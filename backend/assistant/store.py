"""Small, reproducible SQLite knowledge store with bounded local retrieval."""

from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import sqlite3

from .contracts import RetrievedChunk
from .sources import SOURCE_SPECS


_MAX_CHUNK_CHARS = 1_200
_TARGET_CHUNK_CHARS = 900

_QUERY_STOP_TERMS = {
    "当前", "如何", "什么", "哪些", "为什么", "本次", "是否", "影响", "状态", "回答", "说明",
}

_CONCEPT_GROUPS: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (("健康", "电池", "soc", "rul"), ("健康", "healthestimate", "soc", "rul", "能量下界", "容量下界")),
    (("调度", "决策", "发送", "通信", "链路"), ("调度", "决策", "发送", "通信", "链路", "优先级", "窗口")),
    (("证据", "依据", "来源", "引用"), ("证据", "依据", "来源", "引用", "追溯")),
    (("模型", "ai", "人工智能"), ("模型", "learned", "ai", "评分", "推理")),
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip() or fallback
    return fallback


def _chunks(text: str) -> list[str]:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    output: list[str] = []
    current = ""
    for block in blocks:
        parts = [block[index : index + _MAX_CHUNK_CHARS] for index in range(0, len(block), _MAX_CHUNK_CHARS)]
        for part in parts:
            candidate = f"{current}\n\n{part}".strip() if current else part
            if current and len(candidate) > _TARGET_CHUNK_CHARS:
                output.append(current[:_MAX_CHUNK_CHARS])
                current = part
            else:
                current = candidate
    if current:
        output.append(current[:_MAX_CHUNK_CHARS])
    return output


def _terms(value: str) -> list[str]:
    lowered = value.lower()
    latin = re.findall(r"[a-z0-9_]{2,}", lowered)
    chinese_runs = re.findall(r"[\u4e00-\u9fff]{2,}", lowered)
    chinese: list[str] = []
    for run in chinese_runs:
        chinese.extend(run[index : index + 2] for index in range(len(run) - 1))
    return [term for term in dict.fromkeys([*latin, *chinese]) if term not in _QUERY_STOP_TERMS][:48]


def _active_concepts(query: str) -> list[tuple[str, ...]]:
    lowered = query.lower()
    return [evidence for triggers, evidence in _CONCEPT_GROUPS if any(trigger in lowered for trigger in triggers)]


class KnowledgeStore:
    def __init__(self, db_path: Path, repo_root: Path):
        self.db_path = Path(db_path).resolve()
        self.repo_root = Path(repo_root).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._fts_enabled = False
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS collections (
                    name TEXT PRIMARY KEY
                );
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY,
                    source_path TEXT UNIQUE NOT NULL,
                    collection_name TEXT NOT NULL REFERENCES collections(name),
                    title TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    indexed_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY,
                    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    ordinal INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    UNIQUE(document_id, ordinal)
                );
                CREATE TABLE IF NOT EXISTS retrieval_log (
                    id INTEGER PRIMARY KEY,
                    query_summary TEXT NOT NULL,
                    hit_count INTEGER NOT NULL,
                    mode TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )
            try:
                connection.execute(
                    "CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(content, chunk_id UNINDEXED)"
                )
                self._fts_enabled = True
            except sqlite3.OperationalError:
                self._fts_enabled = False
            connection.commit()

    def ensure_index(self) -> None:
        indexed_at = datetime.now(timezone.utc).isoformat()
        with closing(self._connect()) as connection:
            for relative, collection in SOURCE_SPECS:
                source = (self.repo_root / relative).resolve()
                if not source.is_relative_to(self.repo_root) or not source.is_file():
                    continue
                raw = source.read_bytes()
                digest = _sha256(raw)
                text = raw.decode("utf-8")
                connection.execute("INSERT OR IGNORE INTO collections(name) VALUES (?)", (collection,))
                row = connection.execute(
                    "SELECT id, sha256 FROM documents WHERE source_path=?", (relative,)
                ).fetchone()
                if row is not None and row["sha256"] == digest:
                    continue
                if row is None:
                    cursor = connection.execute(
                        "INSERT INTO documents(source_path, collection_name, title, sha256, indexed_at) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (relative, collection, _title(text, source.stem), digest, indexed_at),
                    )
                    document_id = int(cursor.lastrowid)
                else:
                    document_id = int(row["id"])
                    chunk_ids = [item["id"] for item in connection.execute(
                        "SELECT id FROM chunks WHERE document_id=?", (document_id,)
                    )]
                    if self._fts_enabled and chunk_ids:
                        connection.executemany("DELETE FROM chunks_fts WHERE chunk_id=?", ((item,) for item in chunk_ids))
                    connection.execute("DELETE FROM chunks WHERE document_id=?", (document_id,))
                    connection.execute(
                        "UPDATE documents SET collection_name=?, title=?, sha256=?, indexed_at=? WHERE id=?",
                        (collection, _title(text, source.stem), digest, indexed_at, document_id),
                    )
                for ordinal, content in enumerate(_chunks(text)):
                    cursor = connection.execute(
                        "INSERT INTO chunks(document_id, ordinal, content) VALUES (?, ?, ?)",
                        (document_id, ordinal, content),
                    )
                    if self._fts_enabled:
                        connection.execute(
                            "INSERT INTO chunks_fts(content, chunk_id) VALUES (?, ?)",
                            (content, int(cursor.lastrowid)),
                        )
            connection.execute(
                "INSERT INTO metadata(key, value) VALUES ('last_indexed_at', ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (indexed_at,),
            )
            connection.commit()

    def status(self) -> dict[str, object]:
        with closing(self._connect()) as connection:
            counts = {
                "collection_count": connection.execute("SELECT COUNT(*) FROM collections").fetchone()[0],
                "document_count": connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0],
                "chunk_count": connection.execute("SELECT COUNT(*) FROM chunks").fetchone()[0],
            }
            row = connection.execute("SELECT value FROM metadata WHERE key='last_indexed_at'").fetchone()
        return {
            "database": "sqlite",
            "retrieval": "fts5+lexical" if self._fts_enabled else "lexical",
            "last_indexed_at": row[0] if row else None,
            **counts,
        }

    def collections(self) -> list[dict[str, object]]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT c.name, COUNT(DISTINCT d.id) AS documents, COUNT(ch.id) AS chunks "
                "FROM collections c LEFT JOIN documents d ON d.collection_name=c.name "
                "LEFT JOIN chunks ch ON ch.document_id=d.id GROUP BY c.name ORDER BY c.name"
            ).fetchall()
        return [dict(row) for row in rows]

    def search(self, query: str, limit: int = 4) -> list[RetrievedChunk]:
        normalized = query.strip()
        if not normalized:
            return []
        bounded_limit = min(max(int(limit), 1), 8)
        terms = _terms(normalized)
        concepts = _active_concepts(normalized)
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT ch.id, ch.content, d.source_path, d.title, d.collection_name "
                "FROM chunks ch JOIN documents d ON d.id=ch.document_id"
            ).fetchall()
            scored: list[tuple[float, sqlite3.Row]] = []
            for row in rows:
                haystack = f"{row['title']} {row['content']}".lower()
                matches = sum(1 for term in terms if term in haystack)
                if matches == 0:
                    continue
                title_matches = sum(1 for term in terms if term in row["title"].lower())
                concept_matches = sum(
                    min(sum(1 for marker in group if marker in haystack), 3) for group in concepts
                )
                concept_coverage = sum(1 for group in concepts if any(marker in haystack for marker in group))
                stripped_content = row["content"].lstrip()
                structure_penalty = 0.0
                if stripped_content.startswith(("<!--", "|", "```")) or row["content"].count("|") > 18:
                    structure_penalty = 0.28
                raw_score = (
                    matches / max(len(terms), 1)
                    + title_matches * 0.12
                    + concept_matches * 0.18
                    + concept_coverage * 0.22
                    - structure_penalty
                )
                scored.append((raw_score, row))
            scored.sort(key=lambda item: (-item[0], item[1]["source_path"], item[1]["id"]))
            selected = scored[:bounded_limit]
            connection.execute(
                "INSERT INTO retrieval_log(query_summary, hit_count, mode, created_at) VALUES (?, ?, ?, ?)",
                (normalized[:160], len(selected), "hybrid" if self._fts_enabled else "lexical", datetime.now(timezone.utc).isoformat()),
            )
            connection.commit()
        return [
            RetrievedChunk(
                chunk_id=int(row["id"]),
                collection=row["collection_name"],
                title=row["title"],
                source_path=row["source_path"],
                content=row["content"],
                score=round(min(1.0, score), 4),
            )
            for score, row in selected
        ]

    def recent_retrievals(self, limit: int = 10) -> list[dict[str, object]]:
        bounded_limit = min(max(int(limit), 1), 50)
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT query_summary, hit_count, mode, created_at FROM retrieval_log "
                "ORDER BY id DESC LIMIT ?",
                (bounded_limit,),
            ).fetchall()
        return [dict(row) for row in rows]

from pathlib import Path

from backend.assistant.store import KnowledgeStore


def _write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_store_indexes_only_verified_sources_and_returns_relative_citations(tmp_path):
    _write(
        tmp_path,
        "docs/contracts/README.md",
        "# 接口规范\n\nHealthEstimate 包含 SOC 估计、SOC 保守下界、容量下界和能量安全下界。\n",
    )
    _write(
        tmp_path,
        "docs/team/C_materials_dependency_status_2026-11-11.md",
        "# 正式结果\n\n正式实验完成 540 次运行，Learned 域外评估全部选择 idle。\n",
    )
    _write(tmp_path, ".env", "ASSISTANT_API_KEY=must-not-be-indexed")

    store = KnowledgeStore(tmp_path / "knowledge.sqlite3", tmp_path)
    store.ensure_index()

    status = store.status()
    assert status["database"] == "sqlite"
    assert status["document_count"] == 2
    assert status["chunk_count"] >= 2
    assert status["collection_count"] == 2

    hits = store.search("SOC 保守下界如何影响能量安全？", limit=3)
    assert hits
    assert hits[0].source_path == "docs/contracts/README.md"
    assert "SOC 保守下界" in hits[0].content
    assert all(not Path(hit.source_path).is_absolute() for hit in hits)
    assert all(len(hit.content) <= 1_200 for hit in hits)
    assert all("must-not-be-indexed" not in hit.content for hit in hits)


def test_store_handles_chinese_punctuation_and_logs_bounded_retrieval(tmp_path):
    _write(
        tmp_path,
        "docs/contracts/README.md",
        "# 窗口预测\n\n预测窗口记录起止时间、传输速率、丢失概率和预测版本。\n",
    )
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3", tmp_path)
    store.ensure_index()

    hits = store.search("窗口预测：速率、丢失概率？", limit=2)
    assert len(hits) == 1
    assert hits[0].collection == "接口与系统"
    assert 0 < hits[0].score <= 1

    logs = store.recent_retrievals(limit=5)
    assert len(logs) == 1
    assert logs[0]["hit_count"] == 1
    assert "窗口预测" in logs[0]["query_summary"]
    assert "预测窗口记录" not in logs[0]["query_summary"]


def test_store_reindexes_changed_verified_document_without_duplicates(tmp_path):
    relative = "docs/contracts/README.md"
    _write(tmp_path, relative, "# 版本一\n\n健康估计使用保守下界。\n")
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3", tmp_path)
    store.ensure_index()
    first = store.status()

    _write(tmp_path, relative, "# 版本二\n\n健康估计使用保守下界，并记录模型版本。\n")
    store.ensure_index()
    second = store.status()

    assert second["document_count"] == first["document_count"] == 1
    assert second["chunk_count"] == first["chunk_count"] == 1
    assert "模型版本" in store.search("模型版本", limit=1)[0].content


def test_store_prioritizes_health_scheduling_evidence_over_generic_project_risks(tmp_path):
    _write(
        tmp_path,
        "docs/contracts/README.md",
        "# 健康感知调度\n\nHealthEstimate 的 SOC 下界、容量下界与能量下界共同约束通信预算，健康风险升高时调度器优先发送异常摘要。\n",
    )
    _write(
        tmp_path,
        "docs/report/report_v3.md",
        "# 项目风险\n\n当前项目风险影响模型状态，调度实验需要继续复核，决策过程不得美化。\n",
    )
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3", tmp_path)
    store.ensure_index()

    hits = store.search("当前健康状态如何影响调度决策？", limit=2)

    assert hits[0].source_path == "docs/contracts/README.md"
    assert "通信预算" in hits[0].content

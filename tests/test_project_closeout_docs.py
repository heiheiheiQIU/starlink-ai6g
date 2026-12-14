from __future__ import annotations

import csv
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLOSEOUT = ROOT / "archive" / "project_closeout"


def test_closeout_contains_required_knowledge_documents() -> None:
    expected = {
        "README.md",
        "01_最终成果索引.md",
        "02_Idea与技术方法.md",
        "03_成员C工作总结.md",
        "04_问题局限与后续路线.md",
        "05_比赛复盘.md",
        "06_复现与证据地图.md",
        "07_保留清理判定表.md",
        "08_结项验收报告.md",
    }
    assert expected.issubset({path.name for path in CLOSEOUT.glob("*.md")})


def test_closeout_records_project_facts_boundaries_and_member_c_work() -> None:
    combined = "\n".join(path.read_text(encoding="utf-8") for path in CLOSEOUT.glob("*.md"))
    for required in (
        "全国三等奖",
        "180",
        "540/540",
        "Learned",
        "登记合成",
        "成员 C",
        "前端",
        "技术报告",
        "答辩",
        "版本冻结",
        "复现",
        "文档工程",
        "相对路径",
    ):
        assert required in combined
    assert "AI 增益" in combined
    assert "不宣称" in combined or "不得宣称" in combined


def test_final_asset_manifest_matches_files() -> None:
    manifest = CLOSEOUT / "manifests" / "final_assets_sha256.csv"
    with manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) >= 10
    assert set(rows[0]) == {"relative_path", "size_bytes", "sha256", "role"}
    for row in rows:
        asset = ROOT / row["relative_path"]
        assert asset.is_file(), row["relative_path"]
        assert asset.stat().st_size == int(row["size_bytes"])
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        assert digest == row["sha256"]


def test_closeout_uses_relative_paths_for_repository_assets() -> None:
    forbidden = str(ROOT)
    for path in CLOSEOUT.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        assert forbidden not in text
        assert "晋级之路/Final_Product" in text or path.name in {
            "02_Idea与技术方法.md",
            "03_成员C工作总结.md",
            "04_问题局限与后续路线.md",
            "05_比赛复盘.md",
        }


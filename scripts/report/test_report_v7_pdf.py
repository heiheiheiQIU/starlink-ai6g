from __future__ import annotations

import sys
import re
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "docs" / "report" / "星地智调_作品方案_v7_国赛终版候选.pdf"


def main() -> None:
    assert PDF.exists(), PDF
    assert PDF.stat().st_size <= 15 * 1024 * 1024, PDF.stat().st_size
    reader = PdfReader(PDF)
    assert len(reader.pages) == 30, len(reader.pages)
    pages = [(page.extract_text() or "") for page in reader.pages]
    text = "\n".join(pages)
    compact_text = re.sub(r"\s+", "", text)

    assert "人工智能+6G青年创新创业大赛" in pages[0]
    assert "专项赛" not in pages[0]
    assert "作品类型：" not in pages[0]
    assert "目录" not in pages[0]
    assert "目录" in pages[1]
    assert "作品简介" in pages[1]
    assert "附录B：提交与复现清单" in compact_text
    assert "错误!未找到引用源" not in text
    assert "Error! Reference source not found" not in text

    for keyword in ["华南师范大学", "人工智能学院", "秦愉哲", "丘靖伟", "李浩霖", "指导教师", "指导老师", "XA-2026-08"]:
        assert keyword not in text, keyword

    link_count = 0
    targeted_count = 0
    for page in reader.pages:
        for ref in page.get("/Annots", []):
            annotation = ref.get_object()
            if annotation.get("/Subtype") == "/Link":
                link_count += 1
                if "/Dest" in annotation or "/A" in annotation:
                    targeted_count += 1
    assert link_count >= 100, link_count
    assert targeted_count == link_count, (targeted_count, link_count)

    metadata = {str(k): str(v) for k, v in (reader.metadata or {}).items()}
    metadata_text = "\n".join(metadata.values())
    for keyword in ["华南师范大学", "秦愉哲", "丘靖伟", "李浩霖"]:
        assert keyword not in metadata_text, keyword

    print("REPORT_V7_PDF_VERIFY=PASS")
    print(f"pages={len(pages)} bytes={PDF.stat().st_size} links={link_count}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"REPORT_V7_PDF_VERIFY=FAIL: {exc}", file=sys.stderr)
        raise

from __future__ import annotations

import csv
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "toolkits" / "document_engineering" / "technical_report_word"
PYTHON = ROOT / "runs" / "release_doc_env" / "Scripts" / "python.exe"


def test_word_toolkit_has_complete_workflow_and_quality_assets() -> None:
    required = [
        TOOLKIT / "README.md",
        TOOLKIT / "workflow" / "01_需求与模板解析.md",
        TOOLKIT / "workflow" / "02_事实证据与提示词工程.md",
        TOOLKIT / "workflow" / "03_结构与逐章撰写.md",
        TOOLKIT / "workflow" / "04_图表公式三线表.md",
        TOOLKIT / "workflow" / "05_文献题注与交叉引用.md",
        TOOLKIT / "workflow" / "06_Word格式合同.md",
        TOOLKIT / "workflow" / "07_渲染审查与PDF发布.md",
        TOOLKIT / "workflow" / "08_版本冻结与复用.md",
        TOOLKIT / "prompts" / "PROMPT_CHAIN.md",
        TOOLKIT / "checklists" / "AUTHOR_CHECKLIST.md",
        TOOLKIT / "checklists" / "RELEASE_CHECKLIST.md",
        TOOLKIT / "templates" / "technical_report_template.docx",
        TOOLKIT / "scripts" / "build_template.py",
        TOOLKIT / "scripts" / "audit_docx.py",
    ]
    assert all(path.exists() for path in required), [str(path) for path in required if not path.exists()]


def test_word_registries_have_traceable_fields() -> None:
    expected = {
        "FACT_REGISTRY.csv": {"fact_id", "value", "unit", "source", "status", "verified_by", "scope"},
        "CLAIM_EVIDENCE_MATRIX.csv": {"claim_id", "claim", "evidence", "scope", "forbidden_wording", "status"},
        "FIGURE_REGISTRY.csv": {"figure_id", "purpose", "source_data", "generator", "caption", "status"},
        "REFERENCE_REGISTRY.csv": {"reference_id", "title", "source_url", "usage", "verified_by", "status"},
    }
    for name, fields in expected.items():
        with (TOOLKIT / "registries" / name).open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            assert fields.issubset(set(reader.fieldnames or [])), name


def test_word_template_contains_native_structure_and_three_line_table() -> None:
    template = TOOLKIT / "templates" / "technical_report_template.docx"
    with zipfile.ZipFile(template) as package:
        document = package.read("word/document.xml").decode("utf-8")
        styles = package.read("word/styles.xml").decode("utf-8")
        core = package.read("docProps/core.xml").decode("utf-8")

    assert "Heading1" in styles and "Heading2" in styles and "Caption" in styles
    assert 'w:styleId="Title"' in styles
    title_style = styles.split('w:styleId="Title"', 1)[1].split("</w:style>", 1)[0]
    assert "w:pBdr" not in title_style
    assert 'w:color w:val="000000"' in title_style
    assert "TOC" in document
    assert "SEQ Figure" in document and "SEQ Table" in document
    assert "REF fig_architecture" in document
    assert "m:oMath" in document
    assert "w:top" in document and "w:bottom" in document and "w:insideH" in document
    assert "w:insideV" not in document
    assert "模板作者" not in core


def test_word_template_audit_passes_and_toolkit_is_generic() -> None:
    template = TOOLKIT / "templates" / "technical_report_template.docx"
    result = subprocess.run(
        [str(PYTHON), str(TOOLKIT / "scripts" / "audit_docx.py"), str(template)],
        text=True,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    assert report["passed"] is True
    assert report["heading_1_count"] >= 2
    assert report["table_count"] >= 1
    assert report["native_equation_count"] >= 1

    forbidden = ("星地智调", "华南师范大学", "AIC-2026", "C:\\Users\\29929")
    for path in TOOLKIT.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".csv", ".py"}:
            text = path.read_text(encoding="utf-8-sig")
            assert not any(term in text for term in forbidden), (path, forbidden)


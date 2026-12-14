from __future__ import annotations

import csv
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "toolkits" / "document_engineering" / "academic_paper_latex"
PYTHON = ROOT / "runs" / "release_doc_env" / "Scripts" / "python.exe"


def test_academic_toolkit_has_research_paper_contract() -> None:
    expected_dirs = {
        "00_admin", "01_research", "02_literature", "03_data", "04_method",
        "05_experiments", "06_results", "07_figures", "08_paper", "09_ai_log",
        "99_release", "scripts",
    }
    assert expected_dirs.issubset({p.name for p in TOOLKIT.iterdir() if p.is_dir()})
    for relative in (
        "README.md",
        "00_admin/FORMAT_PROFILE.md",
        "01_research/RESEARCH_CONTRACT.md",
        "01_research/CONTRIBUTION_REGISTRY.csv",
        "02_literature/LITERATURE_MATRIX.csv",
        "04_method/SYMBOLS.csv",
        "05_experiments/EXPERIMENT_REGISTRY.csv",
        "06_results/RESULTS_REGISTRY.csv",
        "07_figures/FIGURE_REGISTRY.csv",
        "08_paper/main.tex",
        "08_paper/preamble.tex",
        "08_paper/verified_values.tex",
        "08_paper/CLAIM_EVIDENCE_MATRIX.csv",
        "scripts/quality_gate.py",
        "scripts/generate_verified_values.py",
        "scripts/freeze_manifest.py",
    ):
        assert (TOOLKIT / relative).exists(), relative


def test_paper_section_order_is_general_academic_not_modeling_competition() -> None:
    main = (TOOLKIT / "08_paper/main.tex").read_text(encoding="utf-8")
    required = (
        "01_abstract", "02_introduction", "03_related_work", "04_method",
        "05_experiments", "06_results", "07_discussion", "08_conclusion",
    )
    positions = [main.index(name) for name in required]
    assert positions == sorted(positions)
    assert "问题重述" not in main
    assert "模型假设" not in main
    assert "每小问" not in main


def test_registries_cover_claims_experiments_statistics_and_references() -> None:
    contracts = {
        "01_research/CONTRIBUTION_REGISTRY.csv": {"contribution_id", "claim", "novelty_basis", "evidence", "status"},
        "02_literature/LITERATURE_MATRIX.csv": {"reference_id", "research_question", "method", "finding", "limitation", "verified"},
        "05_experiments/EXPERIMENT_REGISTRY.csv": {"experiment_id", "hypothesis", "dataset", "baseline", "metric", "seed", "command", "status"},
        "06_results/RESULTS_REGISTRY.csv": {"result_id", "experiment_id", "value", "unit", "source_output", "status", "latex_macro"},
        "06_results/STATISTICAL_TESTS.csv": {"test_id", "comparison", "method", "effect_size", "p_value", "status"},
        "07_figures/FIGURE_REGISTRY.csv": {"figure_id", "label", "source_data", "generator", "caption_claim", "status"},
        "08_paper/CITATION_REGISTRY.csv": {"reference_id", "bibliographic_key", "source_url", "claim_supported", "verified_by", "status"},
        "08_paper/CLAIM_EVIDENCE_MATRIX.csv": {"claim_id", "section", "claim", "evidence_type", "evidence_id", "scope", "status"},
    }
    for relative, fields in contracts.items():
        with (TOOLKIT / relative).open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            assert fields.issubset(set(reader.fieldnames or [])), relative


def test_latex_uses_verified_values_semantic_refs_and_three_line_table() -> None:
    main = (TOOLKIT / "08_paper/main.tex").read_text(encoding="utf-8")
    preamble = (TOOLKIT / "08_paper/preamble.tex").read_text(encoding="utf-8")
    sections = "\n".join(p.read_text(encoding="utf-8") for p in (TOOLKIT / "08_paper/sections").glob("*.tex"))
    assert "`" not in sections
    assert "\\input{verified_values.tex}" in main
    assert "\\cref{" in sections
    assert "\\label{eq:" in sections
    assert "\\toprule" in sections and "\\midrule" in sections and "\\bottomrule" in sections
    assert "\\bibliography{references}" in main
    assert "\\detokenize{#1}" in preamble


def test_release_gate_rejects_placeholders_and_sensitive_values(tmp_path: Path) -> None:
    fixture = tmp_path / "paper"
    fixture.mkdir()
    main = fixture / "main.tex"
    gate = TOOLKIT / "scripts" / "quality_gate.py"
    main.write_text("[[CITATION_UNVERIFIED:R1]]", encoding="utf-8")
    blocked = subprocess.run([str(PYTHON), str(gate), "--paper-root", str(fixture), "--mode", "release"], capture_output=True, text=True)
    assert blocked.returncode != 0
    main.write_text("sk-example-secret", encoding="utf-8")
    secret = subprocess.run([str(PYTHON), str(gate), "--paper-root", str(fixture), "--mode", "release"], capture_output=True, text=True)
    assert secret.returncode != 0
    main.write_text("Verified academic text.", encoding="utf-8")
    clean = subprocess.run([str(PYTHON), str(gate), "--paper-root", str(fixture), "--mode", "release"], capture_output=True, text=True)
    assert clean.returncode == 0, clean.stdout + clean.stderr


def test_toolkit_is_generic_and_anonymous() -> None:
    forbidden = ("星地智调", "CUMCM", "华南师范大学", "AIC-2026", "C:\\Users\\29929")
    for path in TOOLKIT.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".csv", ".py", ".tex", ".bib", ".yaml"}:
            text = path.read_text(encoding="utf-8-sig")
            assert not any(term in text for term in forbidden), (path, forbidden)

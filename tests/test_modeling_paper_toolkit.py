from __future__ import annotations

import csv
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLKIT = ROOT / "toolkits" / "document_engineering" / "mathematical_modeling_latex"
PYTHON = ROOT / "runs" / "release_doc_env" / "Scripts" / "python.exe"


def test_modeling_toolkit_has_end_to_end_directory_contract() -> None:
    expected = {
        "00_admin",
        "01_problem",
        "02_data",
        "03_model",
        "04_code",
        "05_results",
        "06_figures",
        "07_paper",
        "08_support",
        "09_ai_log",
        "99_submission",
        "scripts",
    }
    assert expected.issubset({path.name for path in TOOLKIT.iterdir() if path.is_dir()})
    for file in (
        "README.md",
        "00_admin/PROJECT_STATE.md",
        "00_admin/FINAL_REVIEW.md",
        "01_problem/PROBLEM_CONTRACT.md",
        "03_model/DECISIONS.md",
        "05_results/RESULTS_REGISTRY.csv",
        "06_figures/FIGURE_REGISTRY.csv",
        "07_paper/CLAIM_EVIDENCE_MATRIX.md",
        "07_paper/main.tex",
        "07_paper/preamble.tex",
        "07_paper/verified_values.tex",
        "08_support/SUPPORT_MANIFEST.csv",
        "09_ai_log/AI_USAGE_LOG.md",
        "99_submission/README.md",
        "scripts/quality_gate.py",
        "scripts/generate_verified_values.py",
    ):
        assert (TOOLKIT / file).exists(), file


def test_modeling_registries_have_traceability_fields() -> None:
    contracts = {
        "03_model/SYMBOLS.csv": {"symbol_id", "latex", "definition", "unit", "scope", "status"},
        "03_model/PARAMETERS.csv": {"parameter_id", "value", "unit", "source", "status"},
        "03_model/FORMULA_REGISTRY.csv": {"formula_id", "name", "source", "assumptions", "status"},
        "05_results/RESULTS_REGISTRY.csv": {"result_id", "value", "unit", "source_output", "command", "status", "latex_macro"},
        "06_figures/FIGURE_REGISTRY.csv": {"figure_id", "label", "source_data", "generator", "status"},
        "07_paper/CITATION_REGISTRY.csv": {"reference_id", "source_url", "usage", "verified_by", "status"},
        "08_support/SUPPORT_MANIFEST.csv": {"item_id", "relative_path", "purpose", "status"},
    }
    for relative, fields in contracts.items():
        with (TOOLKIT / relative).open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            assert fields.issubset(set(reader.fieldnames or [])), relative


def test_latex_source_uses_semantic_references_and_verified_values() -> None:
    main = (TOOLKIT / "07_paper/main.tex").read_text(encoding="utf-8")
    preamble = (TOOLKIT / "07_paper/preamble.tex").read_text(encoding="utf-8")
    sections = "\n".join(path.read_text(encoding="utf-8") for path in (TOOLKIT / "07_paper/sections").glob("*.tex"))
    combined = main + preamble + sections
    assert "\\input{verified_values.tex}" in main
    assert "\\input{sections/" in main
    assert "\\label{sec:" in sections
    assert "\\label{eq:" in sections
    assert "\\cref{" in sections
    assert "\\Result{" in combined
    assert "\\Pending{" in combined
    assert "\\detokenize{#1}" in preamble
    assert "\\bibliography{references}" in main


def test_quality_gate_rejects_pending_and_accepts_clean_fixture(tmp_path: Path) -> None:
    fixture = tmp_path / "paper"
    fixture.mkdir()
    tex = fixture / "main.tex"
    tex.write_text("Result [[NUMBER_UNVERIFIED:X]]", encoding="utf-8")
    gate = TOOLKIT / "scripts" / "quality_gate.py"

    blocked = subprocess.run([str(PYTHON), str(gate), "--paper-root", str(fixture), "--mode", "release"], capture_output=True, text=True)
    assert blocked.returncode != 0
    assert "NUMBER_UNVERIFIED" in blocked.stdout

    tex.write_text("Verified text only.", encoding="utf-8")
    clean = subprocess.run([str(PYTHON), str(gate), "--paper-root", str(fixture), "--mode", "release"], capture_output=True, text=True)
    assert clean.returncode == 0, clean.stdout + clean.stderr


def test_modeling_toolkit_is_generic_and_contains_no_project_specific_facts() -> None:
    forbidden = ("星地智调", "圆柱形药材", "205824", "AIC-2026", "华南师范大学", "C:\\Users\\29929")
    for path in TOOLKIT.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".csv", ".py", ".tex", ".bib", ".yaml"}:
            text = path.read_text(encoding="utf-8-sig")
            assert not any(term in text for term in forbidden), (path, forbidden)


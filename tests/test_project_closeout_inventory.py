from __future__ import annotations

import csv
import shutil
import subprocess
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "project_closeout_inventory.ps1"
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def test_inventory_generates_required_fields_and_scoped_candidates(tmp_path: Path) -> None:
    assert POWERSHELL, "PowerShell is required"
    repo = tmp_path / "repo"
    project = tmp_path / "project"
    output = tmp_path / "out"
    (repo / "node_modules" / "pkg").mkdir(parents=True)
    (repo / "node_modules" / "pkg" / "index.js").write_text("x", encoding="utf-8")
    (repo / ".pytest_cache").mkdir()
    (repo / ".pytest_cache" / "README.md").write_text("cache", encoding="utf-8")
    (project / "review_worktrees" / "one").mkdir(parents=True)
    (project / "review_worktrees" / "one" / "README.md").write_text("history", encoding="utf-8")

    result = subprocess.run(
        [
            POWERSHELL,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(SCRIPT),
            "-RepoRoot",
            str(repo),
            "-ProjectRoot",
            str(project),
            "-OutputDir",
            str(output),
        ],
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    inventory = read_rows(output / "workspace_inventory.csv")
    candidates = read_rows(output / "cleanup_candidates.csv")
    required = {
        "path",
        "category",
        "file_count",
        "size_bytes",
        "action",
        "reason",
        "recoverability",
        "status",
    }
    assert inventory and required.issubset(inventory[0])
    assert candidates and required.issubset(candidates[0])
    assert any(row["path"].endswith("node_modules") for row in candidates)
    assert any(row["path"].endswith("review_worktrees") for row in candidates)

    allowed = (repo.resolve(), project.resolve())
    for row in inventory + candidates:
        resolved = Path(row["path"]).resolve()
        assert any(resolved == root or root in resolved.parents for root in allowed)


def test_inventory_marks_only_regenerable_paths_for_deletion(tmp_path: Path) -> None:
    assert POWERSHELL, "PowerShell is required"
    repo = tmp_path / "repo"
    project = tmp_path / "project"
    output = tmp_path / "out"
    (repo / "node_modules").mkdir(parents=True)
    (project / "review_worktrees").mkdir(parents=True)

    subprocess.run(
        [
            POWERSHELL,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(SCRIPT),
            "-RepoRoot",
            str(repo),
            "-ProjectRoot",
            str(project),
            "-OutputDir",
            str(output),
        ],
        text=True,
        capture_output=True,
        check=True,
    )

    candidates = read_rows(output / "cleanup_candidates.csv")
    node = next(row for row in candidates if row["path"].endswith("node_modules"))
    reviews = next(row for row in candidates if row["path"].endswith("review_worktrees"))
    assert node["action"] == "delete"
    assert node["status"] == "approved_regenerable"
    assert reviews["action"] == "review"
    assert reviews["status"] == "manual_review_required"


import json
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.api.main import create_app
from backend.sandbox import GOLDEN_AXES, compile_sandbox_axes


def _write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def _run(root: Path, *, identity: str, status: str = "completed", with_snapshot: bool = True) -> Path:
    folder = root / "sandbox" / identity
    compiled = compile_sandbox_axes(GOLDEN_AXES["S3"], 7)
    _write_json(folder / "status.json", {
        "run_id": identity,
        "status": status,
        "progress": 1.0 if status == "completed" else 0.4,
        "active_policies": [] if status == "completed" else ["edf"],
        "error": None,
    })
    _write_json(folder / "config.json", {
        "schema_version": "1.0",
        "config": {"kind": "sandbox_axes", "compiler_version": "sandbox-axis-v1", "axes": GOLDEN_AXES["S3"]},
        "policy_ids": ["edf"],
        "seed": 7,
    })
    _write_json(folder / "compiled_config.json", compiled)
    _write_json(folder / "sandbox.json", {
        "source": "synthetic/sandbox",
        "compiler_version": "sandbox-axis-v1",
        "axes": GOLDEN_AXES["S3"],
        "config_hash": "a" * 64,
        "compiler_sha256": "b" * 64,
    })
    if with_snapshot:
        snapshot = {
            "event_id": 9,
            "run_id": identity,
            "policy_id": "edf",
            "sim_time_s": 6.0,
            "event_type": "snapshot",
            "task_id": None,
            "block_id": None,
            "payload_bytes": 0,
            "overhead_bytes": 0,
            "energy_Wh": 9.7,
            "reason_code": None,
            "data": {
                "soc_est": 0.485,
                "energy_est_Wh": 9.7,
                "energy_lower_Wh": 9.5,
                "queue_count": 2,
                "forecast_energy_band": None,
                "policy_version": "manual-r3-v1",
                "evaluation_truth": None,
                "reason_codes": ["FORECAST_BAND_UNAVAILABLE"],
            },
        }
        (folder / "events.jsonl").write_text(json.dumps(snapshot) + "\n", encoding="utf-8")
    return folder


def test_run_context_returns_source_health_windows_and_latest_snapshot(tmp_path):
    root = tmp_path / "runs"
    identity = "sandbox_run_" + "a" * 32
    _run(root, identity=identity)

    with TestClient(create_app(root)) as client:
        response = client.get(f"/runs/{identity}/context")

    assert response.status_code == 200
    body = response.json()
    assert body["run_id"] == identity
    assert body["status"] == "completed"
    assert body["data_source"] == "standard_scenario"
    assert body["health"]["soc_est"] == 0.5
    assert body["health"]["soc_lower"] == pytest.approx(0.49)
    assert body["health"]["capacity_Wh_est"] == 20.0
    assert body["health"]["capacity_lower_Wh"] == 20.0
    assert body["health"]["energy_lower_Wh"] == pytest.approx(9.8)
    assert body["health"]["rul_est"] is None
    assert body["health"]["rul_unit"] is None
    assert body["health"]["uncertainty_method"] == "synthetic_fixed_bounds"
    assert body["health"]["model_version"] == "sandbox-axis-v1"
    assert body["health"]["observed_at_s"] == 0.0
    assert body["health"]["available_at_s"] == 0.0
    assert body["health"]["reason_codes"] == ["RUL_UNAVAILABLE"]
    assert body["forecast_windows"][0]["window_id"] == "W1"
    assert body["forecast_windows"][0]["rate_profile"][0]["robust_bps"] == 16384.0
    assert body["forecast_windows"][0]["loss_profile"][0]["robust_loss_prob"] == 0.1
    assert body["latest_snapshot"]["energy_lower_Wh"] == 9.5
    assert body["latest_snapshot"]["forecast_energy_band"] is None
    assert body["latest_snapshot"]["reason_codes"] == ["FORECAST_BAND_UNAVAILABLE"]
    assert body["evidence"] == ["compiled_config.json", "sandbox.json", "events.jsonl"]
    assert str(tmp_path) not in response.text


def test_run_context_preserves_running_state_and_missing_snapshot(tmp_path):
    root = tmp_path / "runs"
    identity = "sandbox_run_" + "b" * 32
    with TestClient(create_app(root)) as client:
        _run(root, identity=identity, status="running", with_snapshot=False)
        response = client.get(f"/runs/{identity}/context")

    assert response.status_code == 200
    assert response.json()["status"] == "running"
    assert response.json()["latest_snapshot"] is None
    assert response.json()["health"]["rul_est"] is None
    assert response.json()["health"]["reason_codes"] == ["RUL_UNAVAILABLE"]


def test_run_context_rejects_unknown_or_malformed_identity(tmp_path):
    app = create_app(tmp_path / "runs")
    with TestClient(app) as client:
        assert client.get("/runs/run_" + "c" * 32 + "/context").status_code == 404
    try:
        app.state.service.context("../outside")
    except Exception as error:
        assert getattr(error, "body", {}).get("code") == "RUN_NOT_FOUND"
    else:
        raise AssertionError("malformed identity must be rejected")

import hashlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
RELEASE = "docs/evidence/B/unified_release_2026-11-12/release.json"
RAW_ANALYSIS = "docs/evidence/B/delegated_execution_2026-11-10/analysis"
RECEIPT = "docs/evidence/C/offline_second_machine_2026-11-10/C_receipt.json"
COMPLETE_ACCEPTANCE = "docs/acceptance/C_complete_release_package_acceptance_2026-11-13.md"


def read_json(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def sha256(relative_path):
    return hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def claims():
    return read_json("docs/materials/claims_spec.json")["claims"]


@pytest.mark.parametrize(
    ("claim_id", "source"),
    [
        ("claim-X1", RELEASE),
        ("claim-X2", RELEASE),
        ("claim-X3", RELEASE),
        ("claim-R1", RECEIPT),
        ("claim-R2", COMPLETE_ACCEPTANCE),
    ],
)
def test_national_final_claim_has_signed_status_and_bound_source(claims, claim_id, source):
    assert claims.get(claim_id, {}).get("status") == "signed_off"
    claim = claims[claim_id]
    assert claim["source"] == source
    assert claim["sha256"] == sha256(source)


def test_signed_claims_have_scope_and_forbidden_wording(claims):
    for claim_id, claim in claims.items():
        if claim["status"] == "signed_off":
            assert claim["scope"].strip(), claim_id
            forbidden = claim.get("forbidden_claims")
            assert isinstance(forbidden, list), claim_id
            assert forbidden and all(item.strip() for item in forbidden), claim_id


def test_formal_overall_claim_uses_released_result(claims):
    claim = claims["claim-X1"]
    assert claim.get("sha256") == "c26a97658b0bf366d241f23ee79c7e9dc8e304661f851cc15f3eb29ef52cfb29"
    assert claim["release_version"] == read_json(RELEASE)["release_version"] == "formal-v2-release-20261112-v1"
    assert claim["release_status"] == read_json(RELEASE)["release_status"] == "released"
    value = claim["value"]
    assert value["cell_count"] == 18
    assert value["trajectories_per_cell"] == 10
    assert value["registered_inputs"] == 180
    assert value["completed_runs_by_policy"] == {"edf": 180, "value": 180, "learned": 180}
    assert value["completed_policy_runs"] == value["expected_policy_runs"] == 540
    assert value["failed_policy_runs"] == value["missing_policy_runs"] == 0
    assert value["failed_attempts"] == value["retries"] == 0
    assert value["policy_weighted_on_time_rate"] == {
        "edf": 0.4653873291265777, "value": 0.511472638980967, "learned": 0.0,
    }


def test_paired_claim_preserves_the_negative_pointwise_verdicts(claims):
    claim = claims["claim-X2"]
    value = claim["value"]
    assert value is not None
    comparison_intervals = {
        "learned-edf": (-0.4653873291265777, [-0.49422782912931634, -0.43592598002654237]),
        "learned-value": (-0.5114726389809671, [-0.5385503136194323, -0.4831265616824757]),
    }
    assert value["multiplicity"] == "pointwise_intervals_no_familywise_claim"
    for name, (mean_delta, ci95) in comparison_intervals.items():
        assert value["comparisons"][name] == {
            "mean_delta": mean_delta, "ci95": ci95, "paired_count": 180,
            "formal_verdict": "负", "statistical_verdict": "负",
        }
    paired_deltas = f"{RAW_ANALYSIS}/paired_deltas.csv"
    assert claim["bound_artifacts_sha256"][paired_deltas] == sha256(paired_deltas)
    assert sha256(paired_deltas) == "353f7f589739d2d760ffab415aeb3d79cb59317956e3c6d44ad21134cb2efcf9"


def test_boundary_claim_records_all_idle_without_fallback(claims):
    claim = claims["claim-X3"]
    value = claim["value"]
    assert value is not None
    assert value["failed_policy_runs"] == value["missing_policy_runs"] == value["retries"] == 0
    assert value["learned_idle_actions"] == value["learned_decisions"] == 2160
    assert value["fallback_count"] == 0
    assert value["energy_violation_segments"] == {"edf": 0, "value": 0, "learned": 0}
    ledger = f"{RAW_ANALYSIS}/failure_ledger.csv"
    assert claim["bound_artifacts_sha256"][ledger] == sha256(ledger)
    assert sha256(ledger) == "cbf4f349d9c1d17d214a2d2d9970ea57039052a8a4ae220b45df292e39d65900"


def test_offline_claims_distinguish_second_machine_and_complete_package(claims):
    receipt = claims["claim-R1"]["value"]
    assert receipt is not None
    assert receipt["receipt_status"] == "accepted_with_notes"
    assert receipt["executed_on_distinct_physical_machine"] is True
    assert receipt["package_sha256"] == "8b79351f35447fd8764451bfa0151447316dbd90f16b0be1d8f15bbd212664f4"
    assert set(receipt["passed_checks"]) == {
        "S1", "S2", "S3", "parameter_change_and_new_run_id", "shared_run_id_across_pages",
        "policy_separated_replay", "paged_events_match_export", "browser_export_download",
        "engineering_and_negative_AI_results_distinguished",
    }
    complete = claims["claim-R2"]["value"]
    assert complete["receipt_status"] == "accepted_with_scope"
    assert complete["package_sha256"] == "47d21b4186a2ea663e190ff9eaf0f81ce28ad2db3643c1be4c0f780d85a88967"
    assert complete["zip_members"] == 132
    assert complete["frozen_payloads"] == complete["passed_hash_checks"] == 131
    assert complete["rag_inventory"] == {"documents": 8, "chunks": 77, "collections": 4}


def test_generated_registry_matches_spec_and_data_recovery_is_pending(claims):
    assert read_json("docs/report/claim_values.json")["claims"] == claims
    assert claims["claim-A1"]["status"] == "pending"
    assert claims["claim-A1"]["value"] is None


def test_generated_registry_uses_repository_stable_lf_bytes():
    registry = (ROOT / "docs/report/claim_values.json").read_bytes()
    assert b"\r\n" not in registry
    assert registry.endswith(b"\n")
    assert json.loads(registry)["generated_from"] == "docs/materials/claims_spec.json"


def test_historical_raw_summary_stays_pending_and_byte_identical():
    summary = f"{RAW_ANALYSIS}/summary.json"
    assert read_json(summary)["result_signoff"] == "pending"
    assert sha256(summary) == "872a71029783ca4100ed8d4e6cfec79261f9c7eaaca65b10362ce53a9ffdbae9"

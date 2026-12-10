"""End-to-end detection against the accepted independent Phase 3 manifest."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import func, insert, select
from sqlalchemy.exc import IntegrityError

from app.detection.model import Policy
from app.detection.schema import detection_findings, detection_observations, detection_runs
from app.detection.service import read_detection_run, run_detection
from app.phase3_access import issue_import_token
from app.phase3_generate import generate
from app.phase3_import import import_file
from app.phase3_seed import create_demo, reset_demo
from test_phase3_postgres import database


def load_fixture(engine, organization_id, root, **size):
    counts, _ = generate(root, **size)
    for source, expected in counts.items():
        path = root / f"{source}.csv"
        result = import_file(engine, organization_id, source, path.name, path.read_bytes())
        assert result["accepted"] == expected


def issue_token(engine, tenant):
    return issue_import_token(engine, tenant, expires_at=datetime.now(timezone.utc) + timedelta(hours=1))


def test_accepted_manifest_evaluation(database, tmp_path):
    engine, (tenant, _) = database
    load_fixture(engine, tenant, tmp_path)
    run = run_detection(engine, tenant, issue_token(engine, tenant), Policy(date(2025, 12, 31)))

    manifest_bytes = (tmp_path / "ground_truth.json").read_bytes()
    assert hashlib.sha256(manifest_bytes).hexdigest() == (
        "a4ca5ab9c2b0ebb1d85911d6431c230a00349e06d2cc404cca1b4381da6a9283"
    )
    manifest = json.loads(manifest_bytes)
    families = {
        "missing_invoice": ("A", "A.UNBILLED"),
        "underbilling": ("B", "B.UNDERBILLED"),
        "unauthorized_discount": ("C", "C.UNAUTHORIZED_DISCOUNT"),
        "unallocated_payment_balance": ("D", "D.UNALLOCATED"),
    }
    expected = {module: {} for module, _ in families.values()}
    actual = {module: {} for module in expected}
    legitimate = set()
    for item in manifest:
        family = families.get(item["scenario"])
        if family is None:
            legitimate.add(item["reference"])
        else:
            module, code = family
            expected[module][(code, item["reference"])] = Decimal(item["expected"]) - Decimal(item["actual"])

    for finding in run["findings"]:
        module = finding["evidence"]["module"]
        identity = (finding["rule_code"], finding["subject_reference"])
        assert identity not in actual[module]
        actual[module][identity] = finding["discrepancy"]
        assert finding["evidence"]["source_references"]
        assert all(len(row["source_sha256"]) == 64 for row in finding["evidence"]["source_references"])

    results = {}
    for module in expected:
        known, detected = expected[module], actual[module]
        hits = known.keys() & detected.keys()
        false_positive = detected.keys() - known.keys()
        false_negative = known.keys() - detected.keys()
        results[module] = {
            "true_positives": len(hits), "false_positives": sorted(false_positive),
            "false_negatives": sorted(false_negative),
            "precision": len(hits) / len(detected) if detected else None,
            "recall": len(hits) / len(known) if known else None,
            "detected_discrepancy_myr": str(sum(detected.values(), Decimal("0.00"))),
        }
    print("PHASE4_EVALUATION " + json.dumps({
        "modules": results, "summary": run["summary"], "manifest_count": len(manifest),
        "legitimate_count": len(legitimate), "source_sha256": run["source_sha256"],
    }, sort_keys=True))
    assert len(legitimate) == 105
    assert not ({reference for findings in actual.values() for _, reference in findings} & legitimate)
    assert actual == expected
    assert run["source_sha256"] == "1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8"
    assert run["summary"]["findings_by_module"] == {"A": 15, "B": 15, "C": 15, "D": 15}
    assert run["summary"]["suspected_revenue_exposure"] == "69541.35"
    assert run["summary"]["outstanding_receivables"] == "1500.00"
    assert run["summary"]["variances_by_classification"]["unallocated_cash"] == "1125.00"
    assert run["summary"]["verified_recovered_revenue"] == "0.00"


def test_run_idempotency_versioned_evidence_and_tenant_isolation(database, tmp_path):
    engine, (first, second) = database
    load_fixture(engine, first, tmp_path, customers=2, contracts=3)
    first_token = issue_token(engine, first)
    second_token = issue_token(engine, second)
    policy = Policy(date(2025, 12, 31))

    with pytest.raises(PermissionError):
        run_detection(engine, first, second_token, policy)
    with ThreadPoolExecutor(max_workers=2) as pool:
        original, repeat = sorted(pool.map(
            lambda _: run_detection(engine, first, first_token, policy), range(2)
        ), key=lambda run: run["reused"])
    assert original["run_id"] == repeat["run_id"]
    assert not original["reused"] and repeat["reused"]
    assert len(original["findings"]) == 4
    assert original["findings"] == repeat["findings"]
    assert read_detection_run(engine, first, first_token, original["run_id"])["findings"] == original["findings"]
    with pytest.raises(PermissionError):
        read_detection_run(engine, first, second_token, original["run_id"])
    with pytest.raises(LookupError):
        read_detection_run(engine, second, second_token, original["run_id"])

    different_policy = Policy(policy.as_of, payment_grace_days=45)
    revised = run_detection(engine, first, first_token, different_policy)
    assert revised["run_id"] != original["run_id"]
    assert {row["finding_id"] for row in revised["findings"]} == {
        row["finding_id"] for row in original["findings"]
    }
    assert read_detection_run(engine, first, first_token, original["run_id"])["findings"] == original["findings"]
    empty_run = run_detection(engine, second, second_token, policy)
    assert not empty_run["findings"]

    with engine.begin() as conn:
        def count(table):
            return conn.scalar(select(func.count()).select_from(table).where(table.c.organization_id == first))

        assert count(detection_runs) == 2
        assert count(detection_findings) == 4
        assert count(detection_observations) == 8
        with pytest.raises(IntegrityError), conn.begin_nested():
            conn.execute(insert(detection_observations).values(
                organization_id=second, run_id=empty_run["run_id"],
                finding_id=original["findings"][0]["finding_id"], classification="outstanding_receivable",
                currency="MYR", expected_amount=1, actual_amount=0, discrepancy=1, suspected_exposure=0,
                priority="low", evidence={},
            ))



def test_historical_cutoff_and_demo_reset_remove_saved_detection(database, tmp_path):
    from app.phase3_schema import metadata
    from sqlalchemy import delete

    engine, _ = database
    demo = create_demo(engine, seed=2026, customers=2, contracts=3)
    try:
        load_fixture(engine, demo, tmp_path, customers=2, contracts=3)
        token = issue_token(engine, demo)
        early = run_detection(engine, demo, token, Policy(date(2025, 3, 22)))
        assert not early["findings"]
        late = run_detection(engine, demo, token, Policy(date(2025, 3, 23)))
        assert [(finding["rule_code"], finding["subject_reference"]) for finding in late["findings"]] == [
            ("A.UNBILLED", "K0000-03")
        ]
        assert late["source_sha256"] == early["source_sha256"]
        assert late["run_id"] != early["run_id"]
        reset_demo(engine, demo)
        with engine.connect() as conn:
            for table in (detection_runs, detection_findings, detection_observations):
                assert not conn.scalar(select(func.count()).select_from(table).where(
                    table.c.organization_id == demo
                ))
    finally:
        reset_demo(engine, demo)
        with engine.begin() as conn:
            for table, owner_key in ((metadata.tables["demo_tenants"], "organization_id"),
                                      (metadata.tables["organizations"], "id")):
                conn.execute(delete(table).where(table.c[owner_key] == demo))


def test_equal_source_fingerprints_keep_distinct_tenant_runs(database, tmp_path):
    engine, (first, second) = database
    for tenant in (first, second):
        load_fixture(engine, tenant, tmp_path, customers=2, contracts=3)
    first_token = issue_token(engine, first)
    second_token = issue_token(engine, second)
    policy = Policy(date(2025, 12, 31))

    first_run = run_detection(engine, first, first_token, policy)
    second_run = run_detection(engine, second, second_token, policy)
    assert first_run["source_sha256"] == second_run["source_sha256"]
    assert first_run["run_id"] != second_run["run_id"]
    with pytest.raises(LookupError):
        read_detection_run(engine, second, second_token, first_run["run_id"])

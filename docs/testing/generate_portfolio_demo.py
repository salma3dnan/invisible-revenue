"""Rebuild the public snapshot using only generated source files and a fresh in-memory database."""

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine, insert

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
from app.detection.model import Policy
from app.detection.service import execute_detection
from app.phase3_generate import generate
from app.phase3_import import import_file
from app.workspace.schema import metadata

TARGET = ROOT / "frontend/app/demo/snapshot.json"


def build_snapshot():
    engine = create_engine("sqlite://")
    metadata.create_all(engine)
    with engine.begin() as conn:
        conn.execute(insert(metadata.tables["organizations"]).values(id=1, name="Synthetic portfolio"))
    with TemporaryDirectory() as directory:
        source = Path(directory)
        counts, _ = generate(source, customers=2, contracts=3)
        documents = {}
        for table, count in counts.items():
            path = source / f"{table}.csv"
            imported = import_file(engine, 1, table, path.name, path.read_bytes())
            if imported["accepted"] != count:
                raise ValueError(f"Unexpected imported row count for {table}")
            with path.open(newline="") as stream:
                documents[path.name] = dict(enumerate(csv.DictReader(stream), start=2))

        with engine.begin() as conn:
            run = execute_detection(conn, 1, Policy(date(2025, 12, 31)), include_findings=True)

    cases = []
    for row in run["findings"]:
        evidence = row["evidence"]
        cases.append({
            "id": row["finding_id"][:12],
            **{key: row[key] for key in ("rule_code", "subject_reference", "classification", "priority")},
            **{key: format(row[key], ".2f") for key in ("expected_amount", "actual_amount", "discrepancy")},
            **{key: evidence[key] for key in ("module", "explanation", "recommended_action")},
            "documents": [
                {
                    "table": entry["table"], "file": entry["source_file"],
                    "row": entry["source_row"], "sha256": entry["source_sha256"],
                    "fields": documents[entry["source_file"]][entry["source_row"]],
                }
                for entry in evidence["source_references"]
            ],
        })
    return {
        "reporting_date": run["reporting_date"].isoformat(), "rule_version": run["rule_version"],
        "source_sha256": run["source_sha256"], "summary": run["summary"], "cases": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    encoded = json.dumps(build_snapshot(), indent=2, sort_keys=True) + "\n"
    if parser.parse_args().check:
        if TARGET.read_text() != encoded:
            raise SystemExit("The public snapshot differs from the generated detection results.")
        print("Public synthetic snapshot matches generated detection results.")
    else:
        TARGET.write_text(encoded)

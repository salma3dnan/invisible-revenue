"""Measure the interactive API against a disposable PostgreSQL organization."""
import base64
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from uuid import uuid4

import httpx
import sqlalchemy as sa

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.phase3_generate import generate


def main():
    base = os.environ.get("FOUNDATION_BASE_URL", "http://localhost:3000")
    database = os.environ.get("PHASE9_DATABASE_URL")
    timings = defaultdict(list)
    with httpx.Client(base_url=base, headers={"Origin": base}, timeout=120) as client, TemporaryDirectory() as directory:
        def request(method, path, stage, expected=200, **kwargs):
            start = perf_counter()
            response = client.request(method, path, **kwargs)
            timings[stage].append(round((perf_counter() - start) * 1000, 1))
            assert response.status_code == expected, (stage, response.status_code, response.text[:300])
            return response

        request("POST", "/api/account/register", "register", expected=201, json={
            "email": f"workload-{uuid4().hex}@example.invalid", "password": f"Disposable workload {uuid4().hex}",
        })
        org = request("POST", "/api/account/organizations", "onboarding", expected=201,
                      json={"name": "Synthetic workload archive"}).json()["id"]
        root = f"/api/financial/{org}"
        fixture = Path(directory)
        counts, _ = generate(fixture)
        byte_count = 0
        for table, count in counts.items():
            path = fixture / f"{table}.csv"
            source = path.read_bytes()
            byte_count += len(source)
            accepted = request("POST", f"{root}/imports", f"import_{table}", json={
                "table": table, "filename": path.name, "content": base64.b64encode(source).decode(), "confirm": True,
            }).json()["accepted"]
            assert accepted == count
        run = request("POST", f"{root}/runs", "detection", json={"as_of": "2025-12-31"}).json()
        assert run["summary"]["finding_count"] == 60
        request("GET", f"{root}/records", "record_page", params={"kind": "contracts", "offset": 700})
        page = request("GET", f"{root}/findings", "finding_page", params={"limit": 25}).json()
        assert page["next_offset"] == 25
        report = request("POST", f"{root}/reports", "report_create", expected=201, json={}).json()["id"]
        export = f"{root}/reports/{report}/download"
        sizes = {}
        for extension in ("csv", "pdf"):
            data = request("GET", export, extension, params={"format": extension, "kind": "findings"})
            sizes[extension] = len(data.content)

        def read_page(offset):
            return request("GET", f"{root}/findings", "concurrent_findings", params={"offset": offset}).status_code

        started = perf_counter()
        with ThreadPoolExecutor(6) as pool:
            assert list(pool.map(read_page, [0, 25, 50, 0, 25, 50])) == [200] * 6
        concurrent_wall = round((perf_counter() - started) * 1000, 1)
        if database:
            engine = sa.create_engine(database)
            with engine.begin() as conn:
                conn.execute(sa.text("SELECT id FROM organizations WHERE id=:org FOR UPDATE"), {"org": org})
                request("POST", f"{root}/reports", "contended_report", expected=503, json={})
            request("POST", f"{root}/reports", "report_after_lock", expected=201, json={})
            engine.dispose()
        print(json.dumps({"rows": sum(counts.values()), "import_bytes": byte_count, "findings": 60,
                          "fingerprint": run["source_sha256"], "export_bytes": sizes,
                          "concurrent_wall_ms": concurrent_wall, "milliseconds": timings}, indent=2))


if __name__ == "__main__":
    main()

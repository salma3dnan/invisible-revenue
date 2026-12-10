"""Keep case exposure from reserving the same obligation across snapshots."""

from fastapi import HTTPException
from sqlalchemy import insert, select

from app.workspace.schema import exposure_scopes, review


def schedule_scope(subject_table, subject_ref, evidence):
    if subject_table == "billing_schedules":
        return {subject_ref}
    return set(evidence.get("calculation_inputs", {}).get("schedule_attribution", {}))


def confirmed_scopes(conn, org):
    claims = (
        select(exposure_scopes.c.schedule_ref, review.c.confirmed_run_id)
        .join(review, (review.c.organization_id == exposure_scopes.c.organization_id)
              & (review.c.finding_id == exposure_scopes.c.finding_id))
        .where(exposure_scopes.c.organization_id == org)
    )
    return dict(conn.execute(claims).all())


def register_claim(conn, org, finding_id, case, observed):
    scopes = schedule_scope(case["subject_table"], case["subject_reference"], observed["evidence"])
    if not scopes:
        raise HTTPException(422, "Confirmed exposure requires an attributable billing schedule.")
    existing = confirmed_scopes(conn, org)
    if any(ref in existing and existing[ref] != observed["run_id"] for ref in scopes):
        raise HTTPException(409, "This billing schedule already supports confirmed exposure on another observation run.")
    conn.execute(insert(exposure_scopes), [
        {"organization_id": org, "finding_id": finding_id, "schedule_ref": ref} for ref in sorted(scopes)
    ])

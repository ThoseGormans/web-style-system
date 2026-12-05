"""Check a project's ordered specialist reviews against the frozen implementation plan."""
from datetime import datetime

from worksheet_io import safe_local_path


def ordered_roles(roles):
    if (not isinstance(roles, list) or any(not isinstance(r, str) or not r.strip() for r in roles)
            or len(set(roles)) != len(roles)):
        raise ValueError("specialistSequence must list distinct required review roles in project order.")
    return roles


def _instant(value):
    try:
        instant = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("A specialist review requires a dated start and finish with time zone.") from exc
    if instant.utcoffset() is None:
        raise ValueError("Use time zones when recording sequential reviews.")
    return instant


def review_specialists(root, required_roles, ledger, source_sha256):
    """Return the paths to seal. Unfinished reviews may be reported as gaps."""
    if not ordered_roles(required_roles):
        return []
    rows = ledger.get("specialistReviews")
    if (not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows)
            or [row.get("role") for row in rows] != required_roles):
        raise ValueError("Account for each specialist in the order required by the approved plan.")
    files = []
    previous_finish = None
    missing = False
    all_passed = True
    for row in rows:
        status = row.get("status")
        if status in ("blocked", "uninspected"):
            if not isinstance(row.get("reason"), str) or not row["reason"].strip():
                raise ValueError("Give the reason the required specialist review is incomplete.")
            missing = True
            all_passed = False
            continue
        if (missing or status not in ("passed", "failed") or row.get("sourceSha256") != source_sha256
                or not isinstance(row.get("reviewer"), str) or not row["reviewer"].strip()):
            raise ValueError("A completed specialist review needs its reviewer, final source and completed prerequisite.")
        start, end = _instant(row.get("startedAt")), _instant(row.get("finishedAt"))
        if end < start or (previous_finish is not None and start < previous_finish):
            raise ValueError("Required specialist reviews must run sequentially.")
        safe_local_path(root, row.get("evidence"))
        files.append(row["evidence"])
        previous_finish = end
        if status == "failed":
            all_passed = False
    if not all_passed and any(row.get("status") == "verified" or "verified" in row.get("checks", {}).values()
                              for row in ledger["findings"]):
        raise ValueError("The required specialist sequence is incomplete for this implementation scope.")
    return files

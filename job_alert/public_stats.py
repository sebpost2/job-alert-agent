"""Public counters: what the agent has done so far, as a small JSON anyone can read.

Counts only. No titles, companies, reasons or URLs leave the database through here.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Sequence


def build(
    totals: Mapping[str, Any],
    sources: Sequence[Mapping[str, Any]],
    *,
    runs: int | None,
    now: datetime,
) -> dict[str, Any]:
    """Shape `db.stats` + `db.source_counts` into the published document.

    `runs` is the pipeline's run number on GitHub Actions (None when run locally).
    """
    first_seen = [s["first_seen"] for s in sources if s["first_seen"] is not None]
    return {
        "generated_at": now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "since": min(first_seen).astimezone(timezone.utc).date().isoformat() if first_seen else None,
        "jobs": totals.get("total", 0),
        "scored": totals.get("scored", 0),
        "fit": totals.get("fit_count", 0),
        "stretch": totals.get("stretch_count", 0),
        "skip": totals.get("skip_count", 0),
        "notified": totals.get("notified", 0),
        "by_source": {s["source"]: s["jobs"] for s in sources},
        "runs": runs,
    }

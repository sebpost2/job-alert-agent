"""Tests for the published counters: the shape is a contract with whoever reads stats.json."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from job_alert import public_stats

NOW = datetime(2026, 12, 22, 4, 0, 12, tzinfo=timezone.utc)
TOTALS = {
    "total": 100,
    "scored": 98,
    "fit_count": 5,
    "stretch_count": 10,
    "skip_count": 83,
    "notified": 4,
}
LIMA = timezone(timedelta(hours=-5))


def test_build_maps_totals_and_sources() -> None:
    sources = [
        {"source": "getonboard", "jobs": 60, "first_seen": datetime(2026, 5, 22, 6, 30, tzinfo=timezone.utc)},
        {"source": "remoteok", "jobs": 40, "first_seen": datetime(2026, 5, 23, 4, 0, tzinfo=timezone.utc)},
    ]

    assert public_stats.build(TOTALS, sources, runs=418, now=NOW) == {
        "generated_at": "2026-12-22T04:00:12Z",
        "since": "2026-05-22",
        "jobs": 100,
        "scored": 98,
        "fit": 5,
        "stretch": 10,
        "skip": 83,
        "notified": 4,
        "by_source": {"getonboard": 60, "remoteok": 40},
        "runs": 418,
    }


def test_build_on_an_empty_database() -> None:
    doc = public_stats.build({}, [], runs=None, now=NOW)

    assert doc["since"] is None
    assert doc["jobs"] == 0
    assert doc["by_source"] == {}
    assert doc["runs"] is None


def test_build_reports_dates_in_utc() -> None:
    # 23:30 on the 21st in Lima is already the 22nd in UTC, for both timestamps.
    late = datetime(2026, 5, 21, 23, 30, tzinfo=LIMA)
    sources = [{"source": "remoteok", "jobs": 1, "first_seen": late}]

    doc = public_stats.build(TOTALS, sources, runs=1, now=datetime(2026, 12, 21, 23, 30, tzinfo=LIMA))

    assert doc["since"] == "2026-05-22"
    assert doc["generated_at"] == "2026-12-22T04:30:00Z"


def test_build_publishes_counts_only() -> None:
    sources = [{"source": "remoteok", "jobs": 1, "first_seen": NOW}]

    doc = public_stats.build(TOTALS, sources, runs=1, now=NOW)

    assert set(doc) == {
        "generated_at", "since", "jobs", "scored", "fit", "stretch", "skip", "notified", "by_source", "runs",
    }

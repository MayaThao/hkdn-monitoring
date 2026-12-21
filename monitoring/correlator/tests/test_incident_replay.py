from datetime import UTC, datetime

import pytest

from monitoring.correlator.incident_replay import is_replayed_firing


RESTARTED_AT = datetime(2026, 12, 16, 10, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("status", "starts_at", "expected"),
    [
        ("firing", "2026-12-16T09:58:00Z", True),
        ("firing", "2026-12-16T16:58:00+07:00", True),
        ("firing", "2026-12-16T10:00:00Z", False),
        ("firing", "2026-12-16T10:01:00Z", False),
        ("resolved", "2026-12-16T09:58:00Z", False),
        ("firing", "2026-12-16T09:58:00", False),
        ("firing", "not-a-timestamp", False),
    ],
)
def test_is_replayed_firing(status, starts_at, expected):
    alert = {"status": status, "startsAt": starts_at}

    assert is_replayed_firing(alert, restarted_at=RESTARTED_AT) is expected
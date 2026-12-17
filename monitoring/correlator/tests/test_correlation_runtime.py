from datetime import UTC, datetime
from unittest.mock import Mock, call

import pytest

from monitoring.correlator.correlation_runtime import CorrelationRuntime
from monitoring.correlator.correlation_workflow import CorrelationWorkflow


def test_runtime_dispatches_only_located_alerts_with_one_batch_timestamp():
    workflow = Mock(spec=CorrelationWorkflow)
    clock = Mock(return_value=100.0)
    timestamp = Mock(return_value="2026-12-15T10:00:00Z")
    runtime = CorrelationRuntime(workflow, clock=clock, timestamp=timestamp)

    first = {"fingerprint": "host-down", "status": "firing"}
    second = {"fingerprint": "exporter-down", "status": "firing"}
    runtime.ingest_webhook(
        [
            {"status": "located", "alert": first},
            {"status": "skipped", "raw": {"fingerprint": "outside-scope"}},
            {"status": "invalid", "raw": None},
            {"status": "located", "alert": second},
        ]
    )

    assert workflow.record.call_args_list == [
        call(
            first,
            now=100.0,
            timestamp="2026-12-15T10:00:00Z",
            replayed=False,
        ),
        call(
            second,
            now=100.0,
            timestamp="2026-12-15T10:00:00Z",
            replayed=False,
        ),
    ]
    clock.assert_called_once_with()
    timestamp.assert_called_once_with()


def test_runtime_polls_without_waiting_for_a_webhook():
    workflow = Mock(spec=CorrelationWorkflow)
    runtime = CorrelationRuntime(
        workflow,
        clock=lambda: 160.0,
        timestamp=lambda: "2026-12-15T10:01:00Z",
    )

    runtime.poll()

    workflow.poll.assert_called_once_with(
        now=160.0, timestamp="2026-12-15T10:01:00Z"
    )
    workflow.record.assert_not_called()


@pytest.mark.parametrize(
    ("now", "starts_at", "expected_replayed"),
    [
        (399.0, "2026-12-16T09:58:00Z", True),
        (399.0, "2026-12-16T10:01:00Z", False),
        (400.0, "2026-12-16T09:58:00Z", False),
    ],
)
def test_runtime_marks_old_firing_only_inside_replay_window(
    now, starts_at, expected_replayed
):
    workflow = Mock(spec=CorrelationWorkflow)
    timestamp = "2026-12-16T10:05:00Z"
    runtime = CorrelationRuntime(
        workflow,
        clock=Mock(side_effect=[100.0, now]),
        timestamp=lambda: timestamp,
        restarted_at=datetime(2026, 12, 16, 10, 0, tzinfo=UTC),
        replay_window_seconds=300.0,
    )
    alert = {
        "fingerprint": "host-down",
        "status": "firing",
        "startsAt": starts_at,
    }

    runtime.ingest_webhook([{"status": "located", "alert": alert}])

    workflow.record.assert_called_once_with(
        alert,
        now=now,
        timestamp=timestamp,
        replayed=expected_replayed,
    )
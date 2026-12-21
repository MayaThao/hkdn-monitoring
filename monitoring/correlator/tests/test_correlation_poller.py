from threading import Event
from unittest.mock import Mock, call

import pytest

from monitoring.correlator.correlation_poller import run_polling
from monitoring.correlator.correlation_runtime import CorrelationRuntime


def test_poller_calls_runtime_until_stop_is_requested():
    runtime = Mock(spec=CorrelationRuntime)
    stop_event = Mock(spec=Event)
    stop_event.wait.side_effect = [False, False, True]

    run_polling(runtime, stop_event, interval_seconds=0.5)

    assert runtime.poll.call_count == 2
    assert stop_event.wait.call_args_list == [call(0.5)] * 3


def test_poller_continues_after_runtime_error(caplog):
    runtime = Mock(spec=CorrelationRuntime)
    runtime.poll.side_effect = [RuntimeError("simulated error"), None]
    stop_event = Mock(spec=Event)
    stop_event.wait.side_effect = [False, False, True]

    run_polling(runtime, stop_event)

    assert runtime.poll.call_count == 2
    assert "Could not poll incident deadlines" in caplog.text


def test_poller_rejects_zero_interval():
    runtime = Mock(spec=CorrelationRuntime)
    stop_event = Mock(spec=Event)

    with pytest.raises(ValueError, match="interval_seconds must be positive"):
        run_polling(runtime, stop_event, interval_seconds=0)

    stop_event.wait.assert_not_called()
    runtime.poll.assert_not_called()
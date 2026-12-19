from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from threading import Lock
from time import monotonic

from monitoring.correlator.correlation_workflow import CorrelationWorkflow
from monitoring.correlator.incident_replay import is_replayed_firing


def utc_timestamp() -> str:
    return datetime.now(UTC).isoformat()


class CorrelationRuntime:
    def __init__(
        self,
        workflow: CorrelationWorkflow,
        *,
        clock: Callable[[], float] = monotonic,
        timestamp: Callable[[], str] = utc_timestamp,
        restarted_at: datetime | None = None,
        replay_window_seconds: float = 300.0,
    ) -> None:
        if restarted_at is not None:
            if restarted_at.utcoffset() is None:
                raise ValueError("restarted_at must include a timezone")
            if replay_window_seconds <= 0:
                raise ValueError("replay_window_seconds must be positive")

        self._workflow = workflow
        self._clock = clock
        self._timestamp = timestamp
        self._restarted_at = restarted_at
        self._replay_until = (
            clock() + replay_window_seconds if restarted_at is not None else None
        )
        self._lock = Lock()

    def ingest_webhook(self, results: Sequence[Mapping[str, object]]) -> None:
        with self._lock:
            now = self._clock()
            timestamp = self._timestamp()
            restarted_at = self._restarted_at
            replay_until = self._replay_until

            for item in results:
                if item.get("status") == "skipped":
                    raw = item.get("raw")
                    if isinstance(raw, Mapping) and raw.get("status") in (
                        "firing", "resolved"
                    ):
                        self._workflow.forward_alert(raw, now=now, timestamp=timestamp)
                    continue

                if item.get("status") != "located":
                    continue

                alert = item.get("alert")
                if not isinstance(alert, Mapping):
                    continue

                replayed = (
                    restarted_at is not None
                    and replay_until is not None
                    and now < replay_until
                    and is_replayed_firing(alert, restarted_at=restarted_at)
                )
                self._workflow.record(
                    alert,
                    now=now,
                    timestamp=timestamp,
                    replayed=replayed,
                )

    def poll(self) -> None:
        with self._lock:
            self._workflow.poll(now=self._clock(), timestamp=self._timestamp())
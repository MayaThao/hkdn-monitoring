from collections.abc import Callable, Mapping
from functools import partial
from pathlib import Path
from time import monotonic
from datetime import datetime

from prometheus_client import CollectorRegistry

from monitoring.correlator.correlation_runtime import (
    CorrelationRuntime,
    utc_timestamp,
)
from monitoring.correlator.correlation_service import CorrelationService
from monitoring.correlator.correlation_workflow import CorrelationWorkflow
from monitoring.correlator.incident_manager import IncidentManager
from monitoring.correlator.incident_matching import select_matching_incidents
from monitoring.correlator.incident_metrics import IncidentMetrics
from monitoring.correlator.incident_notifier import IncidentNotifier
from monitoring.correlator.topology import Topology


RootCauseRules = Callable[
    [list[dict[str, object]], Topology],
    Mapping[str, object],
]


def build_correlation_runtime(
    *,
    registry: CollectorRegistry,
    topology: Topology,
    resolve_root_cause: RootCauseRules,
    send_message: Callable[[str], bool],
    log_path: Path,
    window_seconds: float = 60.0,
    dashboard_url: str | None = None,
    restarted_at: datetime | None = None,
    replay_window_seconds: float = 300.0,
    clock: Callable[[], float] = monotonic,
    timestamp: Callable[[], str] = utc_timestamp,
) -> CorrelationRuntime:
    log_path.parent.mkdir(parents=True, exist_ok=True)

    metrics = IncidentMetrics(registry)
    incidents = IncidentManager(
        partial(select_matching_incidents, topology),
        window_seconds=window_seconds,
    )
    service = CorrelationService(incidents, metrics=metrics)
    workflow = CorrelationWorkflow(
        service,
        IncidentNotifier(send_message, metrics),
        lambda alerts: resolve_root_cause(alerts, topology),
        log_path=log_path,
        dashboard_url=dashboard_url,
    )

    return CorrelationRuntime(
        workflow,
        clock=clock,
        timestamp=timestamp,
        restarted_at=restarted_at,
        replay_window_seconds=replay_window_seconds,
    )

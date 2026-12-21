
from typing import Any, TypedDict


class NormalizedAlert(TypedDict):
    """Canonical alert structure shared between Correlator modules."""

    fingerprint: Any
    status: Any
    alertname: Any
    scenario: Any
    severity: Any
    host: Any
    site: Any
    rack: Any
    startsAt: Any
    endsAt: Any
    labels: Any
    annotations: Any
    raw: dict[str, Any]

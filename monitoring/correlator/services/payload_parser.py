
from typing import Any

from monitoring.correlator.models.alert import NormalizedAlert
from monitoring.correlator.services.normalizer import normalize_alert
from monitoring.correlator.services.validator import validate_alert


def parse_alert(raw_alert: Any) -> NormalizedAlert | None:
    """
    Parse and normalize one alert.

    Return None when the input is not a JSON object.
    """

    if not validate_alert(raw_alert):
        return None

    return normalize_alert(raw_alert)

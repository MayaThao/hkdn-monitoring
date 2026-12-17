from pathlib import Path

import pytest

from monitoring.correlator.incident import Incident
from monitoring.correlator.incident_matching import select_matching_incident
from monitoring.correlator.topology import load_topology


@pytest.fixture
def topology():
    path = Path(__file__).resolve().parents[1] / "topology.yml"
    return load_topology(path)


def open_incident(scenario, host):
    incident = Incident(incident_id="incident-01", window_deadline=60.0)
    incident.add_firing(
        ("first-alert", "2026-12-15T10:00:00Z"),
        {"scenario": scenario, "host": host},
    )
    return incident


def test_alert_on_same_host_joins_incident(topology):
    incident = open_incident("AS-04", "vm-web")
    incoming = {"scenario": "AS-09", "host": "vm-web"}

    assert select_matching_incident(topology, (incident,), incoming) is incident


def test_two_host_down_alerts_in_same_rack_are_grouped(topology):
    incident = open_incident("AS-04", "vm-web")
    incoming = {"scenario": "AS-04", "host": "vm-db"}

    assert select_matching_incident(topology, (incident,), incoming) is incident


def test_exporter_errors_in_same_rack_match_before_notification(topology):
    incident = open_incident("AS-09", "vm-web")
    incoming = {"scenario": "AS-09", "host": "vm-db"}

    assert select_matching_incident(topology, (incident,), incoming) is incident


@pytest.mark.parametrize(
    ("first_scenario", "first_host", "next_scenario", "next_host"),
    [
        ("AS-07", "vm-db", "AS-05", "vm-web"),
        ("AS-05", "vm-web", "AS-07", "vm-db"),
    ],
)
def test_web_and_database_alerts_are_grouped_in_both_orders(
    topology, first_scenario, first_host, next_scenario, next_host
):
    incident = open_incident(first_scenario, first_host)
    incoming = {"scenario": next_scenario, "host": next_host}

    assert select_matching_incident(topology, (incident,), incoming) is incident


def test_web_alert_joins_database_host_down_incident(topology):
    incident = open_incident("AS-04", "vm-db")
    incoming = {"scenario": "AS-05", "host": "vm-web"}

    assert select_matching_incident(topology, (incident,), incoming) is incident


def test_database_alert_matches_same_rack_only_before_exporter_notification(topology):
    incident = open_incident("AS-09", "vm-web")
    incoming = {
        "scenario": "AS-07",
        "host": "vm-db",
        "alertname": "MySQLUnavailable",
    }

    # Trong cửa sổ gom, hai cảnh báo cùng rack được ghép.
    assert select_matching_incident(topology, (incident,), incoming) is incident

    # Sau tin R5, lỗi Database không được giải thích bởi lỗi exporter.
    incident.notification_sent = True
    incident.notified_root_cause = {
        "rule": "R5",
        "root_cause_type": "exporter",
        "root_cause": "vm-web",
        "root_causes": ["vm-web"],
        "affected": [],
        "affected_hosts": [],
    }
    assert select_matching_incident(topology, (incident,), incoming) is None
from monitoring.correlator.incident_manager import IncidentManager


FIRST_KEY = ("host-down", "2026-12-15T10:00:00Z")
SECOND_KEY = ("scrape-failure", "2026-12-15T10:01:10Z")


def test_first_firing_opens_incident_with_60_second_window():
    manager = IncidentManager(select_incident=lambda incidents, alert: None)

    incident = manager.add_firing(
        FIRST_KEY, {"alertname": "HostDown"}, received_at=100.0
    )

    assert incident.window_deadline == 160.0
    assert incident.active_keys == {FIRST_KEY}


def test_related_late_alert_joins_incident_without_extending_window():
    def select_first_open(incidents, alert):
        return incidents[0] if incidents else None

    manager = IncidentManager(select_incident=select_first_open)
    opened = manager.add_firing(
        FIRST_KEY, {"alertname": "HostDown"}, received_at=100.0
    )
    joined = manager.add_firing(
        SECOND_KEY, {"alertname": "ScrapeTargetFailure"}, received_at=170.0
    )

    assert joined is opened
    assert joined.window_deadline == 160.0
    assert joined.active_keys == {FIRST_KEY, SECOND_KEY}

def test_manager_closes_incident_once_after_last_alert_resolves():
    def select_first_open(incidents, alert):
        return incidents[0] if incidents else None

    manager = IncidentManager(select_incident=select_first_open)
    opened = manager.add_firing(
        FIRST_KEY, {"alertname": "HostDown"}, received_at=100.0
    )
    manager.add_firing(
        SECOND_KEY, {"alertname": "ScrapeTargetFailure"}, received_at=170.0
    )

    assert manager.resolve(FIRST_KEY) is None
    assert manager.resolve(FIRST_KEY) is None
    assert opened.active_keys == {SECOND_KEY}

    assert manager.resolve(SECOND_KEY) is opened
    assert opened.is_resolved
    assert manager.resolve(SECOND_KEY) is None

    next_incident = manager.add_firing(
        ("another-alert", "2026-12-15T10:10:00Z"),
        {"alertname": "HostDown"},
        received_at=200.0,
    )
    assert next_incident.incident_id != opened.incident_id


def test_manager_ignores_resolved_for_unknown_alert():
    manager = IncidentManager(select_incident=lambda incidents, alert: None)

    assert manager.resolve(FIRST_KEY) is None

def test_take_due_returns_incident_once_at_deadline():
    manager = IncidentManager(select_incident=lambda incidents, alert: None)
    incident = manager.add_firing(
        FIRST_KEY, {"alertname": "HostDown"}, received_at=100.0
    )

    assert manager.take_due(159.9) == []
    assert not incident.correlation_started

    assert manager.take_due(160.0) == [incident]
    assert incident.correlation_started

    assert manager.take_due(170.0) == []
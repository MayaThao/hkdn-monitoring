from monitoring.correlator.incident import Incident


FIRST_KEY = ("alert-01", "2026-12-15T10:00:00Z")
SECOND_KEY = ("alert-02", "2026-12-15T10:00:10Z")


def test_incident_resolves_only_after_the_last_alert():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)
    incident.add_firing(FIRST_KEY, {"alertname": "HostDown"})
    incident.add_firing(SECOND_KEY, {"alertname": "ScrapeTargetFailure"})

    assert not incident.is_resolved

    incident.mark_resolved(FIRST_KEY)
    assert not incident.is_resolved
    assert incident.active_keys == {SECOND_KEY}

    incident.mark_resolved(SECOND_KEY)
    assert incident.is_resolved
    assert set(incident.alerts) == {FIRST_KEY, SECOND_KEY}


def test_repeated_resolved_does_not_remove_another_active_alert():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)
    incident.add_firing(FIRST_KEY, {"alertname": "HostDown"})
    incident.add_firing(SECOND_KEY, {"alertname": "ScrapeTargetFailure"})

    incident.mark_resolved(FIRST_KEY)
    incident.mark_resolved(FIRST_KEY)

    assert incident.active_keys == {SECOND_KEY}
    assert not incident.is_resolved


def test_empty_incident_is_not_resolved():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)

    assert not incident.is_resolved

def test_firing_snapshot_and_current_status_do_not_change_raw():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)
    raw_host_down = {"scenario": "AS-04", "status": "firing"}
    incident.add_firing(
        FIRST_KEY,
        {"scenario": "AS-04", "status": "firing", "raw": raw_host_down},
    )
    incident.add_firing(
        SECOND_KEY,
        {"scenario": "AS-07", "status": "firing"},
    )

    incident.mark_resolved(FIRST_KEY)
    snapshot = {
        alert["scenario"]: alert for alert in incident.alerts_for_correlation()
    }

    assert snapshot["AS-04"]["status"] == "firing"
    current = {
        alert["scenario"]: alert for alert in incident.alerts_with_current_status()
    }
    assert current["AS-04"]["status"] == "resolved"
    assert current["AS-07"]["status"] == "firing"
    assert snapshot["AS-07"]["status"] == "firing"
    assert snapshot["AS-04"]["raw"] == {"scenario": "AS-04", "status": "firing"}
    assert incident.alerts[FIRST_KEY]["status"] == "firing"
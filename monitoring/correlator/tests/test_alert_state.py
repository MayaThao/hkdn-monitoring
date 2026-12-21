import pytest

from monitoring.correlator.alert_state import AlertState


FIRING = {
    "fingerprint": "alert-01",
    "startsAt": "2026-12-15T10:00:00Z",
    "status": "firing",
}


def test_repeated_firing_is_duplicate():
    state = AlertState()

    assert state.record(FIRING) == "firing"
    assert state.record(FIRING) == "duplicate"


def test_resolved_updates_the_same_alert_once():
    state = AlertState()
    resolved = {**FIRING, "status": "resolved"}

    assert state.record(FIRING) == "firing"
    assert state.record(resolved) == "resolved"
    assert state.record(resolved) == "duplicate"
    assert state.record(FIRING) == "duplicate"


def test_same_fingerprint_with_new_start_is_a_new_alert():
    state = AlertState()
    new_firing = {**FIRING, "startsAt": "2026-12-15T10:05:00Z"}

    assert state.record(FIRING) == "firing"
    assert state.record(new_firing) == "firing"


def test_resolved_without_known_firing_is_ignored():
    state = AlertState()

    assert state.record({**FIRING, "status": "resolved"}) == "ignored"
    assert state.record(FIRING) == "firing"


@pytest.mark.parametrize(
    "overrides",
    [
        {"fingerprint": None},
        {"startsAt": ""},
        {"status": "unknown"},
    ],
)
def test_invalid_alert_does_not_change_state(overrides):
    state = AlertState()

    assert state.record({**FIRING, **overrides}) == "invalid"
    assert state.record(FIRING) == "firing"

def test_discard_releases_only_keys_from_the_closed_incident():
    state = AlertState()
    resolved = {**FIRING, "status": "resolved"}
    other_firing = {**FIRING, "fingerprint": "alert-02"}

    assert state.record(FIRING) == "firing"
    assert state.record(other_firing) == "firing"
    assert state.record(resolved) == "resolved"

    state.discard([(FIRING["fingerprint"], FIRING["startsAt"])])

    assert state.record(resolved) == "ignored"
    assert state.record(other_firing) == "duplicate"
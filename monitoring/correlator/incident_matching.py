from collections.abc import Mapping

from monitoring.correlator.incident import Incident
from monitoring.correlator.topology import AlertLocation, Topology


def _services_for(topology: Topology, location: AlertLocation) -> tuple[str, ...]:
    if location.service is not None:
        return (location.service,)

    if location.layer == "host":
        return topology.services_on(location.host)

    return ()


def select_matching_incidents(
    topology: Topology,
    incidents: tuple[Incident, ...],
    alert: Mapping[str, object],
) -> tuple[Incident, ...]:
    return tuple(incident for _, incident in _ranked_matches(topology, incidents, alert))


def select_matching_incident(
    topology: Topology,
    incidents: tuple[Incident, ...],
    alert: Mapping[str, object],
) -> Incident | None:
    matches = _ranked_matches(topology, incidents, alert)
    return max(matches, key=lambda match: match[0])[1] if matches else None


def _ranked_matches(
    topology: Topology,
    incidents: tuple[Incident, ...],
    alert: Mapping[str, object],
) -> tuple[tuple[int, Incident], ...]:
    incoming = topology.locate(alert)
    if incoming is None:
        return ()

    incoming_services = set(_services_for(topology, incoming))
    incoming_affected = topology.affected_services(incoming_services)
    matches = []

    for incident in incidents:
        rank = 0
        for existing_alert in incident.alerts.values():
            existing = topology.locate(existing_alert)
            if existing is None:
                continue

            if existing.host == incoming.host:
                rank = 3
                break

            if (
                incoming.scenario == "AS-04"
                and existing.scenario == "AS-04"
                and incoming.site == existing.site
                and incoming.rack == existing.rack
            ):
                rank = 2
                continue

            if not rank and incoming_services:
                existing_services = set(_services_for(topology, existing))
                if (
                    existing_services & incoming_affected
                    or incoming_services & topology.affected_services(existing_services)
                ):
                    rank = 1
        if rank:
            matches.append((rank, incident))

    return tuple(matches)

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

def _explained_by_reported_cause(
    topology: Topology,
    incoming: AlertLocation,
    cause: Mapping[str, object],
) -> bool:
    root_type = cause.get("root_cause_type")
    roots = cause.get("root_causes") or [cause.get("root_cause")]
    affected_services = cause.get("affected") or []
    affected_hosts = cause.get("affected_hosts") or []

    if root_type == "rack" and incoming.rack in roots:
        return True
    if root_type == "host" and incoming.host in roots:
        return True
    if root_type == "service" and incoming.service in roots:
        return True
    if incoming.service is not None and incoming.service in affected_services:
        return True

    if incoming.layer == "exporter":
        return (
            (root_type == "exporter" and incoming.host in roots)
            or incoming.host in affected_hosts
            or any(
                topology.host_of_service(service) == incoming.host
                for service in affected_services
            )
        )

    return False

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
        if incident.notification_sent:
            cause = incident.notified_root_cause or {}
            if _explained_by_reported_cause(topology, incoming, cause):
                matches.append((3, incident))
            continue
        rank = 0
        for existing_alert in incident.alerts.values():
            existing = topology.locate(existing_alert)
            if existing is None:
                continue

            if existing.host == incoming.host:
                rank = 3
                break

            if (
                incoming.site == existing.site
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

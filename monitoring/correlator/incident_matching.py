from collections.abc import Mapping

from monitoring.correlator.incident import Incident
from monitoring.correlator.topology import AlertLocation, Topology


def _services_for(topology: Topology, location: AlertLocation) -> tuple[str, ...]:
    if location.service is not None:
        return (location.service,)

    if location.layer == "host":
        return topology.services_on(location.host)

    return ()


def select_matching_incident(
    topology: Topology,
    incidents: tuple[Incident, ...],
    alert: Mapping[str, object],
) -> Incident | None:
    incoming = topology.locate(alert)
    if incoming is None:
        return None

    incoming_services = set(_services_for(topology, incoming))
    incoming_affected = topology.affected_services(incoming_services)
    rack_match = None
    dependency_match = None

    for incident in incidents:
        for existing_alert in incident.alerts.values():
            existing = topology.locate(existing_alert)
            if existing is None:
                continue

            if existing.host == incoming.host:
                return incident

            if (
                rack_match is None
                and incoming.scenario == "AS-04"
                and existing.scenario == "AS-04"
                and incoming.site == existing.site
                and incoming.rack == existing.rack
            ):
                rack_match = incident

            if dependency_match is None and incoming_services:
                existing_services = set(_services_for(topology, existing))
                if (
                    existing_services & incoming_affected
                    or incoming_services & topology.affected_services(existing_services)
                ):
                    dependency_match = incident

    return rack_match or dependency_match

# Alertmanager Webhook Receiver

## Overview

Python Flask service for receiving and processing Alertmanager webhook v4 payloads.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/webhook` | Receive Alertmanager webhook payload |
| GET | `/health` | Application health check |
| GET | `/metrics` | Prometheus application metrics |

## Processing flow

1. Receive an HTTP webhook request.
2. Validate the webhook payload.
3. Parse individual alerts.
4. Normalize alerts into the shared 13-field structure.
5. Optionally call topology callbacks when integrated with N3-3B.
6. Return processing results.

## Run

Install dependencies:

```bash
pip install -r monitoring/correlator/requirements.txt
```

Run the application from the repository root:

```bash
python -m monitoring.correlator.app
```

Default address: `127.0.0.1:5001`.

## Tests

```bash
python -m pytest monitoring/correlator/tests -v
```

## Scope

This module implements the webhook receiver and alert normalization foundation for SCRUM-91.

Topology ownership remains with N3-3B.

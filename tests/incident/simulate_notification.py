import argparse
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone


def send_notification(webhook_url, incident):
    payload = {
        "receiver": "test-receiver",
        "status": "firing",
        "alerts": [
            {
                "status": "firing",
                "labels": {
                    "alertname": incident,
                    "severity": "warning",
                    "instance": "test-vm"
                },
                "annotations": {
                    "summary": "Test notification from incident script"
                },
                "startsAt": datetime.now(timezone.utc).isoformat()
            }
        ]
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            print(f"Webhook HTTP status: {response.status}")
            print(response.read().decode("utf-8", errors="replace"))

    except urllib.error.URLError as error:
        print(f"Cannot send notification: {error}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Send a sample incident notification"
    )
    parser.add_argument(
        "--incident",
        choices=["notification-failure", "pipeline"],
        required=True
    )
    parser.add_argument(
        "--webhook",
        default="http://127.0.0.1:5000/webhook"
    )

    args = parser.parse_args()

    print(f"[{args.incident}] Sending sample notification...")
    send_notification(args.webhook, args.incident)
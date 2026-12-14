"""Observe a real Alertmanager-to-Telegram failure/recovery for AS-10.

The script does not send a sample webhook or edit credentials. The operator
temporarily changes the test Alertmanager token, then restores it manually.
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone


FAILED_QUERY = 'sum(alertmanager_notifications_failed_total{integration="telegram"})'
TOTAL_QUERY = 'sum(alertmanager_notifications_total{integration="telegram"})'


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def query_value(base_url, expression, timeout):
    url = base_url.rstrip("/") + "/api/v1/query?" + urllib.parse.urlencode({"query": expression})
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    if body.get("status") != "success":
        raise RuntimeError(f"Prometheus query failed: {body.get('error', 'unknown error')}")
    result = body.get("data", {}).get("result", [])
    if not result:
        return 0.0
    return sum(float(item["value"][1]) for item in result)


def ready(base_url, timeout):
    url = base_url.rstrip("/") + "/-/ready"
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.status == 200


def main():
    parser = argparse.ArgumentParser(description="Observe real Telegram notification failures for AS-10")
    parser.add_argument("--incident", choices=["AS-10"], required=True)
    parser.add_argument("--prometheus-url", required=True, help="Prometheus base URL, e.g. http://VM1-IP:9090")
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--max-wait", type=int, default=1500, help="maximum wait for failure/recovery metrics; default 25 minutes")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args()

    try:
        if not ready(args.prometheus_url, args.timeout):
            print("BLOCKED: Prometheus is not ready.")
            return 2
        failed_before = query_value(args.prometheus_url, FAILED_QUERY, args.timeout)
        total_before = query_value(args.prometheus_url, TOTAL_QUERY, args.timeout)
        succeeded_before = total_before - failed_before
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"BLOCKED: cannot read Prometheus readiness/notification metrics: {error}")
        return 2

    print("AS-10 observer ready. It will not change Alertmanager configuration or expose a token.")
    input("Press Enter immediately before making the test Telegram token invalid...")
    print(f"INCIDENT_START_UTC={utc_now()}")
    print("Apply the temporary invalid token in the test Alertmanager config and trigger one approved test alert.")

    deadline = time.monotonic() + args.max_wait
    failure_seen = False
    while time.monotonic() < deadline:
        try:
            failed_now = query_value(args.prometheus_url, FAILED_QUERY, args.timeout)
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            print(f"BLOCKED: lost access to Prometheus while observing AS-10: {error}")
            return 2
        if failed_now > failed_before:
            print(f"FAILURE_OBSERVED_UTC={utc_now()} failed_total={failed_now:g} (baseline={failed_before:g})")
            failure_seen = True
            break
        time.sleep(args.interval)
    if not failure_seen:
        print("FAIL: Telegram failure counter did not increase before timeout.")
        print("Restore the valid token and reload Alertmanager immediately; then inspect routing, group_wait, notification logs, and metric labels.")
        return 1

    input("Restore the valid token and reload/restart Alertmanager; trigger one approved recovery test alert, then press Enter...")
    print(f"RESTORE_ACTION_UTC={utc_now()}")
    deadline = time.monotonic() + args.max_wait
    while time.monotonic() < deadline:
        try:
            failed_now = query_value(args.prometheus_url, FAILED_QUERY, args.timeout)
            total_now = query_value(args.prometheus_url, TOTAL_QUERY, args.timeout)
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            print(f"BLOCKED: cannot verify recovery through Prometheus metrics: {error}")
            return 2
        succeeded_now = total_now - failed_now
        if succeeded_now > succeeded_before:
            print(f"RECOVERY_UTC={utc_now()} successful_notifications={succeeded_now:g} (baseline={succeeded_before:g})")
            print("A successful Telegram integration notification was observed after restoration.")
            return 0
        time.sleep(args.interval)

    print("FAIL: no successful Telegram notification was observed after restore; verify the token, Alertmanager and metrics.")
    return 1


if __name__ == "__main__":
    sys.exit(main())

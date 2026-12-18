"""Observe a real Alertmanager-to-Telegram failure and recovery for AS-10.

The operator changes and restores the Alertmanager token manually. This observer
waits for a new Alertmanager process to be scraped before capturing each counter
baseline, so counter resets on restart do not look like new notifications.
"""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone


FAILED_QUERY = 'sum(alertmanager_notifications_failed_total{integration="telegram"})'
TOTAL_QUERY = 'sum(alertmanager_notifications_total{integration="telegram"})'
PROCESS_START_QUERY = 'max(process_start_time_seconds{job="alertmanager"})'


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def query_value(base_url, expression, timeout):
    """Return the summed instant value, or None when Prometheus has no series."""
    url = base_url.rstrip("/") + "/api/v1/query?" + urllib.parse.urlencode({"query": expression})
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    if body.get("status") != "success":
        raise RuntimeError(f"Prometheus query failed: {body.get('error', 'unknown error')}")
    result = body.get("data", {}).get("result", [])
    if not result:
        return None
    return sum(float(item["value"][1]) for item in result)


def ready(base_url, timeout):
    url = base_url.rstrip("/") + "/-/ready"
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.status == 200


def wait_for_restart(base_url, previous_start, deadline, interval, timeout, phase):
    """Wait until Prometheus scrapes a different Alertmanager process start time."""
    while time.monotonic() < deadline:
        try:
            current_start = query_value(base_url, PROCESS_START_QUERY, timeout)
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            raise RuntimeError(f"cannot observe Alertmanager restart during {phase}: {error}") from error
        if current_start is not None and abs(current_start - previous_start) >= 1:
            return current_start
        time.sleep(interval)
    raise TimeoutError(f"Alertmanager restart was not observed during {phase}; no alert was triggered")


def counter(value):
    # Once the new process start time has been scraped, an absent counter series
    # means no notifications of that type have occurred in this process yet.
    return 0.0 if value is None else value


def main():
    parser = argparse.ArgumentParser(description="Observe real Telegram notification failures for AS-10")
    parser.add_argument("--incident", choices=["AS-10"], required=True)
    parser.add_argument("--prometheus-url", required=True, help="Prometheus base URL, e.g. http://VM1-IP:9090")
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--max-wait", type=int, default=1500, help="maximum wait for restart/failure/recovery metrics; default 25 minutes")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args()

    try:
        if not ready(args.prometheus_url, args.timeout):
            print("BLOCKED: Prometheus is not ready.")
            return 2
        process_before = query_value(args.prometheus_url, PROCESS_START_QUERY, args.timeout)
        if process_before is None:
            print('BLOCKED: process_start_time_seconds{job="alertmanager"} is missing; verify Prometheus scrapes Alertmanager.')
            return 2
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"BLOCKED: cannot read Prometheus readiness/process metrics: {error}")
        return 2

    print("AS-10 observer ready. It will not change Alertmanager configuration or expose a token.")
    input("Press Enter immediately before making the test Telegram token invalid...")
    print(f"INCIDENT_START_UTC={utc_now()}")
    input("Apply the invalid token, restart Alertmanager, confirm it is active, then press Enter here...")

    deadline = time.monotonic() + args.max_wait
    try:
        failed_process_start = wait_for_restart(
            args.prometheus_url, process_before, deadline, args.interval, args.timeout, "failure setup"
        )
        # process_start_time is observed from a Prometheus scrape of the new process;
        # take counters only after that scrape so their reset is the baseline.
        failed_baseline = counter(query_value(args.prometheus_url, FAILED_QUERY, args.timeout))
    except TimeoutError as error:
        print(f"BLOCKED: {error}")
        return 2
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"BLOCKED: cannot establish post-restart failure baseline: {error}")
        return 2

    print(f"FAILURE_BASELINE_UTC={utc_now()} failed_total={failed_baseline:g}")
    print("Failure baseline is from the restarted Alertmanager process after Prometheus scraped it.")
    input("Now trigger one approved test alert through Alertmanager; then press Enter to begin observing...")
    deadline = time.monotonic() + args.max_wait
    failure_seen = False
    while time.monotonic() < deadline:
        try:
            process_now = query_value(args.prometheus_url, PROCESS_START_QUERY, args.timeout)
            if process_now is not None and abs(process_now - failed_process_start) >= 1:
                print("BLOCKED: Alertmanager restarted again during failure observation; counter baseline is invalid.")
                return 2
            failed_now = counter(query_value(args.prometheus_url, FAILED_QUERY, args.timeout))
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            print(f"BLOCKED: lost access to Prometheus while observing AS-10: {error}")
            return 2
        if failed_now > failed_baseline:
            print(f"FAILURE_OBSERVED_UTC={utc_now()} failed_total={failed_now:g} (baseline={failed_baseline:g})")
            failure_seen = True
            break
        time.sleep(args.interval)
    if not failure_seen:
        print("FAIL: Telegram failure counter did not increase before timeout.")
        print("Restore the valid token and restart Alertmanager immediately; do not leave the test token installed.")
        return 1

    input("Restore the valid token, restart Alertmanager, confirm it is active, then press Enter here...")
    print(f"RESTORE_ACTION_UTC={utc_now()}")
    deadline = time.monotonic() + args.max_wait
    try:
        recovery_process_start = wait_for_restart(
            args.prometheus_url, failed_process_start, deadline, args.interval, args.timeout, "recovery setup"
        )
        failed_after_restore = counter(query_value(args.prometheus_url, FAILED_QUERY, args.timeout))
        total_after_restore = counter(query_value(args.prometheus_url, TOTAL_QUERY, args.timeout))
        succeeded_baseline = max(0.0, total_after_restore - failed_after_restore)
    except TimeoutError as error:
        print(f"BLOCKED: {error}")
        return 2
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"BLOCKED: cannot establish post-restore recovery baseline: {error}")
        return 2

    print(f"RECOVERY_BASELINE_UTC={utc_now()} successful_notifications={succeeded_baseline:g}")
    print("Recovery baseline is from the restored Alertmanager process after Prometheus scraped it.")
    input("Now trigger one approved recovery test alert; then press Enter to begin observing...")
    deadline = time.monotonic() + args.max_wait
    while time.monotonic() < deadline:
        try:
            process_now = query_value(args.prometheus_url, PROCESS_START_QUERY, args.timeout)
            if process_now is not None and abs(process_now - recovery_process_start) >= 1:
                print("BLOCKED: Alertmanager restarted again during recovery observation; counter baseline is invalid.")
                return 2
            failed_now = counter(query_value(args.prometheus_url, FAILED_QUERY, args.timeout))
            total_now = counter(query_value(args.prometheus_url, TOTAL_QUERY, args.timeout))
        except (OSError, ValueError, KeyError, RuntimeError) as error:
            print(f"BLOCKED: cannot verify recovery through Prometheus metrics: {error}")
            return 2
        succeeded_now = max(0.0, total_now - failed_now)
        if succeeded_now > succeeded_baseline:
            print(f"RECOVERY_UTC={utc_now()} successful_notifications={succeeded_now:g} (baseline={succeeded_baseline:g})")
            print("A successful Telegram integration notification was observed after restoration.")
            return 0
        time.sleep(args.interval)

    print("FAIL: no successful Telegram notification was observed after restore; verify the valid token, routing and Alertmanager logs.")
    return 1


if __name__ == "__main__":
    sys.exit(main())


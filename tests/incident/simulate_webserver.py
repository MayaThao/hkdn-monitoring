"""Exercise the real Nginx endpoint on VM2 for AS-05 and AS-06."""

import argparse
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def request(url, timeout):
    started = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "HKDN-AS-test/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            response.read(4096)
            return response.status, time.monotonic() - started, None
    except urllib.error.HTTPError as error:
        return error.code, time.monotonic() - started, str(error)
    except Exception as error:
        return None, time.monotonic() - started, str(error)


def wait_for(url, timeout, interval, max_wait, predicate):
    deadline = time.monotonic() + max_wait
    while time.monotonic() < deadline:
        status, elapsed, error = request(url, timeout)
        if predicate(status, elapsed):
            return status, elapsed, error
        time.sleep(interval)
    return None


def run_as05(args):
    status, _, error = request(args.url, args.timeout)
    if status is None or not 200 <= status < 300:
        print(f"BLOCKED: real VM2 Nginx URL is not healthy before the test (status={status}, error={error}).")
        return 2

    print(f"AS-05 target: {args.url}")
    input("Press Enter immediately before stopping Nginx on VM2...")
    print(f"INCIDENT_START_UTC={utc_now()}")
    print("On VM2 run: sudo systemctl stop nginx")
    down = wait_for(args.url, args.timeout, args.interval, args.max_wait,
                    lambda code, _: code is None or not 200 <= code < 300)
    if down is None:
        print("FAIL: endpoint did not become unavailable. Check the VM2 URL and Nginx service.")
        return 1
    print(f"SERVICE_FAILURE_OBSERVED_UTC={utc_now()} status={down[0]} error={down[2]}")

    input("Now run 'sudo systemctl start nginx' on VM2, then press Enter...")
    recovered = wait_for(args.url, args.timeout, args.interval, args.max_wait,
                         lambda code, _: code is not None and 200 <= code < 300)
    if recovered is None:
        print("FAIL: endpoint did not recover. Restore Nginx on VM2 immediately.")
        return 1
    print(f"RECOVERY_UTC={utc_now()} status={recovered[0]}")
    print("Verify Blackbox probe is healthy and AS-05 is Resolved.")
    return 0


def run_as06(args):
    if args.timeout != 5.0:
        print("BLOCKED: AS-06 timeout must be exactly 5 seconds for this test.")
        return 2
    status, elapsed, error = request(args.url, args.timeout)
    if status is None or not 200 <= status < 300:
        print(f"BLOCKED: baseline URL is not healthy (status={status}, error={error}).")
        return 2
    print(f"AS-06 target: {args.url}; baseline={elapsed:.3f}s")
    input("Press Enter immediately before applying the controlled delay on VM2 Nginx...")
    input("Enable the temporary delay route/backend on VM2 now; confirm Blackbox probes this exact URL with a 5-second timeout, then press Enter...")
    incident_start = utc_now()
    print(f"INCIDENT_START_UTC={incident_start}")
    print(f"DELAY_ENABLED_UTC={incident_start}")
    delayed = request(args.url, args.timeout)
    if delayed[0] is None or not 200 <= delayed[0] < 300:
        print(f"FAIL: delayed request failed or timed out (status={delayed[0]}, error={delayed[2]}).")
        print("The delay must remain below the 5-second timeout; remove the temporary delay now.")
        return 1
    print(f"DELAYED_RESPONSE_UTC={utc_now()} status={delayed[0]} duration={delayed[1]:.3f}s")
    if not 1.5 <= delayed[1] <= 3.0 or delayed[1] >= 5.0:
        print("FAIL: response time is outside 1.5–3.0 seconds or did not meet the intended range.")
        print("Remove the temporary delay and check the test route/configuration.")
        return 1

    print(f"Keeping the temporary delay enabled for at least {args.min_delay_seconds} seconds so the 5-minute alert for can elapse.")
    for remaining in range(args.min_delay_seconds, 0, -1):
        if remaining % 60 == 0:
            print(f"Minimum delay window remaining: {remaining} seconds; watch AS-06 in Prometheus Alerts.")
        time.sleep(1)
    print(f"MIN_DELAY_WINDOW_COMPLETE_UTC={utc_now()}")
    input("Confirm whether WebResponseTimeHigh fired in Prometheus. Then remove the temporary Nginx delay route/backend and press Enter...")
    normal = wait_for(args.url, args.timeout, args.interval, args.max_wait,
                      lambda code, duration: code is not None and 200 <= code < 300 and duration < 1.0)
    if normal is None:
        print("FAIL: normal response time was not observed. Restore the original Nginx configuration.")
        return 1
    print(f"RECOVERY_UTC={utc_now()} status={normal[0]} duration={normal[1]:.3f}s")
    print("Verify Blackbox probe is healthy and AS-06 is Resolved.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Check the actual Nginx endpoint on VM2 for AS-05/AS-06")
    parser.add_argument("--incident", required=True, choices=["AS-05", "AS-06"])
    parser.add_argument("--url", required=True, help="the real HTTP(S) URL configured in Blackbox")
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--max-wait", type=int, default=180)
    parser.add_argument("--min-delay-seconds", type=int, default=420, help="AS-06 minimum controlled delay window; default 420 seconds")
    args = parser.parse_args()
    if args.incident == "AS-06" and args.min_delay_seconds < 360:
        parser.error("AS-06 requires --min-delay-seconds >= 360 so the 5-minute for duration can elapse")
    return run_as05(args) if args.incident == "AS-05" else run_as06(args)


if __name__ == "__main__":
    sys.exit(main())

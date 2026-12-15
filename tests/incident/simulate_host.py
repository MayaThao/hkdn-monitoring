"""
AS-04: TCP Host Monitoring
AS-09: Real Node Exporter Scrape Target Failure

AS-09 runs locally on the approved test VM.
It temporarily stops Node Exporter and restores it automatically.
No fake HTTP endpoint is created.
"""

import argparse
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone


SERVICE = "prometheus-node-exporter"
ALLOWED_HOSTNAME = "vm2-webserver"


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_command(command):
    return subprocess.run(command, check=False)


def check_connection(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, "TCP reachable"
    except OSError as error:
        return False, str(error)


def monitor_host(host, port, timeout, duration, interval, execute):
    print(f"[AS-04] Monitoring {host}:{port} for {duration}s.")

    if not execute:
        print("[DRY RUN] Add --execute to monitor.")
        return

    end_time = time.monotonic() + duration
    checks = failures = 0

    while True:
        checks += 1
        reachable, detail = check_connection(host, port, timeout)

        print(
            f"[{checks:03d}] {utc_now()} "
            f"{'UP' if reachable else 'DOWN'} - {detail}"
        )

        failures += not reachable
        remaining = end_time - time.monotonic()

        if remaining <= 0:
            break

        time.sleep(min(interval, remaining))

    print(
        f"[RESULT] checks={checks}, failed={failures}, "
        f"successful={checks - failures}"
    )


def simulate_scrape(duration, execute):
    hostname = subprocess.run(
        ["hostname"],
        capture_output=True,
        text=True,
        check=True
    ).stdout.strip()

    if hostname != ALLOWED_HOSTNAME:
        sys.exit(
            f"[ERROR] This test is only allowed on "
            f"{ALLOWED_HOSTNAME}. Current host: {hostname}"
        )

    if not execute:
        print("[DRY RUN] AS-09 real Node Exporter test.")
        print(f"Target service: {SERVICE}")
        print(f"Duration: {duration}s")
        return

    active = run_command(
        ["systemctl", "is-active", "--quiet", SERVICE]
    )

    if active.returncode != 0:
        sys.exit("[ERROR] Node Exporter is not active. No changes made.")

    print(f"[AS-09] INCIDENT_START_UTC={utc_now()}")

    stopped = False

    try:
        result = run_command(
            ["sudo", "systemctl", "stop", SERVICE]
        )

        if result.returncode != 0:
            sys.exit("[ERROR] Could not stop Node Exporter.")

        stopped = True
        print("[DOWN] Node Exporter stopped.")
        print(f"[INFO] Holding incident for {duration}s.")

        start = time.monotonic()

        while time.monotonic() - start < duration:
            remaining = duration - int(time.monotonic() - start)
            print(f"[RUNNING] Remaining: {remaining}s")
            time.sleep(min(10, remaining))

    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Restoring Node Exporter.")

    finally:
        if stopped:
            result = run_command(
                ["sudo", "systemctl", "start", SERVICE]
            )

            if result.returncode == 0:
                print("[RECOVERY] Node Exporter started.")
                print(f"[RECOVERY_UTC]={utc_now()}")
            else:
                print(
                    "[CRITICAL] Automatic recovery failed. "
                    "Start Node Exporter manually."
                )

    if stopped and result.returncode == 0:
        print("[RESULT] AS-09 simulation completed.")


def main():
    parser = argparse.ArgumentParser(
        description="AS-04 TCP monitoring and AS-09 real scrape test."
    )

    parser.add_argument(
        "--incident",
        choices=["host", "scrape"],
        required=True
    )
    parser.add_argument("--host")
    parser.add_argument("--port", type=int, default=22)
    parser.add_argument("--timeout", type=float, default=3)
    parser.add_argument("--duration", type=int, default=180)
    parser.add_argument("--interval", type=int, default=5)
    parser.add_argument("--execute", action="store_true")

    args = parser.parse_args()

    if not 1 <= args.duration <= 900:
        parser.error("--duration must be between 1 and 900.")

    if args.incident == "host":
        if not args.host:
            parser.error("--host is required for AS-04.")

        monitor_host(
            args.host,
            args.port,
            args.timeout,
            args.duration,
            args.interval,
            args.execute
        )

    elif args.incident == "scrape":
        simulate_scrape(args.duration, args.execute)


if __name__ == "__main__":
    main()

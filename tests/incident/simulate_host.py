#!/usr/bin/env python3
"""
AS-09 Scrape Target Failure - safe local simulation for VM1.

This script does NOT stop VM2, Node Exporter, Tailscale, or any real service.
It provides a dedicated local HTTP /metrics endpoint on 127.0.0.1:9201.
Prometheus must scrape it with job_name: as09-simulation.

Commands:
  python3 simulate_host.py --setup
  python3 simulate_host.py --incident scrape --duration 300 --execute
  python3 simulate_host.py --status
  python3 simulate_host.py --stop
"""

import argparse
import os
import signal
import socket
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

BASE_DIR = Path.home() / ".as09-simulation"
DOWN_FILE = BASE_DIR / "DOWN"
PID_FILE = BASE_DIR / "server.pid"
LOG_FILE = BASE_DIR / "server.log"
HOST = "127.0.0.1"
PORT = 9201
URL = f"http://{HOST}:{PORT}/metrics"


class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return

        if DOWN_FILE.exists():
            body = b"AS-09 simulated scrape failure\n"
            self.send_response(503)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        body = (
            b"# HELP as09_simulation_up Synthetic AS-09 test endpoint status\n"
            b"# TYPE as09_simulation_up gauge\n"
            b"as09_simulation_up 1\n"
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


def serve():
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    HTTPServer((HOST, PORT), MetricsHandler).serve_forever()


def endpoint_ok():
    try:
        with urlopen(URL, timeout=2) as response:
            return response.status == 200
    except (OSError, URLError):
        return False


def setup():
    BASE_DIR.mkdir(parents=True, exist_ok=True)

    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            os.kill(pid, 0)
            print(f"[INFO] AS-09 simulator server already running (PID {pid}).")
            print(f"[INFO] Endpoint: {URL}")
            return
        except (ValueError, ProcessLookupError, PermissionError):
            PID_FILE.unlink(missing_ok=True)

    DOWN_FILE.unlink(missing_ok=True)
    log = open(LOG_FILE, "a", buffering=1)
    process = subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "--serve"],
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
        close_fds=True,
    )
    PID_FILE.write_text(str(process.pid))
    time.sleep(1)

    if endpoint_ok():
        print("[READY] AS-09 local simulation endpoint is UP.")
        print(f"[INFO] Endpoint: {URL}")
        print(f"[INFO] PID: {process.pid}")
    else:
        PID_FILE.unlink(missing_ok=True)
        print(f"[ERROR] Could not start endpoint. Check log: {LOG_FILE}")
        sys.exit(1)


def status():
    if DOWN_FILE.exists():
        print("[STATUS] SIMULATED DOWN (HTTP 503)")
    elif endpoint_ok():
        print("[STATUS] UP (HTTP 200)")
    else:
        print("[STATUS] STOPPED / NOT REACHABLE")


def simulate(duration, interval, execute):
    if not endpoint_ok():
        print("[ERROR] Local simulator is not running.")
        print("Run: python3 ~/simulate_host.py --setup")
        sys.exit(1)

    if not execute:
        print("DRY RUN: no incident has been started.")
        print("Scenario: AS-09 Scrape Target Failure")
        print(f"Target: {URL}")
        print(f"Simulated DOWN duration: {duration} seconds")
        print("Add --execute to run the timed simulation.")
        return

    if DOWN_FILE.exists():
        print("[ERROR] An AS-09 simulation is already marked DOWN.")
        sys.exit(1)

    print("[AS-09] Starting local Scrape Target Failure simulation.")
    print(f"[DOWN] Prometheus test endpoint will return HTTP 503 for {duration} seconds.")
    print("This does not affect VM2 or any real exporter.")

    start = time.monotonic()
    DOWN_FILE.write_text(f"started={time.time()}\n")
    try:
        while True:
            elapsed = int(time.monotonic() - start)
            remaining = duration - elapsed
            if remaining <= 0:
                break
            print(f"[RUNNING] simulated DOWN; remaining {remaining}s")
            time.sleep(min(interval, remaining))
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Recovering test endpoint immediately.")
    finally:
        DOWN_FILE.unlink(missing_ok=True)

    time.sleep(1)
    if endpoint_ok():
        print("[RECOVERY] Local test endpoint is UP again (HTTP 200).")
        print("[INFO] Prometheus should resolve the test alert after its next evaluations.")
    else:
        print("[WARNING] Recovery marker removed, but endpoint is not reachable.")
        print(f"[INFO] Check server log: {LOG_FILE}")


def stop():
    if DOWN_FILE.exists():
        DOWN_FILE.unlink(missing_ok=True)

    if not PID_FILE.exists():
        print("[INFO] No simulator PID file found.")
        return

    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, signal.SIGTERM)
        print(f"[STOPPED] AS-09 simulator server stopped (PID {pid}).")
    except (ValueError, ProcessLookupError, PermissionError):
        print("[INFO] Simulator server was not running.")
    finally:
        PID_FILE.unlink(missing_ok=True)


def check_connection(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, "TCP reachable"
    except OSError as error:
        return False, str(error)


def monitor_host(host, port, timeout, duration, interval, execute):
    print(f"[AS-04] Monitoring {host}:{port} for {duration} seconds.")
    if not execute:
        print("DRY RUN: add --execute to begin monitoring.")
        return

    end_time = time.monotonic() + duration
    checks = failures = 0
    while True:
        checks += 1
        reachable, detail = check_connection(host, port, timeout)
        print(f"[{checks:03d}] {time.strftime('%H:%M:%S')} "
              f"{'UP' if reachable else 'DOWN'} - {detail}")
        failures += not reachable
        remaining = end_time - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(interval, remaining))
    print(f"[RESULT] checks={checks}, failed={failures}, successful={checks - failures}")


def main():
    parser = argparse.ArgumentParser(
        description="AS-04 TCP monitoring and safe, timed AS-09 local scrape simulation."
    )
    parser.add_argument("--setup", action="store_true", help="Start the local AS-09 test endpoint.")
    parser.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--status", action="store_true", help="Show AS-09 test endpoint status.")
    parser.add_argument("--stop", action="store_true", help="Stop the local AS-09 test endpoint.")
    parser.add_argument("--host", help="Target IP/hostname (required for --incident host).")
    parser.add_argument("--incident", choices=["host", "scrape"], help="Select AS-04 or AS-09.")
    parser.add_argument("--port", type=int, help="TCP port for --incident host (default: 22).")
    parser.add_argument("--timeout", type=float, default=3, help="TCP connection timeout (default: 3s).")
    parser.add_argument("--duration", type=int, default=300, help="Duration in seconds (default: 300).")
    parser.add_argument("--interval", type=int, default=5, help="Check/progress interval in seconds.")
    parser.add_argument("--execute", action="store_true", help="Actually run the selected operation.")
    args = parser.parse_args()

    if args.serve:
        serve()
        return
    if args.duration < 1 or args.duration > 900:
        parser.error("--duration must be between 1 and 900 seconds.")
    if args.interval < 1 or args.interval > 60:
        parser.error("--interval must be between 1 and 60 seconds.")

    if args.setup:
        setup()
    elif args.status:
        status()
    elif args.stop:
        stop()
    elif args.incident == "scrape":
        simulate(args.duration, args.interval, args.execute)
    elif args.incident == "host":
        if not args.host:
            parser.error("--host is required for --incident host.")
        port = args.port if args.port is not None else 22
        if not 1 <= port <= 65535 or args.timeout <= 0:
            parser.error("Invalid --port or --timeout.")
        monitor_host(args.host, port, args.timeout, args.duration, args.interval, args.execute)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

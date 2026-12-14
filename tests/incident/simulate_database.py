"""Run the real MySQL AS-07 and AS-08 checks.

AS-07: an operator stops/starts MySQL on VM3; this script observes TCP/3306.
AS-08: holds N real MySQL client sessions for a configurable window (420 seconds by default).
"""

import argparse
import socket
import sys
import threading
import time
from getpass import getpass
from queue import Queue, Empty
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def tcp_open(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def run_as07(args):
    if not tcp_open(args.host, args.port, args.timeout):
        print("BLOCKED: MySQL TCP port is not reachable before the test.")
        return 2

    print(f"AS-07 target: {args.host}:{args.port}")
    input("Press Enter immediately before stopping MySQL on VM3...")
    started = utc_now()
    print(f"INCIDENT_START_UTC={started}")
    print("On VM3 run: sudo systemctl stop mysql")
    print("Observing until TCP becomes unavailable...")

    deadline = time.monotonic() + args.max_wait
    while time.monotonic() < deadline:
        if not tcp_open(args.host, args.port, args.timeout):
            print(f"MYSQL_TCP_DOWN_UTC={utc_now()}")
            break
        time.sleep(args.interval)
    else:
        print("FAIL: TCP/3306 did not become unavailable. Check MySQL service and target IP.")
        return 1

    input("Now restore MySQL on VM3 with 'sudo systemctl start mysql', then press Enter...")
    print("Observing until TCP is reachable again...")
    deadline = time.monotonic() + args.max_wait
    while time.monotonic() < deadline:
        if tcp_open(args.host, args.port, args.timeout):
            print(f"RECOVERY_UTC={utc_now()}")
            print("TCP/3306 is reachable again. Verify AS-07 Resolved in Alertmanager/Grafana.")
            return 0
        time.sleep(args.interval)

    print("FAIL: TCP/3306 did not recover before timeout. Restore MySQL on VM3 immediately.")
    return 1


def run_as08(args):
    if args.connections > args.approved_max:
        print("BLOCKED: requested connections exceed the approved baseline maximum.")
        return 2
    try:
        import pymysql
    except ImportError:
        print("BLOCKED: install the client library first with: py -m pip install PyMySQL")
        return 2
    if not tcp_open(args.host, args.port, args.timeout):
        print("BLOCKED: MySQL TCP port is not reachable before the test.")
        return 2

    print(f"AS-08 target: {args.host}:{args.port}; requested sessions: {args.connections}; hold: {args.hold_seconds} seconds")
    print("The password is prompted privately and is not passed as a command-line argument or printed.")
    input("Confirm the database owner approved this N-session test, then press Enter...")
    password = getpass("MySQL test-user password: ")
    release = threading.Event()
    ready = Queue()
    threads = []

    def hold_connection():
        connection = None
        try:
            connection = pymysql.connect(
                host=args.host, port=args.port, user=args.user, password=password,
                connect_timeout=args.timeout, read_timeout=400, write_timeout=10,
                autocommit=True,
            )
            ready.put(None)
            while not release.wait(timeout=30):
                connection.ping(reconnect=False)
                with connection.cursor() as cursor:
                    cursor.execute("SELECT 1")
        except Exception as error:
            ready.put(error)
        finally:
            if connection is not None:
                connection.close()

    try:
        for _ in range(args.connections):
            thread = threading.Thread(target=hold_connection, daemon=True)
            threads.append(thread)
            thread.start()

        for _ in range(args.connections):
            try:
                result = ready.get(timeout=30)
            except Empty:
                print("FAIL: timed out while opening the approved MySQL sessions.")
                return 1
            if result is not None:
                print(f"FAIL: could not open all MySQL sessions: {result}")
                return 1

        print(f"INCIDENT_START_UTC={utc_now()}")
        print(f"{len(threads)} real MySQL sessions are open. Hold window: {args.hold_seconds} seconds.")
        for remaining in range(args.hold_seconds, 0, -1):
            if any(not thread.is_alive() for thread in threads):
                print(f"FAIL: a MySQL session exited before {args.hold_seconds} seconds.")
                return 1
            if remaining % 60 == 0:
                print(f"Remaining hold time: {remaining} seconds")
            time.sleep(1)

        release.set()
        for thread in threads:
            thread.join(timeout=10)
        still_open = [thread for thread in threads if thread.is_alive()]
        if still_open:
            print("FAIL: one or more test sessions did not close cleanly.")
            return 1
        print(f"RECOVERY_UTC={utc_now()}")
        print(f"The {args.hold_seconds}-second session hold completed; clients disconnected. Verify AS-08 Resolved.")
        return 0
    except KeyboardInterrupt:
        print(f"INTERRUPTED_UTC={utc_now()}: closing test sessions early.")
        return 130
    finally:
        release.set()
        for thread in threads:
            thread.join(timeout=5)


def main():
    parser = argparse.ArgumentParser(description="Real MySQL checks for AS-07 and AS-08")
    parser.add_argument("--incident", required=True, choices=["AS-07", "AS-08"])
    parser.add_argument("--host", required=True, help="VM3 Tailscale/IP address")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--timeout", type=float, default=3.0)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--max-wait", type=int, default=300)
    parser.add_argument("--connections", type=int, help="N from the approved baseline (AS-08)")
    parser.add_argument("--hold-seconds", type=int, default=420, help="AS-08 hold duration; default 420 seconds to exceed the 5-minute alert for")
    parser.add_argument("--approved-max", type=int, help="approved upper bound from baseline (AS-08)")
    parser.add_argument("--user", help="dedicated least-privilege MySQL test user (AS-08)")
    args = parser.parse_args()

    if args.incident == "AS-08":
        missing = [name for name in ("connections", "approved_max", "user") if getattr(args, name) is None]
        if missing or args.connections < 1 or args.approved_max < 1 or args.hold_seconds < 360:
            parser.error("AS-08 requires positive --connections N, --approved-max from baseline, --user, and --hold-seconds >= 360")
        return run_as08(args)
    return run_as07(args)


if __name__ == "__main__":
    sys.exit(main())
c
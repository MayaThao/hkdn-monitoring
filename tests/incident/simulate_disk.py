#!/usr/bin/env python3

import argparse
import os
import re
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from datetime import datetime, timezone

def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def disk_info(path):
    info = os.statvfs(path)
    total = info.f_blocks * info.f_frsize
    available = info.f_bavail * info.f_frsize
    usage = 100 * (1 - available / total)
    return total, available, usage

def stop_handler(signum, frame):
    raise KeyboardInterrupt

signal.signal(signal.SIGTERM, stop_handler)

parser = argparse.ArgumentParser()
parser.add_argument("--directory", default="/mnt/testfs")
parser.add_argument("--duration", type=int, default=300)
parser.add_argument("--execute", action="store_true")
args = parser.parse_args()

mount = Path(args.directory).resolve()

if mount != Path("/mnt/testfs"):
    parser.error("Invalid mountpoint")

if not os.path.ismount(mount):
    parser.error("Filesystem is not mounted")

if args.duration < 120:
    parser.error("Duration must be at least 120 seconds")

source, fstype = subprocess.check_output(
    ["findmnt", "-n", "-o", "SOURCE,FSTYPE",
     "--mountpoint", str(mount)],
    text=True
).strip().split()

if not re.fullmatch(r"/dev/loop[0-9]+", source) or fstype != "ext4":
    parser.error("Not an isolated loop filesystem")

backing = Path(
    (Path("/sys/class/block") / Path(source).name /
     "loop/backing_file").read_text().strip()
)

if backing != Path("/var/tmp/testfs.img"):
    parser.error("Unexpected loop backing file")

total, available, usage = disk_info(mount)
target = 90
required = max(0, available - total * (100 - target) // 100)

root_total, root_available, _ = disk_info(backing.parent)
root_remaining = root_available - required

print("[AS-03] Real disk load test")
print("Mountpoint:", mount)
print("Device:", source)
print(f"Current disk usage: {usage:.2f}%")
print(f"Target disk usage: {target}%")
print(f"Required allocation: {required / 1024**2:.2f} MiB")
print(f"Duration: {args.duration} seconds")
print("OBSERVED_UTC=" + utc())

if usage >= 85 or required <= 0:
    parser.error("Invalid disk baseline")

if root_remaining < 1024**3:
    parser.error("Insufficient backing filesystem space")


if 100 * (1 - root_remaining / root_total) >= 80:
    parser.error("Backing filesystem would exceed safety threshold")

if not args.execute:
    print("[DRY-RUN] No disk data changed.")
    raise SystemExit(0)

test_file = None
exit_code = 0
mount_device = os.stat(mount).st_dev

print("INCIDENT_START_UTC=" + utc(), flush=True)

try:
    with tempfile.NamedTemporaryFile(
        prefix="as03-load-",
        suffix=".bin",
        dir=mount
    ) as f:
        test_file = Path(f.name)
        print("TEST_FILE=" + str(test_file), flush=True)

        if os.fstat(f.fileno()).st_dev != mount_device:
            raise RuntimeError("Filesystem changed")

        os.posix_fallocate(f.fileno(), 0, required)
        os.fsync(f.fileno())

        _, _, actual = disk_info(mount)
        print(f"Disk usage: {actual:.2f}%", flush=True)

        if not 85 < actual < 95:
            raise RuntimeError("Disk usage outside expected range")

        print("LOAD_READY_UTC=" + utc(), flush=True)
        print(f"Holding disk load for {args.duration} seconds...")

        end = time.monotonic() + args.duration

        while time.monotonic() < end:
            if disk_info(mount)[2] >= 95:
                raise RuntimeError("Disk safety threshold exceeded")
            time.sleep(2)

    print("[RESULT] Disk test process completed.")

except KeyboardInterrupt:
    print("[INTERRUPTED] Test stopped.")
    exit_code = 130

except (OSError, RuntimeError) as exc:
    print("[ERROR]", exc)
    exit_code = 1

finally:
    if test_file is not None and not test_file.exists():
        print("TEST FILE REMOVED")
        print("RECOVERY_UTC=" + utc(), flush=True)
        print(f"Disk usage after recovery: {disk_info(mount)[2]:.2f}%")
    else:
        print("[CHECK] Verify test file cleanup.")
        exit_code = 1

raise SystemExit(exit_code)

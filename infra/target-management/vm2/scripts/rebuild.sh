#!/bin/bash
set -euo pipefail

BASE_DIR="$(dirname "$(dirname "$(realpath "$0")")")"
FILE="${TARGET_FILE:-/etc/prometheus/file_sd/targets.yml}"
BASELINE="${1:-}"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/rebuild.log"

mkdir -p "$LOG_DIR"

log() {
    echo "[$(date '+%F %T')] $*" | tee -a "$LOG_FILE"
}

log "===== Rebuild started ====="

if [[ $# -ne 1 || ! -f "$BASELINE" ]]; then
    log "ERROR: Provide a valid backup file."
    exit 1
fi

if python3 - "$BASELINE" "$FILE" <<'PY'
import ipaddress
import os
import re
import shutil
import stat
import sys
import tempfile
from datetime import datetime

import yaml

baseline, target_file = sys.argv[1:]

if not os.path.isfile(target_file):
    raise SystemExit(f"Target file not found: {target_file}")

required_labels = {
    "host", "site",
    "rack", "environment", "role"
}

def validate_target(address):
    if not isinstance(address, str) or ":" not in address:
        raise ValueError(f"Invalid target format: {address}")

    ip, port = address.rsplit(":", 1)

    if ip.startswith("[") and ip.endswith("]"):
        ip = ip[1:-1]

    ipaddress.ip_address(ip)

    if not port.isdigit() or not 1 <= int(port) <= 65535:
        raise ValueError(f"Invalid port: {address}")

with open(baseline, encoding="utf-8") as f:
    data = yaml.safe_load(f)

if not isinstance(data, list):
    raise SystemExit("Invalid backup: expected a YAML list")

seen = set()
total = 0

for index, group in enumerate(data, start=1):
    if not isinstance(group, dict):
        raise SystemExit(f"Invalid target group #{index}")

    targets = group.get("targets")
    labels = group.get("labels")

    if not isinstance(targets, list) or not targets:
        raise SystemExit(f"Invalid or empty targets in group #{index}")

    if not isinstance(labels, dict):
        raise SystemExit(f"Invalid labels in group #{index}")

    missing = required_labels - labels.keys()
    if missing:
        raise SystemExit(
            f"Group #{index}: missing required labels: {sorted(missing)}"
        )

    if "instance" in labels:
        raise SystemExit(
            f"Group #{index}: instance label must not be overridden"
        )

    if labels["environment"] != "Cloud Simulation":
        raise SystemExit(
            f"Group #{index}: environment must be Cloud Simulation"
        )

    for key, value in labels.items():
        if not isinstance(value, str) or not value.strip():
            raise SystemExit(f"Invalid label value: {key}")

        if not re.fullmatch(r"[A-Za-z0-9_ -]+", value):
            raise SystemExit(f"Invalid label value: {key}={value}")

    for address in targets:
        if not isinstance(address, str):
            raise SystemExit(
                f"Invalid target type in group #{index}: {address}"
            )

        try:
            validate_target(address)
        except ValueError as e:
            raise SystemExit(str(e))

        if address in seen:
            raise SystemExit(f"Duplicate target in backup: {address}")

        seen.add(address)
        total += 1

print("Backup validation: PASS")
print(f"Validated target count: {total}")

# Validate completely before changing the current configuration.
directory = os.path.dirname(target_file)

if os.path.exists(target_file):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup = f"{target_file}.pre-rebuild.{timestamp}"
    shutil.copy2(target_file, backup)
    print(f"Backup created: {backup}")
    mode = stat.S_IMODE(os.stat(target_file).st_mode)
else:
    mode = 0o644

fd, temp_path = tempfile.mkstemp(
    prefix=".targets.yml.tmp.", dir=directory
)

try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        yaml.safe_dump(
            data, f,
            allow_unicode=True,
            sort_keys=False
        )

    with open(temp_path, encoding="utf-8") as f:
        restored = yaml.safe_load(f)

    if restored != data:
        raise ValueError("Restored YAML does not match backup")

    # Preserve existing file ownership before atomic replacement.
    if os.path.exists(target_file):
        original_stat = os.stat(target_file)
        temp_stat = os.stat(temp_path)

        if (temp_stat.st_uid, temp_stat.st_gid) != (
            original_stat.st_uid, original_stat.st_gid
        ):
            os.chown(
                temp_path,
                original_stat.st_uid,
                original_stat.st_gid
            )

    os.chmod(temp_path, mode)
    os.replace(temp_path, target_file)

except Exception:
    if os.path.exists(temp_path):
        os.unlink(temp_path)
    raise

print("Rebuild completed successfully.")
PY
then
    log "Backup validated successfully."
    log "Configuration restored from: $BASELINE"
    log "===== Rebuild completed successfully ====="
else
    log "ERROR: Rebuild failed. Current configuration was not replaced."
    exit 1
fi

#!/bin/bash
set -euo pipefail

BASE_DIR="$(dirname "$(dirname "$(realpath "$0")")")"
FILE="${TARGET_FILE:-/etc/prometheus/file_sd/targets.yml}"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/remove-target.log"

mkdir -p "$LOG_DIR"

log() {
    echo "[$(date '+%F %T')] $*" | tee -a "$LOG_FILE"
}

if [[ $# -ne 2 ]]; then
    log "ERROR: Invalid arguments."
    echo "Usage: $0 IP PORT"
    exit 1
fi

log "===== Remove target started ====="

if python3 - "$FILE" "$@" <<'PY'
import ipaddress
import os
import shutil
import sys
import tempfile
from datetime import datetime

import yaml

target_file = sys.argv[1]
ip, port = sys.argv[2:]

try:
    parsed_ip = ipaddress.ip_address(ip)

    if not port.isdigit() or not 1 <= int(port) <= 65535:
        raise ValueError(f"Invalid port: {port}")

except ValueError as e:
    raise SystemExit(str(e))

if parsed_ip.version == 6:
    address = f"[{parsed_ip}]:{port}"
else:
    address = f"{parsed_ip}:{port}"

if not os.path.isfile(target_file):
    raise SystemExit(f"Target file not found: {target_file}")

with open(target_file, encoding="utf-8") as f:
    data = yaml.safe_load(f)

if not isinstance(data, list):
    raise SystemExit("Invalid YAML: expected a list")

required_labels = {
    "host", "site",
    "rack", "environment", "role"
}

found = False
new_data = []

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

    for existing in targets:
        if not isinstance(existing, str) or ":" not in existing:
            raise SystemExit(f"Invalid target in group #{index}: {existing}")

        existing_ip, existing_port = existing.rsplit(":", 1)

        if existing_ip.startswith("[") and existing_ip.endswith("]"):
            existing_ip = existing_ip[1:-1]

        try:
            ipaddress.ip_address(existing_ip)
        except ValueError:
            raise SystemExit(f"Invalid existing target: {existing}")

        if not existing_port.isdigit() or not 1 <= int(existing_port) <= 65535:
            raise SystemExit(f"Invalid existing target: {existing}")

    if address in targets:
        targets.remove(address)
        found = True

    if targets:
        new_data.append(group)

if not found:
    raise SystemExit(f"Target not found: {address}")

# Backup before modifying the configuration.
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
backup = f"{target_file}.bak.{timestamp}"

shutil.copy2(target_file, backup)
print(f"Backup created: {backup}")

mode = os.stat(target_file).st_mode & 0o777

directory = os.path.dirname(target_file)
fd, temp_path = tempfile.mkstemp(
    prefix=".targets.yml.tmp.", dir=directory
)

try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        yaml.safe_dump(
            new_data, f,
            allow_unicode=True,
            sort_keys=False
        )

    with open(temp_path, encoding="utf-8") as f:
        restored = yaml.safe_load(f)

    if restored != new_data:
        raise ValueError("YAML verification failed")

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

print(f"Target removed successfully: {address}")
PY
then
    log "Target removal completed successfully."
    log "===== Remove target completed ====="
else
    log "ERROR: Remove target failed. Configuration was not replaced."
    exit 1
fi

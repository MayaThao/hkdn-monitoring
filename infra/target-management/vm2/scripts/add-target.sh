#!/bin/bash
set -euo pipefail

BASE_DIR="$(dirname "$(dirname "$(realpath "$0")")")"
FILE="${TARGET_FILE:-/etc/prometheus/file_sd/targets.yml}"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/add-target.log"

mkdir -p "$LOG_DIR"

log() {
    echo "[$(date '+%F %T')] $*" | tee -a "$LOG_FILE"
}

if [[ $# -ne 7 ]]; then
    log "ERROR: Invalid arguments."
    echo "Usage: $0 IP PORT HOST SITE RACK ENVIRONMENT ROLE"
    exit 1
fi

log "===== Add target started ====="

if python3 - "$FILE" "$@" <<'PY'
import ipaddress
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime

import yaml

target_file = sys.argv[1]
ip, port, host, site, rack, environment, role = sys.argv[2:]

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

labels = {
    "host": host,
    "site": site,
    "rack": rack,
    "environment": environment,
    "role": role
}

for key, value in labels.items():
    if not value.strip() or not re.fullmatch(r"[A-Za-z0-9_ -]+", value):
        raise SystemExit(f"Invalid label value: {key}={value}")

if environment != "Cloud Simulation":
    raise SystemExit("Environment must be Cloud Simulation")

if not os.path.isfile(target_file):
    raise SystemExit(f"Target file not found: {target_file}")

with open(target_file, encoding="utf-8") as f:
    data = yaml.safe_load(f)

if not isinstance(data, list):
    raise SystemExit("Invalid YAML: expected a list")

for index, group in enumerate(data, start=1):
    if not isinstance(group, dict):
        raise SystemExit(f"Invalid target group #{index}")

    targets = group.get("targets")
    group_labels = group.get("labels")

    if not isinstance(targets, list) or not isinstance(group_labels, dict):
        raise SystemExit(f"Invalid target group #{index}")

    required_labels = {
        "host", "site",
        "rack", "environment", "role"
    }

    if not isinstance(group_labels, dict):
        raise SystemExit(f"Invalid labels in group #{index}")

    missing = required_labels - group_labels.keys()
    if missing:
        raise SystemExit(
            f"Group #{index}: missing required labels: {sorted(missing)}"
        )

    if "instance" in group_labels:
        raise SystemExit(
            f"Group #{index}: instance label must not be overridden"
        )

    if group_labels["environment"] != "Cloud Simulation":
        raise SystemExit(
            f"Group #{index}: environment must be Cloud Simulation"
        )

    for existing in targets:
        if not isinstance(existing, str):
            raise SystemExit(f"Invalid target type in group #{index}")

        if existing == address:
            raise SystemExit(f"Duplicate target: {address}")

        if ":" not in existing:
            raise SystemExit(f"Invalid existing target: {existing}")

        existing_ip, existing_port = existing.rsplit(":", 1)

        if existing_ip.startswith("[") and existing_ip.endswith("]"):
            existing_ip = existing_ip[1:-1]

        try:
            ipaddress.ip_address(existing_ip)
        except ValueError:
            raise SystemExit(f"Invalid existing target: {existing}")

        if not existing_port.isdigit() or not 1 <= int(existing_port) <= 65535:
            raise SystemExit(f"Invalid existing target: {existing}")

if not data:
    data = [{"targets": [], "labels": labels}]

# Backup existing configuration before updating.
if os.path.exists(target_file):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup = f"{target_file}.bak.{timestamp}"
    shutil.copy2(target_file, backup)
    mode = os.stat(target_file).st_mode & 0o777
    print(f"Backup created: {backup}")
else:
    mode = 0o644

# Add target to an existing group with matching labels,
# otherwise create a new group.
matching_group = next(
    (group for group in data if group["labels"] == labels),
    None
)

if matching_group:
    matching_group["targets"].append(address)
else:
    data.append({
        "targets": [address],
        "labels": labels
    })

directory = os.path.dirname(target_file)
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

print(f"Target added successfully: {address}")
PY
then
    log "Target addition completed successfully."
    log "===== Add target completed ====="
else
    log "ERROR: Add target failed. Configuration was not replaced."
    exit 1
fi

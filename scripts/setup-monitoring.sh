#!/usr/bin/env bash

# ============================================================
# N4.7 - Prometheus Configuration Deployment
# Scope:
#   - Prometheus configuration
#   - File SD targets
#   - RAM simulation rules
# Protected:
#   - /etc/prometheus/alert_rules.yml
# ============================================================
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

SOURCE_CONFIG="$PROJECT_DIR/monitoring/prometheus/prometheus.yml"
SOURCE_TARGETS="$PROJECT_DIR/monitoring/prometheus/file_sd/targets.yml"
SOURCE_RAM_RULES="$PROJECT_DIR/monitoring/prometheus/rules/ram_simulation_rules.yml"

PROM_DIR="/etc/prometheus"
LIVE_CONFIG="$PROM_DIR/prometheus.yml"
LIVE_TARGETS="$PROM_DIR/file_sd/targets.yml"
LIVE_RULES="$PROM_DIR/alert_rules.yml"
LIVE_RAM_RULES="$PROM_DIR/ram_simulation_rules.yml"

SERVICE="prometheus"
BACKUP_DIR="$PROM_DIR/backups"

TEMP_DIR=""
STAGED_CONFIG=""
STAGED_TARGETS=""
STAGED_RAM_RULES=""

BACKUP_CONFIG=""
BACKUP_TARGETS=""
BACKUP_RAM_RULES=""

DEPLOY_STARTED=0
DEPLOY_CHANGED=0

CONFIG_EXISTED=0
TARGETS_EXISTED=0
RAM_RULES_EXISTED=0

log() {
    echo "[INFO] $*"
}

warn() {
    echo "[WARN] $*" >&2
}

error() {
    echo "[ERROR] $*" >&2
    return 1
}

usage() {
    cat <<'EOF'
N4.7 - Prometheus Configuration Manager

Usage:
  sudo bash scripts/setup-monitoring.sh --check
  sudo bash scripts/setup-monitoring.sh --deploy
  bash scripts/setup-monitoring.sh --help

Options:
  --check    Validate source files and current Prometheus service.
  --deploy   Backup, validate, install and reload Prometheus.
  --help     Show this help.

Protected:
  /etc/prometheus/alert_rules.yml
EOF
}

cleanup() {
    if [[ -n "$TEMP_DIR" && -d "$TEMP_DIR" ]]; then
        rm -rf -- "$TEMP_DIR"
    fi

    [[ -z "$STAGED_CONFIG" ]] || rm -f -- "$STAGED_CONFIG"
    [[ -z "$STAGED_TARGETS" ]] || rm -f -- "$STAGED_TARGETS"
    [[ -z "$STAGED_RAM_RULES" ]] || rm -f -- "$STAGED_RAM_RULES"
}

require_root() {
    if [[ "$EUID" -ne 0 ]]; then
        error "Please run with sudo."
        exit 1
    fi
}


check_dependencies() {
    local cmd

    log "Checking required commands..."

    for cmd in \
        promtool \
        systemctl \
        install \
        cp \
        cmp \
        date \
        mktemp \
        python3 \
        grep \
        sed \
        mkdir \
        mv \
        rm
    do
        if ! command -v "$cmd" >/dev/null 2>&1; then
            error "Missing command: $cmd"
            return 1
        fi

        log "Found command: $cmd"
    done

    log "Checking Python YAML module..."

    if ! python3 -c "import yaml" >/dev/null 2>&1; then
        error "Python package PyYAML is required."
        return 1
    fi

    log "PyYAML is available."
}


check_sources() {
    log "Checking source files..."

    [[ -f "$SOURCE_CONFIG" ]] || {
        error "Missing source config: $SOURCE_CONFIG"
        return 1
    }

    [[ -f "$SOURCE_TARGETS" ]] || {
        error "Missing File SD source: $SOURCE_TARGETS"
        return 1
    }

    [[ -f "$SOURCE_RAM_RULES" ]] || {
        error "Missing RAM simulation rules: $SOURCE_RAM_RULES"
        return 1
    }

    [[ -f "$LIVE_RULES" ]] || {
        error "Live alert rules not found: $LIVE_RULES"
        return 1
    }

    log "Prometheus config source found."
    log "File SD source found."
    log "RAM simulation rules source found."
    log "Existing alert rules found and protected."
}

check_service() {
    log "Checking Prometheus service..."

    systemctl cat "$SERVICE" >/dev/null 2>&1 || {
        error "Prometheus service not found."
        return 1
    }

    systemctl is-active --quiet "$SERVICE" || {
        error "Prometheus service is not active."
        return 1
    }

    log "Prometheus service is active."
}

prepare_candidates() {
    TEMP_DIR="$(mktemp -d)"

    local candidate_config="$TEMP_DIR/prometheus.yml"
    local candidate_targets="$TEMP_DIR/targets.yml"

    cp -- "$SOURCE_CONFIG" "$candidate_config"
    cp -- "$SOURCE_TARGETS" "$candidate_targets"

    # Validate File SD YAML as a Prometheus-compatible target list.
    python3 - "$candidate_targets" <<'PY'
import sys
try:
    import yaml
except ImportError:
    print("[ERROR] Python package PyYAML is required.")
    sys.exit(1)

path = sys.argv[1]
try:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        data = []
    if not isinstance(data, list):
        raise ValueError("File SD root must be a YAML list.")
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"Entry {index} must be a mapping.")
        if not isinstance(item.get("targets"), list):
            raise ValueError(f"Entry {index} must contain a targets list.")
        if not isinstance(item.get("labels", {}), dict):
            raise ValueError(f"Entry {index} labels must be a mapping.")
    print("[INFO] File SD YAML structure is valid.")
except Exception as exc:
    print(f"[ERROR] Invalid File SD YAML: {exc}")
    sys.exit(1)
PY

    # Check required PR #47 label conventions in the source config.
    if grep -n 'scenario:' "$candidate_config"; then
        error "Do not attach scenario labels to scrape targets."
        return 1
    fi

    # Validate candidate config against candidate File SD.
    # Keep alert rules pointing to the existing live rules file.
    sed \
    -e "s|$LIVE_TARGETS|$candidate_targets|g" \
    -e "s|$LIVE_RAM_RULES|$SOURCE_RAM_RULES|g" \
    "$candidate_config" > "$TEMP_DIR/prometheus-check.yml"

    log "Validating candidate Prometheus configuration..."
    promtool check config "$TEMP_DIR/prometheus-check.yml"

    log "Validating existing live alert rules..."
    promtool check rules "$LIVE_RULES"

    log "Validating RAM simulation rules source..."
    promtool check rules "$SOURCE_RAM_RULES"

    log "All candidate checks passed."
}

check_only() {
    require_root
    check_dependencies
    check_sources
    check_service
    prepare_candidates

    log "CHECK PASSED. No live configuration was changed."
}

create_backup() {
    local stamp
    stamp="$(date '+%Y%m%d-%H%M%S-%N')"
    install -d -o root -g root -m 0700 "$BACKUP_DIR"
    BACKUP_CONFIG="$BACKUP_DIR/prometheus.yml.$stamp.bak"
    BACKUP_TARGETS="$BACKUP_DIR/targets.yml.$stamp.bak"
    BACKUP_RAM_RULES="$BACKUP_DIR/ram_simulation_rules.yml.$stamp.bak"

    if [[ -f "$LIVE_CONFIG" ]]; then
        cp -a -- "$LIVE_CONFIG" "$BACKUP_CONFIG"
        CONFIG_EXISTED=1
    fi

    if [[ -f "$LIVE_TARGETS" ]]; then
        cp -a -- "$LIVE_TARGETS" "$BACKUP_TARGETS"
        TARGETS_EXISTED=1
    fi

    if [[ -f "$LIVE_RAM_RULES" ]]; then
        cp -a -- "$LIVE_RAM_RULES" "$BACKUP_RAM_RULES"
        RAM_RULES_EXISTED=1
    fi

    log "Backup directory: $BACKUP_DIR"
}


rollback() {
    warn "Deployment failed. Attempting rollback..."

    install -d -o root -g prometheus -m 0755 "$PROM_DIR/file_sd" || {
        error "Cannot prepare File SD directory for rollback."
        return 1
    }

    if [[ "$CONFIG_EXISTED" -eq 1 ]]; then
        [[ -f "$BACKUP_CONFIG" ]] || {
            error "Prometheus config backup is missing."
            return 1
        }
        cp -a -- "$BACKUP_CONFIG" "$LIVE_CONFIG" || {
            error "Cannot restore Prometheus config."
            return 1
        }
    else
        rm -f -- "$LIVE_CONFIG" || {
            error "Cannot remove newly created Prometheus config."
            return 1
        }
    fi

    if [[ "$TARGETS_EXISTED" -eq 1 ]]; then
        [[ -f "$BACKUP_TARGETS" ]] || {
            error "File SD backup is missing."
            return 1
        }
        cp -a -- "$BACKUP_TARGETS" "$LIVE_TARGETS" || {
            error "Cannot restore File SD targets."
            return 1
        }
    else
        rm -f -- "$LIVE_TARGETS" || {
            error "Cannot remove newly created File SD targets."
            return 1
        }
    fi

    if [[ "$RAM_RULES_EXISTED" -eq 1 ]]; then
        [[ -f "$BACKUP_RAM_RULES" ]] || {
            error "RAM simulation rules backup is missing."
            return 1
        }
        cp -a -- "$BACKUP_RAM_RULES" "$LIVE_RAM_RULES" || {
            error "Cannot restore RAM simulation rules."
            return 1
        }
    else
        rm -f -- "$LIVE_RAM_RULES" || {
            error "Cannot remove newly created RAM simulation rules."
            return 1
        }
    fi

    if [[ -f "$LIVE_RAM_RULES" ]]; then
        promtool check rules "$LIVE_RAM_RULES" || {
            error "Restored RAM simulation rules are invalid."
            return 1
        }
    fi

    [[ -f "$LIVE_CONFIG" ]] || {
        error "Previous Prometheus config is unavailable."
        return 1
    }

    promtool check config "$LIVE_CONFIG" || {
        error "Restored Prometheus config is invalid."
        return 1
    }

    systemctl reload "$SERVICE" || {
        error "Could not reload restored configuration."
        return 1
    }

    systemctl is-active --quiet "$SERVICE" || {
        error "Prometheus service is not active after rollback."
        return 1
    }

    log "Rollback completed successfully."
}

on_error() {
    local status=$?
    trap - ERR

    if [[ "$DEPLOY_STARTED" -eq 1 && "$DEPLOY_CHANGED" -eq 1 ]]; then
        rollback || warn "Rollback encountered an error."
    fi

    exit "$status"
}


deploy() {
    require_root
    check_dependencies
    check_sources
    check_service
    prepare_candidates

    # Ensure File SD directory exists.
    install -d -o root -g prometheus -m 0755 "$PROM_DIR/file_sd"

    # Detect changes before creating backups.
    local config_changed=1
    local targets_changed=1
    local ram_rules_changed=1

    if [[ -f "$LIVE_CONFIG" ]] && cmp -s "$SOURCE_CONFIG" "$LIVE_CONFIG"; then
        config_changed=0
    fi

    if [[ -f "$LIVE_TARGETS" ]] && cmp -s "$SOURCE_TARGETS" "$LIVE_TARGETS"; then
        targets_changed=0
    fi

    if [[ -f "$LIVE_RAM_RULES" ]] && cmp -s "$SOURCE_RAM_RULES" "$LIVE_RAM_RULES"; then
        ram_rules_changed=0
    fi

    if [[ "$config_changed" -eq 0 && \
          "$targets_changed" -eq 0 && \
          "$ram_rules_changed" -eq 0 ]]; then
        log "No changes detected. No backup or reload needed."
        return 0
    fi

    # Backup all files that may be replaced.
    create_backup

    # Stage all files before replacing any live file.
    STAGED_CONFIG="$(mktemp "$PROM_DIR/.prometheus.yml.XXXXXX")"
    STAGED_TARGETS="$(mktemp "$PROM_DIR/file_sd/.targets.yml.XXXXXX")"
    STAGED_RAM_RULES="$(mktemp "$PROM_DIR/.ram_simulation_rules.yml.XXXXXX")"

    install -o root -g root -m 0644 \
        "$SOURCE_CONFIG" "$STAGED_CONFIG"

    install -o root -g prometheus -m 0644 \
        "$SOURCE_TARGETS" "$STAGED_TARGETS"

    install -o root -g root -m 0644 \
        "$SOURCE_RAM_RULES" "$STAGED_RAM_RULES"

    # Enable rollback before the first live file replacement.
    DEPLOY_STARTED=1
    DEPLOY_CHANGED=1

    mv -f -- "$STAGED_TARGETS" "$LIVE_TARGETS"
    STAGED_TARGETS=""

    mv -f -- "$STAGED_RAM_RULES" "$LIVE_RAM_RULES"
    STAGED_RAM_RULES=""

    mv -f -- "$STAGED_CONFIG" "$LIVE_CONFIG"
    STAGED_CONFIG=""

    log "Validating installed Prometheus configuration..."
    promtool check config "$LIVE_CONFIG"

    log "Validating installed RAM simulation rules..."
    promtool check rules "$LIVE_RAM_RULES"

    log "Reloading Prometheus..."
    systemctl reload "$SERVICE"
    systemctl is-active --quiet "$SERVICE"

    DEPLOY_STARTED=0

    log "DEPLOYMENT COMPLETED."
    log "Prometheus config, File SD and RAM simulation rules updated."
    log "Existing live alert_rules.yml was not modified."
    log "Backup saved in: $BACKUP_DIR"
}

main() {
    trap cleanup EXIT
    trap on_error ERR

    case "${1:---help}" in
        --check)
            check_only
            ;;
        --deploy)
            deploy
            ;;
        --help|-h)
            usage
            ;;
        *)
            error "Unknown option: $1"
            usage
            exit 1
            ;;
    esac
}

main "$@"

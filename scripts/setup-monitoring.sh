
#!/usr/bin/env bash

# ============================================================
# N4.7 - Prometheus Configuration Deployment
# Scope: Prometheus config + File SD targets
# Does NOT modify /etc/prometheus/alert_rules.yml
# ============================================================

set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

SOURCE_CONFIG="$PROJECT_DIR/monitoring/prometheus/prometheus.yml"
SOURCE_TARGETS="$PROJECT_DIR/monitoring/prometheus/file_sd/targets.yml"

PROM_DIR="/etc/prometheus"
LIVE_CONFIG="$PROM_DIR/prometheus.yml"
LIVE_TARGETS="$PROM_DIR/file_sd/targets.yml"
LIVE_RULES="$PROM_DIR/alert_rules.yml"

SERVICE="prometheus"
BACKUP_DIR="$PROM_DIR/backups"

TEMP_DIR=""
STAGED_CONFIG=""
STAGED_TARGETS=""
BACKUP_CONFIG=""
BACKUP_TARGETS=""
DEPLOY_STARTED=0
DEPLOY_CHANGED=0
CONFIG_EXISTED=0
TARGETS_EXISTED=0

log() {
    echo "[INFO] $*"
}

warn() {
    echo "[WARN] $*" >&2
}

error() {
    echo "[ERROR] $*" >&2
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

    [[ -f "$LIVE_RULES" ]] || {
        error "Live alert rules not found: $LIVE_RULES"
        return 1
    }

    log "Source files found."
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
    sed "s|$LIVE_TARGETS|$candidate_targets|g" \
        "$candidate_config" > "$TEMP_DIR/prometheus-check.yml"

    log "Validating candidate Prometheus configuration..."
    promtool check config "$TEMP_DIR/prometheus-check.yml"

    log "Validating existing live alert rules..."
    promtool check rules "$LIVE_RULES"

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
    mkdir -p "$BACKUP_DIR"
    BACKUP_CONFIG="$BACKUP_DIR/prometheus.yml.$stamp.bak"
    BACKUP_TARGETS="$BACKUP_DIR/targets.yml.$stamp.bak"

    if [[ -f "$LIVE_CONFIG" ]]; then
        cp -a -- "$LIVE_CONFIG" "$BACKUP_CONFIG"
        CONFIG_EXISTED=1
    fi

    if [[ -f "$LIVE_TARGETS" ]]; then
        cp -a -- "$LIVE_TARGETS" "$BACKUP_TARGETS"
        TARGETS_EXISTED=1
    fi

    log "Backup directory: $BACKUP_DIR"
}

restore_file() {
    local backup="$1"
    local destination="$2"
    local existed="$3"

    if [[ "$existed" -eq 1 ]]; then
        cp -a -- "$backup" "$destination"
    else
        rm -f -- "$destination"
    fi
}

rollback() {
    warn "Deployment failed. Attempting rollback..."

    install -d -o root -g prometheus -m 0755 "$PROM_DIR/file_sd"

    if [[ "$CONFIG_EXISTED" -eq 1 && -f "$BACKUP_CONFIG" ]]; then
        cp -a -- "$BACKUP_CONFIG" "$LIVE_CONFIG"
    else
        rm -f -- "$LIVE_CONFIG"
    fi

    if [[ "$TARGETS_EXISTED" -eq 1 && -f "$BACKUP_TARGETS" ]]; then
        cp -a -- "$BACKUP_TARGETS" "$LIVE_TARGETS"
    else
        rm -f -- "$LIVE_TARGETS"
    fi

    if [[ -f "$LIVE_CONFIG" ]] && promtool check config "$LIVE_CONFIG"; then
        systemctl reload "$SERVICE" || \
            warn "Could not reload restored configuration."
    else
        error "No valid previous configuration is available. Manual recovery may be required."
    fi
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

    if [[ -f "$LIVE_CONFIG" ]] && cmp -s "$SOURCE_CONFIG" "$LIVE_CONFIG"; then
        config_changed=0
    fi

    if [[ -f "$LIVE_TARGETS" ]] && cmp -s "$SOURCE_TARGETS" "$LIVE_TARGETS"; then
        targets_changed=0
    fi

    if [[ "$config_changed" -eq 0 && "$targets_changed" -eq 0 ]]; then
        log "No changes detected. No backup or reload needed."
        return 0
    fi

    # Backup only when changes are detected.
    create_backup

    # Stage both files before replacing either live file.
    STAGED_CONFIG="$(mktemp "$PROM_DIR/.prometheus.yml.XXXXXX")"
    STAGED_TARGETS="$(mktemp "$PROM_DIR/file_sd/.targets.yml.XXXXXX")"

    install -o root -g root -m 0644 \
        "$SOURCE_CONFIG" "$STAGED_CONFIG"

    install -o root -g root -m 0644 \
        "$SOURCE_TARGETS" "$STAGED_TARGETS"

    DEPLOY_STARTED=1

    # Replace live files. Alert rules are never copied or modified.
    mv -f -- "$STAGED_TARGETS" "$LIVE_TARGETS"
    STAGED_TARGETS=""
    DEPLOY_CHANGED=1

    mv -f -- "$STAGED_CONFIG" "$LIVE_CONFIG"
    STAGED_CONFIG=""

    log "Validating installed configuration..."
    promtool check config "$LIVE_CONFIG"

    log "Reloading Prometheus..."
    systemctl reload "$SERVICE"
    systemctl is-active --quiet "$SERVICE"

    DEPLOY_STARTED=0

    log "DEPLOYMENT COMPLETED."
    log "Prometheus configuration and File SD updated."
    log "Live alert rules were not modified."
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


#!/usr/bin/env bash
set -Eeuo pipefail

# ============================================================
# N4.7 - PROMETHEUS MONITORING DEPLOYMENT
# Deploy Prometheus config, File SD targets and alert rules.
# ============================================================

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"

SOURCE_CONFIG="$PROJECT_DIR/monitoring/prometheus/prometheus.yml"
SOURCE_TARGETS="$PROJECT_DIR/monitoring/prometheus/file_sd/targets.yml"
SOURCE_RULES="$PROJECT_DIR/monitoring/prometheus/alert_rules.yml"

PROM_DIR="/etc/prometheus"
FILE_SD_DIR="$PROM_DIR/file_sd"

LIVE_CONFIG="$PROM_DIR/prometheus.yml"
LIVE_TARGETS="$FILE_SD_DIR/targets.yml"
LIVE_RULES="$PROM_DIR/alert_rules.yml"

SERVICE="prometheus"
BACKUP_DIR=""

CANDIDATE_DIR=""
STAGED_CONFIG=""
STAGED_TARGETS=""
STAGED_RULES=""

DEPLOY_STARTED=0
HAD_CONFIG=0
HAD_RULES=0

# ------------------------------------------------------------
# Logging
# ------------------------------------------------------------

info() {
    echo "[INFO] $*"
}

warn() {
    echo "[WARN] $*" >&2
}

error() {
    echo "[ERROR] $*" >&2
}

# ------------------------------------------------------------
# Cleanup
# ------------------------------------------------------------

cleanup() {
    [[ -n "$CANDIDATE_DIR" && -d "$CANDIDATE_DIR" ]] &&
        rm -rf "$CANDIDATE_DIR"

    [[ -n "$STAGED_CONFIG" && -f "$STAGED_CONFIG" ]] &&
        rm -f "$STAGED_CONFIG"

    [[ -n "$STAGED_TARGETS" && -f "$STAGED_TARGETS" ]] &&
        rm -f "$STAGED_TARGETS"

    [[ -n "$STAGED_RULES" && -f "$STAGED_RULES" ]] &&
        rm -f "$STAGED_RULES"

    return 0
}

# ------------------------------------------------------------
# Basic checks
# ------------------------------------------------------------

require_root() {
    if [[ "$EUID" -ne 0 ]]; then
        error "Please run this script with sudo."
        return 1
    fi
}

check_dependencies() {
    local commands=(
        promtool systemctl install cp cmp diff
        date mktemp python3 grep sed mkdir mv rm
    )

    for command_name in "${commands[@]}"; do
        if ! command -v "$command_name" >/dev/null 2>&1; then
            error "Missing required command: $command_name"
            return 1
        fi
    done

    python3 -c "import yaml" >/dev/null 2>&1 || {
        error "Python PyYAML is required."
        return 1
    }

    info "Required commands and PyYAML are available."
}

check_sources() {
    local source

    for source in "$SOURCE_CONFIG" "$SOURCE_TARGETS" "$SOURCE_RULES"; do
        if [[ ! -f "$source" ]]; then
            error "Repository source file not found: $source"
            return 1
        fi
    done

    if [[ ! -f "$LIVE_CONFIG" ]]; then
        error "Live Prometheus config not found: $LIVE_CONFIG"
        return 1
    fi

    if [[ ! -f "$LIVE_RULES" ]]; then
        error "Live alert rules not found: $LIVE_RULES"
        return 1
    fi

    info "Repository source files and required live files exist."
}

check_service() {
    if ! systemctl is-active --quiet "$SERVICE"; then
        error "Prometheus service is not active."
        return 1
    fi

    info "Prometheus service is active."
}

# ------------------------------------------------------------
# Alert rules consistency check
# ------------------------------------------------------------

check_rule_sync() {
    info "Comparing repository alert_rules.yml with VM1..."

    if ! cmp -s "$SOURCE_RULES" "$LIVE_RULES"; then
        warn "Repository and VM1 alert_rules.yml are different."
        echo
        echo "===== ALERT RULES DIFF ====="
        diff -u "$LIVE_RULES" "$SOURCE_RULES" || true
        echo
        error "Deployment stopped. Resolve the difference before continuing."
        return 1
    fi

    info "Repository and VM1 alert_rules.yml are identical."
}

# ------------------------------------------------------------
# Source validation
# ------------------------------------------------------------

select_file_sd_source() {
    if [[ -e "$LIVE_TARGETS" || -L "$LIVE_TARGETS" ]]; then
        if [[ ! -f "$LIVE_TARGETS" || ! -r "$LIVE_TARGETS" ]]; then
            error "Existing File SD targets.yml is not a readable file."
            return 1
        fi

        printf '%s\n' "$LIVE_TARGETS"
    else
        printf '%s\n' "$SOURCE_TARGETS"
    fi
}

validate_file_sd() {
    local targets_source
    targets_source="$(select_file_sd_source)"

    info "Validating File SD targets: $targets_source"

    python3 - "$targets_source" <<'PY'
import sys
import yaml

path = sys.argv[1]

with open(path, "r", encoding="utf-8") as file:
    data = yaml.safe_load(file)

if data is None:
    data = []

if not isinstance(data, list):
    raise SystemExit("File SD root must be a YAML list.")

for index, item in enumerate(data):
    if not isinstance(item, dict):
        raise SystemExit(f"Target entry {index} must be a mapping.")

    if not isinstance(item.get("targets"), list):
        raise SystemExit(f"Target entry {index} must contain a targets list.")

    labels = item.get("labels", {})
    if not isinstance(labels, dict):
        raise SystemExit(f"Target entry {index} labels must be a mapping.")

print(f"File SD YAML is valid. Entries: {len(data)}")
PY
}

validate_source_labels() {
    if grep -nE '^[[:space:]]*scenario:' "$SOURCE_CONFIG"; then
        error "scenario labels must not appear in scrape target configuration."
        return 1
    fi

    info "No scenario labels found in Prometheus scrape configuration."
}

# ------------------------------------------------------------
# Candidate configuration validation
# ------------------------------------------------------------

prepare_candidates() {
    CANDIDATE_DIR="$(mktemp -d)"

    cp "$SOURCE_CONFIG" "$CANDIDATE_DIR/prometheus.yml"
    local targets_source
    targets_source="$(select_file_sd_source)"

    cp "$targets_source" "$CANDIDATE_DIR/targets.yml"
    cp "$SOURCE_RULES" "$CANDIDATE_DIR/alert_rules.yml"

    sed -i \
        "s|/etc/prometheus/file_sd/targets.yml|$CANDIDATE_DIR/targets.yml|g" \
        "$CANDIDATE_DIR/prometheus.yml"

    sed -i \
        "s|/etc/prometheus/alert_rules.yml|$CANDIDATE_DIR/alert_rules.yml|g" \
        "$CANDIDATE_DIR/prometheus.yml"

    info "Validating repository alert rules..."
    promtool check rules "$SOURCE_RULES"

    info "Validating candidate Prometheus configuration..."
    promtool check config "$CANDIDATE_DIR/prometheus.yml"

    info "Candidate configuration validation passed."
}

# ------------------------------------------------------------
# Backup
# ------------------------------------------------------------

create_backup() {
    local timestamp
    timestamp="$(date +%Y%m%d_%H%M%S)"

    BACKUP_DIR="$PROM_DIR/backups/$timestamp"
    mkdir -p "$BACKUP_DIR"

    if [[ -f "$LIVE_CONFIG" ]]; then
        cp -a "$LIVE_CONFIG" "$BACKUP_DIR/prometheus.yml"
        HAD_CONFIG=1
    fi

    if [[ -f "$LIVE_TARGETS" ]]; then
        cp -a "$LIVE_TARGETS" "$BACKUP_DIR/targets.yml"
    fi

    if [[ -f "$LIVE_RULES" ]]; then
        cp -a "$LIVE_RULES" "$BACKUP_DIR/alert_rules.yml"
        HAD_RULES=1
    fi

    info "Backup created: $BACKUP_DIR"
}

# ------------------------------------------------------------
# Rollback
# ------------------------------------------------------------

rollback() {
    warn "Deployment failed. Starting rollback..."

    set +e

    if [[ -n "$BACKUP_DIR" && -d "$BACKUP_DIR" ]]; then
        if [[ "$HAD_CONFIG" -eq 1 ]]; then
            cp -a "$BACKUP_DIR/prometheus.yml" "$LIVE_CONFIG"
        else
            rm -f "$LIVE_CONFIG"
        fi

        # File SD targets are operational data.
        # Never overwrite or remove them during rollback.
        info "Preserving File SD targets.yml during rollback."

        if [[ "$HAD_RULES" -eq 1 ]]; then
            cp -a "$BACKUP_DIR/alert_rules.yml" "$LIVE_RULES"
        else
            rm -f "$LIVE_RULES"
        fi
    fi

    if [[ -f "$LIVE_CONFIG" && -f "$LIVE_RULES" ]]; then
        promtool check config "$LIVE_CONFIG"
        promtool check rules "$LIVE_RULES"
        systemctl restart "$SERVICE"
    fi

    systemctl is-active --quiet "$SERVICE"
    set -e

    warn "Rollback procedure completed. Verify service and targets."
}

on_error() {
    local exit_code=$?
    local line_number="${1:-unknown}"

    trap - ERR
    error "Command failed at line $line_number (exit code $exit_code)."

    if [[ "$DEPLOY_STARTED" -eq 1 ]]; then
        rollback
    fi

    cleanup
    exit "$exit_code"
}

trap 'on_error $LINENO' ERR
trap cleanup EXIT

# ------------------------------------------------------------
# Check-only mode
# ------------------------------------------------------------

check_only() {
    require_root
    check_dependencies
    check_sources
    check_service
    check_rule_sync

    validate_file_sd
    validate_source_labels
    prepare_candidates

    info "CHECK PASSED. No live configuration was changed."
}

# ------------------------------------------------------------
# Deployment mode
# ------------------------------------------------------------

deploy() {
    require_root
    check_dependencies
    check_sources
    check_service

    # Stop before changing anything if alert rules differ.
    check_rule_sync

    validate_file_sd
    validate_source_labels
    prepare_candidates

    local config_changed=0
    local targets_changed=0

    if ! cmp -s "$SOURCE_CONFIG" "$LIVE_CONFIG"; then
        config_changed=1
    fi

    if [[ ! -e "$LIVE_TARGETS" && ! -L "$LIVE_TARGETS" ]]; then
        targets_changed=1
        info "File SD targets.yml is missing and will be initialized."
    else
        info "Existing File SD targets.yml will be preserved."
    fi

    if [[ "$config_changed" -eq 0 && "$targets_changed" -eq 0 ]]; then
        info "No configuration changes detected."
        info "Repository alert rules are already identical to VM1."
        return 0
    fi

    create_backup

    mkdir -p "$FILE_SD_DIR"

    # Stage files in their destination directories.
    STAGED_CONFIG="$(mktemp "$PROM_DIR/.prometheus.yml.XXXXXX")"

    if [[ "$targets_changed" -eq 1 ]]; then
        STAGED_TARGETS="$(mktemp "$FILE_SD_DIR/.targets.yml.XXXXXX")"
    fi

    STAGED_RULES="$(mktemp "$PROM_DIR/.alert_rules.yml.XXXXXX")"

    install -o root -g root -m 0644 "$SOURCE_CONFIG" "$STAGED_CONFIG"

    if [[ "$targets_changed" -eq 1 ]]; then
        install -o root -g prometheus -m 0644 "$SOURCE_TARGETS" "$STAGED_TARGETS"
    fi

    install -o root -g root -m 0644 "$SOURCE_RULES" "$STAGED_RULES"

    # Begin deployment. Any subsequent failure triggers rollback.
    DEPLOY_STARTED=1

    mv -f "$STAGED_RULES" "$LIVE_RULES"
    STAGED_RULES=""

    if [[ "$targets_changed" -eq 1 ]]; then
        if mv -nT "$STAGED_TARGETS" "$LIVE_TARGETS" 2>/dev/null && [[ ! -e "$STAGED_TARGETS" ]]; then
            info "File SD targets.yml initialized successfully."
        else
            info "File SD targets.yml already exists. Preserving it."
            rm -f "$STAGED_TARGETS"
        fi

        STAGED_TARGETS=""
    fi

    mv -f "$STAGED_CONFIG" "$LIVE_CONFIG"
    STAGED_CONFIG=""

    info "Validating installed Prometheus configuration..."
    promtool check config "$LIVE_CONFIG"

    info "Validating installed alert rules..."
    promtool check rules "$LIVE_RULES"

    info "Restarting Prometheus..."
    systemctl restart "$SERVICE"
    systemctl is-active --quiet "$SERVICE"

    DEPLOY_STARTED=0

    info "Deployment completed successfully."
    info "Backup location: $BACKUP_DIR"
}

# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

case "${1:---help}" in
    --check)
        check_only
        ;;
    --deploy)
        deploy
        ;;
    --help|-h)
        echo "Usage: sudo bash setup-monitoring.sh [--check|--deploy]"
        echo "  --check   Validate repository and live configuration."
        echo "  --deploy  Validate, back up and deploy configuration."
        ;;
    *)
        error "Unknown option: $1"
        echo "Usage: sudo bash setup-monitoring.sh [--check|--deploy]"
        exit 1
        ;;
esac

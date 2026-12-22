#!/bin/bash
set -Eeuo pipefail

VM1_IPV4="100.88.182.70"
VM1_IPV6="fd7a:115c:a1e0::b32b:b647"

VM3_IPV4="100.75.248.109"
VM3_IPV6="fd7a:115c:a1e0::342b:f86e"

HOST="vm3-database"
PORTS="3306,9100,9104"

CHAIN="HKDN-MONITOR"
RAW_CHAIN="HKDN-MONITOR-RAW"

MODE="${1:---check}"

fail() {
    echo "[ERROR] $*" >&2
    exit 1
}

case "$MODE" in
    --check|--apply) ;;
    *) fail "Usage: $0 --check|--apply" ;;
esac

[[ "$EUID" -eq 0 ]] ||
    fail "Root privileges required."

[[ "$(hostname -s)" == "$HOST" ]] ||
    fail "This script is intended for VM3 only."

for cmd in iptables ip6tables iptables-restore \
           ip6tables-restore tailscale awk mktemp timeout ip; do
    command -v "$cmd" >/dev/null 2>&1 ||
        fail "Missing command: $cmd"
done

echo "[INFO] Waiting for Tailscale interface and addresses..."

READY=0

for i in $(seq 1 30); do
    if ip link show tailscale0 >/dev/null 2>&1 &&
       [[ "$(timeout 2s tailscale ip -4 2>/dev/null)" == "$VM3_IPV4" ]] &&
       [[ "$(timeout 2s tailscale ip -6 2>/dev/null)" == "$VM3_IPV6" ]]; then
        READY=1
        break
    fi

    sleep 2
done

[[ "$READY" -eq 1 ]] ||
    fail "Tailscale interface or addresses are not ready."

echo "[PASS] Tailscale environment is ready."

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

build_raw_rules() {
    local ipt="$1"
    local source="$2"
    local rules
    local count
    local i

    rules="$("$ipt" -w 5 -t raw -S PREROUTING)"

    count="$(printf '%s\n' "$rules" |
        awk -v rule="-A PREROUTING -j ${RAW_CHAIN}" \
        '$0 == rule {n++} END {print n+0}')"

    echo "*raw"
    echo ":${RAW_CHAIN} - [0:0]"
    echo "-F ${RAW_CHAIN}"

    # Protect local services before the filter table.
    # Do not affect unrelated forwarded traffic.
    echo "-A ${RAW_CHAIN} -i tailscale0 ! -s ${source} -p tcp -m addrtype --dst-type LOCAL -m multiport --dports ${PORTS} -j DROP"

    echo "-A ${RAW_CHAIN} -j RETURN"

    for ((i=0; i<count; i++)); do
        echo "-D PREROUTING -j ${RAW_CHAIN}"
    done

    echo "-I PREROUTING 1 -j ${RAW_CHAIN}"

    echo "COMMIT"
}

build_filter_rules() {
    local ipt="$1"
    local source="$2"
    local rules
    local count
    local i

    rules="$("$ipt" -w 5 -S INPUT)"

    count="$(printf '%s\n' "$rules" |
        awk -v rule="-A INPUT -j ${CHAIN}" \
        '$0 == rule {n++} END {print n+0}')"

    echo "*filter"
    echo ":${CHAIN} - [0:0]"
    echo "-F ${CHAIN}"

    # Preserve loopback access.
    echo "-A ${CHAIN} -i lo -j RETURN"

    # VM1 is the only permitted remote monitoring source.
    echo "-A ${CHAIN} -i tailscale0 -s ${source} -p tcp -m multiport --dports ${PORTS} -j ACCEPT"

    # Reject access through other interfaces or sources.
    echo "-A ${CHAIN} -p tcp -m multiport --dports ${PORTS} -j DROP"

    echo "-A ${CHAIN} -j RETURN"

    for ((i=0; i<count; i++)); do
        echo "-D INPUT -j ${CHAIN}"
    done

    echo "-I INPUT 1 -j ${CHAIN}"

    echo "COMMIT"
}

build_raw_rules iptables "${VM1_IPV4}/32" \
    > "$WORKDIR/ipv4-raw.rules"

build_raw_rules ip6tables "${VM1_IPV6}/128" \
    > "$WORKDIR/ipv6-raw.rules"

build_filter_rules iptables "${VM1_IPV4}/32" \
    > "$WORKDIR/ipv4-filter.rules"

build_filter_rules ip6tables "${VM1_IPV6}/128" \
    > "$WORKDIR/ipv6-filter.rules"

echo "[INFO] Validating IPv4 raw rules..."

iptables-restore --wait 5 --noflush --test \
    < "$WORKDIR/ipv4-raw.rules"

echo "[INFO] Validating IPv6 raw rules..."

ip6tables-restore --wait 5 --noflush --test \
    < "$WORKDIR/ipv6-raw.rules"

echo "[INFO] Validating IPv4 filter rules..."

iptables-restore --wait 5 --noflush --test \
    < "$WORKDIR/ipv4-filter.rules"

echo "[INFO] Validating IPv6 filter rules..."

ip6tables-restore --wait 5 --noflush --test \
    < "$WORKDIR/ipv6-filter.rules"

if [[ "$MODE" == "--check" ]]; then
    echo "[PASS] IPv4 and IPv6 raw/filter validation completed."
    echo "[INFO] No firewall rules applied."
    exit 0
fi

echo "[INFO] Applying IPv4 raw rules..."

iptables-restore --wait 5 --noflush \
    < "$WORKDIR/ipv4-raw.rules"

echo "[INFO] Applying IPv6 raw rules..."

ip6tables-restore --wait 5 --noflush \
    < "$WORKDIR/ipv6-raw.rules"

echo "[INFO] Applying IPv4 filter rules..."

iptables-restore --wait 5 --noflush \
    < "$WORKDIR/ipv4-filter.rules"

echo "[INFO] Applying IPv6 filter rules..."

ip6tables-restore --wait 5 --noflush \
    < "$WORKDIR/ipv6-filter.rules"

verify_rules() {
    local ipt="$1"
    local source="$2"
    local first
    local rules

    "$ipt" -w 5 -t raw -C PREROUTING -j "$RAW_CHAIN"

    "$ipt" -w 5 -t raw -C "$RAW_CHAIN" \
        -i tailscale0 ! -s "$source" \
        -p tcp -m addrtype --dst-type LOCAL \
        -m multiport --dports "$PORTS" -j DROP

    rules="$("$ipt" -w 5 -t raw -S PREROUTING)"

    first="$(printf '%s\n' "$rules" |
        awk '$1 == "-A" && !seen {print; seen=1}')"

    [[ "$first" == "-A PREROUTING -j ${RAW_CHAIN}" ]] ||
        fail "$ipt: unexpected raw PREROUTING rule order."

    "$ipt" -w 5 -C INPUT -j "$CHAIN"

    "$ipt" -w 5 -C "$CHAIN" \
        -i tailscale0 -s "$source" \
        -p tcp -m multiport --dports "$PORTS" -j ACCEPT

    "$ipt" -w 5 -C "$CHAIN" \
        -p tcp -m multiport --dports "$PORTS" -j DROP

    echo "[PASS] $ipt raw and filter rules verified."
}

verify_rules iptables "${VM1_IPV4}/32"
verify_rules ip6tables "${VM1_IPV6}/128"

echo "=== IPV4 RAW PREROUTING ==="
iptables -w 5 -t raw -S PREROUTING
iptables -w 5 -t raw -S "$RAW_CHAIN"

echo "=== IPV6 RAW PREROUTING ==="
ip6tables -w 5 -t raw -S PREROUTING
ip6tables -w 5 -t raw -S "$RAW_CHAIN"

echo "=== IPV4 FILTER RULES ==="
iptables -w 5 -S "$CHAIN"

echo "=== IPV6 FILTER RULES ==="
ip6tables -w 5 -S "$CHAIN"

echo "[PASS] Monitoring firewall rules applied."

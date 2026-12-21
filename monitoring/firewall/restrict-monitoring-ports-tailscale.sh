#!/bin/bash
set -Eeuo pipefail

VM1_IPV4="100.88.182.70"
VM1_IPV6="fd7a:115c:a1e0::b32b:b647"

HOST="vm3-database"
PORTS="3306,9100,9104"
CHAIN="HKDN-MONITOR"
MODE="${1:---check}"

fail() {
    echo "[ERROR] $*" >&2
    exit 1
}

case "$MODE" in
    --check|--apply) ;;
    *) fail "Usage: $0 --check|--apply" ;;
esac

[[ "$EUID" -eq 0 ]] || fail "Root privileges required."

[[ "$(hostname -s)" == "$HOST" ]] ||
    fail "This script is intended for VM3 only."

for cmd in iptables ip6tables iptables-restore \
           ip6tables-restore tailscale awk mktemp timeout ip; do
    command -v "$cmd" >/dev/null 2>&1 ||
        fail "Missing command: $cmd"
done

echo "[INFO] Waiting for Tailscale interface, chains and addresses..."

READY=0

for i in $(seq 1 30); do
    if ip link show tailscale0 >/dev/null 2>&1 &&
       iptables -w 1 -S ts-input >/dev/null 2>&1 &&
       ip6tables -w 1 -S ts-input >/dev/null 2>&1 &&
       [[ "$(timeout 2s tailscale ip -4 2>/dev/null)" == "100.75.248.109" ]] &&
       [[ "$(timeout 2s tailscale ip -6 2>/dev/null)" == "fd7a:115c:a1e0::342b:f86e" ]]; then
        READY=1
        break
    fi

    sleep 2
done

[[ "$READY" -eq 1 ]] ||
    fail "Tailscale interface, firewall chains or addresses are not ready."

echo "[PASS] Tailscale environment is ready."

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

build_rules() {
    local ipt="$1"
    local source="$2"
    local parent
    local count
    local rules
    local i

    echo "*filter"
    echo ":${CHAIN} - [0:0]"
    echo "-F ${CHAIN}"

    echo "-A ${CHAIN} -i lo -j RETURN"

    echo "-A ${CHAIN} -i tailscale0 -s ${source} -p tcp -m multiport --dports ${PORTS} -j ACCEPT"

    echo "-A ${CHAIN} -p tcp -m multiport --dports ${PORTS} -j DROP"

    echo "-A ${CHAIN} -j RETURN"

    for parent in INPUT ts-input; do
        rules="$("$ipt" -w 5 -S "$parent")"

        count="$(printf '%s\n' "$rules" |
            awk -v rule="-A ${parent} -j ${CHAIN}" \
            '$0 == rule {n++} END {print n+0}')"

        for ((i=0; i<count; i++)); do
            echo "-D ${parent} -j ${CHAIN}"
        done

        echo "-I ${parent} 1 -j ${CHAIN}"
    done

    echo "COMMIT"
}

build_rules iptables "${VM1_IPV4}/32" \
    > "$WORKDIR/ipv4.rules"

build_rules ip6tables "${VM1_IPV6}/128" \
    > "$WORKDIR/ipv6.rules"

echo "[INFO] Validating IPv4 firewall rules..."

iptables-restore --wait 5 --noflush --test \
    < "$WORKDIR/ipv4.rules"

echo "[INFO] Validating IPv6 firewall rules..."

ip6tables-restore --wait 5 --noflush --test \
    < "$WORKDIR/ipv6.rules"

if [[ "$MODE" == "--check" ]]; then
    echo "[PASS] IPv4 and IPv6 validation completed."
    echo "[INFO] No firewall changes applied."
    exit 0
fi

echo "[INFO] Applying IPv4 firewall rules..."

iptables-restore --wait 5 --noflush \
    < "$WORKDIR/ipv4.rules"

echo "[INFO] Applying IPv6 firewall rules..."

ip6tables-restore --wait 5 --noflush \
    < "$WORKDIR/ipv6.rules"

echo "=== IPV4 MONITORING RULES ==="
iptables -w 5 -S "$CHAIN"

echo "=== IPV6 MONITORING RULES ==="
ip6tables -w 5 -S "$CHAIN"

for ipt in iptables ip6tables; do
    "$ipt" -w 5 -C INPUT -j "$CHAIN"
    "$ipt" -w 5 -C ts-input -j "$CHAIN"
done

echo "[PASS] Monitoring firewall rules applied."

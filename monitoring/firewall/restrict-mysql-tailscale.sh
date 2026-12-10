
#!/bin/bash
set -e

IPT=/usr/sbin/iptables
CHAIN=ts-input
VM1=100.88.182.70
VM3=100.75.248.109

# Wait until Tailscale creates its firewall chain
for i in $(seq 1 30); do
    if $IPT -nL "$CHAIN" >/dev/null 2>&1; then
        break
    fi
    sleep 2
done

$IPT -nL "$CHAIN" >/dev/null 2>&1 || exit 1

# Remove previous copies of the two specific rules
while $IPT -C "$CHAIN" -i tailscale0 -s "$VM1" -d "$VM3" -p tcp --dport 3306 -j ACCEPT 2>/dev/null; do
    $IPT -D "$CHAIN" -i tailscale0 -s "$VM1" -d "$VM3" -p tcp --dport 3306 -j ACCEPT
done

while $IPT -C "$CHAIN" -i tailscale0 -d "$VM3" -p tcp --dport 3306 -j DROP 2>/dev/null; do
    $IPT -D "$CHAIN" -i tailscale0 -d "$VM3" -p tcp --dport 3306 -j DROP
done

# Allow VM1, then block other Tailscale sources to MySQL
$IPT -I "$CHAIN" 2 -i tailscale0 -s "$VM1" -d "$VM3" -p tcp --dport 3306 -j ACCEPT
$IPT -I "$CHAIN" 3 -i tailscale0 -d "$VM3" -p tcp --dport 3306 -j DROP

#!/usr/bin/env bash
# Ubuntu 26.04: NetworkManager's internal DHCPv4 client can ignore valid
# DHCPOFFERs on some networks (seen behind a Wi-Fi range extender): the link
# comes up with IPv6 only. This script gives the affected NetworkManager
# profile a fixed IPv4 address, namely the one the DHCP server offers, and
# keeps it only if IPv4 then reaches the Internet.
#
# Usage:
#   sudo ./fix-nm-dhcp4-static.sh "<profile>"                       # detect the offer, then apply
#   sudo ./fix-nm-dhcp4-static.sh "<profile>" --address 192.168.1.30/24 --gateway 192.168.1.1
#   sudo ./fix-nm-dhcp4-static.sh "<profile>" --remove-old-fix      # also remove the 24.04 dhclient patch
#   sudo ./fix-nm-dhcp4-static.sh "<profile>" --revert              # back to DHCP
#
# Options:
#   --iface IF          Wi-Fi interface (default: the profile's device, else the first Wi-Fi device)
#   --address A/N       fixed address with prefix length (default: detected from the DHCPOFFER)
#   --gateway GW        default gateway (default: detected)
#   --dns "D1 D2"       DNS servers (default: detected, then 1.1.1.1)
#   --check-url URL     IPv4-only site used for the check (default: https://github.com)
#   --remove-old-fix    purge isc-dhcp-client and the Ubuntu 24.04 dhclient/AppArmor patch
#   --revert            put the profile back on DHCP (ipv4.method auto) and exit
set -euo pipefail

die() { echo "Error: $*" >&2; exit 1; }

# Prefix length of a dotted netmask, e.g. 255.255.255.0 -> 24.
mask_to_prefix() {
  local n=0 octet
  IFS=. read -r -a octets <<<"$1"
  for octet in "${octets[@]}"; do
    while ((octet > 0)); do n=$((n + (octet & 1))); octet=$((octet >> 1)); done
  done
  echo "$n"
}

# Read `tcpdump -vv` output of DHCP traffic; print "address mask gateway dns..."
# taken from the first DHCPOFFER.
parse_offer() {
  awk '
    /DHCP-Message .*: Offer/  { offer = 1 }
    /Your-IP/                 { yip = $2 }
    /Subnet-Mask/             { mask = $NF }
    /Default-Gateway/         { gw = $NF; sub(/,$/, "", gw) }
    /Domain-Name-Server/      { sub(/.*: /, ""); gsub(/,/, ""); dns = $0 }
    /BOOTP\/DHCP, Reply/      { if (offer) exit; yip = mask = gw = dns = "" }
    END { if (offer && yip != "") print yip, mask, gw, dns }
  '
}

[[ ${1:-} && $1 != --* ]] || { sed -n '/^# Usage:/,/^set -euo/p' "$0" | sed '$d'; exit 1; }
CON=$1; shift
IFACE="" ADDRESS="" GATEWAY="" DNS="" CHECK_URL=https://github.com
REMOVE_OLD=false REVERT=false
while (($#)); do
  case $1 in
    --iface) IFACE=$2; shift 2 ;;
    --address) ADDRESS=$2; shift 2 ;;
    --gateway) GATEWAY=$2; shift 2 ;;
    --dns) DNS=$2; shift 2 ;;
    --check-url) CHECK_URL=$2; shift 2 ;;
    --remove-old-fix) REMOVE_OLD=true; shift ;;
    --revert) REVERT=true; shift ;;
    *) die "unknown option $1" ;;
  esac
done

((EUID == 0)) || die "run with sudo"
nmcli -t -f NAME con show | grep -qxF -- "$CON" || die "no NetworkManager profile named '$CON'"

to_dhcp() {
  nmcli con mod "$CON" ipv4.method auto ipv4.addresses "" ipv4.gateway "" ipv4.dns ""
}

if $REVERT; then
  to_dhcp
  nmcli con up "$CON" || true
  echo "Profile '$CON' is back on DHCP."
  exit 0
fi

if [[ -z $IFACE ]]; then
  IFACE=$(nmcli -g GENERAL.DEVICES con show "$CON" 2>/dev/null | head -1)
  [[ -n $IFACE ]] || IFACE=$(nmcli -t -f DEVICE,TYPE dev | awk -F: '$2 == "wifi" { print $1; exit }')
fi
[[ -n $IFACE ]] || die "cannot find the interface; pass --iface"

# 1. Detect the offer: reconnect on DHCP and capture the server's reply.
if [[ -z $ADDRESS || -z $GATEWAY ]]; then
  command -v tcpdump >/dev/null || die "tcpdump is missing: sudo apt install tcpdump"
  CAPTURE=$(mktemp)
  trap 'rm -f "$CAPTURE"' EXIT
  to_dhcp
  timeout 50 tcpdump -lni "$IFACE" -vv 'udp src port 67 and udp dst port 68' >"$CAPTURE" 2>/dev/null &
  TCPDUMP=$!
  sleep 2
  echo "Reconnecting '$CON' on DHCP to read the server's offer (up to 45 s)..."
  nmcli --wait 45 con up "$CON" >/dev/null 2>&1 || true
  sleep 3
  if ip -4 -o addr show dev "$IFACE" scope global | grep -q inet; then
    kill "$TCPDUMP" 2>/dev/null || true
    echo "'$CON' got an IPv4 address over DHCP: this network is not affected, nothing changed."
    ip -4 -br addr show dev "$IFACE"
    exit 0
  fi
  wait "$TCPDUMP" 2>/dev/null || true
  read -r OFFER_IP OFFER_MASK OFFER_GW OFFER_DNS <<<"$(parse_offer <"$CAPTURE")" || true
  [[ -n ${OFFER_IP:-} ]] || die "no DHCPOFFER seen on $IFACE; pass --address and --gateway"
  echo "DHCP server offers $OFFER_IP (mask ${OFFER_MASK:-?}, gateway ${OFFER_GW:-?})."
  [[ -n $ADDRESS ]] || ADDRESS="$OFFER_IP/$(mask_to_prefix "${OFFER_MASK:-255.255.255.0}")"
  [[ -n $GATEWAY ]] || GATEWAY=${OFFER_GW:?no gateway in the offer; pass --gateway}
  [[ -n $DNS ]] || DNS="${OFFER_DNS:-$GATEWAY} 1.1.1.1"
fi
[[ -n $DNS ]] || DNS="$GATEWAY 1.1.1.1"

# 2. Apply the fixed address and keep it only if IPv4 works.
nmcli con mod "$CON" ipv4.method manual ipv4.addresses "$ADDRESS" \
  ipv4.gateway "$GATEWAY" ipv4.dns "$DNS"
nmcli con up "$CON" >/dev/null
sleep 5
if ! curl -4 -sfI --max-time 10 "$CHECK_URL" >/dev/null; then
  to_dhcp
  nmcli con up "$CON" >/dev/null 2>&1 || true
  die "$ADDRESS does not reach $CHECK_URL over IPv4; profile put back on DHCP"
fi
echo "IPv4 works: '$CON' now uses $ADDRESS via $GATEWAY (DNS: $DNS)."
echo "Reserve $ADDRESS for this computer in the router's DHCP settings."

# 3. Optional: remove the Ubuntu 24.04 patch, which NetworkManager no longer uses.
if $REMOVE_OLD; then
  if dpkg -s isc-dhcp-client >/dev/null 2>&1; then
    pkill -x dhclient 2>/dev/null || true
    apparmor_parser -R /etc/apparmor.d/sbin.dhclient 2>/dev/null || true
    apt-get purge -y isc-dhcp-client isc-dhcp-common
  fi
  if grep -qs '^dhcp=dhclient' /etc/NetworkManager/conf.d/*.conf; then
    grep -ls '^dhcp=dhclient' /etc/NetworkManager/conf.d/*.conf | xargs rm -f
  fi
  rm -f /etc/apparmor.d/sbin.dhclient.bak.* /var/lib/dhcp/dhclient*.leases
  rmdir /var/lib/dhcp 2>/dev/null || true
  systemctl restart NetworkManager
  sleep 8
  echo "Removed isc-dhcp-client and the 24.04 dhclient/AppArmor patch."
fi

ip -4 -br addr show dev "$IFACE"

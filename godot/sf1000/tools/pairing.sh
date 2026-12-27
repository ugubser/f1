# Read the local IP and hardware address from the rim's Wi-Fi page.
# Reject malformed and non-private IPs before contacting any host.
match_wheel() {
    [ -r "$1" ] || return 1
    read -r ip mac extra < "$1" || [ -n "${mac:-}" ] || return 1
    [ -z "$extra" ] || return 1
    printf '%s %s\n' "$ip" "$mac" | awk '
        split($1, a, /[.]/) == 4 && split($2, b, /[:-]/) == 6 {
            for (i = 1; i <= 4; i++)
                if (a[i] !~ /^(0|[1-9][0-9]*)$/ || a[i] > 255) exit 1
            for (i = 1; i <= 6; i++)
                if (b[i] !~ /^[[:xdigit:]][[:xdigit:]]$/) exit 1
            private_ip = a[1] == 10 || (a[1] == 192 && a[2] == 168) ||
                         (a[1] == 172 && a[2] >= 16 && a[2] <= 31)
            exit !(private_ip && a[4] > 0 && a[4] < 255)
        }
        { exit 1 }
    ' || return 1

    # Populate the neighbour entry even when the rim ignores ICMP. Check
    # just this address in case DHCP has reassigned it to another device.
    ping -n -c 1 -W 600 -t 2 "$ip" >/dev/null 2>&1 || :
    arp -n "$ip" 2>/dev/null | awk -v want="$mac" -v ip="$ip" '
        # macOS arp can omit the leading zero in any octet.
        function normal(mac, parts, i, result) {
            if (split(tolower(mac), parts, /[:-]/) != 6) return ""
            for (i = 1; i <= 6; i++)
                result = result (length(parts[i]) == 1 ? "0" : "") parts[i]
            return result
        }
        $2 == "(" ip ")" && $3 == "at" && $5 == "on" && normal($4) == normal(want) { found=1 }
        END { exit !found }
    '
}

#!/bin/bash
# Load the privacy PF anchor after boot. Keep localhost usable for local proxies.
set -euo pipefail

sleep 10
/sbin/pfctl -E >/dev/null 2>&1 || true
/sbin/pfctl -f /etc/pf.conf >/dev/null 2>&1 || true
/sbin/pfctl -a privacy -f /private/etc/pf.anchors/com.privacy.shield
# IP subnet drops for cloud ranges (not hostname tables).
if [[ -f /private/etc/pf.anchors/com.privacy.blockai ]]; then
  /sbin/pfctl -a com.privacy.blockai -f /private/etc/pf.anchors/com.privacy.blockai >/dev/null 2>&1 || true
fi

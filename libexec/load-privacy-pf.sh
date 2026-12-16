#!/bin/bash
# Load the privacy PF anchor after boot. No bash -c, no && in the LaunchDaemon plist.
set -euo pipefail

sleep 10
/sbin/pfctl -E >/dev/null 2>&1 || true
/sbin/pfctl -a privacy -f /private/etc/pf.anchors/com.privacy.shield

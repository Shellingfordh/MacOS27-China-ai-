#!/bin/bash
# Shared helpers for install / status / uninstall.
set -euo pipefail

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
MARKER_BEGIN='# [Anti-Censorship-Shield] FULL PRIVACY SHIELD (ULTIMATE)'
MARKER_END='# [Anti-Censorship-Shield] END'
HOSTS_FILE='/etc/hosts'
PF_CONF='/etc/pf.conf'
ANCHOR_DIR='/etc/pf.anchors'
SHIELD_ANCHOR="${ANCHOR_DIR}/com.privacy.shield"
BLOCKAI_ANCHOR="${ANCHOR_DIR}/com.privacy.blockai"
LAUNCH_PLIST='/Library/LaunchDaemons/com.privacy.shield.plist'
SUPPORT_DIR='/Library/Application Support/macos-ai-shield'
LOAD_SCRIPT="${SUPPORT_DIR}/load-privacy-pf.sh"
BACKUP_DIR="${HOME}/.macos-ai-shield/backups"

need_root() {
  if [[ "$(id -u)" -ne 0 ]]; then
    echo "需要管理员权限。请用: sudo $0 $*" >&2
    exit 1
  fi
}

ensure_backup_dir() {
  mkdir -p "$BACKUP_DIR"
  chmod 700 "$BACKUP_DIR" 2>/dev/null || true
}

backup_file() {
  local src="$1"
  ensure_backup_dir
  if [[ -f "$src" ]]; then
    local stamp
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    cp -p "$src" "${BACKUP_DIR}/$(basename "$src").${stamp}"
  fi
}

hosts_has_marker() {
  grep -Fq "$MARKER_BEGIN" "$HOSTS_FILE" 2>/dev/null
}

strip_hosts_block() {
  python3 - "$HOSTS_FILE" "$MARKER_BEGIN" "$MARKER_END" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
begin = sys.argv[2]
end = sys.argv[3]
lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
out = []
i = 0
while i < len(lines):
    line = lines[i]
    if begin in line:
        if out and out[-1].lstrip().startswith("# ====="):
            out.pop()
        if out and out[-1].strip() == "":
            out.pop()
        i += 1
        while i < len(lines) and end not in lines[i]:
            i += 1
        if i < len(lines) and end in lines[i]:
            i += 1
        # legacy installs without END: the shield ran to EOF
        continue
    out.append(line)
    i += 1
path.write_text("".join(out).rstrip() + "\n", encoding="utf-8")
PY
}

upsert_hosts_block() {
  local block
  block="$(cat "${ROOT}/config/hosts.block")"
  if ! grep -Fq "$MARKER_END" <<<"$block"; then
    block="${block%$'\n'}
${MARKER_END}
"
  fi
  strip_hosts_block
  {
    printf '\n'
    printf '%s\n' '# ========================================================'
    printf '%s\n' "$block"
  } >>"$HOSTS_FILE"
}

ensure_pf_conf_privacy() {
  if grep -Eq 'anchor "privacy"|com.privacy.shield' "$PF_CONF"; then
    return 0
  fi
  backup_file "$PF_CONF"
  python3 - "$PF_CONF" <<'PY'
from pathlib import Path
path = Path("/etc/pf.conf")
text = path.read_text(encoding="utf-8")
needle = 'load anchor "com.apple" from "/etc/pf.anchors/com.apple"'
insert = (
    'anchor "privacy"\n'
    'load anchor "privacy" from "/etc/pf.anchors/com.privacy.shield"\n'
    'anchor "com.privacy.blockai"\n'
    'load anchor "com.privacy.blockai" from "/etc/pf.anchors/com.privacy.blockai"\n'
)
if needle in text and "com.privacy.shield" not in text:
    text = text.replace(needle, needle + "\n\n" + insert, 1)
else:
    text = text.rstrip() + "\n\n" + insert
path.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
PY
}

remove_pf_conf_privacy() {
  [[ -f "$PF_CONF" ]] || return 0
  python3 - "$PF_CONF" <<'PY'
from pathlib import Path
path = Path("/etc/pf.conf")
lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
skip_phrases = (
    'anchor "privacy"',
    'load anchor "privacy"',
    'anchor "com.privacy.blockai"',
    'load anchor "com.privacy.blockai"',
    'com.privacy.shield',
    'com.privacy.blockai',
)
out = []
for line in lines:
    if any(phrase in line for phrase in skip_phrases):
        continue
    out.append(line)
path.write_text("".join(out).rstrip() + "\n", encoding="utf-8")
PY
}

#!/bin/bash
# 移除本仓库安装的 Privacy Shield（hosts 段、PF 锚点、LaunchDaemon）。
# 不会删除你手动加的其他 hosts / pf 规则。
set -euo pipefail

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
# shellcheck source=common.sh
source "${ROOT}/scripts/common.sh"

need_root "$@"
ensure_backup_dir
backup_file "$HOSTS_FILE"
backup_file "$PF_CONF"
[[ -f "$SHIELD_ANCHOR" ]] && backup_file "$SHIELD_ANCHOR"
[[ -f "$BLOCKAI_ANCHOR" ]] && backup_file "$BLOCKAI_ANCHOR"
[[ -f "$LAUNCH_PLIST" ]] && backup_file "$LAUNCH_PLIST"

echo "==> 卸载 LaunchDaemon"
launchctl bootout system/com.privacy.shield >/dev/null 2>&1 || true
rm -f "$LAUNCH_PLIST"
rm -rf "$SUPPORT_DIR"

echo "==> 移除 hosts 屏蔽段"
if hosts_has_marker; then
  strip_hosts_block
else
  echo "hosts 中未找到标记，跳过"
fi

echo "==> 移除 PF 引用与锚点"
remove_pf_conf_privacy
rm -f "$SHIELD_ANCHOR" "$BLOCKAI_ANCHOR"
pfctl -f "$PF_CONF" >/dev/null 2>&1 || true

echo
echo "已卸载。备份在 ${BACKUP_DIR}"
echo "系统诊断与 .DS_Store 相关 defaults 保持原样，如需恢复请手动改回。"

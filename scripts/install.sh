#!/bin/bash
# 一键安装本机已验证的 Privacy Shield：hosts + PF + LaunchDaemon + defaults。
# 对应本机 MacBook Air / macOS 27.0 上实际落地的配置。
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

echo "==> 写入 /etc/hosts 屏蔽段"
upsert_hosts_block

echo "==> 安装 PF 锚点"
install -m 644 "${ROOT}/config/pf.anchors/com.privacy.shield" "$SHIELD_ANCHOR"
install -m 644 "${ROOT}/config/pf.anchors/com.privacy.blockai" "$BLOCKAI_ANCHOR"
ensure_pf_conf_privacy

echo "==> 安装开机加载脚本与 LaunchDaemon"
mkdir -p "$SUPPORT_DIR"
install -m 755 "${ROOT}/libexec/load-privacy-pf.sh" "$LOAD_SCRIPT"
install -m 644 "${ROOT}/config/launchdaemons/com.privacy.shield.plist" "$LAUNCH_PLIST"
chown root:wheel "$LAUNCH_PLIST" "$LOAD_SCRIPT"
launchctl bootout system/com.privacy.shield >/dev/null 2>&1 || true
launchctl bootstrap system "$LAUNCH_PLIST"
launchctl enable system/com.privacy.shield >/dev/null 2>&1 || true

echo "==> 立刻加载 PF 规则"
pfctl -E >/dev/null 2>&1 || true
pfctl -f "$PF_CONF"
pfctl -a privacy -f "$SHIELD_ANCHOR" >/dev/null 2>&1 || true

echo "==> 关闭诊断上报与 .DS_Store 外泄"
bash "${ROOT}/config/defaults/system.commands.sh"
# user defaults for the invoking console user when available
if [[ -n "${SUDO_USER:-}" ]]; then
  sudo -u "$SUDO_USER" bash "${ROOT}/config/defaults/user.commands.sh"
else
  bash "${ROOT}/config/defaults/user.commands.sh" || true
fi

echo
echo "安装完成。"
echo "代理方案可另加: ${ROOT}/rules/clash.rules.txt"
echo "自检: sudo ${ROOT}/scripts/status.sh"
echo "国行端侧停更需另装描述文件: ${ROOT}/scripts/open-pause-cn-profile.sh"
echo "备份目录: ${BACKUP_DIR}"

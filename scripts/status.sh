#!/bin/bash
# 检查本机 Privacy Shield 是否仍按预期生效。
set -euo pipefail

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
# shellcheck source=common.sh
source "${ROOT}/scripts/common.sh"

ok=0
warn=0
fail=0

pass() { printf '[OK]   %s\n' "$*"; ok=$((ok + 1)); }
note() { printf '[WARN] %s\n' "$*"; warn=$((warn + 1)); }
bad()  { printf '[FAIL] %s\n' "$*"; fail=$((fail + 1)); }

echo "== hosts =="
if hosts_has_marker; then
  pass "hosts 含 Anti-Censorship-Shield 标记"
else
  bad "hosts 缺少 Anti-Censorship-Shield 标记"
fi

for host in \
  eligibility.apple.com \
  eligibilityd.apple.com \
  prod-yabuli.qianwen.com \
  oauth2-open.qianwen.com \
  graph.baidu.com \
  api.deepseek.com \
  qwen.ai \
  dashscope.aliyuncs.com \
  doubao.com \
  api.moonshot.cn
do
  ip="$(dscacheutil -q host -a name "$host" 2>/dev/null | awk '/ip_address/{print $2; exit}')"
  if [[ "$ip" == "127.0.0.1" ]]; then
    pass "$host -> 127.0.0.1"
  else
    bad "$host -> ${ip:-unresolved}"
  fi
done

echo
echo "== pf anchors =="
if [[ -f "$SHIELD_ANCHOR" ]]; then
  pass "存在 $SHIELD_ANCHOR"
else
  bad "缺少 $SHIELD_ANCHOR"
fi
if [[ -f "$BLOCKAI_ANCHOR" ]]; then
  pass "存在 $BLOCKAI_ANCHOR"
else
  note "缺少 $BLOCKAI_ANCHOR"
fi
if grep -Eq 'privacy|com.privacy' "$PF_CONF" 2>/dev/null; then
  pass "pf.conf 已引用 privacy / blockai"
else
  note "pf.conf 未引用 privacy（若 LaunchDaemon 在跑，开机仍会动态加载）"
fi

if [[ "$(id -u)" -eq 0 ]]; then
  if pfctl -s info 2>/dev/null | grep -qi 'Status: Enabled'; then
    pass "pf 已启用"
  else
    bad "pf 未启用或无法读取"
  fi
  if pfctl -a privacy -t privacy_shield -T show 2>/dev/null | grep -q .; then
    count="$(pfctl -a privacy -t privacy_shield -T show 2>/dev/null | wc -l | tr -d ' ')"
    pass "privacy_shield 表已加载 (${count} 项)"
  else
    note "privacy_shield 表未加载，可执行: sudo pfctl -a privacy -f $SHIELD_ANCHOR"
  fi
else
  note "非 root：跳过 pfctl 运行态检查。用 sudo $0 可看完整结果"
fi

echo
echo "== LaunchDaemon =="
if [[ -f "$LAUNCH_PLIST" ]]; then
  pass "存在 $LAUNCH_PLIST"
else
  bad "缺少 $LAUNCH_PLIST"
fi
if [[ -x "$LOAD_SCRIPT" ]]; then
  pass "存在 $LOAD_SCRIPT"
else
  note "缺少 ${LOAD_SCRIPT} (旧版可能把命令写在 plist 的 bash -c 里)"
fi
if launchctl print system/com.privacy.shield >/dev/null 2>&1; then
  pass "launchd 已登记 com.privacy.shield"
else
  note "launchd 未登记 com.privacy.shield"
fi

echo
echo "== defaults =="
if defaults read /Library/Preferences/com.apple.SubmitDiagInfo SubmitDiagInfo 2>/dev/null | grep -Eq '0|false'; then
  pass "SubmitDiagInfo 已关闭"
else
  note "SubmitDiagInfo 未确认关闭"
fi
if defaults read com.apple.desktopservices DSDontWriteNetworkStores 2>/dev/null | grep -Eq '1|true'; then
  pass "DSDontWriteNetworkStores=true"
else
  note "DSDontWriteNetworkStores 未设置"
fi
if defaults read com.apple.desktopservices DSDontWriteUSBStores 2>/dev/null | grep -Eq '1|true'; then
  pass "DSDontWriteUSBStores=true"
else
  note "DSDontWriteUSBStores 未设置"
fi

echo
echo "== SIP =="
sip="$(csrutil status 2>/dev/null || true)"
if grep -qi 'enabled' <<<"$sip"; then
  pass "$sip"
else
  note "${sip:-无法读取 SIP}"
fi

echo
echo "== 国行端侧停更描述文件 =="
if profiles -C 2>/dev/null | grep -q 'local.macos27.pause-cn-ai-assets' \
  || profiles list 2>/dev/null | grep -q 'local.macos27.pause-cn-ai-assets'; then
  pass "已安装 local.macos27.pause-cn-ai-assets"
else
  note "未安装停更描述文件。运行 ${ROOT}/scripts/open-pause-cn-profile.sh 后到 系统设置 → 通用 → 设备管理 批准"
fi
if [[ -f "/Library/Managed Preferences/com.apple.MobileAsset.plist" ]]; then
  pass "系统范围 Managed Preferences 已有 com.apple.MobileAsset.plist"
  if defaults read "/Library/Managed Preferences/com.apple.MobileAsset.plist" "DownloadServerBaseURLOverride-com.apple.MobileAsset.UAF.Siri.Understanding" >/dev/null 2>&1; then
    pass "已覆盖 UAF.Siri.Understanding 下载根路径"
  else
    note "描述文件还没有覆盖 UAF.Siri.Understanding；请安装更新后的系统范围描述文件"
  fi
else
  note "没有系统范围 /Library/Managed Preferences/com.apple.MobileAsset.plist；仅用户范围时 root mobileassetd 仍可能继续下载"
fi

echo
echo "汇总: OK=${ok} WARN=${warn} FAIL=${fail}"
[[ "$fail" -eq 0 ]]

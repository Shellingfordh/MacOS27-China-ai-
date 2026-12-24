#!/bin/bash
# 打开国行端侧模型停更描述文件，交给系统设置由用户批准。
# macOS 27 已移除 `profiles install`，本脚本不会静默安装。
set -euo pipefail

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
PROFILE="${ROOT}/config/pause-cn-ai-assets.mobileconfig"

if [[ ! -f "$PROFILE" ]]; then
  echo "找不到描述文件: $PROFILE" >&2
  exit 1
fi

echo "将打开: $PROFILE"
echo "请在 系统设置 → 通用 → 设备管理 中安装。"
echo "若提示未签名，确认后继续并输入管理员密码。"
echo "若已装过旧的用户范围描述文件，先在设备管理里移除，再装这一份系统范围描述文件。"
open "$PROFILE"

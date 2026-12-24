#!/bin/bash
# 尝试删除本机已下载的国行 Apple 智能端侧残留。
# SIP 开启时 AssetsV2 带 restricted 标记，root 也无法删除；本脚本不会关闭 SIP。
set -euo pipefail

if [[ "$(id -u)" -ne 0 ]]; then
  echo "请用管理员权限运行: sudo $0" >&2
  exit 1
fi

echo "SIP: $(csrutil status 2>/dev/null || true)"
echo "只处理国行 FM / CN_Guardrail 残留，不动 Siri TTS 等其它资源。"

targets=()
for p in \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_Guardrail \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_GuardrailFramework \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_GenerativeModels \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Visual \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Overrides
do
  [[ -e "$p" ]] && targets+=("$p")
done

while IFS= read -r d; do
  targets+=("$d")
done < <(find /System/Library/AssetsV2/downloadDir -maxdepth 1 \( -name '*UAF_FM_Visual*' -o -name '*UAF_FM_GenerativeModels*' -o -name '*CN_Guardrail*' \) -print 2>/dev/null)

if [[ "${#targets[@]}" -eq 0 ]]; then
  echo "没有发现国行端侧残留。"
  exit 0
fi

blocked=0
for p in "${targets[@]}"; do
  echo "--- $p ---"
  ls -ldO "$p" || true
  if rm -rf "$p" 2>/tmp/purge-cn-ai-leftovers.err; then
    echo "已删除"
  else
    blocked=1
    cat /tmp/purge-cn-ai-leftovers.err || true
    ls -ldO "$p" 2>/dev/null || true
  fi
done

if [[ "$blocked" -ne 0 ]]; then
  echo
  echo "SIP 开启时这些目录带 restricted，root 删除会 Operation not permitted。"
  echo "本仓库保持 SIP 开启，不会为了清残留去关 SIP。"
  exit 2
fi

echo "国行端侧残留已清理。"

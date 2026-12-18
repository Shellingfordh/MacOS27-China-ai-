#!/usr/bin/env python3
"""Render iPhone / iPad proxy rules from config/hosts.block.

Mac Clash keywords and PROCESS-NAME lines stay in rules/clash.rules.txt.
This script only writes the iOS files. Re-run it after editing hosts.block.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ROOT / "config" / "hosts.block"

SECTION_RE = re.compile(r"^#\s+(\d+[a-z]?)\.\s+")
HOST_RE = re.compile(r"^(?:127\.0\.0\.1|0\.0\.0\.0)\s+(\S+)\s*$")

# hosts.block section id -> iOS module. Core is the phone default.
SECTION_MODULE = {
    "1": "core",
    "1b": "core",
    "1c": "core",
    "2": "guizhou",
    "3": "core",
    "3b": "core",
    "4": "reporting",
    "4b": "carrier",
    "4c": "carrier",
    "4d": "reporting",
    "5": "reporting",
    "6": "reporting",
    "7": "ultimate",
}

# Apex names in the model section. Suffix-blocking them breaks ordinary
# object storage and cloud apps, so they stay out of the phone default.
CORE_HOLDOUT = {
    "bcebos.com": "wide-cloud",
    "cloud.tencent.com": "wide-cloud",
    "volces.com": "wide-cloud",
}

# Specific AI endpoints that hosts.block files under the Ultimate CDN section.
CORE_PROMOTE = {
    "dashscope.aliyuncs.com",
    "qwen.alicdn.com",
}

MODULES = {
    "core": {
        "path": ROOT / "rules" / "ios.core.rules",
        "title": "iOS / iPadOS 26 与 27 默认规则",
        "body": (
            "贴到手机上已经占着 VPN 槽的 Surge / Stash / Shadowrocket / Clash 规则最前面。",
            "iOS 26 与 27 用这一份。国行千问和百度视觉搜索从 27.3 才出站，提前装上，升级当天就生效。",
            "没有 PROCESS-NAME：手机代理匹配不到 eligibilityd 或其他系统进程。",
            "不含整域 alicdn、运营商门户、云上贵州。那些在 rules/ios.optional/，默认不要开。",
            "端侧模型不走这些域名。请在「设置 → Apple 智能与 Siri」关掉 Apple 智能。",
            "不要拦 Apple 软件更新域名。",
            "DOMAIN-SUFFIX,qianwen.com 已盖住 prod-yabuli.qianwen.com 与 oauth2-open.qianwen.com。",
        ),
    },
    "guizhou": {
        "path": ROOT / "rules" / "ios.optional" / "guizhou.rules",
        "title": "可选：云上贵州 / iCloud 中国区相关主机",
        "body": (
            "默认关闭。会伤中国区 Apple 账户、iCloud 与部分 Apple 服务配置。",
            "只拦 hosts.block 第 2 段点名的主机，不是整个 apple.com.cn。",
        ),
    },
    "carrier": {
        "path": ROOT / "rules" / "ios.optional" / "carrier.rules",
        "title": "可选：运营商门户与家庭网关回调",
        "body": (
            "默认关闭。会伤 10086 / 10010 / 189 / 10099 营业厅、本机号登录和宽带 App。",
            "拦的是手机自己连出去的域名，关不掉运营商网关侧审计。",
        ),
    },
    "reporting": {
        "path": ROOT / "rules" / "ios.optional" / "reporting.rules",
        "title": "可选：上报、企业 Agent、华为与安全厂商",
        "body": (
            "默认关闭。含政府站点、企业 VPN 客户端回调、华为整域和 360 / 腾讯管家一类主机。",
            "个人 iPhone 上通常没有对应进程。打开后，被点名的网站和厂商 App 会打不开。",
        ),
    },
    "ultimate": {
        "path": ROOT / "rules" / "ios.optional" / "ultimate.rules",
        "title": "可选：Ultimate 整域 CDN 与云厂商",
        "body": (
            "默认关闭。DOMAIN-SUFFIX,alicdn.com 会伤支付宝、淘宝、钉钉、微信小程序和大量国内网页。",
            "Mac 上若开着梯子 Fake-IP，可以承受这份清单；手机日常直连不要开。",
            "dashscope.aliyuncs.com 与 qwen.alicdn.com 已放进默认规则，不在这里重复。",
        ),
    },
    "wide-cloud": {
        "path": ROOT / "rules" / "ios.optional" / "wide-cloud.rules",
        "title": "可选：过宽的云厂商整域",
        "body": (
            "默认关闭。这三条在 hosts.block 第 3 段，但是后缀拦截会伤普通业务：",
            "bcebos.com 百度对象存储，cloud.tencent.com 腾讯云，volces.com 火山引擎。",
            "默认规则只拦具体 API 主机，例如 ark.cn-beijing.volces.com、hunyuan.tencent.com。",
        ),
    },
}


def parse_hosts(text: str) -> dict[str, list[str]]:
    buckets: dict[str, list[str]] = {name: [] for name in MODULES}
    section: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        header = SECTION_RE.match(line)
        if header:
            section = header.group(1)
            if section not in SECTION_MODULE:
                raise SystemExit(f"unknown hosts.block section: {section}")
            continue
        host_match = HOST_RE.match(line)
        if not host_match:
            continue
        if section is None:
            raise SystemExit(f"host before any section: {line}")
        host = host_match.group(1).rstrip(".").lower()
        if host in CORE_PROMOTE:
            module = "core"
        elif host in CORE_HOLDOUT:
            module = CORE_HOLDOUT[host]
        else:
            module = SECTION_MODULE[section]
        buckets[module].append(host)
    return buckets


def collapse(hosts: list[str]) -> list[str]:
    kept: list[str] = []
    for host in sorted(set(hosts), key=lambda item: (len(item), item)):
        if any(host == parent or host.endswith("." + parent) for parent in kept):
            continue
        kept.append(host)
    return sorted(kept)


def render(module: str, hosts: list[str]) -> str:
    meta = MODULES[module]
    lines = [
        f"# {meta['title']}",
        "# 由 scripts/render-ios-rules.py 从 config/hosts.block 生成。改清单后重跑脚本，不要手改本文件。",
    ]
    lines.extend(f"# {note}" for note in meta["body"])
    lines.append(f"# 规则条数：{len(hosts)}")
    lines.append("")
    lines.extend(f"DOMAIN-SUFFIX,{host},REJECT" for host in hosts)
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    if not HOSTS.is_file():
        print(f"missing {HOSTS}", file=sys.stderr)
        return 1
    buckets = parse_hosts(HOSTS.read_text(encoding="utf-8"))
    for name, meta in MODULES.items():
        hosts = collapse(buckets[name])
        if not hosts:
            raise SystemExit(f"{name} rendered empty")
        meta["path"].parent.mkdir(parents=True, exist_ok=True)
        meta["path"].write_text(render(name, hosts), encoding="utf-8")
        print(f"{meta['path'].relative_to(ROOT)} {len(hosts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

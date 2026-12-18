#!/usr/bin/env python3
"""Render iPhone / iPad proxy rules from config/hosts.block.

Mac Clash keywords and PROCESS-NAME lines stay in rules/clash.rules.txt.
This script writes the iOS paste files, RULE-SET lists, and one-click modules.
Re-run it after editing hosts.block.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ROOT / "config" / "hosts.block"
IOS_DIR = ROOT / "rules" / "ios"

# GitHub Pages first: no "@" in the URL (jsDelivr @main breaks some Shadowrocket
# URL-scheme installs). jsDelivr / raw remain fallbacks.
REPO_SLUG = "Shellingfordh/MacOS27-China-ai-"
BRANCH = "main"
PAGES_BASE = "https://shellingfordh.github.io/MacOS27-China-ai-"
CDN_BASE = f"https://cdn.jsdelivr.net/gh/{REPO_SLUG}@{BRANCH}"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO_SLUG}/{BRANCH}"

SECTION_RE = re.compile(r"^#\s+(\d+[a-z]?)\.\s+")
HOST_RE = re.compile(r"^(?:127\.0\.0\.1|0\.0\.0\.0)\s+(\S+)\s*$")

SECTION_MODULE = {
    "1": "core",
    "1b": "core",
    "1c": "core",
    "2": "guizhou",
    "3": "core",
    "3b": "core",
    "3c": "core",
    "4": "reporting",
    "4b": "carrier",
    "4c": "carrier",
    "4d": "reporting",
    "5": "reporting",
    "6": "reporting",
    "7": "ultimate",
}

CORE_HOLDOUT = {
    "bcebos.com": "wide-cloud",
    "cloud.tencent.com": "wide-cloud",
    "volces.com": "wide-cloud",
}

CORE_PROMOTE = {
    "dashscope.aliyuncs.com",
    "qwen.alicdn.com",
}

MODULES = {
    "core": {
        "rules_path": ROOT / "rules" / "ios.core.rules",
        "list_path": IOS_DIR / "core.list",
        "title": "iOS / iPadOS 26 与 27 默认规则",
        "body": (
            "一键：装 rules/ios/china-ai-core.sgmodule，或把 RULE-SET 订阅链贴进现有配置。",
            "iOS 26 与 27 用这一份。国行千问和百度视觉搜索从 27.3 才出站，提前装上，升级当天就生效。",
            "没有 PROCESS-NAME：手机代理匹配不到 eligibilityd 或其他系统进程。",
            "不含整域 alicdn、运营商门户、云上贵州。那些在 rules/ios.optional/，默认不要开。",
            "端侧模型不走这些域名。请在「设置 → Apple 智能与 Siri」关掉 Apple 智能。",
            "不要拦 Apple 软件更新域名。",
            "DOMAIN-SUFFIX,qianwen.com 已盖住 prod-yabuli.qianwen.com 与 oauth2-open.qianwen.com。",
        ),
    },
    "guizhou": {
        "rules_path": ROOT / "rules" / "ios.optional" / "guizhou.rules",
        "list_path": ROOT / "rules" / "ios.optional" / "guizhou.list",
        "title": "可选：云上贵州 / iCloud 中国区相关主机",
        "body": (
            "默认关闭。会伤中国区 Apple 账户、iCloud 与部分 Apple 服务配置。",
            "只拦 hosts.block 第 2 段点名的主机，不是整个 apple.com.cn。",
        ),
    },
    "carrier": {
        "rules_path": ROOT / "rules" / "ios.optional" / "carrier.rules",
        "list_path": ROOT / "rules" / "ios.optional" / "carrier.list",
        "title": "可选：运营商门户与家庭网关回调",
        "body": (
            "默认关闭。会伤 10086 / 10010 / 189 / 10099 营业厅、本机号登录和宽带 App。",
            "拦的是手机自己连出去的域名，关不掉运营商网关侧审计。",
        ),
    },
    "reporting": {
        "rules_path": ROOT / "rules" / "ios.optional" / "reporting.rules",
        "list_path": ROOT / "rules" / "ios.optional" / "reporting.list",
        "title": "可选：上报、企业 Agent、华为与安全厂商",
        "body": (
            "默认关闭。含政府站点、企业 VPN 客户端回调、华为整域和 360 / 腾讯管家一类主机。",
            "个人 iPhone 上通常没有对应进程。打开后，被点名的网站和厂商 App 会打不开。",
        ),
    },
    "ultimate": {
        "rules_path": ROOT / "rules" / "ios.optional" / "ultimate.rules",
        "list_path": ROOT / "rules" / "ios.optional" / "ultimate.list",
        "title": "可选：Ultimate 整域 CDN 与云厂商",
        "body": (
            "默认关闭。DOMAIN-SUFFIX,alicdn.com 会伤支付宝、淘宝、钉钉、微信小程序和大量国内网页。",
            "Mac 上若开着梯子 Fake-IP，可以承受这份清单；手机日常直连不要开。",
            "dashscope.aliyuncs.com 与 qwen.alicdn.com 已放进默认规则，不在这里重复。",
        ),
    },
    "wide-cloud": {
        "rules_path": ROOT / "rules" / "ios.optional" / "wide-cloud.rules",
        "list_path": ROOT / "rules" / "ios.optional" / "wide-cloud.list",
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


def comment_header(title: str, body: tuple[str, ...], count: int) -> list[str]:
    lines = [
        f"# {title}",
        "# 由 scripts/render-ios-rules.py 从 config/hosts.block 生成。改清单后重跑脚本，不要手改本文件。",
    ]
    lines.extend(f"# {note}" for note in body)
    lines.append(f"# 规则条数：{count}")
    lines.append("")
    return lines


def render_rules(module: str, hosts: list[str]) -> str:
    meta = MODULES[module]
    lines = comment_header(meta["title"], meta["body"], len(hosts))
    lines.extend(f"DOMAIN-SUFFIX,{host},REJECT" for host in hosts)
    lines.append("")
    return "\n".join(lines)


def render_list(module: str, hosts: list[str]) -> str:
    meta = MODULES[module]
    lines = comment_header(meta["title"] + "（RULE-SET / 远程规则集）", meta["body"], len(hosts))
    lines.append("# 本文件不含策略名。策略由 RULE-SET 行或模块里的 REJECT 指定。")
    lines.append("")
    lines.extend(f"DOMAIN-SUFFIX,{host}" for host in hosts)
    lines.append("")
    return "\n".join(lines)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(path.relative_to(ROOT))


def render_one_click(core_count: int) -> None:
    list_rel = "rules/ios/core.list"
    module_rel = "rules/ios/china-ai-core.sgmodule"
    stash_rel = "rules/ios/china-ai-core.stoverride"
    # Primary: GitHub Pages (works for copy-paste; no "@" for URL schemes).
    pages_list = f"{PAGES_BASE}/{list_rel}"
    pages_module = f"{PAGES_BASE}/{module_rel}"
    pages_stash = f"{PAGES_BASE}/{stash_rel}"
    cdn_list = f"{CDN_BASE}/{list_rel}"
    raw_list = f"{RAW_BASE}/{list_rel}"
    cdn_module = f"{CDN_BASE}/{module_rel}"
    raw_module = f"{RAW_BASE}/{module_rel}"
    cdn_stash = f"{CDN_BASE}/{stash_rel}"
    raw_stash = f"{RAW_BASE}/{stash_rel}"

    pages_list_v = f"{pages_list}?v={core_count}"
    sgmodule = "\n".join(
        [
            "#!name=China AI Core Block",
            f"#!desc=iOS 26/27 AI block · {core_count} hosts. Install: Config → Modules → + → paste module URL. Not Home.",
            "#!category=Privacy",
            "#!arguments=",
            "",
            "# Generated by scripts/render-ios-rules.py. Do not hand-edit.",
            f"# Core DOMAIN-SUFFIX count: {core_count}",
            "# Shadowrocket URL-scheme one-tap is unreliable; copy-paste into Config → Modules is the supported path.",
            "# Module UI shows ONE RULE-SET line. Open the list URL to see all hosts including yuanbao.tencent.com.",
            "",
            "[Rule]",
            f"RULE-SET,{pages_list_v},REJECT",
            "",
        ]
    )
    write(IOS_DIR / "china-ai-core.sgmodule", sgmodule)

    stoverride = "\n".join(
        [
            "name: China AI Core Block",
            "desc: Reject mainland Apple Intelligence cloud extension, eligibility, and model APIs on iOS 26/27",
            "rules:",
            "  - RULE-SET,china-ai-core,REJECT",
            "rule-providers:",
            "  china-ai-core:",
            "    type: http",
            "    behavior: classical",
            "    format: text",
            f"    url: {pages_list}",
            "    interval: 86400",
            "",
        ]
    )
    write(IOS_DIR / "china-ai-core.stoverride", stoverride)

    clipboard = "\n".join(
        [
            "# 唯一推荐：模块 URL → Shadowrocket「配置 → 模块 → ➕」粘贴（Home 无效；URL Scheme 常失败）",
            pages_module,
            "",
            "# 备用模块 URL",
            cdn_module,
            raw_module,
            "",
            "# RULE-SET 表单（配置 → ⓘ → 规则 → ➕ → 类型 RULE-SET → 策略 REJECT）内容框只贴 URL：",
            pages_list_v,
            "",
            "# 不要把上面的模块 URL 贴进 RULE-SET 表单；模块入口只吃 .sgmodule。",
            "# 不要把整行 RULE-SET,... 贴进表单；整行只用于「配置 → 文本编辑 → [Rule]」：",
            f"RULE-SET,{pages_list_v},REJECT",
            "",
        ]
    )
    write(IOS_DIR / "clipboard-ruleset.txt", clipboard)

    urls = "\n".join(
        [
            "# iOS 安装链接（生成文件，勿手改）",
            "",
            "## 支持的安装方式",
            "",
            "1. 复制模块 URL，在 Shadowrocket「配置 → 模块 → ➕」粘贴（推荐，实测可用）",
            "2. URL Scheme / 安装页「一键唤起」不可靠，失败时仍用第 1 步",
            "",
            "## 模块 / 覆写 URL",
            "",
            f"优先 Pages: {pages_module}",
            f"备用 jsDelivr: {cdn_module}",
            f"备用 raw: {raw_module}",
            f"Stash Pages: {pages_stash}",
            f"Stash jsDelivr: {cdn_stash}",
            f"Stash raw: {raw_stash}",
            "",
            "## RULE-SET 规则集 URL（表单内容框只贴这个）",
            "",
            f"优先 Pages: {pages_list_v}",
            f"备用 jsDelivr: {cdn_list}?v={core_count}",
            f"备用 raw: {raw_list}?v={core_count}",
            "",
            "## 安装页",
            "",
            f"{PAGES_BASE}/ios.html",
            "",
            "## URL Scheme（可选，常失败）",
            "",
            f"shadowrocket://install?module={quote(pages_module, safe='')}",
            f"surge:///install-module?url={quote(pages_module, safe='')}",
            f"stash://install-override?url={quote(pages_stash, safe='')}",
            "",
        ]
    )
    write(IOS_DIR / "URLS.md", urls)

    shadowrocket_scheme = f"shadowrocket://install?module={quote(pages_module, safe='')}"
    surge_scheme = f"surge:///install-module?url={quote(pages_module, safe='')}"
    stash_scheme = f"stash://install-override?url={quote(pages_stash, safe='')}"

    install_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>iOS China AI Core Block</title>
  <style>
    :root {{ color-scheme: dark; font-family: -apple-system, system-ui, sans-serif; }}
    body {{ margin: 0; padding: 24px 16px 48px; background: #0b1220; color: #e8eefc; }}
    main {{ max-width: 640px; margin: 0 auto; }}
    h1 {{ font-size: 1.4rem; margin: 0 0 8px; }}
    p, li {{ color: #b7c3dc; line-height: 1.5; }}
    .card {{ background: #121a2b; border: 1px solid #24324d; border-radius: 14px; padding: 14px; margin: 14px 0; }}
    a.btn, button.btn {{ display: block; width: 100%; box-sizing: border-box; text-align: center;
      text-decoration: none; color: #041018; background: #5eead4; border: 0; border-radius: 12px;
      padding: 14px 12px; font-weight: 700; margin: 8px 0; font-size: 1rem; }}
    button.btn.secondary, a.btn.secondary {{ background: #1f2a44; color: #dbe7ff; }}
    code, .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.78rem; word-break: break-all; }}
    .warn {{ color: #fbbf24; }}
    .ok {{ color: #5eead4; }}
  </style>
</head>
<body>
  <main>
    <h1>Shadowrocket：放到「配置」</h1>
    <p class="ok">规则放在 App 底部「配置 → 模块」，不是系统「设置 → VPN」，也不是 Home。</p>
    <p class="warn">苹果系统 VPN 描述文件塞不进这些规则。Shadowrocket 连接后会占用系统 VPN 槽，规则才全局生效。</p>
    <div class="card">
      <p><strong>1. 复制模块 URL</strong></p>
      <button class="btn" type="button" data-copy="{pages_module}">复制模块 URL</button>
      <p class="mono">{pages_module}</p>
      <p><strong>2. Shadowrocket → 配置 → 模块</strong></p>
      <ol style="padding-left:1.2rem;color:#b7c3dc;font-size:0.9rem;">
        <li>底部「配置」（Config），不是 Home，也不是系统设置</li>
        <li>「模块」→ ➕ → 粘贴 → 下载 → 打开开关</li>
        <li>全局路由选「配置」</li>
        <li>回到连接页，打开 VPN（这时系统状态栏才出现 VPN）</li>
      </ol>
      <p>成功：配置→模块有 <strong>China AI Core Block</strong>。系统「设置→VPN」不会多出单独一条——正常。</p>
    </div>
    <div class="card">
      <p><strong>只用 RULE-SET、不加模块时</strong></p>
      <p style="font-size:0.9rem;">配置 → 当前配置 ⓘ → 规则 → ➕ → 类型选 RULE-SET → 策略选 REJECT → 内容框<strong>只贴下面 URL</strong>：</p>
      <button class="btn secondary" type="button" data-copy="{pages_list_v}">复制规则集 URL（仅 RULE-SET 表单）</button>
      <p class="mono">{pages_list_v}</p>
      <p class="warn">把模块 URL 贴进 RULE-SET 表单会失败。把 RULE-SET 贴进「模块」也会失败。</p>
    </div>
    <div class="card">
      <a class="btn secondary" href="{pages_list}">打开规则集正文（应含 yuanbao）</a>
      <a class="btn secondary" href="{shadowrocket_scheme}">可选：尝试 URL Scheme（常失败）</a>
      <button class="btn secondary" type="button" data-copy="{cdn_module}">备用：复制 jsDelivr 模块 URL</button>
    </div>
    <div class="card">
      <p><strong>Surge</strong></p>
      <button class="btn secondary" type="button" data-copy="{pages_module}">复制模块 URL</button>
      <a class="btn secondary" href="{surge_scheme}">尝试 Surge 一键（可选）</a>
      <p><strong>Stash</strong></p>
      <button class="btn secondary" type="button" data-copy="{pages_stash}">复制覆写 URL</button>
      <a class="btn secondary" href="{stash_scheme}">尝试 Stash 一键（可选）</a>
    </div>
  </main>
  <script>
    document.querySelectorAll("[data-copy]").forEach((el) => {{
      el.addEventListener("click", async () => {{
        const text = el.getAttribute("data-copy") || "";
        try {{
          await navigator.clipboard.writeText(text);
          const old = el.dataset.label || el.textContent;
          el.dataset.label = old;
          el.textContent = "已复制，去 Shadowrocket 配置→模块粘贴";
          setTimeout(() => {{ el.textContent = el.dataset.label; }}, 1600);
        }} catch (err) {{
          prompt("自动复制失败，请长按全选复制：", text);
        }}
      }});
      el.dataset.label = el.textContent;
    }});
  </script>
</body>
</html>
"""
    write(ROOT / "ios.html", install_html)
    write(
        IOS_DIR / "install.html",
        "\n".join(
            [
                "<!DOCTYPE html>",
                '<meta charset="utf-8" />',
                f'<meta http-equiv="refresh" content="0; url={PAGES_BASE}/ios.html" />',
                "<title>Redirect</title>",
                f'<p><a href="{PAGES_BASE}/ios.html">{PAGES_BASE}/ios.html</a></p>',
                "",
            ]
        ),
    )


def main() -> int:
    if not HOSTS.is_file():
        print(f"missing {HOSTS}", file=sys.stderr)
        return 1
    buckets = parse_hosts(HOSTS.read_text(encoding="utf-8"))
    core_count = 0
    for name, meta in MODULES.items():
        hosts = collapse(buckets[name])
        if not hosts:
            raise SystemExit(f"{name} rendered empty")
        write(meta["rules_path"], render_rules(name, hosts))
        write(meta["list_path"], render_list(name, hosts))
        if name == "core":
            core_count = len(hosts)
            print(f"core hosts={core_count}")
    render_one_click(core_count)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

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

# Prefer jsDelivr in China. raw.githubusercontent.com is the fallback.
REPO_SLUG = "Shellingfordh/MacOS27-China-ai-"
BRANCH = "main"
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
    cdn_list = f"{CDN_BASE}/{list_rel}"
    raw_list = f"{RAW_BASE}/{list_rel}"
    cdn_module = f"{CDN_BASE}/{module_rel}"
    raw_module = f"{RAW_BASE}/{module_rel}"
    cdn_stash = f"{CDN_BASE}/{stash_rel}"
    raw_stash = f"{RAW_BASE}/{stash_rel}"

    # Cache-bust query so Shadowrocket re-fetches after list growth.
    cdn_list_v = f"{cdn_list}?v={core_count}"
    sgmodule = "\n".join(
        [
            "#!name=China AI Core Block",
            f"#!desc=iOS 26/27 AI block · {core_count} hosts via RULE-SET (Yuanbao/Qwen/eligibility). UI shows 1 RULE-SET line, not {core_count} rows. Update module to refresh.",
            "#!category=Privacy",
            "#!arguments=",
            "",
            "# Generated by scripts/render-ios-rules.py. Do not hand-edit.",
            f"# Core DOMAIN-SUFFIX count: {core_count}",
            "# Shadowrocket: Config → Modules → this module. You will see ONE RULE-SET entry.",
            "# To confirm Yuanbao: open the RULE-SET URL in Safari, or check request log for yuanbao.tencent.com = REJECT.",
            "# Turn Apple Intelligence off in Settings. Leave optional Ultimate/carrier modules off.",
            "",
            "[Rule]",
            f"RULE-SET,{cdn_list_v},REJECT",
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
            f"    url: {cdn_list}",
            "    interval: 86400",
            "",
        ]
    )
    write(IOS_DIR / "china-ai-core.stoverride", stoverride)

    clipboard = "\n".join(
        [
            "# === 推荐：模块 URL（Shadowrocket → 配置 → 模块 → ➕；不要贴到 Home）===",
            cdn_module,
            "",
            "# === 表单添加 RULE-SET：配置 → ⓘ → 规则 → ➕ → 类型 RULE-SET → 策略 REJECT → 内容只贴下一行 URL ===",
            cdn_list_v,
            "",
            "# === 仅文本编辑 [Rule] 时才贴整行（Home / 订阅 / RULE-SET 表单都不要贴整行）===",
            f"RULE-SET,{cdn_list_v},REJECT",
            "",
            "# 备用 raw 整行",
            f"RULE-SET,{raw_list}?v={core_count},REJECT",
            "",
        ]
    )
    write(IOS_DIR / "clipboard-ruleset.txt", clipboard)

    urls = "\n".join(
        [
            "# iOS 一键链接（生成文件，勿手改）",
            "",
            "## 模块 / 覆写 URL",
            "",
            f"Shadowrocket / Surge 模块（优先）: {cdn_module}",
            f"Shadowrocket / Surge 模块（备用）: {raw_module}",
            f"Stash 覆写（优先）: {cdn_stash}",
            f"Stash 覆写（备用）: {raw_stash}",
            "",
            "## RULE-SET 规则集 URL",
            "",
            f"优先: {cdn_list}",
            f"备用: {raw_list}",
            "",
            "## 安装页（必须用 GitHub Pages，不要用 jsDelivr/raw 打开 html）",
            "",
            "https://shellingfordh.github.io/MacOS27-China-ai-/ios.html",
            "",
            "## URL Scheme（在 iPhone Safari 打开；GitHub App 内常点不开）",
            "",
            f"shadowrocket://install?module={quote(cdn_module, safe='')}",
            f"surge:///install-module?url={quote(cdn_module, safe='')}",
            f"stash://install-override?url={quote(cdn_stash, safe='')}",
            "",
        ]
    )
    write(IOS_DIR / "URLS.md", urls)

    shadowrocket_scheme = f"shadowrocket://install?module={quote(cdn_module, safe='')}"
    surge_scheme = f"surge:///install-module?url={quote(cdn_module, safe='')}"
    stash_scheme = f"stash://install-override?url={quote(cdn_stash, safe='')}"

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
  </style>
</head>
<body>
  <main>
    <h1>iPhone / iPad 一键拦截</h1>
    <p>国行 Apple 智能云端扩展、微信元宝 / 混元、资格域名。先关掉「Apple 智能与 Siri」。不要另装第二个 VPN。</p>
    <p class="warn">Shadowrocket 的 Home 只显示节点，规则不会出现在 Home。请到「配置 → 模块」查看。模块里通常只有 1 条 RULE-SET；规则集约 {core_count} 条。</p>
    <div class="card">
      <p><strong>Shadowrocket（推荐）</strong></p>
      <ol style="padding-left:1.2rem;color:#b7c3dc;font-size:0.9rem;">
        <li>打开 App → 底部「配置」（不是 Home）</li>
        <li>「模块」→ 右上角 ➕ → 粘贴模块 URL → 下载并启用</li>
        <li>全局路由选「配置」</li>
      </ol>
      <button class="btn" type="button" data-copy="{cdn_module}">复制模块 URL（去配置→模块粘贴）</button>
      <a class="btn secondary" href="{shadowrocket_scheme}">尝试 URL Scheme 唤起（常失败，以复制为准）</a>
      <a class="btn secondary" href="{cdn_list}">打开规则集正文（应含 yuanbao）</a>
      <button class="btn secondary" type="button" data-copy="{cdn_list_v}">复制规则集 URL（表单 RULE-SET 用）</button>
      <p class="mono">{cdn_module}</p>
      <p style="font-size:0.85rem;">表单加 RULE-SET：配置 → ⓘ → 规则 → ➕ → 类型 RULE-SET → 策略 REJECT → 内容<strong>只贴 URL</strong>，不要贴整行 RULE-SET,...,REJECT。</p>
    </div>
    <div class="card">
      <p><strong>Surge</strong></p>
      <a class="btn" href="{surge_scheme}">一键安装模块</a>
      <button class="btn secondary" type="button" data-copy="{cdn_module}">复制模块 URL</button>
    </div>
    <div class="card">
      <p><strong>Stash</strong></p>
      <a class="btn" href="{stash_scheme}">一键安装覆写</a>
      <button class="btn secondary" type="button" data-copy="{cdn_stash}">复制覆写 URL</button>
    </div>
    <div class="card">
      <p class="warn">GitHub App 里 URL Scheme 常点不开。用 Safari 打开本页，或复制 URL 后在 App 内「模块 / 覆写 → ➕」粘贴。</p>
      <p>规则集（优先 jsDelivr）：</p>
      <p class="mono">{cdn_list}</p>
      <p>备用 raw：</p>
      <p class="mono">{raw_list}</p>
    </div>
  </main>
  <script>
    document.querySelectorAll("[data-copy]").forEach((el) => {{
      el.addEventListener("click", async () => {{
        const text = el.getAttribute("data-copy") || "";
        try {{
          await navigator.clipboard.writeText(text);
          el.textContent = "已复制";
          setTimeout(() => {{ el.textContent = el.dataset.label || "复制"; }}, 1200);
        }} catch (err) {{
          prompt("复制失败，请手动复制：", text);
        }}
      }});
      el.dataset.label = el.textContent;
    }});
  </script>
</body>
</html>
"""
    # GitHub Pages serves root HTML as text/html. jsDelivr/raw serve .html as
    # text/plain, so phones would see source code if we linked those.
    write(ROOT / "ios.html", install_html)
    write(
        IOS_DIR / "install.html",
        "\n".join(
            [
                "<!DOCTYPE html>",
                '<meta charset="utf-8" />',
                '<meta http-equiv="refresh" content="0; url=https://shellingfordh.github.io/MacOS27-China-ai-/ios.html" />',
                "<title>Redirect</title>",
                "<p>Open the rendered page: "
                '<a href="https://shellingfordh.github.io/MacOS27-China-ai-/ios.html">'
                "https://shellingfordh.github.io/MacOS27-China-ai-/ios.html</a></p>",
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

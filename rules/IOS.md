# iPhone / iPad（iOS 26 与 iOS 27）

安装步骤写在仓库 README 的「iPhone / iPad 安装（iOS 26 / 27）」和 “iPhone / iPad install (iOS 26 / 27)”。本文件只留规则文件索引。

同一套出站拦截，挂进手机上**已经在用**的代理。不要再装第二个永远在线的 VPN。hosts、PF、LaunchDaemon 是 Mac 的，非越狱 iPhone 写不了，这里也不提供越狱或改系统资格进程的做法。

国行 Apple 智能于 2026-12-15 随 **iOS 27.3** 上手机。iOS 26 还没有千问网关和百度视觉搜索那条出站，但默认规则是同一份：升到 27.3 当天就生效。

English: paste `rules/ios.core.rules` at the top of the VPN app that already owns the packet tunnel. Leave `rules/ios.optional/` off unless you accept the breakage noted in each file. Turn Apple Intelligence off in Settings; network rules do not stop on-device models.

## 先关端侧

「设置 → Apple 智能与 Siri」关掉 Apple 智能。翻译、消除、摘要和中国区设备端安全机制都在本地，域名规则掐不断。不要登录千问，视觉「搜索」不要走百度识图。

AirPods 和 Apple Watch 的实时翻译从配对的 iPhone 出去，拦这台手机就盖住了。

## 默认装哪一份

[`ios.core.rules`](ios.core.rules)：26 条 `DOMAIN-SUFFIX`。资格域名、千问（含 `prod-yabuli.qianwen.com`）、通义、视觉搜索的 `graph.baidu.com` / `image.baidu.com`、各家模型的具体 API。没有 `PROCESS-NAME`，也没有 `DOMAIN-KEYWORD,baidu` 这种宽关键字。

改域名请改 [`config/hosts.block`](../config/hosts.block)，然后在仓库根目录执行：

```bash
python3 scripts/render-ios-rules.py
```

生成文件不要手改。

### Surge

配置编辑器里，把 `ios.core.rules` 的 `DOMAIN-SUFFIX` 行贴到 `[Rule]` 最上面。打开增强模式。不要另开系统 HTTP 代理去替代增强模式。

### Stash / Clash Meta

贴到 `rules:` 最前面，每行前面补两个空格和 `- `：

```yaml
rules:
  - DOMAIN-SUFFIX,qianwen.com,REJECT
```

打开虚拟网卡 / TUN。

### Shadowrocket

配置 → 文本编辑，贴到 `[Rule]` 最上面。类型保持 `DOMAIN-SUFFIX`。

## 可选模块（默认不要开）

| 文件 | 会坏什么 |
|---|---|
| [`ios.optional/guizhou.rules`](ios.optional/guizhou.rules) | 中国区 Apple 账户、iCloud 的部分配置域名 |
| [`ios.optional/carrier.rules`](ios.optional/carrier.rules) | 营业厅、本机号登录、宽带 App |
| [`ios.optional/reporting.rules`](ios.optional/reporting.rules) | 被点名的政府站点、企业 Agent、华为整域、安全厂商 |
| [`ios.optional/ultimate.rules`](ios.optional/ultimate.rules) | 支付宝、淘宝、钉钉、微信小程序，以及依赖 `alicdn.com` 的国内站 |
| [`ios.optional/wide-cloud.rules`](ios.optional/wide-cloud.rules) | 百度对象存储、腾讯云、火山引擎上的普通业务 |

Mac 上的 Ultimate 整域可以留在 Mac。手机默认不要带上。

## 怎么确认

代理最近请求里，`qianwen.com`（或 `prod-yabuli.qianwen.com`）和 `graph.baidu.com` 是拒绝。支付宝、微信、App Store 仍能打开。iOS 26 上这两条域名可能还不会出现，升到 27.3 后再看一次。

公司 Wi‑Fi 和运营商网关上的审计不在这套规则里，手机侧拦不到。

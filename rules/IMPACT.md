# 对本机上网与 VPN 的影响说明

## 拦得住什么

- 本机 DNS / hosts、PF、Clash `REJECT`：只能处理**这台 Mac 主动连出去的目的地址**。
- 拦得住千问 / 百度 / 资格审查等点名域名。拦不住 Apple CDN 下发的国行端侧模型（`updates.cdn-apple.com`、`mesu.apple.com`）。不要把这两域整域写进 hosts。系统级停更描述文件在 27.3.1 上没有挡住续传。SIP 开启时已下载残留删不掉。清残留需要短暂关 SIP，给国行目录做占位锁定，再 `csrutil enable`。恢复模式删 Data 卷上的密封残留前，若卷加密锁定，先解锁。步骤见 README「27.3.1 停国行端侧下载」。SIP 全开后，安装路径占位仍可能挡不住 `downloadDir` 再拉 Siri 包。2026-12-25 起，描述文件还把 `UAF.Siri.Understanding` 的下载根路径改到不存在的 Apple CDN 子路径；这不是把 CDN 整域指到 `127.0.0.1`。
- 公司 WiFi / 公司出口上的审计、镜像、上网行为管理：发生在**网关或旁路设备**，本机规则**不能关掉**对方已经看到的流量日志。
- 梯子服务商若在**服务端**依法留存：本机同样关不掉；只能尽量减少客户端自己的统计 / 安装归因 / 企业 Agent 回传。

## 一般不会影响什么

- 已建立的 VPN / TUN 隧道本身（例如当前的 `utun4`、龙虾 Packet Tunnel、Biuuu/mihomo）。
- 节点域名、VPS IP 只要**不在**本仓库屏蔽列表里，握手与转发可继续。
- 走梯子 Fake-IP / 规则分流的正常网页：多数解析由代理内核接管，不完全依赖 `/etc/hosts`。

## 可能影响什么

- **直连**（不走梯子）访问已被 hosts 点名的域名：会打到 `127.0.0.1`。  
  例如整域 `alicdn.com` / 若干百度腾讯 CDN：国内站直连可能异常。
- 若把 `rules/clash.rules.txt` 里较宽的 `DOMAIN-KEYWORD,baidu/tencent/alicdn` **原样贴进** Clash 并 `REJECT`：代理模式下也会误伤大量正常站。需要时请只导入与你目标相关的段，或把这些宽规则改成更窄的 `DOMAIN-SUFFIX`。
- 运营商门户（`10086` / `10010` / `189` / `10099`）被故意屏蔽：不影响一般上网，但会影响办理业务页面。

## GitHub

- 推送请走当前梯子 SOCKS（例如龙虾常见 `127.0.0.1:10808`）：  
  `ALL_PROXY=socks5h://127.0.0.1:10808 git push`
- 不要把 `github.com` 永久写进 `/etc/hosts`；临时钉 IP 容易和 TLS/节点路径打架。
- 梯子控制面域名（订阅 / API）不要加入屏蔽列表。

## iPhone / iPad

- 规则写进 Shadowrocket / Surge / Stash 的 **App 内配置（Config / 模块）**，不是「设置 → VPN」里的系统描述文件。苹果自带 VPN 不支持本仓库的 `RULE-SET`。
- Shadowrocket **连接后**会占用系统 VPN 槽；规则随这条隧道生效。配置 → 模块里能看到 China AI Core Block，系统 VPN 列表里不会多出单独一条。
- iOS 只有一条数据包隧道，再装一个永远在线的代理会把原来的挤掉。
- 默认装 `rules/ios/china-ai-core.sgmodule`，或订阅 `rules/ios/core.list`。不要把 Mac 的 `rules/clash.rules.txt` 原样贴进手机。
- 微信自带 AI / 元宝拦的是 `yuanbao.tencent.com`、`ai.qq.com`、混元 API 等。默认**不**拦 `weixin.qq.com`。
- `rules/ios.optional/ultimate.rules` 的 `alicdn.com` 整域会伤支付宝等；手机默认关闭。
- 端侧 Apple 智能仍要在系统设置里关闭。安装步骤见 README「iPhone / iPad 安装」。

## 建议用法

1. 继续开梯子上网；本仓库规则用于挡资格审查、模型扩展、CPE/企业 Agent 回传。  
2. Clash/Surge：优先合并「资格审查 / 千问网关 / CPE / enterprise」段；宽 CDN 关键字按需裁剪。  
3. 公司网：真正减少暴露靠 VPN 隧道；不要指望 hosts 能让公司网关“看不见你”。

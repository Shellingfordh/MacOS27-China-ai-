# 对本机上网与 VPN 的影响说明

## 拦得住什么

- 本机 DNS / hosts、PF、Clash `REJECT`：只能处理**这台 Mac 主动连出去的目的地址**。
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

- 规则写进**当前这一个** VPN 客户端。iOS 只有一条数据包隧道，再装一个永远在线的代理会把原来的挤掉。
- 默认装 `rules/ios/china-ai-core.sgmodule`，或订阅 `rules/ios/core.list`。不要把 Mac 的 `rules/clash.rules.txt` 原样贴进手机：里面的 `DOMAIN-KEYWORD,baidu/alicdn/tencent` 和 `PROCESS-NAME` 要么误伤日常 App，要么在 iOS 上根本匹配不到。
- 微信自带 AI / 元宝拦的是 `yuanbao.tencent.com`、`ai.qq.com`、混元 API 等。默认**不**拦 `weixin.qq.com`，聊天和支付应仍可用；元宝对话、小程序与混元云端会挂。
- `rules/ios.optional/ultimate.rules` 里的 `alicdn.com` 整域会伤支付宝、淘宝、钉钉和微信小程序。手机默认关闭。
- `rules/ios.optional/carrier.rules` 会伤营业厅和本机号登录。
- 端侧 Apple 智能仍要在系统设置里关闭。安装步骤见仓库 README 的「iPhone / iPad 安装」。

## 建议用法

1. 继续开梯子上网；本仓库规则用于挡资格审查、模型扩展、CPE/企业 Agent 回传。  
2. Clash/Surge：优先合并「资格审查 / 千问网关 / CPE / enterprise」段；宽 CDN 关键字按需裁剪。  
3. 公司网：真正减少暴露靠 VPN 隧道；不要指望 hosts 能让公司网关“看不见你”。

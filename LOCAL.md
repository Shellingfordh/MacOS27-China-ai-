# 本机落地记录

这是从当前这台 MacBook Air（macOS 27.3.1, SIP enabled）上已经做过的操作整理出来的，不是空理论。

## 2026-12 更新要点

Apple 已于 **2026-12-15** 随 iOS / iPadOS / macOS **27.3** 在中国大陆正式推出 Apple 智能。

| 能力 | 实际落点 | 本仓库对应拦截 |
|---|---|---|
| 端侧模型 / 翻译 / 消除等 | 设备本地 | 无法用网络规则掐断；可在设置里关 Apple 智能 |
| Siri / 写作工具 / 视觉「询问」云端扩展 | 阿里千问网关 `prod-yabuli.qianwen.com` | hosts + PF + Clash |
| 千问登录 | `oauth2-open.qianwen.com` | 同上 |
| 视觉智能「搜索」 | 百度识图 | `graph.baidu.com` / `image.baidu.com` 等 |
| 资格与区域判定 | `eligibilityd` / `eligibility.apple.com` | 继续拦截 |
| 云上贵州相关 | `*.apple.com.cn` / `*.gccloud.com` | 继续拦截 |

旧规则缺千问国行网关和一批新厂商 API；已补进 `config/` 与 `rules/clash.rules.txt`。

iPhone / iPad 用同一份 `config/hosts.block` 生成的窄规则：一键模块在 `rules/ios/china-ai-core.sgmodule`，规则集在 `rules/ios/core.list`。整域 CDN、运营商和云上贵州在 `rules/ios.optional/`，不进手机默认集。这台 Mac 的 hosts / PF 没有因为手机规则而改动。说明见 README 的「iPhone / iPad 安装」。

微信自带 AI / 腾讯元宝：`hosts.block` 第 3c 段点名 `yuanbao.tencent.com`、`ai.qq.com`、混元 API 等，不整域 `weixin.qq.com`。Mac Clash 宽 `DOMAIN-KEYWORD,tencent` 仍比手机默认更激进。

## 2026-12-24 升到 27.3.1 后

- `/etc/hosts` 屏蔽段还在，千问网关仍解析到 `127.0.0.1`。
- `/etc/pf.conf` 被洗回苹果默认文件，privacy / blockai 引用消失；已重跑安装脚本恢复。
- 系统设置显示 Apple Intelligence 正在下载。实际流量来自 Apple CDN，不是 `prod-yabuli.qianwen.com`。
- 下载目录出现 `UAF_FM_*`，视觉包文件名带 `MAINLAND_CHINA`；同时安装 `CN_Guardrail` / `CN_GuardrailFramework`。
- 本机 Clash Verge 未运行；订阅配置里仍有 `DOMAIN-SUFFIX,qwen.ai,全球直连`。
- 已用 CLI 把 Apple 智能 opt-in 和千问扩展关掉。27.3.1 上仅改 `defaults` 或手写 `/Library/Managed Preferences` **停不住** root `mobileassetd` 继续拉国行包。`profiles install` 已被系统移除，强制停更需要你批准 [`config/pause-cn-ai-assets.mobileconfig`](config/pause-cn-ai-assets.mobileconfig)。
- 2026-12-24 15:29 你已装上 `local.macos27.pause-cn-ai-assets`，但是**用户范围**：配置落在 `/Library/Managed Preferences/blahbla/`。之后国行视觉包仍在写，Siri TTS 也还在下。仓库描述文件已改成 `PayloadScope=System`，需要先移除旧描述文件再装一次。
- 国行残留：`CN_Guardrail`、`UAF_FM_*`、下载中的 `MAINLAND_CHINA` 视觉包都在 `/System/Library/AssetsV2`，带 `restricted`。SIP 开启时 `sudo rm` / `chflags norestricted` 都是 `Operation not permitted`。不要关 SIP。清理脚本：`sudo ./scripts/purge-cn-ai-leftovers.sh`。
- 美区模型不走本仓库安装。国行机要改 `CH/A` -> `LL/A`，按开源项目 [SkyBlue997/enableMacosAI](https://github.com/SkyBlue997/enableMacosAI) 由你进恢复模式操作。本仓库不装 kext、不关 SIP。这台是 M1 / 8 GB，解锁后也不保证能跑满血美区模型。

## 做过什么

1. **`/etc/hosts`**  
   Ultimate 屏蔽段：`eligibilityd`、国行千问网关、百度识图、云上贵州、DeepSeek / 通义 / 文心 / 混元 / 豆包、新厂商 API，以及更激进的 CDN / 云厂商域名。

2. **PF 锚点 `com.privacy.blockai`**  
   按厂商机房网段丢弃出站 TCP。

3. **PF 锚点 `com.privacy.shield`**  
   只 `pass` 本机回环（`lo0` / `127.0.0.1`），避免黑掉梯子 SOCKS；域名拦截交给 hosts / Clash。开机由 LaunchDaemon 加载。

4. **`/Library/LaunchDaemons/com.privacy.shield.plist`**  
   开机后加载 privacy 锚点。旧版把 `bash -c '... && ...'` 写进 plist，别的工具解析时容易踩 `&`；仓库现改成独立脚本。

5. **defaults**  
   - `SubmitDiagInfo=false`  
   - `DSDontWriteNetworkStores=true`  
   - `DSDontWriteUSBStores=true`

## OTA 后会发生什么

- `/etc/hosts`、`/etc/pf.conf` 可能被系统洗掉。  
- 用户目录里的代理规则和 defaults 通常还在。  
- 小版本升级后重新跑一次：

```bash
sudo ./scripts/install.sh
sudo ./scripts/status.sh
```

## 注意

- `alicdn.com` / `aliyun.com` / `myqcloud.com` 这类整域拦截很重，会误伤非 AI 业务。这是 Ultimate 配置，原样收录。  
- 需要更温和时，改 `config/hosts.block` 和 `config/pf.anchors/com.privacy.shield` 后再安装。  
- Clash / Surge 规则见 `rules/clash.rules.txt`，升级后通常不用重做。  
- 端侧模型下载与本地推理不走这些域名；要彻底关掉请在「系统设置 → Apple 智能与 Siri」关闭 Apple 智能，或批准仓库里的停更描述文件。
- 能用 CLI 就不要去点系统设置。

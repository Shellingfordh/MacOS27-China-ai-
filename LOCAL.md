# 本机落地记录

这是从当前这台 MacBook Air（macOS 27.3.1）上已经做过的操作整理出来的，不是空理论。2026-12-24 下午清残留期间 SIP 曾暂时关闭。17:41 复核：`csrutil status` 为 enabled，`authenticated-root` 为 enabled。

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
- 已用 CLI 把 Apple 智能 opt-in 和千问扩展关掉。27.3.1 上仅改 `defaults` 或手写 `/Library/Managed Preferences` **停不住** root `mobileassetd` 继续拉国行包。`profiles install` 已被系统移除。
- 2026-12-24 15:29 第一次装上的是用户范围描述文件，国行视觉包当时还在写。15:37 已改成系统级：`profiles -C` 可见 `local.macos27.pause-cn-ai-assets`，并写出 `/Library/Managed Preferences/com.apple.MobileAsset.plist`。随后 `downloadDir` 一度变空，但 15:44 国行视觉包和 Siri 包仍从 Apple CDN 续传成功。描述文件不是可靠停更办法。
- 后来改回保持 Apple 智能开启。SIP 全开时国行残留删不掉。短暂关闭 SIP 后，已删 `CN_Guardrail`、`UAF_FM_GenerativeModels`、`UAF_FM_Visual`、`UAF_FM_Overrides`，以及大部分 `en_US` / `zh_CN` Siri 包，英式 `en_GB` 留下。
- `CN_GuardrailFramework` 和 `asr.assistant` 的 `en_US` / `zh_CN` 是 cryptex 密封包。SIP 已关、`authenticated-root` 仍开时，root 删除报 `Read-only file system`。这 1.1G 先移到 `/private/var/tmp/macos27-sealed-leftovers`。恢复模式里 Data 卷 `disk3s5` 是加密锁定的，要先 `diskutil apfs unlockVolume disk3s5` 再挂载。17:41 复核：该残留目录已不存在。
- 只删不占位时，系统会重建国行目录，并把 `en_US` / `zh_CN` Hammer 包拉回约 26M / 28M。这台决定：Hammer 停在这个体积就不处理。国行 5 个目录已改成空目录，并加上 `schg,restricted,uchg`。16:50 锁定后到 16:53，这 5 个目录仍为空，`downloadDir` 为空。
- 16:58 系统仍在拉 `com.apple.siri.asr.assistant.zh_CN`，`downloadDir` 已到 161M。Siri 语言是 `en-GB`，但听写 `zh-CN` 仍是 Installed，输入法还开着简体拼音和仓颉，系统 `Country` 仍是 `CN`。已停掉这次下载，并在原 asset 路径放上空目录，加上 `schg,restricted,uchg`。16:59 到 17:00 `downloadDir` 未再出现该包。英式 `asr.assistant.en_GB` 留下。
- 17:41 SIP 全开后复核：国行 5 个空目录和 zh_CN 占位仍在，标志仍是 `schg,restricted,uchg`。恢复模式里 `ls -ld` 只看到 64 字节，看不到这些标志。不要删这 5 个空目录。同时系统又在 `downloadDir` 拉 `UC_SIRI_ASR_ASSISTANT_ZH_CN` cryptex，17:43 已到 68M；安装路径仍是空占位。国行 FM/Guardrail 当时没有进入 `downloadDir`。Hammer 仍是 zh_CN 26M、en_GB 16M、en_US 28M。Data 卷仍约 93%，可用约 32Gi。
- 17:51 `zh_CN` 从 `updates.cdn-apple.com` 下完，占位仍挡住安装。随后 `en_US` 的 `asr.assistant` 装回 650M。2026-12-25 决定留下这份 `en_US`，不再占位。同日把描述文件升到版本 3，增加 `DownloadServerBaseURLOverride-com.apple.MobileAsset.UAF.Siri.Understanding` = `https://updates.cdn-apple.com/cn-ai-paused/`。14:31 `/Library/Managed Preferences/com.apple.MobileAsset.plist` 已有这条键。`downloadDir` 当时为空。不要把 Apple CDN 整域改到 `127.0.0.1`。
- 区码仍是 `CH/A`，系统 `Country` 仍是 `CN`。语言已是 `en-GB`。没有叫 `EN` 的区码。美区模型不走本仓库安装；若要改区码，是 `CH/A` -> `LL/A`，不是把 CN 改成 EN。本仓库不装 kext。恢复 SIP 用 `csrutil enable`，不要用 `csrutil enable --without kext`，也不要用 `diskutil`。这台是 M1 / 8 GB，解锁后也不保证能跑满血美区模型。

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
- 端侧模型下载与本地推理不走这些域名。停更描述文件挡不住 27.3.1 续传。清残留要短暂关 SIP，国行目录占位后再全开 SIP。
- 能用 CLI 就不要去点系统设置。

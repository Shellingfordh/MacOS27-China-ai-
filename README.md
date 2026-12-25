#  iOS / iPadOS / macOS Anti Censorship Shield

如果不开放，就毁灭它——切断国行 Apple 智能的云端扩展、资格审查与国内主流大模型出站通道的硬核隐私加固指南（macOS 15+ / 27+；iOS / iPadOS 26 / 27）。

If Apple refuses transparency and user choice, the community will continue to study and block these outbound paths — a hardcore privacy-hardening guide for macOS 15+ / 27+ and iOS / iPadOS 26 / 27 that severs mainland Apple Intelligence cloud extensions, eligibility enforcement, and outbound traffic to major domestic model / cloud providers.

**现状（2026-12-15）**：Apple 已随 iOS / iPadOS / macOS **27.3** 在中国大陆正式推出 Apple 智能。端侧能力走本地模型；云端扩展官方接入**阿里千问**（Siri / 写作工具 / 视觉「询问」），视觉「搜索」走**百度识图**。系统还会使用第三方设备端安全机制以符合当地法规。本仓库拦截的是这些**出站通道与资格/审计域名**，不是“解锁海外满血版”的神仙脚本。

**Status (2026-12-15)**: Apple Intelligence is now available in mainland China with iOS / iPadOS / macOS **27.3**. On-device features run locally; optional cloud extension uses **Alibaba Qwen** (Siri / Writing Tools / Visual Intelligence “Ask”); Visual Intelligence “Search” uses **Baidu image search**. China also uses third-party on-device safety mechanisms for local compliance. This repository blocks those **outbound paths and eligibility / audit domains**. It is not a magic unlock for the overseas full feature set.

**[Warning]** 如果苹果与本地合作方继续把用户内容默认送进不可审计的云端扩展，社区会持续公开对应域名与阻断方式。用户应有权关闭、旁路或拒绝这些通道。

**[Warning]** If Apple and local partners keep sending user content into unauditable cloud extensions by default, the community will keep publishing the corresponding domains and block methods. Users deserve the right to disable, bypass, or refuse those paths.

Transparency builds trust. Restrictions invite resistance.

---

## 2026-12 覆盖检查

| 目标 | 状态 | 说明 |
|---|---|---|
| `eligibilityd` / `eligibility.apple.com` | 已覆盖 | 资格与区域判定 |
| 国行千问网关 `prod-yabuli.qianwen.com` | **已补** | 27.3 系统实际请求的云端扩展 |
| 千问登录 `oauth2-open.qianwen.com` | **已补** | Sign in with Qwen / Apple |
| 百度视觉搜索 `graph.baidu.com` 等 | **已补** | 视觉智能「搜索」 |
| DashScope / 通义 / DeepSeek / 混元 / 豆包 | 已覆盖 | 旧规则保留并加强 |
| 微信自带 AI / 腾讯元宝 / 混元 API | **已补** | `yuanbao.tencent.com`、`ai.qq.com`、`api.hunyuan.cloud.tencent.com` 等；不拦 `weixin.qq.com` 消息主干 |
| 月之暗面 / 智谱 / MiniMax / 阶跃 / 小米 / 硅基流动 / 百川 | **已补** | 常见国内 API |
| 云上贵州 `*.apple.com.cn` / `*.gccloud.com` | 已覆盖 | iCloud China 相关 |
| 边缘合规 / 上报相关域名（含地方别名） | **已补** | 见 `config/hosts.block` 与 Clash 对应段 |
| 运营商 CPE / ACS-RMS 相关出站 | **已补** | 客户端侧；关不掉网关侧审计 |
| 企业 SWG / VPN Agent / 安装统计回传 | **已补** | 如深信服 / 奇安信 / deepinstall 等客户端回调 |
| Ultimate CDN / 云厂商整域（如 `alicdn.com`） | 已收录 | **会误伤**依赖这些 CDN 的国内站直连；见下方影响说明 |
| 端侧模型下载与本地推理 | **网络规则掐不断** | 27.3.1 实测走 `updates.cdn-apple.com` / `mesu.apple.com`，包名带 `MAINLAND_CHINA`，并另下 `CN_Guardrail`。不要整域封锁 Apple CDN。系统级停更描述文件挡不住 27.3.1 续传。SIP 开启时已下载残留删不掉；清残留需要短暂关 SIP，删完后给国行目录做占位锁定，再把 SIP 全开。见下方「27.3.1 停国行端侧下载」。 |
| iPhone / iPad（iOS 26 与 27） | **已加** | 一键模块 / RULE-SET：[`rules/ios/`](rules/ios/)；整域 CDN 与运营商仍在 `rules/ios.optional/` |

官方说明：[如何在中国获取 Apple 智能](https://support.apple.com/zh-cn/127035) · [新闻稿 2026-12-15](https://www.apple.com.cn/newsroom/2026/12/apple-intelligence-features-are-available-to-users-in-china/)

## 2026-12 Coverage Check

| Target | Status | Notes |
|---|---|---|
| `eligibilityd` / `eligibility.apple.com` | Covered | Eligibility / region checks |
| Mainland Qwen gateway `prod-yabuli.qianwen.com` | **Added** | Cloud extension actually used by 27.3 |
| Qwen auth `oauth2-open.qianwen.com` | **Added** | Sign in with Qwen / Apple |
| Baidu visual search `graph.baidu.com`, etc. | **Added** | Visual Intelligence “Search” |
| DashScope / Tongyi / DeepSeek / Hunyuan / Doubao | Covered | Legacy rules kept and strengthened |
| WeChat built-in AI / Yuanbao / Hunyuan APIs | **Added** | `yuanbao.tencent.com`, `ai.qq.com`, `api.hunyuan.cloud.tencent.com`, etc.; does **not** block `weixin.qq.com` messaging |
| Moonshot / Zhipu / MiniMax / StepFun / Xiaomi / SiliconFlow / Baichuan | **Added** | Common domestic APIs |
| Guizhou iCloud China `*.apple.com.cn` / `*.gccloud.com` | Covered | China iCloud-related endpoints |
| Edge compliance / reporting domains (incl. regional aliases) | **Added** | See `config/hosts.block` and matching Clash section |
| Carrier CPE / ACS-RMS related egress | **Added** | Client-side only; cannot disable gateway-side audit |
| Enterprise SWG / VPN agent / install-stat callbacks | **Added** | e.g. Sangfor / Qianxin / deepinstall client callbacks |
| Ultimate whole-domain CDN / cloud pins (e.g. `alicdn.com`) | Included | **Can break** domestic sites that need those CDNs on direct path; see impact notes |
| On-device model download & local inference | **Not blockable by network rules** | On 27.3.1 these assets come from `updates.cdn-apple.com` / `mesu.apple.com`, with `MAINLAND_CHINA` payloads plus `CN_Guardrail`. Do not blackhole all of Apple CDN. The system-scoped pause profile did not stop 27.3.1 resume downloads. With SIP on, leftovers cannot be deleted. Purge needs a temporary SIP disable, then empty locked tombstones on the China asset directories, then full SIP enable. See “27.3.1 stop China on-device downloads” below. |
| iPhone / iPad (iOS 26 and 27) | **Added** | One-tap module / RULE-SET under [`rules/ios/`](rules/ios/); whole-domain CDN and carrier lists stay in `rules/ios.optional/` |

Official references: [How to get Apple Intelligence in China](https://support.apple.com/en-us/127035) · [Newsroom 2026-12-15](https://www.apple.com.cn/newsroom/2026/12/apple-intelligence-features-are-available-to-users-in-china/)

---

## Mac 与 iOS / iPadOS：一样吗？

**目标一类，实现不一样。不要把 Mac 的宽规则原样贴到手机。**

两边拦的都是国行 Apple 智能云端扩展、资格域名、千问 / 百度视觉搜索、微信元宝与腾讯混元 API 等出站。域名清单同源：`config/hosts.block`。  
但手机不能 hosts / PF，默认规则也刻意比 Mac 窄，避免打挂微信聊天、支付宝。

| | Mac | iPhone / iPad |
|---|---|---|
| 清单 | `config/hosts.block` | 同一份，生成 [`rules/ios/`](rules/ios/) |
| 怎么拦 | `sudo ./scripts/install.sh`：hosts + PF + LaunchDaemon；可选 Clash 贴 [`rules/clash.rules.txt`](rules/clash.rules.txt) | 只能进 Shadowrocket / Surge / Stash 的 **Config / 模块** |
| 系统 VPN / hosts / PF | 有 hosts、PF、开机脚本 | **没有**；不能写进「设置 → VPN」描述文件 |
| 默认强度 | Clash 仍带宽关键字（如 `DOMAIN-KEYWORD,tencent`）；hosts 含 Ultimate 整域 | 默认只要窄规则：模块 / `core.list` 约 43 条 `DOMAIN-SUFFIX` |
| `PROCESS-NAME`（如 `eligibilityd`） | Clash 可用 | iOS 匹配不到，已去掉 |
| 千问 / 百度视觉 / 元宝·混元 | 有 | 有（进默认 core） |
| 整域 CDN、运营商、云上贵州 | Mac hosts / Clash 更全 | **默认关**，在 [`rules/ios.optional/`](rules/ios.optional/) |
| 端侧 Apple 智能 | 网络掐不断，设置里关 | 一样 |

Mac 安装见下方「一键安装」。iPhone / iPad 见「iPhone / iPad 安装」——复制模块 URL 到 Shadowrocket **配置 → 模块**，不是 Home，也不是系统 VPN。

## Mac vs iOS / iPadOS: the same?

**Same targets, different delivery. Do not paste the wide Mac Clash file onto a phone.**

Both aim to block mainland Apple Intelligence cloud extension, eligibility hosts, Qwen / Baidu visual search, WeChat Yuanbao and Hunyuan APIs, and similar egress. The domain list is shared: `config/hosts.block`.  
iOS cannot use hosts or PF, and the phone default is intentionally narrower so WeChat chat and Alipay keep working.

| | Mac | iPhone / iPad |
|---|---|---|
| List | `config/hosts.block` | Same source → [`rules/ios/`](rules/ios/) |
| How | `install.sh`: hosts + PF + LaunchDaemon; optional Clash [`rules/clash.rules.txt`](rules/clash.rules.txt) | Shadowrocket / Surge / Stash **Config / Modules only** |
| System VPN / hosts / PF | Yes | **No** Apple VPN profiles; no hosts/PF |
| Default strength | Wide Clash keywords; Ultimate CDN pins in hosts | Narrow ~43 `DOMAIN-SUFFIX` via module / `core.list` |
| `PROCESS-NAME` | Clash can use | Removed on iOS |
| Qwen / Baidu visual / Yuanbao | Yes | Yes (in default core) |
| Whole-domain CDN, carrier, Guizhou | Fuller on Mac | **Off by default** → [`rules/ios.optional/`](rules/ios.optional/) |
| On-device Apple Intelligence | Turn off in Settings | Same |

Mac: “One-click install” below. iPhone / iPad: “iPhone / iPad install” — paste the module URL into Shadowrocket **Config → Modules**, not Home and not Settings → VPN.

---

## 一键安装（推荐）

**这节只给 Mac。** iPhone / iPad 不要跑这些脚本，见「iPhone / iPad 安装」和上文「Mac 与 iOS / iPadOS：一样吗？」。

本仓库把本机实际落地过的配置收成脚本：hosts、PF、开机 LaunchDaemon、诊断关闭。无需再手工 `nano`。

```bash
git clone https://github.com/Shellingfordh/MacOS27-China-ai-.git
cd MacOS27-China-ai-
sudo ./scripts/install.sh
sudo ./scripts/status.sh
```

| 脚本 | 作用 |
|---|---|
| `scripts/install.sh` | 安装 / 覆盖安装上述防线 |
| `scripts/status.sh` | 检查 hosts、PF、LaunchDaemon、defaults、停更描述文件 |
| `scripts/uninstall.sh` | 卸载本仓库写入的部分并保留备份 |
| `scripts/open-pause-cn-profile.sh` | 打开国行端侧停更描述文件，交给你在系统设置里批准 |
| `scripts/purge-cn-ai-leftovers.sh` | 尝试删除已下载的国行 FM / `CN_Guardrail` 残留；SIP 开启时会失败并退出 |

代理方案仍推荐把 `rules/clash.rules.txt` 贴进 Mac 上的 Clash / Surge；升级后一般不用重做。手机用下面的「iPhone / iPad 安装」，不要贴这份宽关键字。本机操作对照见 `LOCAL.md`。上网与 VPN 边界见 [`rules/IMPACT.md`](rules/IMPACT.md)。

系统小版本 OTA 后，`/etc/hosts` 和 `/etc/pf.conf` 可能被洗掉，再跑一次：

```bash
sudo ./scripts/install.sh
sudo ./scripts/status.sh
```

### 27.3.1 停国行端侧下载

`sudo ./scripts/install.sh` 只管 hosts / PF。国行模型走 Apple CDN。不要整域封锁 `updates.cdn-apple.com` / `mesu.apple.com`。

2026-12-24 本机实测：

- [`config/pause-cn-ai-assets.mobileconfig`](config/pause-cn-ai-assets.mobileconfig) 即使用系统级安装，`profiles -C` 能看到 `local.macos27.pause-cn-ai-assets`，15:44 仍从 Apple CDN 续传国行视觉包和 Siri 包。描述文件不是可靠停更办法。
- SIP 全开时，`/System/Library/AssetsV2` 下国行残留 root 也删不掉。
- 短暂 `csrutil disable` 后可以删掉大部分国行目录，以及 `en_US` / `zh_CN` Siri 包；英式 `en_GB` 留下。
- 部分 cryptex 包在 SIP 关闭、但 `authenticated-root` 仍开启时，root 删除会报 `Read-only file system`。这些包要在恢复模式挂上 Data 卷后再删。
- 只删不占位时，系统会把目录和部分 Siri 包拉回来。国行 5 个目录清空后，放空目录并加上 `schg,restricted,uchg`，可以挡住写回原路径。
- 日常应恢复完整 SIP：恢复模式执行 `csrutil enable`，不要用 `csrutil enable --without kext`。后者只放开 kext 签名，不是全开 SIP。`diskutil` 不能开关 SIP。恢复模式挂 Data 前，若卷加密锁定，先 `diskutil apfs unlockVolume`。
- 本机 17:41 SIP 已全开。国行 5 个空目录仍是锁定占位，不要删。安装路径占位挡不住 `downloadDir` 再次拉 `asr.assistant.zh_CN`。
- 2026-12-25 已把 `UAF.Siri.Understanding` 加进同一份描述文件，下载根路径改到 `https://updates.cdn-apple.com/cn-ai-paused/`。14:31 系统范围 Managed Preferences 已写出这条覆盖。不要把 `updates.cdn-apple.com` 整域改到 `127.0.0.1`。这个开关按资源类型生效，以后英式 Understanding 更新也会被改走。已装好的 `en_US` / `en_GB` 包留下；`en_US` 不再占位。

清残留和占位必须你本人进恢复模式关 SIP。回来后确认 `csrutil status` 为 disabled，再删国行目录并占位：

```bash
sudo mkdir -p \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_Guardrail \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_GuardrailFramework \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_GenerativeModels \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Visual \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Overrides
sudo chflags restricted,schg,uchg \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_Guardrail \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_GuardrailFramework \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_GenerativeModels \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Visual \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Overrides
```

不要锁整个 Siri 目录，英式包也在里面。若系统继续拉某个已删的 `zh_CN` / `en_US` Siri 包，就在它原来的 `.asset` 路径放空目录并同样加锁。本机后来又拉 `asr.assistant.zh_CN`，就是这样占位停住的。占位后 Apple 智能可以继续开着，但国行端侧模型装不回去，相关功能可能不可用。密封残留删完、占位还在之后，再恢复模式执行 `csrutil enable` 并重启。本机记录见 [`LOCAL.md`](LOCAL.md)。

## iPhone / iPad 安装（iOS 26 / 27）

和 Mac **不是同一套实现**。手机没有 hosts / PF，默认也不要用 [`rules/clash.rules.txt`](rules/clash.rules.txt)。对照见上文「Mac 与 iOS / iPadOS：一样吗？」。

先关掉「设置 → Apple 智能与 Siri」。iOS 26 / 27 共用窄规则模块；国行千问 / 百度视觉搜索从 **27.3** 才出站。

### 放哪里：Shadowrocket 的「配置」，不是系统 VPN 描述文件

| 位置 | 要不要放本仓库规则 |
|---|---|
| **Shadowrocket → 底部「配置」→「模块」** | **要。** 唯一支持的安装入口 |
| Shadowrocket → Home（首页） | 不要。只放节点订阅 |
| iPhone **设置 → 通用 → VPN 与设备管理 / VPN** | **不要、也放不进。** 苹果自带 VPN 描述文件不支持 `DOMAIN-SUFFIX` / `RULE-SET` |
| 再装第二个「永远在线」的 VPN App | 不要。iOS 只有一条数据包隧道，会把 Shadowrocket 挤掉 |

Shadowrocket **连上之后**，它自己会占用系统状态栏里的 VPN，规则这时才对全局流量生效。  
所以是：「规则写在 App 的**配置**里」→「打开 Shadowrocket 连接」→「系统 VPN 开关跟着亮」。  
**不是**把规则写进「设置 → VPN」里的某个 `.mobileconfig`。

非越狱 iPhone 无法像 Mac 那样改 `/etc/hosts` 或 PF；也不能把 Clash/Shadowrocket 规则塞进苹果 IKEv2/IPSec 描述文件。要系统级拦截，仍然依赖 Shadowrocket / Surge / Stash 这类隧道 App。

### Shadowrocket（唯一可靠装法：复制模块 URL → 配置）

网页「一键唤起 / URL Scheme」经常无效。可靠做法：

1. 复制模块 URL：

```text
https://shellingfordh.github.io/MacOS27-China-ai-/rules/ios/china-ai-core.sgmodule
```

2. 打开 **Shadowrocket** → 底部 **配置（Config）**（不是 Home，也不是系统「设置→VPN」）  
3. 点 **模块** → 右上角 **➕** → 粘贴 → 下载 → **打开开关**  
4. 顶部全局路由选 **配置**  
5. 回到 Home（或连接页）**打开 VPN 连接**——这时系统状态栏才会出现 VPN，规则才生效

成功标志：

- Shadowrocket **配置 → 模块** 里有 **China AI Core Block**（通常只有 1 条 RULE-SET）  
- 连接打开后，系统状态栏有 VPN 图标  
- Home /「设置→VPN」里**不会**多出一条叫 China AI 的独立描述文件——这是正常的

安装页：https://shellingfordh.github.io/MacOS27-China-ai-/ios.html

#### 为什么「复制 RULE-SET 去添加」也没有

| 你贴到的地方 | 结果 |
|---|---|
| Home / 订阅 | 无效（只认节点） |
| 配置 → 模块 | 无效（模块只吃 `.sgmodule`，不吃 `.list` / `RULE-SET` 行） |
| 配置 → ⓘ → 规则 → ➕，类型 RULE-SET，内容贴整行 `RULE-SET,url,REJECT` | 无效（内容框只要纯 URL） |
| 配置 → ⓘ → 规则 → ➕，类型 RULE-SET，策略 REJECT，内容只贴 URL | 有效 |

RULE-SET 表单只贴：

```text
https://shellingfordh.github.io/MacOS27-China-ai-/rules/ios/core.list?v=43
```

文本编辑 `[Rule]` 才贴整行：

```text
RULE-SET,https://shellingfordh.github.io/MacOS27-China-ai-/rules/ios/core.list?v=43,REJECT
```

核对：数据 → 代理 → 开日志，访问元宝，看 `yuanbao.tencent.com` 是否 REJECT。规则集正文：  
https://shellingfordh.github.io/MacOS27-China-ai-/rules/ios/core.list

| 其他客户端 | 做法 |
|---|---|
| **Surge** | 复制同一模块 URL → 模块 → 安装新模块 |
| **Stash** | 复制 `https://shellingfordh.github.io/MacOS27-China-ai-/rules/ios/china-ai-core.stoverride` → 覆写 |

### 手动逐条粘贴（不推荐）

打开 [`rules/ios.core.rules`](rules/ios.core.rules)，只复制 `DOMAIN-SUFFIX,...,REJECT` 行。不要贴 Mac 的 [`rules/clash.rules.txt`](rules/clash.rules.txt)。

### 验收

代理最近请求里，`qianwen.com`（或 `prod-yabuli.qianwen.com`）和 `graph.baidu.com` 应为拒绝。支付宝、微信、App Store 仍能打开。iOS 26 上这两条域名可能还没出现，升到 27.3 后再看一次。

可选模块默认不要开：[`rules/ios.optional/`](rules/ios.optional/)。云上贵州会伤中国区 Apple 账户和 iCloud；运营商会伤营业厅和本机号登录；Ultimate 整域 `alicdn.com` 会伤支付宝、淘宝、钉钉和微信小程序。

改域名请改 `config/hosts.block`，再执行 `python3 scripts/render-ios-rules.py`。生成文件不要手改。

## One-click install (recommended)

**Mac only.** For iPhone / iPad see “iPhone / iPad install” and “Mac vs iOS / iPadOS” above.

This repository packages the defenses that were actually landed on a real Mac: hosts block, PF anchors, a boot LaunchDaemon, and diagnostics defaults. No more hand-editing with `nano`.

```bash
git clone https://github.com/Shellingfordh/MacOS27-China-ai-.git
cd MacOS27-China-ai-
sudo ./scripts/install.sh
sudo ./scripts/status.sh
```

| Script | Purpose |
|---|---|
| `scripts/install.sh` | Install / reinstall the defenses above |
| `scripts/status.sh` | Audit hosts, PF, LaunchDaemon, defaults, pause profile |
| `scripts/uninstall.sh` | Remove what this repo wrote, keep backups |
| `scripts/open-pause-cn-profile.sh` | Open the China on-device pause profile for you to approve in System Settings |
| `scripts/purge-cn-ai-leftovers.sh` | Try to delete downloaded China FM / `CN_Guardrail` leftovers; fails while SIP is on |

For the proxy path on a Mac, paste `rules/clash.rules.txt` into Clash / Surge; that usually survives OS updates. iPhone and iPad use the install section below, not that wide keyword list. Machine-local notes are in `LOCAL.md`. Impact on browsing / VPN: [`rules/IMPACT.md`](rules/IMPACT.md).

After a minor OTA, `/etc/hosts` and `/etc/pf.conf` may be wiped. Re-run:

```bash
sudo ./scripts/install.sh
sudo ./scripts/status.sh
```

### 27.3.1 stop China on-device downloads

`sudo ./scripts/install.sh` only covers hosts / PF. China models come from Apple CDN. Do not blackhole `updates.cdn-apple.com` / `mesu.apple.com`.

Measured on this Mac on 2026-12-24:

- The system-scoped [`config/pause-cn-ai-assets.mobileconfig`](config/pause-cn-ai-assets.mobileconfig) showed up in `profiles -C` as `local.macos27.pause-cn-ai-assets`, but at 15:44 Apple CDN still resumed the China visual pack and Siri packs. The profile is not a reliable stop.
- With SIP fully on, root cannot delete China leftovers under `/System/Library/AssetsV2`.
- After a temporary `csrutil disable`, most China directories and `en_US` / `zh_CN` Siri packs can be deleted; keep `en_GB`.
- Some cryptex payloads still fail with `Read-only file system` while SIP is off and authenticated-root stays on. Delete those from Recovery after mounting the Data volume.
- Delete-only does not stick: the system recreates directories and some Siri packs. After emptying the five China directories, replace them with empty dirs flagged `schg,restricted,uchg`.
- For everyday use restore full SIP with `csrutil enable` in Recovery. Do not use `csrutil enable --without kext`; that only relaxes kext signing. `diskutil` cannot change SIP. In Recovery, unlock an encrypted Data volume with `diskutil apfs unlockVolume` before mounting it.
- On this Mac at 17:41 SIP was fully enabled again. The five empty China directories are still the locked tombstones; do not delete them. An install-path tombstone does not stop `downloadDir` from fetching `asr.assistant.zh_CN` again.
- On 2026-12-25 the same profile also overrode `UAF.Siri.Understanding` to `https://updates.cdn-apple.com/cn-ai-paused/`. At 14:31 the system-scoped Managed Preferences contained that key. Do not point all of `updates.cdn-apple.com` at `127.0.0.1`. The override applies to the whole asset type, so later British Understanding updates are redirected too. Keep the installed `en_US` and `en_GB` packs; do not tombstone `en_US`.

You must disable SIP yourself in Recovery. After reboot, confirm `csrutil status` is disabled, then purge and place the tombstones:

```bash
sudo mkdir -p \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_Guardrail \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_GuardrailFramework \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_GenerativeModels \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Visual \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Overrides
sudo chflags restricted,schg,uchg \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_Guardrail \
  /System/Library/AssetsV2/com_apple_MobileAsset_CN_GuardrailFramework \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_GenerativeModels \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Visual \
  /System/Library/AssetsV2/com_apple_MobileAsset_UAF_FM_Overrides
```

Do not lock whole Siri directories; British packs live there too. If the system keeps fetching a deleted `zh_CN` / `en_US` Siri pack, place an empty locked directory at that pack’s original `.asset` path. On this Mac that stopped a later `asr.assistant.zh_CN` download. Apple Intelligence can stay on, but China on-device models will not reinstall and related features may fail. After sealed leftovers are gone and the tombstones remain, run `csrutil enable` in Recovery and reboot. Machine notes: [`LOCAL.md`](LOCAL.md).

## iPhone / iPad install (iOS 26 / 27)

Not the same stack as Mac. No hosts/PF; do not paste [`rules/clash.rules.txt`](rules/clash.rules.txt). See “Mac vs iOS / iPadOS” above.

Turn Apple Intelligence off first. iOS 26 / 27 share the narrow module; mainland Qwen / Baidu visual search start at **27.3**.

### Where it goes: Shadowrocket Config, not iOS Settings → VPN

| Place | Use |
|---|---|
| **Shadowrocket → Config → Modules** | **Yes.** Supported install path |
| Shadowrocket Home | No. Servers only |
| iPhone **Settings → VPN** | **No.** Apple VPN profiles cannot hold `RULE-SET` / `DOMAIN-SUFFIX` lists |
| A second always-on VPN app | No. It steals the single packet-tunnel slot |

After the module is enabled, **connect Shadowrocket**. That connection *is* the system VPN. Rules do not appear as a separate profile under Settings → VPN.

```text
https://shellingfordh.github.io/MacOS27-China-ai-/rules/ios/china-ai-core.sgmodule
```

Copy → Shadowrocket **Config** → **Modules** → **+** → paste → enable → set routing to Config → connect VPN.

Install page: https://shellingfordh.github.io/MacOS27-China-ai-/ios.html

### Manual paste (fallback)

Copy `DOMAIN-SUFFIX,...,REJECT` lines from [`rules/ios.core.rules`](rules/ios.core.rules). Do not paste the Mac [`rules/clash.rules.txt`](rules/clash.rules.txt).

Leave [`rules/ios.optional/`](rules/ios.optional/) off unless you accept the breakage named in each file header. Edit domains in `config/hosts.block`, then run `python3 scripts/render-ios-rules.py`.

---

## 上网、梯子与 GitHub（影响边界）

完整说明见 [`rules/IMPACT.md`](rules/IMPACT.md)。摘要：

| 点 | 说明 |
|---|---|
| 拦什么 | 本机主动连出的 AI / 资格审查 / CPE / 企业 Agent 等域名 |
| 拦不住什么 | 公司 WiFi / 出口网关审计；梯子**服务端**留存 |
| VPN / Clash | `com.privacy.shield` **只放行** `lo0` / `127.0.0.1`，避免黑掉本机 SOCKS；可多开、手动切换梯子 |
| Ultimate CDN | hosts 里整域 `alicdn.com` 等会让**直连**国内站异常；开梯子 Fake-IP 时多数页面由代理接管 |
| Clash 宽关键字 | `DOMAIN-KEYWORD,baidu/alicdn/tencent` 原样 `REJECT` 会误伤正常站；按需裁剪或只贴核心段 |
| GitHub | 推送建议走当前梯子 SOCKS，例如 `ALL_PROXY=socks5h://127.0.0.1:10808 git push`（端口以你客户端为准） |
| 梯子控制面 | 订阅 / 控制域名不要写进 hosts 屏蔽列表，否则客户端会挂 |

## Browsing, VPN, and GitHub (impact boundary)

Full notes: [`rules/IMPACT.md`](rules/IMPACT.md). Summary:

| Point | Notes |
|---|---|
| What we block | Domains this Mac actively dials for AI / eligibility / CPE / enterprise agents |
| What we cannot | Company Wi‑Fi / gateway audit; **server-side** retention by a VPN provider |
| VPN / Clash | `com.privacy.shield` only **passes** `lo0` / `127.0.0.1`, so local SOCKS ports stay alive; multiple clients / manual switching OK |
| Ultimate CDN pins | Whole-domain hosts like `alicdn.com` can break **direct** domestic sites; with VPN Fake-IP, most pages are handled by the proxy |
| Wide Clash keywords | Pasting `DOMAIN-KEYWORD,baidu/alicdn/tencent` as `REJECT` can break normal sites; trim or import only the core sections |
| GitHub | Prefer your VPN SOCKS for push, e.g. `ALL_PROXY=socks5h://127.0.0.1:10808 git push` (use your client’s port) |
| VPN control plane | Do not add the app’s subscription / control domains to hosts, or the client will break |

---

## 背景说明

国行 Apple 智能不是“没有 AI”，而是换了一套本地化架构：

1. **端侧**：Apple 自研模型跑翻译、消除、摘要等；中国区另有第三方设备端安全机制。  
2. **云端扩展（可选）**：复杂问答 / 创作 / 视觉询问交给**千问**（网关已观测到 `prod-yabuli.qianwen.com`）。  
3. **视觉搜索**：走**百度**识图，不是千问。  
4. **未上线**：WWDC 2026 宣布的下一代 Siri AI 等仍未进入本轮中国推送。

资格审查进程 `eligibilityd` 与云上贵州相关域名仍在；本项目继续切断它们，并补上 27.3 后真实出现的千问 / 百度出站域名。

**27.3.1 本机补充**：升级后 `/etc/hosts` 可能还在，但 `/etc/pf.conf` 会被洗回苹果默认文件，需要重跑 `sudo ./scripts/install.sh`。此时占带宽的通常不是千问网关，而是 Apple CDN 下发的国行端侧模型和 `CN_Guardrail`。Clash 订阅若把 `qwen.ai` 写成直连，会绕过本仓库 REJECT。停更描述文件挡不住这次续传。清残留需要短暂关 SIP，占位后再全开 SIP。本仓库不提供美区 kext，也不为改区码关闭 SIP。

早期 Beta 阶段曾出现 CSR/SIP 与 Manifest 校验失败、只能 DFU 恢复的案例；日常请保持 **SIP enabled**，只使用本仓库的 hosts / PF / 代理方案，不要为了改系统完整性去关 SIP。

## Background

Mainland Apple Intelligence is not “no AI”. It is a localized stack:

1. **On-device**: Apple’s own models handle translation, Clean Up, summaries, and similar features; China also uses third-party on-device safety mechanisms.  
2. **Optional cloud extension**: Harder Q&A / creation / Visual “Ask” goes to **Qwen** (observed gateway: `prod-yabuli.qianwen.com`).  
3. **Visual search**: Uses **Baidu** image search, not Qwen.  
4. **Not in this wave**: Next-gen Siri AI and other WWDC 2026 features are still absent from the China rollout.

`eligibilityd` and Guizhou-related domains remain relevant. This project keeps blocking them, and now also blocks the Qwen / Baidu outbound domains that appeared with 27.3.

**27.3.1 local note**: after the update, `/etc/hosts` may survive while `/etc/pf.conf` is reset. Re-run `sudo ./scripts/install.sh`. The bandwidth spike is usually Apple CDN on-device `MAINLAND_CHINA` models plus `CN_Guardrail`, not the Qwen gateway. A Clash subscription rule that sends `qwen.ai` DIRECT bypasses this repo’s REJECT rules. The pause profile did not stop that resume. Purging leftovers needs a temporary SIP disable, then tombstones, then full SIP enable. This repo does not ship a US-region kext and does not disable SIP to spoof region.

Early betas saw CSR/SIP and Manifest verification failures that sometimes ended in DFU restore. For everyday use keep **SIP enabled**, and stick to the hosts / PF / proxy methods in this repo. Do not disable SIP just to fight integrity checks.

---

## ⚠️ 重要警告：小版本更新失效说明 (OTA Updates Warning)

在进行系统升级或小版本更新（例如从 **macOS 27.0** 升级到 **macOS 27.1**）时，系统底层的重构机制会对本项目的防线产生不同的影响。请务必仔细阅读以下说明：

## ⚠️ Important Warning: Minor Version Update Impact (OTA Updates Warning)

When performing system upgrades or minor updates (for example, from **macOS 27.0** to **macOS 27.1**), low-level system refactors may affect the defenses implemented by this project in different ways. Please read the following notes carefully.

### 1. 每次系统小版本更新后【必须重新运行】的部分

* **`/etc/hosts` 拦截**：系统更新时，苹果官方会用干净的默认文件完全重写覆盖 `/etc/hosts`。升级后，所有写入的本地域名重定向会彻底失效。
* **PF 防火墙（`/etc/pf.conf`）**：`/etc` 目录属于系统级根目录，OTA 升级会重置防火墙主配置文件。你配置的底层物理 IP 网段拦截规则会被洗掉。
* **应急对策**：系统升级重启后，优先执行 `sudo ./scripts/install.sh`；或手动重做【方案 B】和【方案 C】。

### 1. Parts that MUST be re-run after each minor system update

* **`/etc/hosts` interception**: During system updates, Apple may overwrite `/etc/hosts` with a clean default file. After an upgrade, any local hostname redirects you added will be completely lost.
* **PF firewall (`/etc/pf.conf`)**: The `/etc` directory is part of the system root; OTA upgrades can reset the main firewall configuration. Low-level IP subnet block rules you added will be wiped.
* **Emergency action**: After the system upgrades and restarts, run `sudo ./scripts/install.sh` again, or manually re-apply Plan B and Plan C.

### 2. 系统更新后【依然保持有效】的部分

* **代理软件规则（Clash / Surge）**：由于配置文件存储在用户目录（User Space）中，完全不受系统升级影响。**这是最推荐的一劳永逸方案**。
* **系统诊断与行为追踪关闭（`defaults write`）**：这些属于用户自定义偏好设置（User Preferences），升级时系统会自动保留用户数据，无需重新运行。

### 2. Parts that remain effective after system updates

* **Proxy app rules (Clash / Surge)**: Because their configuration files live in user space, they are not affected by system upgrades. **This is the most recommended long-term solution.**
* **Disabling system diagnostics and behavior tracking (`defaults write`)**: These are user preference settings; they are preserved across upgrades and do not need to be re-applied.

---

## 🛠️ 防线构建方案（三选一）

## 🛠️ Defense Construction Plans (Choose one of three)

### 方案 A：利用代理软件（Clash / Surge）实施全域拦截【最推荐・抗升级】
将以下规则直接复制到你的 **Clash** 或 **Surge** 自定义配置文件的 `[Rule]` 或 `rules:` 最顶部。此方案在系统小版本升级后依然有效。

**注意**：下方含 `DOMAIN-KEYWORD,baidu/alicdn/tencent` 等宽规则，原样全贴会误伤大量正常站。日常建议优先贴「资格审查 / 千问 / CPE / enterprise」段；宽 CDN 关键字按需裁剪。详见 [`rules/IMPACT.md`](rules/IMPACT.md)。

### Plan A: Use proxy apps (Clash / Surge) for system-wide blocking [Recommended · Upgrade-resistant]
Copy the following rules directly to the top of your custom configuration's `[Rule]` or `rules:` in **Clash** or **Surge**. This approach remains effective after minor system updates.

**Note**: The block below includes wide keywords such as `DOMAIN-KEYWORD,baidu/alicdn/tencent`. Pasting everything as `REJECT` can break many normal sites. Prefer the eligibility / Qwen / CPE / enterprise sections day-to-day; trim wide CDN keywords as needed. See [`rules/IMPACT.md`](rules/IMPACT.md).

完整规则以仓库文件为准（含国行千问网关与新厂商）：[`rules/clash.rules.txt`](rules/clash.rules.txt)

若订阅里出现 `DOMAIN-SUFFIX,qwen.ai,全球直连` 或同类直连，会漏过千问拦截，需要改成 REJECT 或删掉该直连。

Canonical full rules (including mainland Qwen gateway and newer vendors): [`rules/clash.rules.txt`](rules/clash.rules.txt)

```text
# ======= 核心进程阻断 =======
PROCESS-NAME,eligibilityd,REJECT

# ======= 国行 Apple 智能云端扩展 (27.3+) =======
# Siri / 写作工具 / 视觉智能「询问」-> 千问网关
DOMAIN-SUFFIX,qianwen.com,REJECT
DOMAIN-KEYWORD,yabuli,REJECT
DOMAIN-SUFFIX,tongyi.aliyun.com,REJECT
DOMAIN-KEYWORD,tongyi,REJECT
# 视觉智能「搜索」-> 百度识图 / 千帆
DOMAIN-SUFFIX,graph.baidu.com,REJECT
DOMAIN-SUFFIX,image.baidu.com,REJECT
DOMAIN-KEYWORD,qianfan,REJECT

# ======= DeepSeek =======
DOMAIN-KEYWORD,deepseek,REJECT

# ======= 阿里系 (Ali / 通义千问 / DashScope) =======
DOMAIN-KEYWORD,qwen,REJECT
DOMAIN-KEYWORD,alicdn,REJECT
DOMAIN-KEYWORD,aliyuncs,REJECT
DOMAIN-KEYWORD,alibaba,REJECT
DOMAIN-KEYWORD,dashscope,REJECT

# ======= 百度系 (Baidu / 文心一言) =======
DOMAIN-KEYWORD,baidu,REJECT
DOMAIN-KEYWORD,bdstatic,REJECT
DOMAIN-KEYWORD,baidubce,REJECT
DOMAIN-KEYWORD,yiyan,REJECT

# ======= 微信 / 腾讯元宝 / 混元 AI =======
DOMAIN-SUFFIX,yuanbao.tencent.com,REJECT
DOMAIN-SUFFIX,ai.qq.com,REJECT
DOMAIN-SUFFIX,igtm-yuanbao.com,REJECT
DOMAIN-SUFFIX,api.hunyuan.cloud.tencent.com,REJECT
DOMAIN-KEYWORD,yuanbao,REJECT
DOMAIN-KEYWORD,hunyuan,REJECT
DOMAIN-KEYWORD,tencent,REJECT
DOMAIN-KEYWORD,myqcloud,REJECT

# ======= 字节跳动系 (ByteDance / 豆包) =======
DOMAIN-KEYWORD,doubao,REJECT
DOMAIN-KEYWORD,volces,REJECT
DOMAIN-KEYWORD,bytedance,REJECT
DOMAIN-KEYWORD,volcengine,REJECT

# ======= 其他国内模型厂商 =======
DOMAIN-KEYWORD,moonshot,REJECT
DOMAIN-KEYWORD,bigmodel,REJECT
DOMAIN-KEYWORD,chatglm,REJECT
DOMAIN-KEYWORD,minimax,REJECT
DOMAIN-KEYWORD,stepfun,REJECT
DOMAIN-KEYWORD,xiaomimimo,REJECT
DOMAIN-KEYWORD,siliconflow,REJECT
DOMAIN-KEYWORD,baichuan,REJECT

# ======= edge reporting / compliance (incl. regional aliases) =======
DOMAIN-SUFFIX,gjfzpt.cn,REJECT
DOMAIN-SUFFIX,chanct.cn,REJECT
DOMAIN-SUFFIX,cyberpolice.cn,REJECT
DOMAIN-SUFFIX,mps.gov.cn,REJECT
DOMAIN-SUFFIX,cac.gov.cn,REJECT
DOMAIN-SUFFIX,mss.gov.cn,REJECT
DOMAIN-SUFFIX,beian.gov.cn,REJECT
DOMAIN-SUFFIX,12389.gov.cn,REJECT
DOMAIN-SUFFIX,96110.gov.cn,REJECT
DOMAIN-SUFFIX,webthreat.gov.cn,REJECT
DOMAIN-SUFFIX,piyao.org.cn,REJECT
DOMAIN-KEYWORD,gjfzpt,REJECT
DOMAIN-KEYWORD,chanct,REJECT
DOMAIN-KEYWORD,cyberpolice,REJECT
DOMAIN-KEYWORD,96110,REJECT
DOMAIN-KEYWORD,fzapp,REJECT
DOMAIN-KEYWORD,fzpt,REJECT
DOMAIN-KEYWORD,antifraud,REJECT
DOMAIN-KEYWORD,preventfraud,REJECT
DOMAIN-KEYWORD,webthreat,REJECT
DOMAIN-KEYWORD,gongan,REJECT
DOMAIN-KEYWORD,gajg,REJECT
DOMAIN-KEYWORD,12389,REJECT
DOMAIN-KEYWORD,jingwang,REJECT
DOMAIN-KEYWORD,wangjian,REJECT

# ======= CPE remote-mgmt / ACS-RMS edges (carriers + provincial aliases) =======
DOMAIN-KEYWORD,edatahome,REJECT
DOMAIN-KEYWORD,bbums,REJECT
DOMAIN-KEYWORD,teleitms,REJECT
DOMAIN-KEYWORD,itmsdevacs,REJECT
DOMAIN-KEYWORD,devacs,REJECT
DOMAIN-KEYWORD,rms.,REJECT
DOMAIN-KEYWORD,itms.,REJECT
DOMAIN-KEYWORD,acs.,REJECT
DOMAIN-SUFFIX,scmcc.com.cn,REJECT
DOMAIN-SUFFIX,sxchinamobile.com,REJECT
DOMAIN-SUFFIX,edatahome.com,REJECT
DOMAIN-SUFFIX,bbums.cn,REJECT
DOMAIN-SUFFIX,bbums.org.cn,REJECT
DOMAIN-SUFFIX,chinaunicom.cn,REJECT
DOMAIN-SUFFIX,chinaunicom.com,REJECT
DOMAIN-SUFFIX,chinamobile.com,REJECT
DOMAIN-SUFFIX,chinatelecom.com.cn,REJECT
DOMAIN-SUFFIX,chinatelecom.cn,REJECT
DOMAIN-KEYWORD,chinamobile,REJECT
DOMAIN-KEYWORD,chinaunicom,REJECT
DOMAIN-KEYWORD,chinatelecom,REJECT
DOMAIN-KEYWORD,telecomadmin,REJECT
DOMAIN-KEYWORD,chinabroadcast,REJECT
DOMAIN-KEYWORD,chinabroadnet,REJECT
DOMAIN-KEYWORD,chinabtn,REJECT
DOMAIN-KEYWORD,chbn,REJECT
DOMAIN-KEYWORD,cbn.com.cn,REJECT
DOMAIN-KEYWORD,topway,REJECT
DOMAIN-KEYWORD,jltele,REJECT
DOMAIN-KEYWORD,hljtele,REJECT
DOMAIN-KEYWORD,nmgtele,REJECT
DOMAIN-KEYWORD,jsshuzijiating,REJECT
DOMAIN-KEYWORD,andlink,REJECT
DOMAIN-KEYWORD,komect,REJECT
DOMAIN-KEYWORD,cmpassport,REJECT
DOMAIN-KEYWORD,monternet,REJECT
DOMAIN-KEYWORD,wostore,REJECT
DOMAIN-KEYWORD,besttone,REJECT
DOMAIN-KEYWORD,cmicrwx,REJECT
DOMAIN-KEYWORD,cmic.,REJECT
DOMAIN-SUFFIX,10086.cn,REJECT
DOMAIN-SUFFIX,10010.com,REJECT
DOMAIN-SUFFIX,189.cn,REJECT
DOMAIN-SUFFIX,10099.cn,REJECT
DOMAIN-SUFFIX,wo.com.cn,REJECT
DOMAIN-SUFFIX,cmcc.com,REJECT
DOMAIN-SUFFIX,21cn.com,REJECT

# ======= enterprise SWG / VPN-agent / install-stat edges =======
PROCESS-NAME,SangforService,REJECT
PROCESS-NAME,aTrustAgent,REJECT
PROCESS-NAME,EasyMonitor,REJECT
PROCESS-NAME,EasyConnect,REJECT
PROCESS-NAME,QaxBrowser,REJECT
DOMAIN-SUFFIX,sangfor.com.cn,REJECT
DOMAIN-SUFFIX,sangfor.com,REJECT
DOMAIN-KEYWORD,sangfor,REJECT
DOMAIN-KEYWORD,atrust,REJECT
DOMAIN-SUFFIX,qianxin.com,REJECT
DOMAIN-SUFFIX,qax.com,REJECT
DOMAIN-KEYWORD,qianxin,REJECT
DOMAIN-SUFFIX,topsec.com.cn,REJECT
DOMAIN-SUFFIX,venustech.com.cn,REJECT
DOMAIN-SUFFIX,nsfocus.com,REJECT
DOMAIN-SUFFIX,nsfocusglobal.com,REJECT
DOMAIN-SUFFIX,dbappsecurity.com.cn,REJECT
DOMAIN-SUFFIX,netentsec.com,REJECT
DOMAIN-SUFFIX,leadsec.com.cn,REJECT
DOMAIN-SUFFIX,deepinstall.com,REJECT
DOMAIN-SUFFIX,opinstallinit.com,REJECT
DOMAIN-SUFFIX,app-analytics-services.com,REJECT
DOMAIN-SUFFIX,app-analytics-services-att.com,REJECT
DOMAIN-SUFFIX,app-ads-services.com,REJECT
DOMAIN-KEYWORD,deepinstall,REJECT
DOMAIN-KEYWORD,opinstall,REJECT
```

---

### 方案 B：内核级物理防御 - macOS PF 防火墙【系统升级后需重建】

直接封锁核心大模型及云厂商最底层的物理 IP 广播网段。即使它们更换全新 AI 域名，只要服务器在这些机房，流量就会在出网卡瞬间被丢弃（Drop）。

### Plan B: Kernel-level physical defense - macOS PF firewall [Requires reapplication after updates]

Directly block core IP subnets of major models and cloud vendors. Even if they change domains, as long as their servers remain in these data center networks, traffic will be dropped at the network egress.

1. 创建独立的规则配置文件：

```bash
sudo nano /etc/pf.anchors/com.privacy.blockai

```

1. Create a separate anchor rules file:

```bash
sudo nano /etc/pf.anchors/com.privacy.blockai

```

2. 粘贴以下内容并保存（`Ctrl+O` 回车，`Ctrl+X` 退出）：

```text
block drop out proto tcp to eligibility.apple.com
block drop out proto tcp to eligibilityd.apple.com

# 0. DeepSeek 专属核心机房网段封锁
block drop out proto tcp to 103.197.68.0/22
block drop out proto tcp to 45.45.148.0/22

# 1. 阿里云 & 阿里 AI (包含 DashScope)
block drop out proto tcp to 140.205.0.0/16
block drop out proto tcp to 106.11.0.0/16
block drop out proto tcp to 47.92.0.0/14
block drop out proto tcp to 8.210.0.0/16

# 2. 百度云 & 文心一言
block drop out proto tcp to 111.206.0.0/16
block drop out proto tcp to 180.76.0.0/16
block drop out proto tcp to 220.181.0.0/16

# 3. 腾讯云 & 混元
block drop out proto tcp to 119.28.0.0/16
block drop out proto tcp to 150.109.0.0/16
block drop out proto tcp to 129.211.0.0/16
block drop out proto tcp to 43.138.0.0/16

# 4. 火山引擎 & 字节豆包
block drop out proto tcp to 113.108.0.0/16
block drop out proto tcp to 222.126.0.0/16

```

2. Paste and save the following content (Ctrl+O, Enter, Ctrl+X to exit):

```text
block drop out proto tcp to eligibility.apple.com
block drop out proto tcp to eligibilityd.apple.com

# 0. DeepSeek core data center IP blocks
block drop out proto tcp to 103.197.68.0/22
block drop out proto tcp to 45.45.148.0/22

# 1. Aliyun & Ali AI (incl. DashScope)
block drop out proto tcp to 140.205.0.0/16
block drop out proto tcp to 106.11.0.0/16
block drop out proto tcp to 47.92.0.0/14
block drop out proto tcp to 8.210.0.0/16

# 2. Baidu Cloud & Wenxin
block drop out proto tcp to 111.206.0.0/16
block drop out proto tcp to 180.76.0.0/16
block drop out proto tcp to 220.181.0.0/16

# 3. Tencent Cloud & Hunyuan
block drop out proto tcp to 119.28.0.0/16
block drop out proto tcp to 150.109.0.0/16
block drop out proto tcp to 129.211.0.0/16
block drop out proto tcp to 43.138.0.0/16

# 4. Volcano Engine & ByteDance
block drop out proto tcp to 113.108.0.0/16
block drop out proto tcp to 222.126.0.0/16

```

3. 修改主配置文件 `sudo nano /etc/pf.conf`：
* 在 `rdr-anchor "com.apple/*"` 下方添加：`anchor "com.privacy.blockai"`
* 在文件最末尾添加：`load anchor "com.privacy.blockai" from "/etc/pf.anchors/com.privacy.blockai"`

3. Modify the main config `sudo nano /etc/pf.conf`:
* Add `anchor "com.privacy.blockai"` under `rdr-anchor "com.apple/*"`
* Add `load anchor "com.privacy.blockai" from "/etc/pf.anchors/com.privacy.blockai"` at the end of the file.

4. 强制启动防火墙并应用规则：

```bash
sudo pfctl -E -f /etc/pf.conf

```

4. Enable pf and apply rules:

```bash
sudo pfctl -E -f /etc/pf.conf

```

---

### 方案 C：本地流向重定向 - `/etc/hosts`【系统升级后需重建】

通过本地 Hosts 将核心 AI 接口直接拦截到 `127.0.0.1`。完整列表（含国行千问网关、百度识图、新厂商 API）在 [`config/hosts.block`](config/hosts.block)。

优先用一键脚本（会按标记段幂等写入，不会无限追加）：

```bash
sudo ./scripts/install.sh
```

只想手工合并 hosts 时，把 `config/hosts.block` 整段贴进 `/etc/hosts` 即可。不要再用旧版十几行的精简列表，会漏掉 `prod-yabuli.qianwen.com`。

### Plan C: Local redirect via `/etc/hosts` [Requires reapplication after updates]

Redirect core AI endpoints to `127.0.0.1` with local hosts. The full list (mainland Qwen gateway, Baidu image search, newer vendor APIs) lives in [`config/hosts.block`](config/hosts.block).

Prefer the one-click script (idempotent marker-based upsert, no endless append):

```bash
sudo ./scripts/install.sh
```

If you merge hosts by hand, paste the entire `config/hosts.block` section into `/etc/hosts`. Do not reuse the old short list; it misses `prod-yabuli.qianwen.com`.

---

## 🔒 进阶底层隐私优化（永久生效）

以下优化命令直接写入用户偏好配置文件，**不受系统小版本升级影响，重启依然有效**。

## 🔒 Advanced low-level privacy optimizations (persistent)

The following optimization commands write directly to user preference files and are **not affected by minor system upgrades; they remain effective after reboot**.

### 1. 关闭系统诊断、分析日志与 Apple 追踪

```bash
# 禁用系统诊断与日志自动提报服务
sudo defaults write /Library/Preferences/com.apple.SubmitDiagInfo SubmitDiagInfo -bool false

# 禁用向苹果发送损毁报告与分析数据
defaults write com.apple.CrashReporter DialogType -string "none"

# 关闭系统内置广告和偏好行为追踪
defaults write com.apple.AdLib ADMonetizationEnabled -bool false

```

### 1. Disable system diagnostics, analytics and Apple tracking

```bash
# Disable system diagnostics upload
sudo defaults write /Library/Preferences/com.apple.SubmitDiagInfo SubmitDiagInfo -bool false

# Disable crash reports and analytics
defaults write com.apple.CrashReporter DialogType -string "none"

# Disable built-in ad/behavior tracking
defaults write com.apple.AdLib ADMonetizationEnabled -bool false

```

### 2. 禁止外接设备自动挂载与锁屏安全加固

```bash
# 当 Mac 锁定或睡眠时，断开与未授权硬件的通信（防物理注入）
sudo defaults write /Library/Preferences/com.apple.security.deviceenrollment SUBMIT_DIAGNOSTICS -bool false
sudo defaults write /Library/Preferences/com.apple.frameworks.diskimages skip-verify -bool false

# 强制锁屏后立刻（0秒）要求输入密码
defaults write com.apple.screensaver askForPassword -int 1
defaults write com.apple.screensaver askForPasswordDelay -int 0

```

### 2. Prevent automatic mounting of external devices & tighten lockscreen

```bash
# When Mac is locked or sleeping, disable communication with unauthorized hardware
sudo defaults write /Library/Preferences/com.apple.security.deviceenrollment SUBMIT_DIAGNOSTICS -bool false
sudo defaults write /Library/Preferences/com.apple.frameworks.diskimages skip-verify -bool false

# Require password immediately after lock (0s delay)
defaults write com.apple.screensaver askForPassword -int 1
defaults write com.apple.screensaver askForPasswordDelay -int 0

```

### 3. 防止本地共享或外接盘产生隐私痕迹 `.DS_Store`

```bash
# 禁止在网络共享盘（SMB/AFP）上自动生成 .DS_Store 文件
defaults write com.apple.desktopservices DSDontWriteNetworkStores -bool true

# 禁止在外接设备（U盘/移动硬盘）上自动生成 .DS_Store 文件
defaults write com.apple.desktopservices DSDontWriteUSBStores -bool true

```

### 3. Prevent .DS_Store artifacts on shared or external drives

```bash
# Disable .DS_Store creation on network shares
defaults write com.apple.desktopservices DSDontWriteNetworkStores -bool true

# Disable .DS_Store creation on USB/external drives
defaults write com.apple.desktopservices DSDontWriteUSBStores -bool true

```

---

## 🔍 自检与审计 (Audit)

配置完成后，建议通过以下命令检查防护状态：

1. **检查防火墙状态**：运行 `sudo pfctl -s info` 确认防火墙为 enabled。
2. **一键自检**：`sudo ./scripts/status.sh`（会查 `eligibilityd`、`prod-yabuli.qianwen.com`、`graph.baidu.com` 等）。
3. **手工抽查**：`ping prod-yabuli.qianwen.com` / `ping api.deepseek.com`，应回到 `127.0.0.1`（若开着 Fake-IP 代理，以 `dscacheutil` 或关掉代理后再查为准）。
4. **确认 SIP**：`csrutil status`，日常保持 `enabled`。

## 🔍 Self-check & Audit

After configuration, verify protection status with the following commands:

1. **Check the firewall status**: run `sudo pfctl -s info` to confirm pf is enabled.
2. **One-click audit**: `sudo ./scripts/status.sh` (checks `eligibilityd`, `prod-yabuli.qianwen.com`, `graph.baidu.com`, and more).
3. **Manual spot-check**: `ping prod-yabuli.qianwen.com` / `ping api.deepseek.com` should return `127.0.0.1` (if a Fake-IP proxy is on, trust `dscacheutil` or recheck with the proxy off).
4. **Confirm SIP**: run `csrutil status` and keep it `enabled` for everyday use.

## 许可证 / License

Copyright (C) 2026 Shellingfordh

本项目以 GNU GPL v3.0（SPDX：`GPL-3.0-only`）发布。你可以自由使用、修改和分发，但衍生作品必须以相同许可证开源；完整条款见 [LICENSE](LICENSE)。

This project is licensed under the GNU GPL v3.0 (SPDX: `GPL-3.0-only`). Derivative works must be distributed under the same license. See [LICENSE](LICENSE) for the full terms.

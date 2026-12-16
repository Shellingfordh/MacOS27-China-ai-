# 本机落地记录

这是从当前这台 MacBook Air（macOS 27.0, SIP enabled）上已经做过的操作整理出来的，不是空理论。

## 做过什么

1. **`/etc/hosts`**  
   写入完整 Anti-Censorship-Shield 段：`eligibilityd`、云上贵州、DeepSeek / 通义 / 文心 / 混元 / 豆包，以及更激进的 CDN / 云厂商域名。

2. **PF 锚点 `com.privacy.blockai`**  
   按厂商机房网段丢弃出站 TCP。

3. **PF 锚点 `com.privacy.shield`**  
   用 `privacy_shield` 表按域名阻断；开机由 LaunchDaemon 动态加载。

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

- `alicdn.com` / `aliyun.com` / `myqcloud.com` 这类整域拦截很重，会误伤非 AI 业务。这是本机当时的 Ultimate 配置，原样收录。  
- 需要更温和时，改 `config/hosts.block` 和 `config/pf.anchors/com.privacy.shield` 后再安装。  
- Clash / Surge 规则见 `rules/clash.rules.txt`，升级后通常不用重做。

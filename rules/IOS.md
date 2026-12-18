# iOS 文件索引

安装步骤写在仓库 README 的「iPhone / iPad 安装（iOS 26 / 27）」和 “iPhone / iPad install”。

| 文件 | 用途 |
|---|---|
| [GitHub Pages 安装页](https://shellingfordh.github.io/MacOS27-China-ai-/ios.html) | 手机 Safari 真正渲染的一键页（不要用 jsDelivr/raw 打开 html） |
| [`../ios.html`](../ios.html) | 安装页源文件（Pages 从仓库根目录发布） |
| [`ios/china-ai-core.sgmodule`](ios/china-ai-core.sgmodule) | Shadowrocket / Surge 模块（引用远程 RULE-SET） |
| [`ios/china-ai-core.stoverride`](ios/china-ai-core.stoverride) | Stash 覆写 |
| [`ios/core.list`](ios/core.list) | 远程规则集正文（无策略名，给 RULE-SET 用） |
| [`ios/clipboard-ruleset.txt`](ios/clipboard-ruleset.txt) | 可直接复制的 `RULE-SET,...` 一行 |
| [`ios/URLS.md`](ios/URLS.md) | jsDelivr / raw / URL Scheme 列表 |
| [`ios.core.rules`](ios.core.rules) | 带 `REJECT` 的手动粘贴版 |
| [`ios.optional/`](ios.optional/) | 默认关闭的可选模块（含 `.rules` 与 `.list`） |

改域名只改 `config/hosts.block`，然后：

```bash
python3 scripts/render-ios-rules.py
```

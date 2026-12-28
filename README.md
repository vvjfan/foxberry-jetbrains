# Foxberry for IntelliJ IDEA

[![Sync upstream Foxberry palette](https://github.com/vvjfan/foxberry-jetbrains/actions/workflows/upstream-sync.yml/badge.svg)](https://github.com/vvjfan/foxberry-jetbrains/actions/workflows/upstream-sync.yml)
[![Foxberry v2.10.0](https://img.shields.io/badge/Foxberry-v2.10.0-A35E75)](https://github.com/miskiewiczm/foxberry/releases/tag/v2.10.0)

Foxberry 的 JetBrains IDE 移植版，基于上游 [miskiewiczm/foxberry](https://github.com/miskiewiczm/foxberry) 的浅色 Nord 调色板。
适配 **IntelliJ IDEA 2026.3（build 263.x）**，兼容 2026.3 默认的 Islands Light 界面，同时提供界面主题、编辑器语法配色与控制台配色。

## 包含的两种主题

| 主题 | 用途 |
| --- | --- |
| **Foxberry** | 标准语法配色，适合常规编辑器字号 |
| **Foxberry Contrast** | 语法色加深到 5:1，适合 12–14pt 小字号，与上游 VS Code / Zed 的 Contrast 变体一致 |

两个变体共用同一套 UI 配色；区别只在编辑器语法配色。选择主题时会自动带出同名的编辑器配色方案，也可以单独调整。

## 安装

### 从 Releases 安装（推荐）

1. 打开 [Releases 页面](https://github.com/vvjfan/foxberry-jetbrains/releases)，下载最新版本附带的 `foxberry-jetbrains-<版本>.zip`（不要解压）。
2. 在 IDEA 中打开 `Settings → Plugins → ⚙ → Install Plugin from Disk...`，选择该 ZIP。
3. 按提示重启 IDE。

### 手动解压安装

也可以把 ZIP 内的 `foxberry-jetbrains/` 目录（含 `lib/` 或 `META-INF/`）直接解压到插件目录：

- Windows: `%APPDATA%\JetBrains\IdeaIC2026.3\plugins\`
- macOS: `~/Library/Application Support/JetBrains/IdeaIC2026.3/plugins/`
- Linux: `~/.local/share/JetBrains/IdeaIC2026.3/plugins/`

IDE 安装目录名可能不同（例如 `IntelliJIdea2026.3`），以本机实际目录为准；解压后重启 IDE。

> 想从源码构建插件？构建步骤与环境要求见 [AGENTS.md](AGENTS.md)。

## 启用

1. `Settings → Appearance & Behavior → Appearance → Theme` → 选择 **Foxberry** 或 **Foxberry Contrast**
2. `Settings → Editor → Color Scheme` → 选择同名方案（UI 主题会自动带出对应方案，也可单独选择）

## 配色一览

- 表面层级：编辑器 `#EFF2F6`，工具窗口/面板 `#DFE3EA`，标题栏/状态栏 `#D1D6E0`
- 基础文字 `#3B4252`，强文字 `#2E3440`，注释 `#6A7488`，行号 `#AAB1BE`
- 强调色按角色取 text / bright / badge 三档：nord7 teal、nord8 cyan、nord9 blue、nord10 deep blue、nord11 red、nord12 orange、nord13 bronze、nord14 green、nord15 purple
- 光标 `#A35E75`（foxberry pink）
- 控制台配色随编辑器方案一起提供；内置终端的 16 色 ANSI 与编辑器方案相互独立，如需统一风格，可在 `Settings → Tools → Terminal → Color scheme` 中选择或配置

## 其他

- 上游调色板会定期自动同步；插件自身版本与上游调色板版本独立维护。
- 开发与构建、主题资源生成、自动发布等维护说明见 [AGENTS.md](AGENTS.md)。
- 许可证：MIT，与上游 Foxberry 一致。详见 [LICENSE](LICENSE)。

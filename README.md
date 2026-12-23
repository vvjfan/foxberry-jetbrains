# Foxberry for IntelliJ IDEA

[![Sync upstream Foxberry palette](https://github.com/vvjfan/foxberry-jetbrains/actions/workflows/upstream-sync.yml/badge.svg)](https://github.com/vvjfan/foxberry-jetbrains/actions/workflows/upstream-sync.yml)
[![Foxberry v2.10.0](https://img.shields.io/badge/Foxberry-v2.10.0-A35E75)](https://github.com/miskiewiczm/foxberry/releases/tag/v2.10.0)

Foxberry 的 JetBrains IDE 移植版，基于上游 [miskiewiczm/foxberry](https://github.com/miskiewiczm/foxberry) 的 palette。
适配 **IntelliJ IDEA 2026.3（build 263.x）**，兼容 2026.3 默认的 Islands Light 界面。

## 包含的两种主题

| 主题 | 用途 |
| --- | --- |
| **Foxberry** | 标准语法配色，适合常规编辑器字号 |
| **Foxberry Contrast** | 语法色加深到 5:1，适合 12–14pt 小字号，与上游 VS Code / Zed 的 Contrast 变体一致 |

两个变体共用同一套 UI 配色；区别只在编辑器语法配色 XML。

## 安装

### 从源码构建

需要 JDK 21（Gradle 会自动使用toolchain）。

```bash
./gradlew buildPlugin
```

产物在 `build/distributions/foxberry-jetbrains-2.10.0.zip`。

在 IDEA 中：`Settings → Plugins → ⚙ → Install Plugin from Disk...`，选择该 ZIP，重启。

### 手动安装

把 ZIP 内的 `foxberry-jetbrains/` 目录（含 `lib/` 或 `META-INF/`）解压到：

- Windows: `%APPDATA%\JetBrains\IdeaIC2026.3\plugins\`
- macOS: `~/Library/Application Support/JetBrains/IdeaIC2026.3/plugins/`
- Linux: `~/.local/share/JetBrains/IdeaIC2026.3/plugins/`

目录名含版本号时以实际安装目录为准（如 `IntelliJIdea2026.3`）。

## 启用

1. `Settings → Appearance & Behavior → Appearance → Theme` → 选择 **Foxberry** 或 **Foxberry Contrast**
2. `Settings → Editor → Color Scheme` → 选择同名方案（UI 主题会自动带出对应方案，也可单独选择）

## 配色来源

- 表面层级：编辑器 `#EFF2F6`，工具窗口/面板 `#DFE3EA`，标题栏/状态栏 `#D1D6E0`
- 基础文字 `#3B4252`，强文字 `#2E3440`，注释 `#6A7488`，行号 `#AAB1BE`
- 强调色按角色取 text / bright / badge 三档：nord7 teal、nord8 cyan、nord9 blue、nord10 deep blue、nord11 red、nord12 orange、nord13 bronze、nord14 green、nord15 purple
- 光标 `#A35E75`（foxberry pink）
- 控制台颜色与编辑器方案一起提供；内置终端的 16 色 ANSI 需在 `Settings → Tools → Terminal → Color scheme` 中选择/配置（JetBrains 终端调色板与编辑器方案相互独立）

## 项目结构

```
src/main/resources/
├── META-INF/plugin.xml          # 插件元数据 + 两个 themeProvider
├── foxberry.theme.json          # Foxberry UI 主题（基于 2026.3 Islands Light 键结构）
├── foxberry-contrast.theme.json # Contrast UI 主题
├── foxberry.xml                 # Foxberry 编辑器/控制台配色方案
└── foxberry-contrast.xml        # Contrast 编辑器/控制台配色方案
```

## 主题生成脚本（开发用）

`.scratch/generate.py` 是主题资源的生成脚本，不属于插件运行时代码。它从 JetBrains 官方仓库 `JetBrains/intellij-community` 下载 Islands Light 主题骨架（`idea/2026.3.1` 标签），套用脚本中定义的 Foxberry 调色板，重新生成：

- `src/main/resources/foxberry.theme.json`、`foxberry-contrast.theme.json`（UI 主题）
- `src/main/resources/foxberry.xml`、`foxberry-contrast.xml`（编辑器 / 控制台配色方案）
- `src/main/resources/icons/foxberry-*.svg`（浅色复选框、单选框图标）

运行方式（需 Python 3，在项目根目录执行）：

```bash
python .scratch/generate.py
```

骨架版本由脚本中的 `THEME_REF` 固定为 `idea/2026.3.1`，与 `build.gradle.kts` 里的 `intellijIdea("2026.3.1")` 保持一致；升级目标 IDE 时两处要一起改，然后重新运行脚本。下载结果会缓存到 `.scratch/ManyIslandsLight.theme.json`（不纳入版本控制），断网时回退读取该缓存；若缓存也不存在，脚本会报错退出。输出路径基于脚本自身位置解析，无需修改脚本里的路径。

注意：运行会**覆盖**上述已生成的资源文件；如果手工改过 `src/main/resources/` 下的主题文件，请先备份。日常构建插件不需要运行此脚本，直接 `./gradlew buildPlugin` 即可。

## 自动同步上游调色板

`.github/workflows/upstream-sync.yml` 每天 UTC 03:17（北京时间 11:17）运行一次，也可在 Actions 页面手动触发。它对比上游 `miskiewiczm/foxberry` 最新 Release 的三个调色板文件（`docs/PALETTE.md` 与两份 VS Code 主题 JSON）的哈希：

- **无变化**：直接结束，不提交、不发布。
- **有变化**：把上游快照存入 `.github/upstream/` 并更新 `.github/upstream-state.json`；把上游调色板版本号同步到 `plugin.xml` 的说明、`README.md` 的 Foxberry badge 和生成脚本（插件自身版本号独立维护，不随上游变化）；按 `.github/scripts/color_map.json` 把可映射到上游主题键的颜色写入生成脚本；随后重新生成资源、执行 `buildPlugin`、提交并推送，最后创建（或更新）同名 GitHub Release 并附带 ZIP 产物。发布使用工作流自带的 `GITHUB_TOKEN`，无需额外配置密钥。

映射表覆盖 50 个色值；其余为 JetBrains 侧派生色（色阶明暗锚点、编辑器专用背景、diff 高亮等），不会自动改动。若上游引入了映射表之外的新颜色，需要人工补充映射并核对生成脚本。

## 手动改动后自动发布

`.github/workflows/release-on-push.yml` 在每次向 `master` 推送人工提交后运行：读取 `build.gradle.kts` 中的版本，执行 `buildPlugin`，然后把 `build/distributions/foxberry-jetbrains-<版本>.zip` 发布为一个新的 Release。标签为 `v<版本>-g<提交短哈希>`（例如 `v2.7.0-gbeef57d`），因此每次推送都能在 Releases 列表看到独立条目；插件内版本仍为 `build.gradle.kts` 中的值。若同一提交被重复推送，则只替换该标签下的 ZIP。使用工作流自带的 `GITHUB_TOKEN`，无需额外配置密钥。

由上游同步工作流（`github-actions[bot]`）产生的推送会被跳过，以免同一个版本被重复发布；这类推送的发布仍由上游同步工作流负责。

## 许可证

MIT，与上游 Foxberry 一致。详见 [LICENSE](LICENSE)。

# 开发、构建与发布指南

本文件面向维护者与开发代理，记录 Foxberry for IntelliJ IDEA 的构建方式、主题资源生成流程与自动化发布机制。使用者安装与启用说明见 [README.md](README.md)。

## 项目概览

- 资源型 JetBrains 主题插件，无 Java 源码；通过两个 `themeProvider` 提供 UI 主题，并附带编辑器 / 控制台配色方案 XML。
- 上游调色板来源：[miskiewiczm/foxberry](https://github.com/miskiewiczm/foxberry)，当前同步至 v2.10.0。
- 技术栈：Gradle Wrapper + `org.jetbrains.intellij.platform` 插件，JDK 21（Gradle toolchain）；目标 IDE 为 IntelliJ IDEA `2026.3.1`（build 263.x）。

## 构建与验证

```bash
# 构建插件 ZIP，产物位于 build/distributions/foxberry-jetbrains-<版本>.zip
./gradlew buildPlugin

# 运行插件验证器，检查与目标 IDE 的兼容性
./gradlew verifyPlugin
```

- 需要 JDK 21，Gradle 会自动使用 toolchain。
- Windows / Git Bash 下如遇 `./gradlew: Permission denied`，使用 `bash ./gradlew buildPlugin --console=plain`（CI 也采用该写法）。
- 已知环境问题：若 shell 中存在超长环境变量（如 `CODEBUDDY_MCP_CONFIG`），`verifyPlugin` fork 子进程可能报 `xargs: environment is too large for exec`。运行时剔除该变量并精简 `PATH` 即可。
- `buildSearchableOptions` 已在 `build.gradle.kts` 中禁用（纯资源插件无需该任务）。
- 插件版本号独立维护，在 `build.gradle.kts` 的 `version` 与 `src/main/resources/META-INF/plugin.xml` 的 `<version>` / `<change-notes>` 中同步；不随上游调色板版本变化。

## 项目结构

```
src/main/resources/
├── META-INF/plugin.xml          # 插件元数据 + 两个 themeProvider
├── foxberry.theme.json          # Foxberry UI 主题（基于 2026.3 Islands Light 键结构）
├── foxberry-contrast.theme.json # Contrast UI 主题
├── foxberry.xml                 # Foxberry 编辑器/控制台配色方案
├── foxberry-contrast.xml        # Contrast 编辑器/控制台配色方案
└── icons/foxberry-*.svg         # 浅色复选框、单选框图标

.scratch/generate.py             # 主题资源生成脚本（非运行时代码）
.github/scripts/sync_upstream.py # 上游调色板同步脚本
.github/scripts/color_map.json   # 上游主题键 -> 本插件颜色的映射表
.github/workflows/               # CI / 发布工作流
```

## 主题生成脚本

`.scratch/generate.py` 从 JetBrains 官方仓库 `JetBrains/intellij-community` 下载 Islands Light 主题骨架（`idea/2026.3.1` 标签），套用脚本中定义的 Foxberry 调色板，重新生成：

- `src/main/resources/foxberry.theme.json`、`foxberry-contrast.theme.json`（UI 主题）
- `src/main/resources/foxberry.xml`、`foxberry-contrast.xml`（编辑器 / 控制台配色方案）
- `src/main/resources/icons/foxberry-*.svg`（浅色复选框、单选框图标）

运行方式（需 Python 3，在项目根目录执行）：

```bash
python .scratch/generate.py
```

- 骨架版本由脚本中的 `THEME_REF = "idea/2026.3.1"` 固定，与 `build.gradle.kts` 中的 `intellijIdea("2026.3.1")` 保持一致；升级目标 IDE 时两处必须一起改，然后重新运行脚本。
- 下载结果缓存到 `.scratch/ManyIslandsLight.theme.json`（不纳入版本控制），断网时回退读取该缓存；若缓存也不存在，脚本会报错退出。
- 输出路径基于脚本自身位置解析，无需修改脚本里的路径。
- **注意**：运行会覆盖上述已生成的资源文件；若手工改过 `src/main/resources/` 下的主题文件，请先备份。日常构建插件不需要运行此脚本，直接 `./gradlew buildPlugin` 即可。

## 自动同步上游调色板

`.github/workflows/upstream-sync.yml` 每天 UTC 03:17（北京时间 11:17）运行一次，也可在 Actions 页面手动触发。

- 通过 `.github/scripts/sync_upstream.py` 对比上游最新 Release 的三个调色板文件（`docs/PALETTE.md` 与两份 VS Code 主题 JSON）的哈希：
  - **无变化**：直接结束，不提交、不发布。
  - **有变化**：把上游快照存入 `.github/upstream/` 并更新 `.github/upstream-state.json`；同步上游调色板版本号到 `plugin.xml` 的说明、`README.md` 的 Foxberry badge 和 `.scratch/generate.py`（插件自身版本号保持不变）；按 `.github/scripts/color_map.json` 把可映射到上游主题键的颜色写入生成脚本。
- 随后执行 `python .scratch/generate.py`、`bash ./gradlew buildPlugin`、提交并推送，最后创建（或更新）同名 GitHub Release 并附带 ZIP 产物；同时触发 `publish-marketplace.yml`。发布使用工作流自带的 `GITHUB_TOKEN`，无需额外配置密钥。
- 映射表覆盖 50 个色值；其余为 JetBrains 侧派生色（色阶明暗锚点、编辑器专用背景、diff 高亮等），不会自动改动。若上游引入了映射表之外的新颜色，需要人工补充映射并核对生成脚本。
- **维护约束**：`sync_upstream.py` 通过固定字符串定位并更新 `README.md` 中的徽章（`[![Foxberry v<版本>]`、`badge/Foxberry-v<版本>-` 与 `miskiewiczm/foxberry/releases/tag/v<版本>`）。修改 README 时请保留这三处格式，否则同步工作流会报错退出。

## 手动改动后自动发布

`.github/workflows/release-on-push.yml` 在每次向 `master` 推送人工提交后运行：从 `build.gradle.kts` 读取版本，执行 `buildPlugin`，校验 `build/distributions/foxberry-jetbrains-<版本>.zip`，然后发布新的 GitHub Release。

- 标签为 `v<版本>-g<提交短哈希>`（例如 `v2.7.0-gbeef57d`），因此每次推送都有独立条目；插件内版本仍为 `build.gradle.kts` 中的值。同一提交重复推送时只替换该标签下的 ZIP。
- 由上游同步工作流（`github-actions[bot]`）产生的推送会被跳过，避免同一版本重复发布；这类推送的发布由 `upstream-sync.yml` 负责。
- 使用工作流自带的 `GITHUB_TOKEN`，无需额外配置密钥。

## JetBrains Marketplace 发布

`.github/workflows/publish-marketplace.yml` 为可复用工作流，由上述两个工作流调用：检查 Marketplace 上是否已存在同版本，不存在则执行 `bash ./gradlew publishPlugin` 签名并发布。

- 需要仓库 Secrets：`CERTIFICATE_CHAIN`、`PRIVATE_KEY`、`PRIVATE_KEY_PASSWORD`、`PUBLISH_TOKEN`（见 `build.gradle.kts` 的 `signing` / `publishing` 配置）。
- 若插件尚未在 Marketplace 创建，工作流会失败并提示首次发布必须手动在 `https://plugins.jetbrains.com/author/me` 上传。

## 许可证

MIT，与上游 Foxberry 一致。详见 [LICENSE](LICENSE)。

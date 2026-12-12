# GitHub Release 发布规则

每次正式发布沿用以下流程。以 `X.Y.Z` 表示版本号，Git 标签为 `vX.Y.Z`，Release 标题为 `mp305-cli vX.Y.Z`。

## 发布附件

| 平台 | 文件名 | 可执行文件 |
| --- | --- | --- |
| Windows x64 | `mp305-cli-vX.Y.Z-windows-x86_64.zip` | `mp305-cli.exe` |
| Linux x86_64 | `mp305-cli-vX.Y.Z-linux-x86_64.tar.gz` | `mp305-cli` |
| macOS Intel | `mp305-cli-vX.Y.Z-macos-x86_64.zip` | `mp305-cli` |
| macOS Apple 芯片 | `mp305-cli-vX.Y.Z-macos-arm64.zip` | `mp305-cli` |

每个包的顶层目录名称与压缩包去掉扩展名后的名称相同。可执行文件、`LICENSE` 和示例 `mp305-limits.json` 放在该目录内。CI 从 [仓库示例](contrib/mp305-limits.example.json) 复制配置。Linux 包还包含 `contrib/70-mp305.rules`。

Release 提供四个压缩包和一个 `SHA256SUMS.txt`。配置随包分发，正式工位的限值配置由工位负责人单独维护。

## 发布步骤

1. 更新 `Cargo.toml` 和 `Cargo.lock` 中的项目版本，以及 [更新日志](CHANGELOG.md)。下载说明若仍使用旧版本作为示例，更新中英文 README 中的文件名。
2. 将版本提交推送到 `main`，等待该提交的 [CI](.github/workflows/ci.yml) 四个任务全部通过。记录提交 SHA，并下载同一次运行生成的四个压缩包。
3. 核对包名、目录结构、可执行文件、许可证和示例配置，检查 Linux 包中的 udev 规则。确认 `--version` 与标签一致，并保留 CI 的架构和启动检查结果。
4. 对实际上传的四个压缩包计算 SHA-256。将每个包的校验值和文件名写入 `SHA256SUMS.txt`，每行使用 `<sha256><两个空格><文件名>`，以 LF 换行。将清单加入附件。
5. 创建指向该 CI 提交的 Release 草稿，附上四个压缩包和校验清单。发布说明列出下载平台、版本变更、示例限值的用途以及该版本的实机验证范围。
6. 核对标签目标、标题和附件列表。对照 GitHub 附件的 SHA-256 与本地校验清单，确认一致后发布，将正式版本设为 Latest。最后从发布页核对下载项。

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

1. 更新 `Cargo.toml` 和 `Cargo.lock` 中的项目版本，并在 [更新日志](CHANGELOG.md) 添加 `## vX.Y.Z` 小节。同步更新中英文 README 中的下载文件名和实机验证范围。
2. 将版本提交推送到 `main`，等待该提交的 [CI](.github/workflows/ci.yml) 通过。
3. 在确认发布时，给通过检查的提交打标签并推送。将示例中的 `X.Y.Z` 和 `<提交 SHA>` 替换为本次发布的值。

   ```sh
   git tag vX.Y.Z <提交 SHA>
   git push origin refs/tags/vX.Y.Z
   ```

4. 查看 [Release 工作流](https://github.com/chenkaiyao/mp305-cli/actions/workflows/release.yml) 的结果，并从发布页确认下载项。

标签推送触发 [Release 工作流](.github/workflows/release.yml)。它核对版本号和提交是否在 `main` 历史上，复用四个平台的构建与测试，检查包内文件并生成 `SHA256SUMS.txt`。发布说明取自该版本的更新日志，并附下载表和使用说明。工作流先上传到 Release 草稿，核对标签目标及 GitHub 附件的 SHA-256，再正式发布并设为 Latest。

需要预览时，在 Actions 的 **Release** 工作流上选择 **Run workflow** 和 `main`。预览会构建并检查四个包，同时生成校验清单及发布说明，以工作流附件提供。失败的正式发布可重跑对应工作流，继续已有草稿。已正式发布的版本由工作流保护。

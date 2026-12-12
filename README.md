# mp305-cli

**简体中文** · [English](README.en.md)

[![CI](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml?query=branch%3Amain)

**面向 Agent 的 ISDT MP305A / MP305B 电源命令行工具。** Agent 在连接电源的本机通过 USB HID 调用，读取电压、电流和输出状态，按工位批准的参数设置直流输出，并通过设备回读确认结果。

![ISDT MP305A 电源，展示显示屏、旋钮和输出接口](docs/mp305a.png)

![ISDT MP305A 与 MP305B 背部接口对比，MP305A 位于左侧](https://www.isdt.co/wp-content/uploads/2025/12/MP305-5.png)

背部接口对比图来自 [ISDT 官方 MP305 产品页](https://www.isdt.co/mp305.html)。

## 下载与使用

从 [GitHub Releases](https://github.com/chenkaiyao/mp305-cli/releases/latest) 下载适合本机的压缩包和同一版本的 `SHA256SUMS.txt`。以下以 `v0.9.2` 为例。

| 平台 | 下载文件 |
| --- | --- |
| Windows x64 | `mp305-cli-v0.9.2-windows-x86_64.zip` |
| Linux x86_64 | `mp305-cli-v0.9.2-linux-x86_64.tar.gz` |
| macOS Intel | `mp305-cli-v0.9.2-macos-x86_64.zip` |
| macOS Apple 芯片 | `mp305-cli-v0.9.2-macos-arm64.zip` |

在下载目录运行下面对应平台的校验命令，确认 SHA-256 与清单中同名文件的值一致，再解压。连接一台 MP305 后运行 `info` 确认型号，再用 `status` 查询状态。

### Windows PowerShell

```powershell
$archive = 'mp305-cli-v0.9.2-windows-x86_64.zip'
Get-FileHash -Algorithm SHA256 -LiteralPath $archive
```

```powershell
Expand-Archive -LiteralPath $archive -DestinationPath .
Set-Location ([IO.Path]::GetFileNameWithoutExtension($archive))
.\mp305-cli.exe --json info
.\mp305-cli.exe --json status
```

### Linux

Ubuntu / Debian 运行时需要 `libudev1`。如果普通用户无法访问电源的 USB HID 接口，按 [Linux USB 权限说明](#构建与-ci) 安装包内的 udev 规则，然后重新插拔电源的 USB 线。

```sh
archive=mp305-cli-v0.9.2-linux-x86_64.tar.gz
sha256sum "$archive"
```

```sh
tar -xzf "$archive"
cd "${archive%.tar.gz}"
./mp305-cli --json info
./mp305-cli --json status
```

### macOS

Apple 芯片使用下面的 `arm64` 文件。Intel Mac 将文件名中的 `arm64` 替换为 `x86_64`。

```sh
archive=mp305-cli-v0.9.2-macos-arm64.zip
shasum -a 256 "$archive"
```

```sh
unzip "$archive"
cd "${archive%.zip}"
./mp305-cli --json info
./mp305-cli --json status
```

每个压缩包都将 `mp305-limits.json` 示例放在可执行文件旁边。实际限值由工位负责人根据被测硬件批准并维护。输出控制的要求见下文。

## Agent 快速开始

Agent 应先阅读 [AGENTS.md](AGENTS.md)。在连接 MP305A 或 MP305B 的主机上，从仓库根目录调用已构建的可执行文件。Windows 使用 PowerShell。

```powershell
.\target\release\mp305-cli.exe --json info
.\target\release\mp305-cli.exe --json status
```

Linux 和 macOS 使用以下命令。

```sh
./target/release/mp305-cli --json info
./target/release/mp305-cli --json status
```

CLI 自动使用唯一连接的 MP305。用 `info` 确认型号，用 `status` 读取输出状态。

Agent 应同时检查退出码为 `0` 和 JSON 中的 `ok: true`，再读取 `data`。失败时读取 `error.code` 和 `error.message`。参数语法错误由命令行解析器通过 stderr 报告。

`status` 返回实测电压 `voltage_v`、电流 `current_a` 和功率 `power_w`，以及设定电压 `set_voltage_v` 和限流 `current_limit_a`。用 `output_enabled` 确认输出开关，`mode: 0` 表示直流模式。

## 控制输出

负责人在 EXE 同目录维护 `mp305-limits.json`。部署时应通过文件权限限制修改者，并在更换被测硬件后核对上限。


CLI 按实际运行的可执行文件位置查找配置。仓库内调试时可放在 `target/release/`。长期使用时，建议把可执行文件和配置一起放在调试主机的固定目录，例如 `D:\tools\mp305-cli\`，再将该目录加入 `PATH`。这样多个项目可以共用同一套工位配置，`cargo clean` 也不会清除它。真实配置保存在工位本机。

| 字段 | 说明 |
| --- | --- |
| `max_voltage_v` | 被测硬件允许的最高电压，使用十进制字符串。 |
| `max_current_a` | 被测硬件允许的最大电流，使用十进制字符串。 |


```json
{
  "max_voltage_v": "12.00",
  "max_current_a": "0.500"
}
```

- `set --voltage <V> --current <A>` 在输出关闭时更新两项设定值。电压最多两位小数，限流最多三位小数。
- `on` 使用当前设定值。设备必须处于直流模式，且设定值必须在有效配置的上限内。
- `off` 关闭直流输出，保护配置缺失时仍可调用。其他模式请使用前面板。

执行写入后，CLI 回读确认设定值和输出状态。若输出已处于目标开关状态，`on` 或 `off` 可直接返回读到的状态。控制流程取得远程控制后，按设备面板提示恢复本地操作。

Agent 只在用户授权实机操作时执行写入，电压和限流必须来自用户指定值或已批准的测试配置。收到 `state_unknown` 或 `verification_failed` 后停止后续写入，通过前面板确认实际状态。收到 `state_changed` 时重新查询，确认设定值和输出状态后再决定如何处理。

## 构建与 CI

```text
cargo test --locked
cargo build --release --locked
```

Ubuntu / Debian 使用 hidraw 后端，构建前安装依赖。

```sh
sudo apt install build-essential libudev-dev pkg-config
```

在使用 systemd-udev 和 logind 的 Linux 桌面上，管理员可安装随仓库提供的 udev 规则，授权当前活动的本地会话访问 USB ID 为 `28e9:028a` 的 hidraw 设备。

```sh
sudo install -m 0644 contrib/70-mp305.rules /etc/udev/rules.d/70-mp305.rules
sudo udevadm control --reload-rules
```

重新插拔电源的 USB 线后，以普通用户运行查询。对于无本地登录会话的工位，管理员可通过定向 udev 规则授权专用用户组。如果设备使用其他 USB ID，由管理员核对实际 VID/PID 后配置对应规则。

macOS 使用系统 IOKit。安装 Rust 和 Xcode Command Line Tools（`xcode-select --install`）即可构建。如果系统提示允许 USB 配件连接，请解锁 Mac 并确认。若打开设备失败，先关闭可能占用电源的 WebLink 或其他 HID 客户端。

在 Intel Mac 和 Apple 芯片 Mac 上使用各自的原生 Rust 工具链构建，分别生成 `x86_64` 和 `arm64` 可执行文件。CI 分别构建和测试这两种架构，并检查产物架构。

顶部徽章显示 GitHub Actions 在 `main` 上的 CI 状态。CI 在 Windows、Linux 和 macOS 上执行单元测试、发布构建与版本命令检查，并在 Linux 和 macOS 上验证未连接电源时的 JSON 错误。实机已验证 Windows x64 上 MP305A 的设备枚举、只读查询和缺少限值时的上电拒绝。Linux、macOS 和 MP305B 的实机验收待完成。

协议和验收条件见 [项目需求文档](docs/mp305-cli%20%E9%9C%80%E6%B1%82%E6%96%87%E6%A1%A3.md)。

## 项目资料

- [Agent 调用说明](AGENTS.md)
- [更新日志](CHANGELOG.md)
- [Release 发布规则](RELEASE.md)
- [MIT 许可证](LICENSE)

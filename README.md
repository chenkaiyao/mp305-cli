# mp305-cli

**简体中文** · [English](README.en.md)

[![CI](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml?query=branch%3Amain)

**面向 Agent 的 ISDT MP305A / MP305B 电源命令行工具。** Agent 在连接电源的本机通过 USB HID 调用，读取电压、电流和输出状态，按工位批准的参数设置直流输出，并通过设备回读确认结果。

![ISDT MP305A 电源，展示显示屏、旋钮和输出接口](docs/mp305a.png)

![ISDT MP305A 与 MP305B 背部接口对比，MP305A 位于左侧](https://www.isdt.co/wp-content/uploads/2025/12/MP305-5.png)

背部接口对比图来自 [ISDT 官方 MP305 产品页](https://www.isdt.co/mp305.html)。

## Agent 快速开始

Agent 应先阅读 [AGENTS.md](AGENTS.md)。在连接 MP305A 或 MP305B 的 Windows 主机上，从仓库根目录调用已构建的 EXE。

```powershell
.\target\release\mp305-cli.exe --json list
.\target\release\mp305-cli.exe --json info
.\target\release\mp305-cli.exe --json status
```

`list` 返回匹配的 USB HID 候选，无候选时返回空列表。只有一个候选时自动选择。有多个时，用 `--device <id>` 指定完整 ID，或用 `--name <name>` 选择已绑定的设备。实际型号以 `info` 的 `model` 字段为准。

Agent 应同时检查退出码为 `0` 和 JSON 中的 `ok: true`，再读取 `data`。失败时读取 `error.code` 和 `error.message`。参数语法错误由命令行解析器通过 stderr 报告。

`status` 返回实测电压 `voltage_v`、电流 `current_a` 和功率 `power_w`，以及设定电压 `set_voltage_v` 和限流 `current_limit_a`。用 `output_enabled` 确认输出开关，`mode: 0` 表示直流模式。

## 控制输出

负责人在 EXE 同目录维护 `mp305-limits.json`，在 `devices` 下为每台电源配置一个条目。部署时应通过文件权限限制修改者，并在更换被测硬件后核对上限。

在 Windows 上，`list` 优先返回以 `usb:` 开头的物理 USB 设备实例 ID。它不随 HID 子接口重新枚举而变化。依赖端口位置的 ID 在更换 USB 口、集线器或主机后可能变化。同一端口上的同型号电源也可能共用该 ID。升级后，请由工位负责人核对设备，并把配置中的 `device_id` 更新为 `list` 返回的完整 ID。

CLI 按实际运行的可执行文件位置查找配置。仓库内调试时可放在 `target/release/`。长期使用时，建议把可执行文件和配置一起放在调试主机的固定目录，例如 `D:\tools\mp305-cli\`，再将该目录加入 `PATH`。这样多个项目可以共用同一套工位配置，`cargo clean` 也不会清除它。真实配置保存在工位本机。

| 字段 | 说明 |
| --- | --- |
| `device_id` | `list` 返回的目标电源 ID。CLI 用它核对电源身份，工位负责人仍需确认实际连接的被测硬件。 |
| `max_voltage_v` | 被测硬件允许的最高电压，使用十进制字符串。 |
| `max_current_a` | 被测硬件允许的最大电流，使用十进制字符串。 |

从旧配置升级时，把原有上限移入 `devices` 下的命名条目，再用 `bind` 确认绑定。尚未绑定的条目使用空的 `device_id`。下面的数值仅演示配置格式。

```json
{
  "devices": {
    "bench-a": {"device_id": "", "max_voltage_v": "12.00", "max_current_a": "0.500"},
    "bench-b": {"device_id": "", "max_voltage_v": "5.00", "max_current_a": "0.200"}
  }
}
```

```powershell
mp305-cli --json list
mp305-cli --json --device '<A 的完整 ID>' bind bench-a
mp305-cli --json --device '<B 的完整 ID>' bind bench-b
mp305-cli --json --name bench-a status
```

`bind <名称>` 只更新对应条目的 `device_id`，保留所有上限。每个设备 ID 只能绑定一个名称。`--name` 可用于 `info`、`status`、`set`、`on` 和 `off`，也可继续通过 `--device` 指定完整 ID。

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

Windows 发布产物位于 `target\release\mp305-cli.exe`。Linux 和 macOS 产物为 `target/release/mp305-cli`。Ubuntu 本地构建需要 `libudev-dev` 和 `pkg-config`。

顶部徽章显示 GitHub Actions 在 `main` 上的 CI 状态。CI 在 Windows、Linux 和 macOS 上执行单元测试、发布构建与版本命令检查。实机 USB 验收单独进行，目前已验证 Windows x64 上 MP305A 的设备枚举、只读查询和缺少限值时的上电拒绝。MP305B 按共用协议实现，实机验收待完成。

协议和验收条件见 [项目需求文档](docs/mp305-cli%20%E9%9C%80%E6%B1%82%E6%96%87%E6%A1%A3.md)。

## 项目资料

- [Agent 调用说明](AGENTS.md)
- [更新日志](CHANGELOG.md)
- [MIT 许可证](LICENSE)

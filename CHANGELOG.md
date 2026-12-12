# 更新日志

## v0.9.3

- 提供 Linux x86_64、macOS Intel 和 Apple 芯片的二进制压缩包。CI 验证原生构建、macOS 产物架构和无设备时的 HID 错误。
- Linux 使用 hidraw，并附带适用于已知 USB ID `28e9:028a` 的 udev 规则。macOS 使用系统 IOKit。

## v0.9.2

- 每个工位支持一台 MP305 电源。保护配置只包含电压和电流上限，移除设备 ID。移除 `--device`、`--name` 和 `bind`，移除 `list`。检测到多台候选电源时返回错误。
- 重新发布 Windows x64、Linux x86_64、macOS Intel 和 Apple 芯片版。各平台压缩包随附示例 `mp305-limits.json`，Linux 包还含 udev 规则。
- 使用 GitHub Actions 自动构建、测试、校验并发布版本标签对应的四个平台产物。

## v0.9.1

- 同一份 `mp305-limits.json` 可在 `devices` 下配置多台命名电源。旧版顶层单设备格式及 `mp305a-limits.json` 文件名已移除。
- 新增 `--device <id> bind <name>` 和 `--name <name>`。换绑只更新目标条目的设备 ID，继续使用该条目的保护上限。
- Windows 优先使用 USB 父设备实例 ID。MP305A 实测同口拔插 ID 保持一致，换口后 ID 变化，需要重新绑定。

## v0.9.0

- 提供 `mp305-cli` USB HID 命令行工具，支持设备枚举、型号和固件查询、电源状态查询、输出设定和开关控制。兼容 MP305A 和 MP305B 的共用协议。
- 支持单台设备自动选择、多台设备通过 `--device` 指定，以及通过 `--json` 返回机器可读结果。
- 设值和上电需通过工位电压及限流校验。写入后短暂轮询设备状态，确认设定值和输出开关。
- 上限配置文件为 `mp305-limits.json`，与可执行文件同目录。MP305A 在新文件缺失时兼容旧文件名。
- 本次发布提供 Windows x64 可执行文件。已用 Windows 和 MP305A 实机验证查询、保护拒绝、设值和输出通断。MP305B 及 Linux、macOS 的 USB 实机验收待完成。
- 添加 MIT 许可证和 Agent 调用说明。

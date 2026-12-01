# mp305-cli

[简体中文](README.md) · **English**

[![CI](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml?query=branch%3Amain)

**A command-line tool for agents working with ISDT MP305A and MP305B bench power supplies.** Run it on the host connected to the power supply over USB HID. Agents can read voltage, current, and output state, set approved DC output values, and verify changes by reading the device state back.

![ISDT MP305A power supply showing the display, dial, and output connectors](docs/mp305a.png)

![Rear connector comparison of the ISDT MP305A and MP305B, with the MP305A on the left](https://www.isdt.co/wp-content/uploads/2025/12/MP305-5.png)

Rear connector comparison from the [official ISDT MP305 product page](https://www.isdt.co/mp305.html).

## Agent quick start

Read [AGENTS.md](AGENTS.md) before operating the power supply. On the Windows host connected to an MP305A or MP305B, run the built executable from the repository root.

```powershell
.\target\release\mp305-cli.exe --json list
.\target\release\mp305-cli.exe --json info
.\target\release\mp305-cli.exe --json status
```

`list` returns matching USB HID candidates, or an empty array when none are found. The CLI selects a single candidate automatically. When multiple candidates are present, use `--device <id>` with the ID from `list`, or `--name <name>` for an existing binding. Confirm the actual model in the `model` field returned by `info`.

Check for exit code `0` and `ok: true` in the JSON response before using `data`. On failure, read `error.code` and `error.message`. Command-line syntax errors are reported on stderr.

`status` reports measured voltage (`voltage_v`), current (`current_a`), and power (`power_w`), alongside the voltage setpoint (`set_voltage_v`) and current limit (`current_limit_a`). Use `output_enabled` to confirm the output state. `mode: 0` means DC mode.

## Control the output

The bench operator maintains `mp305-limits.json` next to the executable. Create one entry per supply under the top-level `devices` object. Restrict write access to authorized operators and check the limits whenever the device under test changes.

On Windows, `list` prefers the physical USB device instance ID, prefixed with `usb:`. This ID survives re-enumeration of the HID child interface. Port-based IDs may change after moving to a different port, hub, or computer, and same-model supplies on the same port can share an ID. After upgrading, the bench operator should confirm the device and update `device_id` to the full ID returned by `list`.

The CLI looks for the file alongside the executable that is actually running. For local development, place it in `target/release/`. For regular bench use, keep the executable and configuration together in a fixed directory on the bench host, such as `D:\tools\mp305-cli\`, and add that directory to `PATH`. This lets multiple projects share the bench configuration and keeps it outside the files removed by `cargo clean`. Keep the actual configuration on the bench host.

| Field | Description |
| --- | --- |
| `device_id` | Power supply ID returned by `list`. The CLI checks this ID. The bench operator must confirm which hardware is attached to the output. |
| `max_voltage_v` | Maximum voltage allowed by the device under test, as a decimal string. |
| `max_current_a` | Maximum current allowed by the device under test, as a decimal string. |

When upgrading, move the existing approved limits into a named entry under `devices`, then run `bind` with the current USB ID. The values below illustrate the format.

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
mp305-cli --json --device '<full ID>' bind bench-a
mp305-cli --json --name bench-a status
```

- `set --voltage <V> --current <A>` updates both setpoints while the output is off. Voltage accepts up to two decimal places and current up to three.
- `bind <name>` requires an explicit `--device <id>` from `list` and an existing named entry. Use `--name <name>` to select the bound device in subsequent commands. An empty `device_id` is an unbound entry. Each ID can be assigned to one name, and binding preserves both limits.
- `on` enables output using the current setpoints. The supply must be in DC mode, and the setpoints must be within the limits in a valid configuration.
- `off` disables DC output and works without a limits file. Use the front panel in other modes.

After a write, the CLI reads back the setpoints and output state. If output is already in the requested state, `on` or `off` can return the existing state without writing. Follow the front-panel prompt to resume local operation after remote control.

Agents may write only when the user authorizes hardware operation. Use voltage and current values specified by the user or an approved test configuration. If the CLI returns `state_unknown` or `verification_failed`, stop further writes and confirm the actual state on the front panel. On `state_changed`, read the current setpoints and output state before deciding how to proceed.

## Build and CI

```text
cargo test --locked
cargo build --release --locked
```

The Windows executable is `target\release\mp305-cli.exe`. On Linux and macOS, the binary is `target/release/mp305-cli`. Local builds on Ubuntu require `libudev-dev` and `pkg-config`.

The badge shows the GitHub Actions status for `main`. CI runs unit tests, builds the release binary, and checks the version command on Windows, Linux, and macOS. USB hardware verification to date covers device enumeration, read-only queries, and rejection of output enablement without a limits file on an MP305A connected to Windows x64. MP305B support uses the shared protocol and awaits hardware verification.

## Project resources

- [Agent instructions (Chinese)](AGENTS.md)
- [Protocol and acceptance criteria (Chinese)](docs/mp305-cli%20%E9%9C%80%E6%B1%82%E6%96%87%E6%A1%A3.md)
- [Changelog (Chinese)](CHANGELOG.md)
- [MIT License](LICENSE)

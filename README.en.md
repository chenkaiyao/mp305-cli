# mp305-cli

[简体中文](README.md) · **English**

[![CI](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/chenkaiyao/mp305-cli/actions/workflows/ci.yml?query=branch%3Amain)

**A command-line tool for agents working with ISDT MP305A and MP305B bench power supplies.** Run it on the host connected to the power supply over USB HID. Agents can read voltage, current, and output state, set approved DC output values, and verify changes by reading the device state back.

![ISDT MP305A power supply showing the display, dial, and output connectors](docs/mp305a.png)

![Rear connector comparison of the ISDT MP305A and MP305B, with the MP305A on the left](https://www.isdt.co/wp-content/uploads/2025/12/MP305-5.png)

Rear connector comparison from the [official ISDT MP305 product page](https://www.isdt.co/mp305.html).

## Download and run

Download the archive for your platform and the matching `SHA256SUMS.txt` from [GitHub Releases](https://github.com/chenkaiyao/mp305-cli/releases/latest). The examples use `v0.9.2`.

| Platform | Download |
| --- | --- |
| Windows x64 | `mp305-cli-v0.9.2-windows-x86_64.zip` |
| Linux x86_64 | `mp305-cli-v0.9.2-linux-x86_64.tar.gz` |
| macOS Intel | `mp305-cli-v0.9.2-macos-x86_64.zip` |
| macOS Apple silicon | `mp305-cli-v0.9.2-macos-arm64.zip` |

Run the checksum command for your platform from the download directory. Match the SHA-256 value against the entry for that filename before extracting. Connect one MP305, use `info` to confirm the model, and use `status` to read the state.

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

Ubuntu and Debian require `libudev1` at runtime. If your user cannot access the USB HID device, follow the [Linux USB permissions instructions](#build-and-ci) to install the udev rule shipped in the archive, then reconnect the USB cable.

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

Use the `arm64` archive below on Apple silicon. On an Intel Mac, replace `arm64` in the filename with `x86_64`.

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

Each archive includes an example `mp305-limits.json` next to the executable. The bench operator approves and maintains the actual limits for the hardware under test. See the output control instructions below.

## Agent quick start

Read [AGENTS.md](AGENTS.md) before operating the power supply. Run the built executable from the repository root on the host connected to an MP305A or MP305B. On Windows, use PowerShell.

```powershell
.\target\release\mp305-cli.exe --json info
.\target\release\mp305-cli.exe --json status
```

On Linux and macOS, run the following commands.

```sh
./target/release/mp305-cli --json info
./target/release/mp305-cli --json status
```

The CLI automatically uses the single connected MP305. Use `info` to confirm the model and `status` to read the output state.

Check for exit code `0` and `ok: true` in the JSON response before using `data`. On failure, read `error.code` and `error.message`. Command-line syntax errors are reported on stderr.

`status` reports measured voltage (`voltage_v`), current (`current_a`), and power (`power_w`), alongside the voltage setpoint (`set_voltage_v`) and current limit (`current_limit_a`). Use `output_enabled` to confirm the output state. `mode: 0` means DC mode.

## Control the output

The bench operator maintains `mp305-limits.json` next to the executable. Restrict write access to authorized operators and check the limits whenever the device under test changes.


The CLI looks for the file alongside the executable that is actually running. For local development, place it in `target/release/`. For regular bench use, keep the executable and configuration together in a fixed directory on the bench host, such as `D:\tools\mp305-cli\`, and add that directory to `PATH`. This lets multiple projects share the bench configuration and keeps it outside the files removed by `cargo clean`. Keep the actual configuration on the bench host.

| Field | Description |
| --- | --- |
| `max_voltage_v` | Maximum voltage allowed by the device under test, as a decimal string. |
| `max_current_a` | Maximum current allowed by the device under test, as a decimal string. |


```json
{
  "max_voltage_v": "12.00",
  "max_current_a": "0.500"
}
```

- `set --voltage <V> --current <A>` updates both setpoints while the output is off. Voltage accepts up to two decimal places and current up to three.
- `on` enables output using the current setpoints. The supply must be in DC mode, and the setpoints must be within the limits in a valid configuration.
- `off` disables DC output and works without a limits file. Use the front panel in other modes.

After a write, the CLI reads back the setpoints and output state. If output is already in the requested state, `on` or `off` can return the existing state without writing. Follow the front-panel prompt to resume local operation after remote control.

Agents may write only when the user authorizes hardware operation. Use voltage and current values specified by the user or an approved test configuration. If the CLI returns `state_unknown` or `verification_failed`, stop further writes and confirm the actual state on the front panel. On `state_changed`, read the current setpoints and output state before deciding how to proceed.

## Build and CI

```text
cargo test --locked
cargo build --release --locked
```

Linux uses the hidraw backend. On Ubuntu and Debian, install the build dependencies first.

```sh
sudo apt install build-essential libudev-dev pkg-config
```

On Linux desktops using systemd-udev and logind, an administrator can install the supplied rule to grant the active local session access to the hidraw device with USB ID `28e9:028a`.

```sh
sudo install -m 0644 contrib/70-mp305.rules /etc/udev/rules.d/70-mp305.rules
sudo udevadm control --reload-rules
```

Reconnect the USB cable and run the query as a regular user. For a headless bench, an administrator can grant access to a dedicated group with a device-specific udev rule. If the device has a different USB ID, have the administrator verify its VID/PID and configure a matching rule.

macOS uses the system IOKit framework. Install Rust and the Xcode Command Line Tools (`xcode-select --install`) to build. If macOS asks to allow the USB accessory, unlock the Mac and approve the connection. If opening the device fails, close WebLink and any other HID client that may have it open.

Build with the native Rust toolchain on each Mac to produce an `x86_64` binary on Intel or an `arm64` binary on Apple silicon. CI builds and tests both architectures and checks the resulting binaries.

The badge shows the GitHub Actions status for `main`. CI runs unit tests, builds the release binary, and checks the version command on Windows, Linux, and macOS. On Linux and macOS it also checks the JSON error when no power supply is connected. Hardware verification to date covers device enumeration, read-only queries, and rejection of output enablement without a limits file on an MP305A connected to Windows x64. Linux, macOS, and MP305B still await hardware verification.

## Project resources

- [Agent instructions (Chinese)](AGENTS.md)
- [Protocol and acceptance criteria (Chinese)](docs/mp305-cli%20%E9%9C%80%E6%B1%82%E6%96%87%E6%A1%A3.md)
- [Changelog (Chinese)](CHANGELOG.md)
- [Release process (Chinese)](RELEASE.md)
- [MIT License](LICENSE)

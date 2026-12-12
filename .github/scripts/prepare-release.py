"""Validate the CI archives and generate GitHub Release metadata."""

import hashlib
import re
import sys
import tarfile
import zipfile
from pathlib import Path


def verify_archive(path, folder, binary, sources):
    expected_files = {f"{folder}/{name}" for name in sources} | {f"{folder}/{binary}"}
    executable = f"{folder}/{binary}"
    if path.name.endswith(".tar.gz"):
        with tarfile.open(path, "r:gz") as archive:
            files = [entry.name for entry in archive.getmembers() if entry.isfile()]
            if len(files) != len(expected_files) or set(files) != expected_files:
                raise ValueError(f"Unexpected files in {path.name}")
            if not archive.getmember(executable).mode & 0o111:
                raise ValueError(f"Missing executable permission in {path.name}")
            for name, source in sources.items():
                with archive.extractfile(f"{folder}/{name}") as member:
                    if member.read().splitlines() != source.read_bytes().splitlines():
                        raise ValueError(f"{name} differs from {source} in {path.name}")
    else:
        with zipfile.ZipFile(path) as archive:
            files = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
            if len(files) != len(expected_files) or set(files) != expected_files:
                raise ValueError(f"Unexpected files in {path.name}")
            if not binary.endswith(".exe") and not archive.getinfo(executable).external_attr & (0o111 << 16):
                raise ValueError(f"Missing executable permission in {path.name}")
            if archive.testzip() is not None:
                raise ValueError(f"Corrupt ZIP entry in {path.name}")
            for name, source in sources.items():
                if archive.read(f"{folder}/{name}").splitlines() != source.read_bytes().splitlines():
                    raise ValueError(f"{name} differs from {source} in {path.name}")


def main(tag, directory):
    platforms = (
        ("Windows x64", "windows-x86_64", ".zip", "mp305-cli.exe"),
        ("Linux x86_64", "linux-x86_64", ".tar.gz", "mp305-cli"),
        ("macOS Intel", "macos-x86_64", ".zip", "mp305-cli"),
        ("macOS Apple 芯片", "macos-arm64", ".zip", "mp305-cli"),
    )
    expected_archives = {
        f"mp305-cli-{tag}-{platform}{extension}"
        for _, platform, extension, _ in platforms
    }
    actual_archives = {path.name for path in directory.iterdir()}
    if actual_archives != expected_archives:
        missing = sorted(expected_archives - actual_archives)
        extra = sorted(actual_archives - expected_archives)
        raise ValueError(f"Unexpected release archive list. Missing: {missing}. Extra: {extra}.")

    entries = []
    checksums = []
    for label, platform, extension, binary in platforms:
        folder = f"mp305-cli-{tag}-{platform}"
        path = directory / f"{folder}{extension}"
        sources = {
            "LICENSE": Path("LICENSE"),
            "mp305-limits.json": Path("contrib/mp305-limits.example.json"),
        }
        if platform == "linux-x86_64":
            sources["contrib/70-mp305.rules"] = Path("contrib/70-mp305.rules")
        verify_archive(path, folder, binary, sources)
        with path.open("rb") as archive:
            digest = hashlib.file_digest(archive, "sha256").hexdigest()
        checksums.append(f"{digest}  {path.name}\n")
        entries.append(f"| {label} | `{path.name}` |")

    changelog = Path("CHANGELOG.md").read_text(encoding="utf-8")
    section = re.search(
        rf"^## {re.escape(tag)}[ \t]*\n(.*?)(?=^## |\Z)", changelog, re.MULTILINE | re.DOTALL
    )
    if section is None or not section[1].strip():
        raise ValueError(f"Missing release notes for {tag} in CHANGELOG.md")

    (directory / "SHA256SUMS.txt").write_text(
        "".join(checksums), encoding="ascii", newline="\n"
    )
    notes = [
        "## 版本变更",
        "",
        section[1].strip(),
        "",
        "## 下载与使用",
        "",
        "| 平台 | 压缩包 |",
        "| --- | --- |",
        *entries,
        "",
        "用 `SHA256SUMS.txt` 校验压缩包。解压后进入对应目录，在 Windows 运行 "
        "`.\\mp305-cli.exe --json info`，在 Linux 和 macOS 运行 `./mp305-cli --json info`。",
        "",
        "每个包的 `mp305-limits.json` 是示例。工位负责人根据被测硬件批准并维护实际限值。"
        "Linux 包还附带 udev 规则。下载与 USB 权限说明见 "
        f"[README](https://github.com/chenkaiyao/mp305-cli/blob/{tag}/README.md#下载与使用)。",
        "",
        "四个平台均通过 CI 单元测试和启动检查。Linux 和 macOS 也通过未连接电源时的 HID 检查。",
        "该版本的实机验证范围见 "
        f"[README](https://github.com/chenkaiyao/mp305-cli/blob/{tag}/README.md#构建与-ci)。",
    ]
    Path("release-notes.md").write_text("\n".join(notes) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))

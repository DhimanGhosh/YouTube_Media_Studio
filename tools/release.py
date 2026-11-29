#!/usr/bin/env python3
"""One entry point for validation and platform-native release builds."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import tarfile
import tempfile
import time
import tomllib
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.request import Request

from youtube_audio_video_downloader.core.network import urlopen

from youtube_audio_video_downloader.config.app_identity import (
    APP_DISPLAY_NAME,
    CLI_COMMAND,
    CLI_UNINSTALL_COMMAND,
    DESKTOP_FILE_ID,
    EXECUTABLE_BASENAME,
    ORGANIZATION_NAME,
    PACKAGE_DISTRIBUTION,
)

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"
LINUX_FFMPEG_ARCHIVE_URL = (
    "https://johnvansickle.com/ffmpeg/old-releases/"
    "ffmpeg-6.0.1-amd64-static.tar.xz"
)
LINUX_FFMPEG_ARCHIVE_SHA256 = (
    "28268bf402f1083833ea269331587f60a242848880073be8016501d864bd07a5"
)
WINDOWS_FFMPEG_ARCHIVE_URL = (
    "https://github.com/GyanD/codexffmpeg/releases/download/8.1.1/"
    "ffmpeg-8.1.1-essentials_build.zip"
)
WINDOWS_FFMPEG_ARCHIVE_SHA256 = (
    "6f58ce889f59c311410f7d2b18895b33c03456463486f3b1ebc93d97a0f54541"
)
# OSXExperts publishes checksums for the extracted binaries, not their ZIPs.
# Source: https://www.osxexperts.net/
MACOS_FFMPEG_DOWNLOADS = (
    ("ffmpeg", "https://www.osxexperts.net/ffmpeg91arm.zip",
     "f3cc9de031a39020b7285a62667b951949a0377483b7cbf708c7126234fda34f"),
    ("ffprobe", "https://www.osxexperts.net/ffprobe91arm.zip",
     "a663dbfafcd144f441834bc4af50077ccb969b635775612e5eddb6574f2caed0"),
)
MACOS_FFMPEG_MAX_BYTES = 128 * 1024 * 1024


@dataclass(frozen=True)
class Target:
    name: str
    status: str
    runner: str
    artifact: str
    note: str


TARGETS = {
    "wheel": Target("wheel", "ready", "any", "wheel + source archive", "CLI/core package"),
    "windows": Target(
        "windows",
        "ready",
        "windows",
        "GUI setup EXE",
        "Per-user GUI installer with optional CLI checkbox",
    ),
    "linux": Target(
        "linux",
        "ready",
        "linux",
        "GUI installer .run",
        "Per-user GUI installer with optional CLI checkbox",
    ),
    "macos": Target(
        "macos",
        "ready",
        "macos-arm64",
        "drag-and-drop DMG",
        "Apple-silicon app bundle DMG; signs and notarizes when configured",
    ),
    "raspi": Target(
        "raspi", "ready", "any", "CLI installer tar.gz", "Installs on Pi OS arm64; no Qt dependency"
    ),
}


def project_version() -> str:
    with (ROOT / "pyproject.toml").open("rb") as handle:
        return str(tomllib.load(handle)["project"]["version"])


def host_target() -> str:
    return {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}.get(
        platform.system(), "unsupported"
    )


def run(command: list[str], *, cwd: Path = ROOT) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def plan(*, json_output: bool = False) -> None:
    payload = {
        "host": host_target(),
        "version": project_version(),
        "targets": [asdict(target) for target in TARGETS.values()],
    }
    if json_output:
        print(json.dumps(payload, indent=2))
        return
    print(f"{APP_DISPLAY_NAME} {payload['version']} (host: {payload['host']})")
    for target in TARGETS.values():
        print(f"  {target.name:8} {target.status:7} {target.runner:11} {target.artifact}")
        if target.status != "ready":
            print(f"           {target.note}")


def list_build_targets() -> None:
    """Print copyable build commands and the host required for every target."""

    print("Available values for build --target:")
    print(f"  {'current':8} {'ready':7} {'this host':11} native {host_target()} desktop package")
    print("           uv run python tools/release.py build --target current")
    for target in TARGETS.values():
        print(f"  {target.name:8} {target.status:7} {target.runner:11} {target.artifact}")
        print(f"           uv run python tools/release.py build --target {target.name}")
        if target.note:
            print(f"           {target.note}")


def check() -> None:
    run(["uv", "run", "--group", "dev", "ruff", "check", "src", "tests", "tools"])
    # Qt Multimedia on Windows can terminate natively after hundreds of prior
    # tests have created and released unrelated Qt objects. Keep its focused
    # lifecycle suite in a fresh process while still running every test.
    run(
        [
            "uv",
            "run",
            "--group",
            "dev",
            "pytest",
            "-q",
            "--ignore=tests/gui/test_media_player.py",
        ]
    )
    run_media_player_tests_batched()


def run_media_player_tests_batched(*, batch_size: int = 1) -> None:
    """Run Qt Multimedia cases in fresh, bounded processes.

    Some headless Qt multimedia backends abort natively after enough player,
    thumbnail, and full-screen lifecycles have accumulated in one process.
    One fresh process per case still executes every collected test while
    completely isolating multimedia backends and worker teardown.
    """

    test_file = "tests/gui/test_media_player.py"
    collected = subprocess.run(
        [
            "uv",
            "run",
            "--group",
            "dev",
            "pytest",
            "--collect-only",
            "-q",
            test_file,
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    node_ids = [
        line.strip()
        for line in collected.stdout.splitlines()
        if line.strip().startswith(f"{test_file}::")
    ]
    if not node_ids:
        raise RuntimeError(f"No tests were collected from {test_file}")
    size = max(1, int(batch_size))
    for start in range(0, len(node_ids), size):
        run(
            [
                "uv",
                "run",
                "--group",
                "dev",
                "pytest",
                "-q",
                *node_ids[start : start + size],
            ]
        )


def _generated_paths(*, include_ide: bool = False) -> list[Path]:
    """Return only known generated paths, deliberately excluding user/runtime data."""
    candidates = [
        ROOT / "build",
        ROOT / "dist",
        ROOT / ".pytest_cache",
        ROOT / ".ruff_cache",
        ROOT / "__pycache__",
    ]
    if include_ide:
        candidates.append(ROOT / ".idea")
    for base in (ROOT / "src", ROOT / "tests", ROOT / "tools"):
        if not base.exists():
            continue
        candidates.extend(base.rglob("__pycache__"))
        candidates.extend(base.rglob("*.egg-info"))
    candidates.extend(ROOT.glob("*.spec"))
    return sorted(set(candidates), key=lambda path: (len(path.parts), str(path)), reverse=True)


def clean_generated(*, dry_run: bool = False, include_ide: bool = False) -> int:
    """Remove build/cache output using a repository-contained allowlist."""
    _preserve_legacy_windows_release_data(dry_run=dry_run)
    root = ROOT.resolve()
    removed = 0
    for path in _generated_paths(include_ide=include_ide):
        if not path.exists() and not path.is_symlink():
            continue
        resolved = path.resolve()
        if resolved == root or root not in resolved.parents:
            raise RuntimeError(f"Refusing to clean path outside the project: {path}")
        relative = path.relative_to(ROOT)
        print(f"{'Would remove' if dry_run else 'Removing'} {relative}")
        if dry_run:
            removed += 1
            continue
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink()
        removed += 1
    print(f"{'Found' if dry_run else 'Removed'} {removed} generated path(s).")
    print("Preserved source, config/input files, .venv, crash reports, and runtime media.")
    return removed


def _preserve_legacy_windows_release_data(*, dry_run: bool) -> None:
    """Move old beside-the-EXE settings out of ``dist`` before cleaning it."""

    if platform.system() != "Windows":
        return
    source = ROOT / "dist" / "YouTubeMediaStudioData"
    if not source.is_dir():
        return
    appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    destination = appdata / ORGANIZATION_NAME / APP_DISPLAY_NAME
    print(
        f"{'Would preserve' if dry_run else 'Preserving'} legacy application data "
        f"from {source.relative_to(ROOT)} to {destination}"
    )
    if dry_run:
        return
    destination.mkdir(parents=True, exist_ok=True)
    for item in source.rglob("*"):
        relative = item.relative_to(source)
        if ".legacy-data-imported" in relative.parts:
            continue
        target = destination / relative
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        if target.exists() and target.stat().st_mtime_ns >= item.stat().st_mtime_ns:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)


def clean_build_outputs() -> None:
    for path in (DIST / "desktop", DIST / "payload", DIST / "installer-output"):
        if path.exists():
            shutil.rmtree(path)
    DIST.mkdir(parents=True, exist_ok=True)


def build_python() -> Path:
    """Build Python artifacts and give the wheel a user-facing version label.

    Wheel filenames require compatibility tags, so the published form is
    ``youtube_media_studio-v<version>-py3-none-any.whl``.  A leading ``v`` is
    valid and normalizes to the same package version in Python packaging tools.
    """

    DIST.mkdir(parents=True, exist_ok=True)
    run(["uv", "run", "--group", "package", "python", "-m", "build", "--outdir", str(DIST)])
    version = project_version()
    distribution = PACKAGE_DISTRIBUTION.replace("-", "_")
    candidates = sorted(
        DIST.glob(f"{distribution}-{version}-*.whl"),
        key=lambda item: item.stat().st_mtime,
    )
    if not candidates:
        raise FileNotFoundError(f"Python build did not create a wheel for version {version}")
    canonical = candidates[-1]
    published = canonical.with_name(
        canonical.name.replace(f"-{version}-", f"-v{version}-", 1)
    )
    if published.exists():
        published.unlink()
    canonical.replace(published)
    return published


def newest_wheel() -> Path:
    wheels = sorted(DIST.glob("*.whl"), key=lambda item: item.stat().st_mtime)
    if not wheels:
        build_python()
        wheels = sorted(DIST.glob("*.whl"), key=lambda item: item.stat().st_mtime)
    return wheels[-1]


def build_raspi() -> Path:
    wheel = newest_wheel()
    version = project_version()
    archive = DIST / f"youtube-media-tools-{version}-raspi-cli.tar.gz"
    with tempfile.TemporaryDirectory() as temporary:
        staging = Path(temporary) / f"youtube-media-tools-{version}-raspi-cli"
        staging.mkdir()
        shutil.copy2(wheel, staging / wheel.name)
        shutil.copy2(ROOT / "README.md", staging / "README.md")
        installer = staging / "install.sh"
        installer.write_text(
            "#!/bin/sh\nset -eu\n"
            "command -v python3 >/dev/null || { echo 'Python 3.11+ is required'; exit 1; }\n"
            'python3 -m venv "${HOME}/.local/share/youtube-media-tools"\n'
            '. "${HOME}/.local/share/youtube-media-tools/bin/activate"\n'
            f"python -m pip install --upgrade pip ./{wheel.name}\n"
            'mkdir -p "${HOME}/.local/bin"\n'
            f'cp ./uninstall.sh "${{HOME}}/.local/bin/{CLI_UNINSTALL_COMMAND}"\n'
            f'chmod 755 "${{HOME}}/.local/bin/{CLI_UNINSTALL_COMMAND}"\n'
            "echo 'Installed. Add ~/.local/share/youtube-media-tools/bin and ~/.local/bin to PATH.'\n",
            encoding="utf-8",
            newline="\n",
        )
        installer.chmod(0o755)
        uninstaller = staging / "uninstall.sh"
        uninstaller.write_text(
            "#!/bin/sh\nset -eu\n"
            'install_root="${HOME}/.local/share/youtube-media-tools"\n'
            'case "${install_root}" in "${HOME}/.local/share/youtube-media-tools") ;; '
            "*) echo 'Refusing unsafe uninstall path' >&2; exit 1 ;; esac\n"
            'rm -rf -- "${install_root}"\n'
            f'rm -f -- "${{HOME}}/.local/bin/{CLI_UNINSTALL_COMMAND}"\n'
            f"echo '{APP_DISPLAY_NAME} CLI was removed.'\n",
            encoding="utf-8",
            newline="\n",
        )
        uninstaller.chmod(0o755)
        with tarfile.open(archive, "w:gz") as bundle:
            bundle.add(staging, arcname=staging.name)
    print(f"Created {archive}")
    return archive


def desktop_icon_for_target(target: str) -> Path:
    """Return the native icon source used by a desktop release target."""

    names = {
        "windows": "youtube_media_studio.ico",
        "macos": "youtube_media_studio.icns",
        "linux": "youtube_media_studio_512.png",
    }
    try:
        icon = ASSETS / names[target]
    except KeyError as exc:
        raise ValueError(f"No desktop icon is defined for {target}") from exc
    if not icon.is_file():
        raise FileNotFoundError(f"Missing desktop icon: {icon}")
    return icon


def build_desktop(target: str) -> Path:
    if target != host_target():
        raise SystemExit(
            f"{target} is a native build. Run it on a {target} runner or use 'all' to dispatch CI."
        )
    if target == "macos" and platform.machine().lower() not in {"arm64", "aarch64"}:
        raise SystemExit(
            "Intel macOS builds are not supported. Build the macOS installer on Apple silicon."
        )
    clean_build_outputs()
    build_root = ROOT / "build"
    work_path = build_root / f"pyinstaller-{target}-{os.getpid()}-{time.time_ns()}"
    spec_path = build_root / "specs"
    work_path.mkdir(parents=True, exist_ok=True)
    spec_path.mkdir(parents=True, exist_ok=True)
    runtime_tools = prepare_runtime_tools(target)
    icon_path = desktop_icon_for_target(target)
    payload = DIST / "payload"
    gui_output = payload / "gui"
    cli_output = payload / "cli"
    uninstaller_output = payload / "uninstaller"
    installer_output = DIST / "installer-output"

    def frozen_command(
        *, name: str, entry: str, output: Path, windowed: bool, onefile: bool
    ) -> list[str]:
        command = [
            "uv",
            "run",
            "--extra",
            "gui",
            "--group",
            "package",
            "pyinstaller",
            "--noconfirm",
            "--clean",
            "--windowed" if windowed else "--console",
            "--onefile" if onefile else "--onedir",
            "--name",
            name,
            entry,
            "--distpath",
            str(output),
            "--workpath",
            str(work_path / name),
            "--specpath",
            str(spec_path),
        ]
        if target in {"windows", "macos"}:
            command.extend(["--icon", str(icon_path)])
        for binary in runtime_tools:
            command.extend(["--add-binary", f"{binary}{os.pathsep}runtime-tools"])
        command.extend(
            [
                "--collect-all",
                "yt_dlp_ejs",
                "--collect-data",
                "certifi",
                "--copy-metadata",
                PACKAGE_DISTRIBUTION,
                "--add-data",
                f"{ROOT / 'THIRD_PARTY_NOTICES.md'}{os.pathsep}.",
                "--add-data",
                f"{ASSETS}{os.pathsep}assets",
            ]
        )
        return command

    run(
        frozen_command(
            name=EXECUTABLE_BASENAME,
            entry="run_app.py",
            output=gui_output,
            windowed=True,
            onefile=False,
        )
    )
    run(
        frozen_command(
            name=CLI_COMMAND,
            entry="run_app.py",
            output=cli_output,
            windowed=False,
            onefile=True,
        )
    )

    (payload / "version.txt").write_text(project_version() + "\n", encoding="utf-8")
    cli_executable = cli_output / (f"{CLI_COMMAND}.exe" if target == "windows" else CLI_COMMAND)
    verify_packaged_application(cli_executable)

    version = project_version()
    machine = platform.machine().lower()
    if target == "macos":
        app_bundle = gui_output / f"{EXECUTABLE_BASENAME}.app"
        artifact = DIST / f"{PACKAGE_DISTRIBUTION}-{version}-macos-{machine}-installer.dmg"
        if artifact.exists():
            artifact.unlink()
        verify_packaged_application(app_bundle / "Contents" / "MacOS" / EXECUTABLE_BASENAME)
        notarized = sign_and_notarize_macos_app(app_bundle, work_path)
        create_macos_drag_drop_dmg(app_bundle, artifact)
        if notarized:
            sign_and_notarize_macos_dmg(artifact)
        shutil.rmtree(payload)
        print(f"Created {artifact}")
        return artifact

    if target == "windows":
        artifact = DIST / f"{EXECUTABLE_BASENAME}-{version}-windows-{machine}-Setup.exe"
        gui_bundle = gui_output / EXECUTABLE_BASENAME
        verify_windows_gui_bundle(gui_bundle)
        verify_packaged_application(gui_bundle / f"{EXECUTABLE_BASENAME}.exe")
        build_windows_nsis_installer(
            gui_bundle,
            cli_executable,
            icon_path,
            artifact,
            version,
        )
        verify_nsis_installer(artifact)
        shutil.rmtree(payload)
        print(f"Created {artifact}")
        return artifact

    uninstaller_name = (
        f"Uninstall {APP_DISPLAY_NAME}" if target == "windows" else f"{CLI_COMMAND}-uninstaller"
    )
    uninstaller_command = [
        "uv",
        "run",
        "--extra",
        "gui",
        "--group",
        "package",
        "pyinstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onefile",
        "--name",
        uninstaller_name,
        "tools/desktop_installer.py",
        "--distpath",
        str(uninstaller_output),
        "--workpath",
        str(work_path / "uninstaller"),
        "--specpath",
        str(spec_path),
    ]
    if target == "windows":
        uninstaller_command.extend(["--icon", str(icon_path)])
    run(uninstaller_command)

    if target == "linux":
        app_dir = gui_output / EXECUTABLE_BASENAME
        shutil.copy2(
            ASSETS / "youtube_media_studio_512.png",
            app_dir / f"{DESKTOP_FILE_ID}.png",
        )

    installer_command = [
        "uv",
        "run",
        "--extra",
        "gui",
        "--group",
        "package",
        "pyinstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onefile",
        "--name",
        f"{EXECUTABLE_BASENAME}-Setup",
        "tools/desktop_installer.py",
        "--distpath",
        str(installer_output),
        "--workpath",
        str(work_path / "installer"),
        "--specpath",
        str(spec_path),
    ]
    installer_command.extend(["--add-data", f"{payload}{os.pathsep}payload"])
    if target == "windows":
        installer_command.extend(["--icon", str(icon_path)])
    run(installer_command)

    if target == "windows":
        built = installer_output / f"{EXECUTABLE_BASENAME}-Setup.exe"
        artifact = DIST / f"{EXECUTABLE_BASENAME}-{version}-windows-{machine}-Setup.exe"
        if artifact.exists():
            artifact.unlink()
        built.replace(artifact)
        verify_packaged_installer(artifact)
    elif target == "linux":
        built = installer_output / f"{EXECUTABLE_BASENAME}-Setup"
        artifact = DIST / f"{PACKAGE_DISTRIBUTION}-{version}-linux-{machine}-installer.run"
        if artifact.exists():
            artifact.unlink()
        built.replace(artifact)
        artifact.chmod(artifact.stat().st_mode | 0o111)
        verify_packaged_installer(artifact)
    shutil.rmtree(payload)
    shutil.rmtree(installer_output)
    print(f"Created {artifact}")
    return artifact


def build_windows_nsis_installer(
    gui_bundle: Path,
    cli_executable: Path,
    icon_path: Path,
    artifact: Path,
    version: str,
) -> None:
    """Compile the native per-user Windows installer with NSIS Modern UI."""

    script = ROOT / "installers" / "windows" / "installer.nsi"
    makensis = shutil.which("makensis")
    if not makensis:
        candidates = (
            Path(os.environ.get("PROGRAMFILES(X86)", "")) / "NSIS" / "makensis.exe",
            Path(os.environ.get("PROGRAMFILES", "")) / "NSIS" / "makensis.exe",
        )
        makensis = next((str(path) for path in candidates if path.is_file()), "")
    if not makensis:
        raise RuntimeError("NSIS makensis was not found. Install NSIS before building Windows.")
    if artifact.exists():
        artifact.unlink()
    run(
        [
            makensis,
            f"/DVERSION={version}",
            f"/DGUI_PAYLOAD_DIR={gui_bundle.resolve()}",
            f"/DGUI_BUNDLE_EXE={EXECUTABLE_BASENAME}.exe",
            f"/DCLI_PAYLOAD={cli_executable.resolve()}",
            f"/DAPP_ICON={icon_path.resolve()}",
            f"/DOUTPUT_FILE={artifact.resolve()}",
            str(script),
        ],
        cwd=script.parent,
    )


def verify_windows_gui_bundle(gui_bundle: Path) -> None:
    """Require the self-contained onedir runtime before compiling its installer."""

    executable = gui_bundle / f"{EXECUTABLE_BASENAME}.exe"
    python_dlls = list(gui_bundle.rglob("python3*.dll"))
    runtime_dlls = list(gui_bundle.rglob("VCRUNTIME140*.dll"))
    if not executable.is_file() or not python_dlls or not runtime_dlls:
        raise RuntimeError(
            "Windows GUI bundle is incomplete: expected the application executable, "
            "Python runtime DLL, and Visual C++ runtime DLLs"
        )


def verify_nsis_installer(installer: Path) -> None:
    """Perform a non-interactive structural smoke check on the NSIS executable."""

    if not installer.is_file() or installer.stat().st_size < 64 * 1024:
        raise RuntimeError(f"NSIS did not create a usable installer: {installer}")
    with installer.open("rb") as executable:
        header = executable.read(2)
    if header != b"MZ":
        raise RuntimeError(f"Windows installer is not a PE executable: {installer}")


def create_macos_drag_drop_dmg(app_bundle: Path, artifact: Path) -> None:
    """Create a Finder-friendly DMG containing the app and an Applications alias."""

    if not app_bundle.is_dir():
        raise RuntimeError(f"macOS app bundle was not found: {app_bundle}")
    with tempfile.TemporaryDirectory() as temporary:
        staging = Path(temporary) / APP_DISPLAY_NAME
        staging.mkdir()
        shutil.copytree(app_bundle, staging / app_bundle.name, symlinks=True)
        (staging / "Applications").symlink_to("/Applications", target_is_directory=True)
        run(
            [
                "hdiutil",
                "create",
                "-volname",
                APP_DISPLAY_NAME,
                "-srcfolder",
                str(staging),
                "-ov",
                "-format",
                "UDZO",
                str(artifact),
            ]
        )


def sign_and_notarize_macos_app(app_bundle: Path, work_path: Path) -> bool:
    """Sign and notarize a macOS app bundle when release credentials are configured."""

    identity = os.environ.get("MACOS_CODESIGN_IDENTITY", "").strip()
    if not identity:
        print("Skipping macOS signing: MACOS_CODESIGN_IDENTITY is not set.")
        return False
    run(
        [
            "codesign",
            "--force",
            "--deep",
            "--options",
            "runtime",
            "--timestamp",
            "--sign",
            identity,
            str(app_bundle),
        ]
    )
    run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", str(app_bundle)])
    if not macos_notarization_configured():
        missing = ", ".join(missing_macos_notarization_variables())
        raise RuntimeError(
            "MACOS_CODESIGN_IDENTITY is set, but Apple notarization credentials are missing: "
            + missing
        )
    archive = work_path / f"{app_bundle.name}.zip"
    if archive.exists():
        archive.unlink()
    run(
        [
            "ditto",
            "-c",
            "-k",
            "--keepParent",
            str(app_bundle),
            str(archive),
        ],
        cwd=app_bundle.parent,
    )
    notarize_macos_artifact(archive)
    run(["xcrun", "stapler", "staple", str(app_bundle)])
    run(["xcrun", "stapler", "validate", str(app_bundle)])
    return True


def sign_and_notarize_macos_dmg(artifact: Path) -> None:
    """Sign, notarize, and staple a macOS DMG."""

    identity = os.environ["MACOS_CODESIGN_IDENTITY"].strip()
    run(
        [
            "codesign",
            "--force",
            "--timestamp",
            "--sign",
            identity,
            str(artifact),
        ]
    )
    run(["codesign", "--verify", "--verbose=2", str(artifact)])
    notarize_macos_artifact(artifact)
    run(["xcrun", "stapler", "staple", str(artifact)])
    run(["xcrun", "stapler", "validate", str(artifact)])


def macos_notarization_configured() -> bool:
    """Return whether all Apple notarization environment variables are present."""

    return not missing_macos_notarization_variables()


def missing_macos_notarization_variables() -> list[str]:
    """Return Apple notarization environment variable names that are not configured."""

    required = (
        "APPLE_ID",
        "APPLE_TEAM_ID",
        "APPLE_APP_SPECIFIC_PASSWORD",
    )
    return [name for name in required if not os.environ.get(name, "").strip()]


def notarize_macos_artifact(artifact: Path) -> None:
    """Submit a signed macOS artifact to Apple's notary service and wait for approval."""

    run(
        [
            "xcrun",
            "notarytool",
            "submit",
            str(artifact),
            "--apple-id",
            os.environ["APPLE_ID"],
            "--team-id",
            os.environ["APPLE_TEAM_ID"],
            "--password",
            os.environ["APPLE_APP_SPECIFIC_PASSWORD"],
            "--wait",
        ]
    )


def prepare_runtime_tools(target: str) -> list[Path]:
    """Fetch pinned FFmpeg/FFprobe and the installed Deno binary for packaging."""

    staging = ROOT / "build" / "runtime-tools" / target
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    if target == "linux":
        ffmpeg, ffprobe = _download_pinned_linux_ffmpeg(staging)
    elif target == "windows":
        ffmpeg, ffprobe = _download_pinned_windows_ffmpeg(staging)
    elif target == "macos":
        ffmpeg, ffprobe = _download_pinned_macos_ffmpeg(staging)
    else:
        raise ValueError(f"Unsupported desktop runtime target: {target}")
    script = (
        "import json\n"
        "import deno\n"
        "print('RUNTIME_TOOLS_JSON=' + json.dumps({"
        f"'ffmpeg': {str(ffmpeg)!r}, 'ffprobe': {str(ffprobe)!r}, "
        "'deno': str(deno.find_deno_bin())}))\n"
    )
    command = [
        "uv",
        "run",
        "--extra",
        "gui",
        "--group",
        "package",
        "python",
        "-c",
        script,
    ]
    print("+", " ".join(command[:-1]), "<runtime discovery>", flush=True)
    runtime_environment = os.environ.copy()
    runtime_environment["PYTHONIOENCODING"] = "utf-8"
    completed = subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=runtime_environment,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "Could not fetch packaging runtime tools:\n" + (completed.stderr or completed.stdout)
        )
    marker = next(
        (
            line.removeprefix("RUNTIME_TOOLS_JSON=")
            for line in completed.stdout.splitlines()
            if line.startswith("RUNTIME_TOOLS_JSON=")
        ),
        "",
    )
    if not marker:
        raise RuntimeError(f"Could not discover packaging runtime tools:\n{completed.stdout}")
    discovered = json.loads(marker)
    expected_names = {
        "ffmpeg": "ffmpeg.exe" if target == "windows" else "ffmpeg",
        "ffprobe": "ffprobe.exe" if target == "windows" else "ffprobe",
        "deno": "deno.exe" if target == "windows" else "deno",
    }
    packaged: list[Path] = []
    for tool, output_name in expected_names.items():
        source = Path(discovered[tool])
        if not source.is_file():
            raise RuntimeError(f"Required packaging tool was not found: {source}")
        destination = staging / output_name
        if source.resolve() != destination.resolve():
            shutil.copy2(source, destination)
        destination.chmod(destination.stat().st_mode | 0o111)
        packaged.append(destination)
    _verify_runtime_tools(packaged)
    return packaged


def _download_pinned_linux_ffmpeg(staging: Path) -> tuple[Path, Path]:
    """Download and safely extract the checksum-pinned static Linux runtimes."""

    machine = platform.machine().casefold()
    if machine not in {"amd64", "x86_64"}:
        raise RuntimeError(
            f"The pinned Linux FFmpeg runtime supports x86_64 only, not {machine or 'unknown'}"
        )
    archive = staging / "ffmpeg-6.0.1-amd64-static.tar.xz"
    request = Request(
        LINUX_FFMPEG_ARCHIVE_URL,
        headers={"User-Agent": "YouTube-Media-Studio release builder"},
    )
    destinations = (staging / "ffmpeg", staging / "ffprobe")
    try:
        digest = hashlib.sha256()
        with urlopen(request, timeout=120) as response, archive.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                digest.update(chunk)
        if digest.hexdigest() != LINUX_FFMPEG_ARCHIVE_SHA256:
            raise RuntimeError("Pinned Linux FFmpeg archive failed SHA-256 verification")

        with tarfile.open(archive, "r:xz") as bundle:
            for name, destination in zip(("ffmpeg", "ffprobe"), destinations):
                member = next(
                    (
                        candidate
                        for candidate in bundle.getmembers()
                        if candidate.isfile() and Path(candidate.name).name == name
                    ),
                    None,
                )
                if member is None:
                    raise RuntimeError(f"Pinned Linux FFmpeg archive is missing {name}")
                source = bundle.extractfile(member)
                if source is None:
                    raise RuntimeError(f"Could not read {name} from Linux FFmpeg archive")
                with source, destination.open("wb") as output:
                    shutil.copyfileobj(source, output)
                destination.chmod(destination.stat().st_mode | 0o111)
    except Exception:
        for destination in destinations:
            destination.unlink(missing_ok=True)
        raise
    finally:
        archive.unlink(missing_ok=True)
    return destinations


def _download_pinned_windows_ffmpeg(staging: Path) -> tuple[Path, Path]:
    """Download and safely extract checksum-pinned Windows media runtimes."""

    machine = platform.machine().casefold()
    if machine not in {"amd64", "x86_64"}:
        raise RuntimeError(
            "The pinned Windows FFmpeg runtime supports x86_64 only, "
            f"not {machine or 'unknown'}"
        )
    archive = staging / "ffmpeg-8.1.1-essentials_build.zip"
    request = Request(
        WINDOWS_FFMPEG_ARCHIVE_URL,
        headers={"User-Agent": "YouTube-Media-Studio release builder"},
    )
    destinations = (staging / "ffmpeg.exe", staging / "ffprobe.exe")
    try:
        digest = hashlib.sha256()
        with urlopen(request, timeout=120) as response, archive.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                digest.update(chunk)
        if digest.hexdigest() != WINDOWS_FFMPEG_ARCHIVE_SHA256:
            raise RuntimeError("Pinned Windows FFmpeg archive failed SHA-256 verification")

        with zipfile.ZipFile(archive) as bundle:
            members = bundle.namelist()
            for name, destination in zip(("ffmpeg.exe", "ffprobe.exe"), destinations):
                member = next(
                    (candidate for candidate in members if Path(candidate).name == name),
                    None,
                )
                if member is None:
                    raise RuntimeError(f"Pinned Windows FFmpeg archive is missing {name}")
                with bundle.open(member) as source, destination.open("wb") as output:
                    shutil.copyfileobj(source, output)
                destination.chmod(destination.stat().st_mode | 0o111)
    except Exception:
        for destination in destinations:
            destination.unlink(missing_ok=True)
        raise
    finally:
        archive.unlink(missing_ok=True)
    return destinations


def _download_pinned_macos_ffmpeg(staging: Path) -> tuple[Path, Path]:
    """Download static Apple Silicon runtimes and verify their published hashes."""

    machine = platform.machine().casefold()
    if machine not in {"arm64", "aarch64"}:
        raise RuntimeError(
            "The pinned macOS FFmpeg runtime supports arm64 only, "
            f"not {machine or 'unknown'}"
        )
    destinations = (staging / "ffmpeg", staging / "ffprobe")
    archives = [staging / f"{name}.zip" for name, _, _ in MACOS_FFMPEG_DOWNLOADS]
    try:
        for (name, url, expected_hash), archive, destination in zip(
            MACOS_FFMPEG_DOWNLOADS, archives, destinations
        ):
            request = Request(url, headers={"User-Agent": "YouTube-Media-Studio release builder"})
            with urlopen(request, timeout=120) as response, archive.open("wb") as output:
                downloaded = 0
                while chunk := response.read(1024 * 1024):
                    downloaded += len(chunk)
                    if downloaded > MACOS_FFMPEG_MAX_BYTES:
                        raise RuntimeError(f"Pinned macOS {name} archive exceeds size limit")
                    output.write(chunk)
            with zipfile.ZipFile(archive) as bundle:
                member = next(
                    (item for item in bundle.infolist()
                     if not item.is_dir() and Path(item.filename).name == name),
                    None,
                )
                if member is None:
                    raise RuntimeError(f"Pinned macOS FFmpeg archive is missing {name}")
                if member.file_size > MACOS_FFMPEG_MAX_BYTES:
                    raise RuntimeError(f"Pinned macOS {name} binary exceeds size limit")
                digest = hashlib.sha256()
                with bundle.open(member) as source, destination.open("wb") as output:
                    while chunk := source.read(1024 * 1024):
                        output.write(chunk)
                        digest.update(chunk)
                if digest.hexdigest() != expected_hash:
                    raise RuntimeError(f"Pinned macOS {name} failed SHA-256 verification")
                destination.chmod(destination.stat().st_mode | 0o111)
    except Exception:
        for destination in destinations:
            destination.unlink(missing_ok=True)
        raise
    finally:
        for archive in archives:
            archive.unlink(missing_ok=True)
    return destinations


def _verify_runtime_tools(tools: list[Path]) -> None:
    for binary in tools:
        version_flag = "--version" if binary.stem == "deno" else "-version"
        completed = subprocess.run(
            [str(binary), version_flag],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if completed.returncode != 0:
            raise RuntimeError(
                f"Bundled runtime check failed for {binary.name}: "
                f"{completed.stderr or completed.stdout}"
            )

    ffmpeg = next(binary for binary in tools if binary.stem == "ffmpeg")
    ffprobe = next(binary for binary in tools if binary.stem == "ffprobe")
    with tempfile.TemporaryDirectory() as temporary:
        sample = Path(temporary) / "runtime-smoke.wav"
        render = subprocess.run(
            [
                str(ffmpeg),
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "anullsrc=r=8000:cl=mono",
                "-t",
                "0.05",
                "-c:a",
                "pcm_s16le",
                str(sample),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        probe = subprocess.run(
            [
                str(ffprobe),
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(sample),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if render.returncode != 0 or probe.returncode != 0 or not probe.stdout.strip():
            detail = render.stderr or probe.stderr or "no duration returned"
            raise RuntimeError(f"Bundled FFmpeg media smoke check failed: {detail}")


def verify_packaged_application(executable: Path) -> None:
    """Run the frozen artifact's doctor command with external tools removed from PATH."""

    if not executable.is_file():
        raise RuntimeError(f"Packaged executable was not found: {executable}")
    environment = os.environ.copy()
    if os.name == "nt":
        system_root = environment.get("SystemRoot", r"C:\Windows")
        environment["PATH"] = os.pathsep.join([str(Path(system_root) / "System32"), system_root])
    else:
        environment["PATH"] = "/usr/bin:/bin"
    completed = subprocess.run(
        [str(executable), "doctor"],
        check=False,
        env=environment,
        timeout=120,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "The packaged application could not find its bundled FFmpeg, FFprobe, and Deno."
        )


def verify_packaged_installer(installer: Path) -> None:
    """Verify that a frozen installer can extract and locate both payloads."""

    completed = subprocess.run(
        [str(installer), "--check"],
        check=False,
        capture_output=True,
        text=True,
        timeout=180,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "The packaged installer failed its embedded-payload check:\n"
            + (completed.stderr or completed.stdout)
        )


def write_manifest() -> None:
    generated = {"build-manifest.json", "SHA256SUMS.txt"}
    artifacts = [path for path in DIST.iterdir() if path.is_file() and path.name not in generated]
    manifest = {
        "project": PACKAGE_DISTRIBUTION,
        "version": project_version(),
        "host": {"os": platform.system(), "architecture": platform.machine()},
        "artifacts": [],
    }
    for path in sorted(artifacts):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest["artifacts"].append(
            {"file": path.name, "sha256": digest, "bytes": path.stat().st_size}
        )
    (DIST / "build-manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    checksum_files = sorted(
        path for path in DIST.iterdir() if path.is_file() and path.name != "SHA256SUMS.txt"
    )
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}" for path in checksum_files
    ]
    (DIST / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def dispatch(ref: str) -> None:
    if not (ROOT / ".git").exists():
        raise SystemExit("CI dispatch requires a Git checkout. This folder has no .git directory.")
    if shutil.which("gh") is None:
        raise SystemExit("GitHub CLI (gh) is required to dispatch platform-native builders.")
    run(["gh", "workflow", "run", "cross-platform-build.yml", "--ref", ref])
    print("Build dispatched. Use 'gh run watch' and 'gh run download --dir dist/releases'.")


def build_target(target: str) -> None:
    if target == "wheel":
        build_python()
    elif target == "raspi":
        build_raspi()
    elif target == "current":
        current = host_target()
        if current == "unsupported":
            raise SystemExit("This host cannot produce a desktop package.")
        build_desktop(current)
    else:
        build_desktop(target)
    write_manifest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    plan_parser = subparsers.add_parser("plan", help="show the support/build matrix")
    plan_parser.add_argument("--json", action="store_true")
    subparsers.add_parser("check", help="run lint and tests")
    clean_parser = subparsers.add_parser("clean", help="remove generated build and cache files")
    clean_parser.add_argument("--dry-run", action="store_true", help="show without deleting")
    clean_parser.add_argument(
        "--include-ide", action="store_true", help="also remove the optional .idea folder"
    )
    build_parser = subparsers.add_parser("build", help="build one target")
    build_selection = build_parser.add_mutually_exclusive_group(required=True)
    build_selection.add_argument(
        "--target", choices=["current", *TARGETS], help="platform/package to build"
    )
    build_selection.add_argument(
        "--list-targets",
        action="store_true",
        help="show every target, required host, artifact, and copyable command",
    )
    all_parser = subparsers.add_parser("all", help="validate and dispatch every native build")
    all_parser.add_argument("--ref", default="HEAD", help="pushed Git ref for CI")
    all_parser.add_argument(
        "--local-only",
        action="store_true",
        help="build host-independent and current-host artifacts only",
    )
    return parser.parse_args()


def main() -> int:
    os.chdir(ROOT)
    args = parse_args()
    if args.command == "plan":
        plan(json_output=args.json)
    elif args.command == "check":
        check()
    elif args.command == "clean":
        clean_generated(dry_run=args.dry_run, include_ide=args.include_ide)
    elif args.command == "build":
        if args.list_targets:
            list_build_targets()
        else:
            build_target(args.target)
    else:
        plan()
        check()
        build_python()
        build_raspi()
        build_desktop(host_target())
        write_manifest()
        if not args.local_only:
            dispatch(args.ref)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

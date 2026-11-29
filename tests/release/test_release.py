from __future__ import annotations

import importlib.util
import hashlib
import io
import json
import os
import sys
import tarfile
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "tools" / "release.py"
SPEC = importlib.util.spec_from_file_location("release_tool", SCRIPT)
assert SPEC and SPEC.loader
release_tool = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = release_tool
SPEC.loader.exec_module(release_tool)


def test_every_requested_platform_has_an_explicit_capability() -> None:
    assert set(release_tool.TARGETS) == {"wheel", "windows", "linux", "macos", "raspi"}
    assert release_tool.TARGETS["raspi"].artifact == "CLI installer tar.gz"
    assert release_tool.TARGETS["windows"].artifact == "GUI setup EXE"
    assert release_tool.TARGETS["linux"].artifact == "GUI installer .run"
    assert release_tool.TARGETS["macos"].artifact == "drag-and-drop DMG"


def test_plan_json_is_machine_readable(capsys) -> None:
    release_tool.plan(json_output=True)
    payload = json.loads(capsys.readouterr().out)
    assert payload["version"] == release_tool.project_version()
    assert len(payload["targets"]) == 5


def test_build_target_listing_prints_every_copyable_target_command(capsys) -> None:
    release_tool.list_build_targets()
    output = capsys.readouterr().out
    assert "Available values for build --target:" in output
    assert "--target current" in output
    for target in release_tool.TARGETS:
        assert f"--target {target}" in output


def test_host_target_is_known() -> None:
    assert release_tool.host_target() in {"windows", "linux", "macos", "unsupported"}


def test_media_player_release_tests_run_every_collected_case_in_small_batches(
    monkeypatch,
) -> None:
    collected = "\n".join(
        f"tests/gui/test_media_player.py::MediaPlayerPageTest::test_{index}"
        for index in range(23)
    )
    monkeypatch.setattr(
        release_tool.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(stdout=collected),
    )
    commands: list[list[str]] = []
    monkeypatch.setattr(release_tool, "run", lambda command: commands.append(command))

    release_tool.run_media_player_tests_batched(batch_size=10)

    assert [len(command) - 6 for command in commands] == [10, 10, 3]
    executed = [node_id for command in commands for node_id in command[6:]]
    assert executed == collected.splitlines()

    commands.clear()
    release_tool.run_media_player_tests_batched()
    assert len(commands) == 23
    assert all(len(command[6:]) == 1 for command in commands)


def test_every_desktop_target_has_a_native_icon() -> None:
    assert release_tool.desktop_icon_for_target("windows").suffix == ".ico"
    assert release_tool.desktop_icon_for_target("macos").suffix == ".icns"
    assert release_tool.desktop_icon_for_target("linux").suffix == ".png"


def test_pinned_linux_ffmpeg_archive_is_verified_and_safely_extracted(
    monkeypatch, tmp_path
) -> None:
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "x86_64")
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w:xz") as bundle:
        for name, payload in (("ffmpeg", b"static ffmpeg"), ("ffprobe", b"static ffprobe")):
            member = tarfile.TarInfo(f"ffmpeg-static/{name}")
            member.size = len(payload)
            bundle.addfile(member, io.BytesIO(payload))
    payload = archive.getvalue()
    monkeypatch.setattr(
        release_tool,
        "LINUX_FFMPEG_ARCHIVE_SHA256",
        hashlib.sha256(payload).hexdigest(),
    )
    monkeypatch.setattr(
        release_tool,
        "urlopen",
        lambda _request, timeout: io.BytesIO(payload),
    )

    ffmpeg, ffprobe = release_tool._download_pinned_linux_ffmpeg(tmp_path)

    assert ffmpeg.read_bytes() == b"static ffmpeg"
    assert ffprobe.read_bytes() == b"static ffprobe"
    if os.name != "nt":
        assert ffmpeg.stat().st_mode & 0o111
        assert ffprobe.stat().st_mode & 0o111
    assert not (tmp_path / "ffmpeg-6.0.1-amd64-static.tar.xz").exists()


def test_pinned_linux_ffmpeg_rejects_non_x64_hosts(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "aarch64")

    with pytest.raises(RuntimeError, match="supports x86_64 only"):
        release_tool._download_pinned_linux_ffmpeg(tmp_path)


def test_failed_linux_ffmpeg_extraction_removes_archive_and_partial_files(
    monkeypatch, tmp_path
) -> None:
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "x86_64")
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w:xz") as bundle:
        member = tarfile.TarInfo("ffmpeg-static/ffmpeg")
        member.size = 6
        bundle.addfile(member, io.BytesIO(b"binary"))
    payload = archive.getvalue()
    monkeypatch.setattr(
        release_tool,
        "LINUX_FFMPEG_ARCHIVE_SHA256",
        hashlib.sha256(payload).hexdigest(),
    )
    monkeypatch.setattr(
        release_tool,
        "urlopen",
        lambda _request, timeout: io.BytesIO(payload),
    )

    with pytest.raises(RuntimeError, match="missing ffprobe"):
        release_tool._download_pinned_linux_ffmpeg(tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_failed_linux_ffmpeg_download_removes_partial_archive(
    monkeypatch, tmp_path
) -> None:
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "x86_64")
    class BrokenResponse(io.BytesIO):
        def read(self, size=-1):
            if self.tell():
                raise OSError("connection interrupted")
            return super().read(4 if size != 0 else size)

    monkeypatch.setattr(
        release_tool,
        "urlopen",
        lambda _request, timeout: BrokenResponse(b"partial archive"),
    )

    with pytest.raises(OSError, match="connection interrupted"):
        release_tool._download_pinned_linux_ffmpeg(tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_pinned_windows_ffmpeg_archive_is_verified_and_safely_extracted(
    monkeypatch, tmp_path
) -> None:
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, mode="w") as bundle:
        bundle.writestr("ffmpeg-8.1.1/bin/ffmpeg.exe", b"windows ffmpeg")
        bundle.writestr("ffmpeg-8.1.1/bin/ffprobe.exe", b"windows ffprobe")
    payload = archive.getvalue()
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(
        release_tool,
        "WINDOWS_FFMPEG_ARCHIVE_SHA256",
        hashlib.sha256(payload).hexdigest(),
    )
    monkeypatch.setattr(
        release_tool,
        "urlopen",
        lambda _request, timeout: io.BytesIO(payload),
    )

    ffmpeg, ffprobe = release_tool._download_pinned_windows_ffmpeg(tmp_path)

    assert ffmpeg.read_bytes() == b"windows ffmpeg"
    assert ffprobe.read_bytes() == b"windows ffprobe"
    assert not (tmp_path / "ffmpeg-8.1.1-essentials_build.zip").exists()


@pytest.fixture
def macos_runtime_downloads(monkeypatch):
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "arm64")
    downloads = []
    archives = {}
    for name in ("ffmpeg", "ffprobe"):
        payload = f"static macOS {name}".encode()
        url = f"https://example.test/{name}.zip"
        downloads.append((name, url, hashlib.sha256(payload).hexdigest()))
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr(f"nested/{name}", payload)
        archives[url] = archive.getvalue()
    monkeypatch.setattr(release_tool, "MACOS_FFMPEG_DOWNLOADS", tuple(downloads))
    monkeypatch.setattr(
        release_tool, "urlopen",
        lambda request, timeout: io.BytesIO(archives[request.full_url]),
    )
    return archives


def test_pinned_macos_ffmpeg_verifies_extracted_binary_hashes(
    macos_runtime_downloads, tmp_path,
) -> None:
    ffmpeg, ffprobe = release_tool._download_pinned_macos_ffmpeg(tmp_path)
    assert ffmpeg.read_bytes() == b"static macOS ffmpeg"
    assert ffprobe.read_bytes() == b"static macOS ffprobe"
    assert sorted(item.name for item in tmp_path.iterdir()) == ["ffmpeg", "ffprobe"]
    if os.name != "nt":
        assert all(binary.stat().st_mode & 0o111 for binary in (ffmpeg, ffprobe))


@pytest.mark.parametrize("failure", ["checksum", "missing", "interrupted"])
def test_failed_macos_download_cleans_archives_and_both_binaries(
    monkeypatch, macos_runtime_downloads, tmp_path, failure,
) -> None:
    url = release_tool.MACOS_FFMPEG_DOWNLOADS[1][1]
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("wrong-name" if failure == "missing" else "ffprobe", b"corrupted")
    macos_runtime_downloads[url] = archive.getvalue()
    if failure == "interrupted":
        def download(request, timeout):
            if request.full_url == url:
                raise OSError("connection interrupted")
            return io.BytesIO(macos_runtime_downloads[request.full_url])
        monkeypatch.setattr(release_tool, "urlopen", download)
    message = {"checksum": "SHA-256", "missing": "missing ffprobe",
               "interrupted": "connection interrupted"}[failure]
    with pytest.raises((RuntimeError, OSError), match=message):
        release_tool._download_pinned_macos_ffmpeg(tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_pinned_macos_ffmpeg_rejects_intel_hosts(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "x86_64")
    with pytest.raises(RuntimeError, match="supports arm64 only"):
        release_tool._download_pinned_macos_ffmpeg(tmp_path)


@pytest.mark.parametrize("oversized", ["archive", "binary"])
def test_pinned_macos_ffmpeg_rejects_oversized_downloads(
    monkeypatch, macos_runtime_downloads, tmp_path, oversized,
) -> None:
    limit = 512
    monkeypatch.setattr(release_tool, "MACOS_FFMPEG_MAX_BYTES", limit)
    archive = io.BytesIO()
    if oversized == "archive":
        payload = b"x" * (limit + 1)
    else:
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            bundle.writestr("ffprobe", b"x" * (limit + 1))
        payload = archive.getvalue()
        assert len(payload) < limit
    macos_runtime_downloads[release_tool.MACOS_FFMPEG_DOWNLOADS[1][1]] = payload
    with pytest.raises(RuntimeError, match=f"{oversized} exceeds size limit"):
        release_tool._download_pinned_macos_ffmpeg(tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_macos_runtime_packaging_uses_pinned_downloads(
    monkeypatch, macos_runtime_downloads, tmp_path,
) -> None:
    monkeypatch.setattr(release_tool, "ROOT", tmp_path)
    deno = tmp_path / "deno"
    deno.write_bytes(b"deno")
    staging = tmp_path / "build" / "runtime-tools" / "macos"
    commands = []
    def discover(command, **kwargs):
        commands.append(command)
        return SimpleNamespace(returncode=0, stdout="RUNTIME_TOOLS_JSON=" + json.dumps({
            "ffmpeg": str(staging / "ffmpeg"), "ffprobe": str(staging / "ffprobe"),
            "deno": str(deno),
        }))
    monkeypatch.setattr(release_tool.subprocess, "run", discover)
    verified = []
    monkeypatch.setattr(release_tool, "_verify_runtime_tools", verified.extend)
    packaged = release_tool.prepare_runtime_tools("macos")
    assert [binary.name for binary in packaged] == ["ffmpeg", "ffprobe", "deno"]
    assert verified == packaged
    assert "portable_ffmpeg" not in commands[0][-1]


def test_macos_desktop_build_rejects_intel_hosts(monkeypatch) -> None:
    monkeypatch.setattr(release_tool.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(release_tool.platform, "machine", lambda: "x86_64")

    with pytest.raises(SystemExit, match="Intel macOS builds are not supported"):
        release_tool.build_desktop("macos")


def test_windows_gui_bundle_requires_embedded_python_and_vc_runtimes(tmp_path) -> None:
    bundle = tmp_path / release_tool.EXECUTABLE_BASENAME
    internal = bundle / "_internal"
    internal.mkdir(parents=True)
    (bundle / f"{release_tool.EXECUTABLE_BASENAME}.exe").write_bytes(b"MZ")
    (internal / "python311.dll").write_bytes(b"python")
    (internal / "VCRUNTIME140.dll").write_bytes(b"runtime")

    release_tool.verify_windows_gui_bundle(bundle)

    (internal / "python311.dll").unlink()
    with pytest.raises(RuntimeError, match="Python runtime DLL"):
        release_tool.verify_windows_gui_bundle(bundle)


def test_nsis_installer_renames_internal_gui_executable() -> None:
    script = (release_tool.ROOT / "installers" / "windows" / "installer.nsi").read_text(
        encoding="utf-8"
    )

    unpack = 'File /r "${GUI_PAYLOAD_DIR}\\*"'
    stage = 'Rename "$INSTDIR\\${APP_EXE}" "$INSTDIR\\${APP_EXE}.previous"'
    runtime_stage = 'Rename "$INSTDIR\\_internal" "$INSTDIR\\_internal.previous"'
    runtime_swap = 'Rename "$INSTDIR\\.update\\_internal" "$INSTDIR\\_internal"'
    rename = 'Rename "$INSTDIR\\.update\\${GUI_BUNDLE_EXE}" "$INSTDIR\\${APP_EXE}"'
    restore = 'Rename "$INSTDIR\\${APP_EXE}.previous" "$INSTDIR\\${APP_EXE}"'

    assert -1 < script.index(unpack) < script.index(stage) < script.index(runtime_stage)
    assert script.index(runtime_stage) < script.index(runtime_swap) < script.index(rename)
    assert script.index(rename) < script.index(restore, script.index(rename))
    assert 'RMDir /r "$INSTDIR\\_internal.previous"' in script
    assert 'Rename "$INSTDIR\\_internal" "$INSTDIR\\_internal.failed"' in script
    assert "IfErrors rollback_failed" in script
    assert "automatic rollback" in script
    assert 'Abort "Could not replace ${APP_EXE}' in script


def test_clean_removes_only_generated_paths(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(release_tool, "ROOT", tmp_path)
    generated = [
        tmp_path / "build",
        tmp_path / "dist",
        tmp_path / ".pytest_cache",
        tmp_path / "src" / "package" / "__pycache__",
        tmp_path / "src" / "package.egg-info",
    ]
    for path in generated:
        path.mkdir(parents=True)
        (path / "generated.txt").write_text("generated", encoding="utf-8")
    preserved = [tmp_path / ".venv", tmp_path / "config", tmp_path / "crash_reports"]
    for path in preserved:
        path.mkdir()
    (tmp_path / "songs.json").write_text("[]", encoding="utf-8")

    assert release_tool.clean_generated() == len(generated)
    assert all(not path.exists() for path in generated)
    assert all(path.exists() for path in preserved)
    assert (tmp_path / "songs.json").exists()


def test_clean_dry_run_does_not_remove(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(release_tool, "ROOT", tmp_path)
    generated = tmp_path / "dist"
    generated.mkdir()
    assert release_tool.clean_generated(dry_run=True) == 1
    assert generated.exists()


def test_clean_preserves_legacy_windows_settings_before_removing_dist(
    monkeypatch, tmp_path
) -> None:
    dist = tmp_path / "dist"
    legacy = dist / "YouTubeMediaStudioData"
    legacy.mkdir(parents=True)
    (legacy / "settings.ini").write_text("[defaults]\nworkers=6\n", encoding="utf-8")
    appdata = tmp_path / "AppData" / "Roaming"
    monkeypatch.setattr(release_tool, "ROOT", tmp_path)
    monkeypatch.setattr(release_tool, "DIST", dist)
    monkeypatch.setattr(release_tool.platform, "system", lambda: "Windows")
    monkeypatch.setenv("APPDATA", str(appdata))

    release_tool.clean_generated()

    preserved = appdata / "DhimanTools" / "YouTube Media Studio" / "settings.ini"
    assert preserved.read_text(encoding="utf-8") == "[defaults]\nworkers=6\n"
    assert not dist.exists()


def test_packaged_doctor_runs_with_sanitized_path(monkeypatch, tmp_path) -> None:
    executable = tmp_path / "YouTubeMediaStudio.exe"
    executable.touch()
    captured: dict[str, object] = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["environment"] = kwargs["env"]
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(release_tool.subprocess, "run", fake_run)

    release_tool.verify_packaged_application(executable)

    assert captured["command"] == [str(executable), "doctor"]
    environment = captured["environment"]
    assert ".venv" not in environment["PATH"]


def test_packaged_installer_runs_payload_self_check(monkeypatch, tmp_path) -> None:
    installer = tmp_path / "YouTubeMediaStudio-Setup.exe"
    installer.touch()
    captured: dict[str, object] = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        return SimpleNamespace(returncode=0, stdout="GUI payload", stderr="")

    monkeypatch.setattr(release_tool.subprocess, "run", fake_run)
    release_tool.verify_packaged_installer(installer)

    assert captured["command"] == [str(installer), "--check"]


@pytest.mark.skipif(
    os.name == "nt",
    reason="Windows cannot create the macOS Applications symlink without elevation",
)
def test_macos_dmg_contains_app_and_applications_alias(monkeypatch, tmp_path) -> None:
    app = tmp_path / "YouTubeMediaStudio.app"
    executable = app / "Contents" / "MacOS"
    executable.mkdir(parents=True)
    (executable / "YouTubeMediaStudio").write_text("binary", encoding="utf-8")
    artifact = tmp_path / "youtube-media-studio-2.0.0-macos-arm64-installer.dmg"
    captured: dict[str, object] = {}

    def fake_run(command, *, cwd=release_tool.ROOT):
        source_folder = Path(command[command.index("-srcfolder") + 1])
        captured["command"] = command
        captured["cwd"] = cwd
        captured["entries"] = sorted(item.name for item in source_folder.iterdir())
        captured["applications_target"] = (source_folder / "Applications").readlink()

    monkeypatch.setattr(release_tool, "run", fake_run)

    release_tool.create_macos_drag_drop_dmg(app, artifact)

    assert captured["entries"] == ["Applications", "YouTubeMediaStudio.app"]
    assert captured["applications_target"] == Path("/Applications")
    assert captured["command"][-1] == str(artifact)


def test_macos_signing_skips_without_identity(monkeypatch, tmp_path) -> None:
    app = tmp_path / "YouTubeMediaStudio.app"
    app.mkdir()
    calls: list[list[str]] = []

    monkeypatch.delenv("MACOS_CODESIGN_IDENTITY", raising=False)
    monkeypatch.setattr(
        release_tool,
        "run",
        lambda command, *, cwd=release_tool.ROOT: calls.append(command),
    )

    notarized = release_tool.sign_and_notarize_macos_app(app, tmp_path)

    assert notarized is False
    assert calls == []


def test_macos_signing_requires_notarization_credentials(monkeypatch, tmp_path) -> None:
    app = tmp_path / "YouTubeMediaStudio.app"
    app.mkdir()

    monkeypatch.setenv("MACOS_CODESIGN_IDENTITY", "Developer ID Application: Example")
    monkeypatch.delenv("APPLE_ID", raising=False)
    monkeypatch.delenv("APPLE_TEAM_ID", raising=False)
    monkeypatch.delenv("APPLE_APP_SPECIFIC_PASSWORD", raising=False)
    monkeypatch.setattr(
        release_tool,
        "run",
        lambda command, *, cwd=release_tool.ROOT: None,
    )

    with pytest.raises(RuntimeError, match="notarization credentials are missing"):
        release_tool.sign_and_notarize_macos_app(app, tmp_path)


def test_macos_signing_notarizes_app_and_dmg(monkeypatch, tmp_path) -> None:
    app = tmp_path / "YouTubeMediaStudio.app"
    app.mkdir()
    dmg = tmp_path / "youtube-media-studio-2.0.0-macos-arm64-installer.dmg"
    commands: list[list[str]] = []

    monkeypatch.setenv("MACOS_CODESIGN_IDENTITY", "Developer ID Application: Example")
    monkeypatch.setenv("APPLE_ID", "developer@example.com")
    monkeypatch.setenv("APPLE_TEAM_ID", "ABCDE12345")
    monkeypatch.setenv("APPLE_APP_SPECIFIC_PASSWORD", "app-specific-password")
    monkeypatch.setattr(
        release_tool,
        "run",
        lambda command, *, cwd=release_tool.ROOT: commands.append(command),
    )

    assert release_tool.sign_and_notarize_macos_app(app, tmp_path) is True
    release_tool.sign_and_notarize_macos_dmg(dmg)

    command_names = [" ".join(command[:3]) for command in commands]
    assert "codesign --force --deep" in command_names
    assert "ditto -c -k" in command_names
    assert command_names.count("xcrun notarytool submit") == 2
    assert command_names.count("xcrun stapler staple") == 2
    assert command_names.count("xcrun stapler validate") == 2


def test_raspi_bundle_installs_an_uninstall_command(monkeypatch, tmp_path) -> None:
    root = tmp_path / "project"
    dist = root / "dist"
    dist.mkdir(parents=True)
    wheel = dist / "youtube_media_studio-2.0.0-py3-none-any.whl"
    wheel.touch()
    (root / "README.md").write_text("setup", encoding="utf-8")
    monkeypatch.setattr(release_tool, "ROOT", root)
    monkeypatch.setattr(release_tool, "DIST", dist)
    monkeypatch.setattr(release_tool, "project_version", lambda: "2.0.0")
    monkeypatch.setattr(release_tool, "newest_wheel", lambda: wheel)

    archive = release_tool.build_raspi()

    with tarfile.open(archive, "r:gz") as bundle:
        names = bundle.getnames()
        install_text = bundle.extractfile(
            next(name for name in names if name.endswith("install.sh"))
        )
        uninstall_text = bundle.extractfile(
            next(name for name in names if name.endswith("uninstall.sh"))
        )
        assert install_text and uninstall_text
        assert "youtube-media-studio-uninstall" in install_text.read().decode()
        assert "youtube-media-tools" in uninstall_text.read().decode()


def test_python_wheel_uses_installable_v_prefixed_release_name(
    monkeypatch, tmp_path
) -> None:
    root = tmp_path / "project"
    dist = root / "dist"
    canonical = dist / "youtube_media_studio-2.10.0-py3-none-any.whl"

    def fake_run(_command, *, cwd=release_tool.ROOT):
        dist.mkdir(parents=True, exist_ok=True)
        canonical.touch()

    monkeypatch.setattr(release_tool, "ROOT", root)
    monkeypatch.setattr(release_tool, "DIST", dist)
    monkeypatch.setattr(release_tool, "project_version", lambda: "2.10.0")
    monkeypatch.setattr(release_tool, "run", fake_run)

    wheel = release_tool.build_python()

    assert wheel.name == "youtube_media_studio-v2.10.0-py3-none-any.whl"
    assert wheel.is_file()
    assert not canonical.exists()

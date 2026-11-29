from __future__ import annotations

import gc
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QSettings, Qt, QTimer, QUrl  # noqa: E402
from PyQt6.QtGui import QDesktopServices, QKeySequence  # noqa: E402
from PyQt6.QtTest import QTest  # noqa: E402
from PyQt6.QtWidgets import (  # noqa: E402
    QApplication,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QWidget,
)

from youtube_audio_video_downloader.gui.application.main_window import (  # noqa: E402
    ApplicationUpdateDialog,
    MainWindow,
)
from youtube_audio_video_downloader.gui.components.theme import APP_STYLE  # noqa: E402
from youtube_audio_video_downloader.config.app_identity import APP_DISPLAY_NAME  # noqa: E402
from youtube_audio_video_downloader.config.settings import machine_parallel_workers  # noqa: E402
from youtube_audio_video_downloader.version import application_version  # noqa: E402
from youtube_audio_video_downloader.services.updates import AvailableUpdate  # noqa: E402
from youtube_audio_video_downloader.services.albums.album_editor import (  # noqa: E402
    AlbumFolderMetadata,
)


class MainWindowGlobalAiUiTest(unittest.TestCase):
    def _settings_after_process_restart(self) -> dict:
        """Read the persisted file in a new GUI process without Qt's shared cache."""
        result = subprocess.run(
            [sys.executable, "-c", """
import json
import sys
from unittest.mock import patch
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication
from youtube_audio_video_downloader.gui.application.main_window import MainWindow
app = QApplication([])
settings = QSettings(sys.argv[1], QSettings.Format.IniFormat)
with patch('youtube_audio_video_downloader.gui.application.main_window.available_ollama_models',
           return_value=['global-agent:test']):
    window = MainWindow(settings=settings, data_directory=sys.argv[2])
print(json.dumps({
    'crystalness': window.settings_crystalness.value(),
    'applied_crystalness': window._crystal_level,
    'connections': window.settings_connections.value(),
    'audio_quality': window.settings_audio_quality.currentText(),
    'video_seek_seconds': window.settings_video_seek_seconds.value(),
    'remember_video_display_modes': window.settings_remember_video_display_modes.isChecked(),
    'ai_enabled': window.settings_ai_enabled.isChecked(),
}))
window.close()
""", self.window.settings.fileName(), str(self.data_directory)],
            capture_output=True, text=True, check=True, timeout=60,
        )
        return json.loads(result.stdout)

    def test_crystalness_survives_immediate_close_without_save_or_workspace_memory(self) -> None:
        self.window.settings_persist_state.setChecked(False)
        for level in (20, 0, 100):
            with self.subTest(level=level):
                self.window.show()
                self.window.settings_crystalness.setValue(level)
                self.assertTrue(self.window._crystal_preview_timer.isActive())
                self.window.close()
                restored = self._settings_after_process_restart()
                self.assertEqual(restored["crystalness"], level)
                self.assertEqual(restored["applied_crystalness"], level)

    def test_saved_settings_from_multiple_categories_survive_process_restart(self) -> None:
        self.window.settings_connections.setValue(3)
        self.window.settings_audio_quality.setCurrentText("192")
        self.window.settings_video_seek_seconds.setValue(7)
        self.window.settings_remember_video_display_modes.setChecked(True)
        self.window.settings_ai_enabled.setChecked(False)
        self.window.settings_crystalness.setValue(20)
        with patch.object(QMessageBox, "information"):
            self.window._save_defaults()
        self.window.close()
        self.assertEqual(self._settings_after_process_restart(), {
            "crystalness": 20,
            "applied_crystalness": 20,
            "connections": 3,
            "audio_quality": "192",
            "video_seek_seconds": 7,
            "remember_video_display_modes": True,
            "ai_enabled": False,
        })

    def test_crystalness_coalesces_disk_flushes_and_schedules_cloud_backup(self) -> None:
        with patch.object(self.window.settings, "sync") as sync:
            for level in (21, 22, 23):
                self.window.settings_crystalness.setValue(level)
            sync.assert_not_called()
            self.assertTrue(self.window._cloud_autosave.isActive())
            for _ in range(20):
                QTest.qWait(50)
                if sync.called:
                    break
            sync.assert_called_once_with()
        self.assertFalse(self.window._crystal_preview_timer.isActive())

    def test_restoring_cloud_crystalness_does_not_schedule_another_backup(self) -> None:
        self.window._cloud_autosave.stop()
        self.window._applying_cloud_profile = True
        try:
            self.window.settings_crystalness.setValue(20)
            self.assertFalse(self.window._cloud_autosave.isActive())
        finally:
            self.window._applying_cloud_profile = False

    def test_download_icons_are_visible_in_the_normal_unhovered_state(self) -> None:
        from PyQt6.QtGui import QIcon
        download = next(action.menu() for action in self.window.menuBar().actions() if action.text() == "Download")
        actions = {action.text(): action for action in download.actions()}
        for title in ("Audio Downloader", "Video Downloader", "Jukebox Splitter"):
            image = actions[title].icon().pixmap(32, 32, QIcon.Mode.Normal).toImage()
            colors = [image.pixelColor(x, y) for x in range(image.width()) for y in range(image.height())
                      if image.pixelColor(x, y).alpha() > 200]
            self.assertTrue(colors, title)
            self.assertTrue(all(min(color.red(), color.green(), color.blue()) >= 230 for color in colors), title)

    def test_crystalness_click_jumps_to_position_and_keeps_dragging(self) -> None:
        from PyQt6.QtCore import QPoint
        slider = self.window.settings_crystalness
        slider.resize(400, 26)
        slider.setValue(1)
        QTest.mouseClick(slider, Qt.MouseButton.LeftButton, pos=QPoint(300, 13))
        self.assertGreater(slider.value(), 70)
        self.assertLess(slider.value(), 80)
        QTest.mousePress(slider, Qt.MouseButton.LeftButton, pos=QPoint(300, 13))
        QTest.mouseMove(slider, QPoint(100, 13))
        QTest.mouseRelease(slider, Qt.MouseButton.LeftButton, pos=QPoint(100, 13))
        self.assertGreater(slider.value(), 20)
        self.assertLess(slider.value(), 30)

    def test_settings_transparency_has_a_small_first_step_and_visible_range(self) -> None:
        with patch("youtube_audio_video_downloader.gui.application.main_window.native_glass_supported", return_value=True), patch(
            "youtube_audio_video_downloader.gui.application.main_window.apply_native_glass", return_value=True,
        ):
            self.window.show()
            self.window._open_settings_dialog()
            self.window.settings_categories.setCurrentRow(7)
            colors = []
            menu_colors = []
            for level in (0, 1, 50, 100):
                self.window._apply_crystalness(level, persist=False)
                self.app.processEvents()
                image = self.window._settings_surface.grab().toImage()
                colors.append(image.pixelColor(image.width() // 2, image.height() - 100))
                menu_image = self.window.menuBar().grab().toImage()
                menu_colors.append(menu_image.pixelColor(menu_image.width() // 2, menu_image.height() // 2))
            self.assertEqual(colors[0].alpha(), 255)
            self.assertLessEqual(abs(colors[0].alpha() - colors[1].alpha()), 3)
            self.assertGreater(colors[1].alpha(), colors[2].alpha())
            self.assertGreater(colors[2].alpha(), colors[3].alpha())
            self.assertGreater(menu_colors[1].alpha(), menu_colors[2].alpha())
            self.assertGreater(menu_colors[2].alpha(), menu_colors[3].alpha())
            self.assertEqual(self.window.windowOpacity(), 1.0)

    def test_download_menu_contains_all_download_workflows(self) -> None:
        menus = {action.text(): action.menu() for action in self.window.menuBar().actions() if action.menu()}
        download = [action.text() for action in menus["Download"].actions() if not action.isSeparator()]
        self.assertEqual(download, ["Search Song", "Audio Downloader", "Video Downloader",
                                    "Album Splitter", "Jukebox Splitter"])
        organize = [action.text() for action in menus["Organize"].actions()]
        self.assertNotIn("Album Splitter", organize)
        self.assertNotIn("Jukebox Splitter", organize)

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_edit_file_and_album_have_verified_cover_search_and_preview(self) -> None:
        for controls in (self.window.edit_file_cover_controls, self.window.edit_album_cover_controls):
            self.assertEqual(controls.find_button.text(), "Find cover")
            self.assertEqual(controls.preview_button.text(), "Preview")
        self.window.edit_meta_album.setText("Goodbye (2022)")
        self.window.edit_meta_year.setText("2022")
        self.window.edit_meta_title.setText("Maaye")
        self.window.edit_meta_remove_artwork.setChecked(True)
        controls = self.window.edit_file_cover_controls
        with patch("youtube_audio_video_downloader.gui.components.widgets.AlbumArtSearcher.start"):
            controls.find_cover()
        worker = next(iter(controls._threads))
        self.assertEqual(worker.release_year, "2022")
        self.assertEqual(worker.expected_titles, ("Maaye",))
        worker.found.emit("Goodbye (2022)", "https://verified/cover.jpg")
        self.assertEqual(self.window.edit_meta_artwork.text(), "https://verified/cover.jpg")
        self.assertFalse(self.window.edit_meta_remove_artwork.isChecked())
        worker.finished.emit()

    def test_cover_result_for_previous_album_does_not_replace_current_edit(self) -> None:
        self.window.edit_meta_album.setText("Goodbye")
        self.window.edit_meta_title.setText("Maaye")
        controls = self.window.edit_file_cover_controls
        with patch("youtube_audio_video_downloader.gui.components.widgets.AlbumArtSearcher.start"):
            controls.find_cover()
        worker = next(iter(controls._threads))
        self.window.edit_meta_album.setText("Another Album")
        worker.found.emit("Goodbye", "https://stale/cover.jpg")
        self.assertEqual(self.window.edit_meta_artwork.text(), "")
        worker.finished.emit()

    def test_edit_lookup_buttons_fill_editable_year_and_artists_without_saving(self) -> None:
        for scope in ("file", "album"):
            with self.subTest(scope=scope):
                album = self.window.edit_meta_album if scope == "file" else self.window.edit_album_name
                album.setText("Goodbye (2022)")
                controls = self.window.edit_file_cover_controls if scope == "file" else self.window.edit_album_cover_controls
                for target, value, worker_class in (("year", "2022", "ReleaseYearSearcher"),
                                                     ("artists", "Amit Trivedi", "ArtistNamesSearcher")):
                    button = getattr(self.window, f"edit_{scope}_find_{target}_button")
                    with patch(f"youtube_audio_video_downloader.gui.application.main_window.{worker_class}.start"):
                        button.click()
                    worker = next(iter(controls._threads))
                    worker.found.emit("Goodbye", {target: value})
                    field = (self.window.edit_meta_year if target == "year" else self.window.edit_meta_artists) if scope == "file" else (
                        self.window.edit_album_year if target == "year" else self.window.edit_album_artist)
                    self.assertEqual(field.text(), value)
                    correction = "2021" if target == "year" else "My correction"
                    field.setText(correction)
                    self.assertEqual(field.text(), correction)
                    worker.finished.emit()

    def test_stale_downloader_at_startup_is_logged_without_a_popup(self) -> None:
        with (
            patch.object(sys, "frozen", True, create=True),
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.ytdlp_runtime_diagnostic",
                return_value=Mock(version="2026.08.19", browser="", stale=True, age_days=83),
            ),
            patch.object(self.window, "_append_log") as log,
            patch.object(QMessageBox, "warning") as warning,
        ):
            self.window._report_downloader_health_on_startup()

        warning.assert_not_called()
        self.assertIn("age=83 days", log.call_args_list[0].args[0])
        self.assertIn("Downloader Diagnostics", log.call_args.args[0])

    def test_packaged_downloader_diagnostics_offers_app_updates(self) -> None:
        with (
            patch.object(sys, "frozen", True, create=True),
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.ytdlp_runtime_diagnostic",
                return_value=Mock(version="2026.08.19", browser="", stale=True, age_days=83),
            ),
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.configure_runtime_tools",
                return_value=Mock(ffmpeg="ffmpeg", ffprobe="ffprobe", deno="deno"),
            ),
            patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes) as prompt,
            patch.object(self.window, "_check_for_updates") as check,
        ):
            self.window._diagnose_download_setup()

        self.assertIn("through app releases", prompt.call_args.args[2])
        self.assertIn("age: 83 days", prompt.call_args.args[2])
        check.assert_called_once_with(interactive=True)

    def setUp(self) -> None:
        self.environment_patch = patch.dict(
            os.environ, {"NVIDIA_API_KEY": "", "SERPAPI_API_KEY": ""}
        )
        self.environment_patch.start()
        self.temporary_directory = tempfile.TemporaryDirectory()
        settings = QSettings(
            str(Path(self.temporary_directory.name) / "settings.ini"),
            QSettings.Format.IniFormat,
        )
        settings.setValue("defaults/agentic_model", "global-agent:test")
        self.settings_patch = patch(
            "youtube_audio_video_downloader.gui.application.main_window.QSettings",
            return_value=settings,
        )
        self.models_patch = patch(
            "youtube_audio_video_downloader.gui.application.main_window.available_ollama_models",
            return_value=["global-agent:test"],
        )
        self.settings_patch.start()
        self.models_patch.start()
        self.data_directory = Path(self.temporary_directory.name).resolve()
        self.window = MainWindow(data_directory=self.data_directory)

    def tearDown(self) -> None:
        self.window._workspace_autosave.stop()
        self.window.media_library.shutdown()
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()
        gc.collect()
        self.models_patch.stop()
        self.settings_patch.stop()
        self.environment_patch.stop()
        self.temporary_directory.cleanup()

    def test_stop_is_enabled_only_when_a_worker_exists(self) -> None:
        self.assertFalse(self.window.cancel_button.isEnabled())

        self.window._active_worker = object()
        self.window._sync_stop_button()
        self.assertTrue(self.window.cancel_button.isEnabled())

        self.window._active_worker = None
        self.window._parallel_jobs = {object(): ("search_song", object())}
        self.window._set_idle_state("Completed")
        self.assertTrue(self.window.cancel_button.isEnabled())
        self.assertEqual(self.window.activity_progress.minimum(), 0)
        self.assertEqual(self.window.activity_progress.maximum(), 0)

        self.window._parallel_jobs.clear()
        self.window._sync_stop_button()
        self.assertFalse(self.window.cancel_button.isEnabled())
        self.assertIn("QPushButton#dangerButton:disabled", APP_STYLE)

    def test_update_dialog_renders_notes_and_keeps_install_in_one_window(self) -> None:
        update = AvailableUpdate(
            version="2.16.0",
            tag="v2.16.0",
            name="YouTube Media Studio 2.16.0",
            notes="## What’s Changed\n\n* Better updates",
            prerelease=False,
            asset_name="YouTubeMediaStudio-2.16.0-windows-amd64-Setup.exe",
            asset_url="https://example.invalid/setup.exe",
            checksum_url="https://example.invalid/SHA256SUMS.txt",
            page_url="https://example.invalid/release",
        )
        dialog = ApplicationUpdateDialog(update, self.window)
        self.assertNotIn("##", dialog.notes.toPlainText())
        self.assertIn("What’s Changed", dialog.notes.toPlainText())

        dialog.start_download()
        dialog.set_download_progress(63)
        self.assertEqual(dialog.progress.value(), 63)
        self.assertFalse(dialog.primary_button.isEnabled())

        installer = self.data_directory / update.asset_name
        installer.touch()
        dialog.set_ready(installer)
        self.assertEqual(dialog.primary_button.text(), "Install update")
        self.assertTrue(dialog.primary_button.isEnabled())
        self.assertIn("SHA-256 verified", dialog.progress.format())
        dialog.close()

    def test_background_startup_result_opens_update_dialog_when_available(self) -> None:
        update = AvailableUpdate(
            version="2.16.2",
            tag="v2.16.2",
            name="YouTube Media Studio 2.16.2",
            notes="A newer stable release is ready.",
            prerelease=False,
            asset_name="YouTubeMediaStudio-2.16.2-windows-amd64-Setup.exe",
            asset_url="https://example.invalid/setup.exe",
            checksum_url="https://example.invalid/SHA256SUMS.txt",
            page_url="https://example.invalid/release",
        )

        self.window._update_check_finished(update, "", interactive=False)

        self.assertIsNotNone(self.window._update_dialog)
        assert self.window._update_dialog is not None
        self.assertTrue(self.window._update_dialog.isVisible())
        self.assertIn("2.16.2", self.window.update_status.text())
        self.window._update_dialog.close()

    def test_normal_launch_schedules_background_update_check(self) -> None:
        settings = QSettings(
            str(self.data_directory / "startup-settings.ini"),
            QSettings.Format.IniFormat,
        )
        with (
            patch.dict(os.environ) as environment,
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.QSettings",
                return_value=settings,
            ),
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.available_ollama_models",
                return_value=["global-agent:test"],
            ),
            patch.object(MainWindow, "_check_for_updates") as check_updates,
            patch.object(QTimer, "singleShot") as single_shot,
        ):
            environment.pop("PYTEST_CURRENT_TEST", None)
            launched_window = MainWindow(data_directory=self.data_directory)
            startup_callbacks = [
                call.args[1]
                for call in single_shot.call_args_list
                if len(call.args) >= 2 and call.args[0] == 2500
            ]
            self.assertTrue(startup_callbacks)
            for callback in startup_callbacks:
                callback()
            check_updates.assert_called_once_with(interactive=False)
        launched_window.media_library.shutdown()
        launched_window.close()
        launched_window.deleteLater()
        self.app.processEvents()

    def test_saved_beta_preference_is_ignored_by_update_checks(self) -> None:
        self.window.settings.setValue("updates/include_betas", True)
        with patch(
            "youtube_audio_video_downloader.gui.application.main_window.UpdateWorker"
        ) as worker, patch(
            "youtube_audio_video_downloader.gui.application.main_window.QThread"
        ):
            self.window._check_for_updates(interactive=False)
            worker.assert_called_once_with()
        self.window._update_thread = None
        self.window._update_worker = None

    def test_updates_have_a_dedicated_section_and_standard_menu_command(self) -> None:
        menus = {
            action.text().replace("&", ""): action.menu()
            for action in self.window.menuBar().actions()
        }

        self.assertEqual(
            set(menus),
            {"File", "Download", "Organize", "Edit", "View", "Help"},
        )
        self.assertNotIn("&", "".join(action.text() for action in self.window.menuBar().actions()))
        workspace_labels = {
            "Search Song",
            "Audio Downloader",
            "Video Downloader",
            "Album Splitter",
            "Jukebox Splitter",
            "Track Reorder",
            "Album Consolidator",
            "Utilities",
            "Edit File",
            "Edit Album",
            "Dashboard",
            "Live Logs",
        }
        workspace_actions = {
            action.text(): action
            for menu_name in ("Download", "Organize", "Edit", "View")
            for action in menus[menu_name].actions()
            if not action.isSeparator()
        }
        self.assertEqual(set(workspace_actions), workspace_labels)
        self.assertEqual(self.window.media_player_action.shortcut(), QKeySequence("Ctrl+L"))
        self.assertIs(
            self.window.menuBar().cornerWidget(Qt.Corner.TopRightCorner),
            self.window.media_player_menu_button,
        )
        self.assertEqual(self.window.media_player_menu_button.text(), "Media Player")
        self.assertIs(
            self.window.media_player_menu_button.defaultAction(),
            self.window.media_player_action,
        )
        self.assertTrue(all(not action.icon().isNull() for action in workspace_actions.values()))
        self.assertIn(
            "Check for Updates…",
            [action.text() for action in menus["Help"].actions()],
        )
        self.assertIn(
            "Open Last Output Folder",
            [action.text() for action in menus["File"].actions()],
        )
        self.assertIn(
            "Settings…",
            [action.text().replace("&", "") for action in menus["File"].actions()],
        )
        with patch.object(self.window, "_check_for_updates") as check_updates:
            self.window.check_for_updates_action.trigger()
        check_updates.assert_called_once_with(interactive=True)

        settings_action = next(
            action
            for action in menus["File"].actions()
            if action.text().replace("&", "") == "Settings…"
        )
        settings_action.trigger()
        self.assertTrue(self.window._settings_dialog.isVisible())
        self.assertEqual(self.window.settings_categories.currentItem().text(), "Software updates")
        self.assertIsNone(self.window.findChild(QWidget, "sidebar"))
        self.assertFalse(self.window.player_status.isHidden())
        self.assertTrue(self.window.settings_sections["software_updates"].isVisible())
        self.assertTrue(
            self.window.settings_sections["software_updates"].toggle.text(),
            "Software updates",
        )
        self.assertNotIn(
            "updates",
            self.window.settings_sections["behavior_privacy"].toggle.text().casefold(),
        )
        self.assertFalse(self.window._settings_dialog.isModal())
        self.assertEqual(self.window.settings_categories.count(), 8)
        self.window.settings_categories.setCurrentRow(6)
        self.assertTrue(self.window.settings_sections["behavior_privacy"].isVisible())
        self.assertTrue(self.window.settings_sections["software_updates"].isHidden())

        about_action = next(
            action
            for action in menus["Help"].actions()
            if action.text() == "About YouTube Media Studio"
        )
        with patch.object(QMessageBox, "about") as about:
            about_action.trigger()
        self.assertIn("Dhiman Ghosh", about.call_args.args[2])

    def test_different_workspaces_remain_available_while_jobs_run(self) -> None:
        self.window._active_thread = object()
        self.window._active_operation_name = "album"
        self.window._parallel_jobs = {
            object(): ("video", Mock()),
        }

        self.window._sync_run_buttons()
        self.window._parallel_jobs.clear()

        self.assertFalse(self.window._form_runs["album"].isEnabled())
        self.assertFalse(self.window._form_runs["video"].isEnabled())
        self.assertTrue(self.window._form_runs["audio"].isEnabled())
        self.assertTrue(self.window._form_runs["album_metadata_enricher"].isEnabled())

    def test_new_workspace_routes_to_parallel_dispatcher(self) -> None:
        self.window._active_thread = object()
        self.window._active_operation_name = "album"

        with patch.object(self.window, "_start_parallel_operation") as start_parallel:
            self.window._start_operation("video", {"input_data": {}})

        start_parallel.assert_called_once_with("video", {"input_data": {}})

    def test_same_workspace_cannot_start_twice(self) -> None:
        self.window._active_thread = object()
        self.window._active_operation_name = "video"

        with (
            patch.object(QMessageBox, "information") as information,
            patch.object(self.window, "_start_parallel_operation") as start_parallel,
        ):
            self.window._start_operation("video", {"input_data": {}})

        information.assert_called_once()
        start_parallel.assert_not_called()

    def test_stop_cancels_every_running_workspace(self) -> None:
        primary = Mock()
        video = Mock()
        audio = Mock()
        self.window._active_worker = primary
        self.window._parallel_jobs = {
            object(): ("video", video),
            object(): ("audio", audio),
        }

        self.window._cancel_active_operation()
        self.window._active_worker = None
        self.window._parallel_jobs.clear()

        primary.cancel.assert_called_once_with()
        video.cancel.assert_called_once_with()
        audio.cancel.assert_called_once_with()

    def test_completed_output_folder_can_be_opened(self) -> None:
        output_folder = self.data_directory / "songs"
        output_folder.mkdir()

        self.window._handle_operation_output(
            {"operation": "audio", "output_path": str(output_folder)}
        )

        self.assertEqual(Path(self.window._last_output_folder), output_folder)
        self.assertTrue(self.window.open_output_button.isEnabled())
        with patch.object(QDesktopServices, "openUrl", return_value=True) as open_url:
            self.window._open_last_output()
        open_url.assert_called_once_with(QUrl.fromLocalFile(str(output_folder)))

    def test_search_uses_global_model_without_a_local_model_field(self) -> None:
        self.assertFalse(hasattr(self.window, "song_search_model"))
        self.window.song_search_text.setText("find a song")

        with patch.object(self.window, "_start_operation") as start:
            self.window._start_song_search()

        operation, params = start.call_args.args
        self.assertEqual(operation, "search_song")
        self.assertEqual(params["model"], "global-agent:test")

        self.window._append_log("[AI-PROVIDER] NVIDIA NIM | model=z-ai/glm-5.2")
        self.assertIn("NVIDIA NIM", self.window.ai_status_badge.text())
        self.window._append_log("[AI-STATIC-FALLBACK] Library ranking | offline")
        self.assertIn("STATIC FALLBACK", self.window.ai_status_badge.text())

    def test_dashboard_describes_the_ai_assisted_workflow(self) -> None:
        labels = {label.text() for label in self.window.findChildren(QLabel)}
        self.assertIn("AI-assisted media workflows", labels)
        self.assertNotIn("Liquid-glass batch processing", labels)
        self.assertEqual(
            self.window.settings_nvidia_api_key.echoMode(),
            QLineEdit.EchoMode.Password,
        )
        self.assertEqual(
            self.window.settings_serpapi_api_key.echoMode(),
            QLineEdit.EchoMode.Password,
        )
        self.assertEqual(self.window.settings_ai_provider.currentData(), "ollama")
        self.assertFalse(self.window.settings_ai_model.isEnabled())
        self.assertEqual(
            {
                self.window.settings_ai_provider.itemData(index)
                for index in range(self.window.settings_ai_provider.count())
            },
            {
                "ollama",
                "nvidia",
                "openai",
                "anthropic",
                "google",
                "groq",
                "huggingface",
                "openrouter",
                "opencode",
                "custom",
            },
        )
        self.assertEqual(self.window.version_label.text(), f"Version {application_version()}")
        self.assertEqual(self.window.windowTitle(), APP_DISPLAY_NAME)
        self.assertNotIn(application_version(), self.window.windowTitle())

    def test_dashboard_quick_launch_buttons_open_the_named_workspace(self) -> None:
        expected_pages = {
            "Open media player": 13,
            "Consolidate albums": 9,
            "Open utilities": 10,
        }

        for label, page_index in expected_pages.items():
            with self.subTest(label=label):
                button = next(
                    button
                    for button in self.window.findChildren(QPushButton)
                    if button.text() == label
                )
                button.click()
                self.assertEqual(self.window.pages.currentIndex(), page_index)

    def test_every_task_workspace_has_an_independent_ai_switch(self) -> None:
        expected = {
            "search_song",
            "audio",
            "video",
            "album",
            "jukebox",
            "track_reorder",
            "edit_media",
            "album_consolidator",
            "utilities",
        }
        self.assertEqual(set(self.window._tool_ai_checks), expected)
        for operation in expected:
            checkbox = self.window._tool_ai_checks[operation]
            self.assertTrue(checkbox.text().startswith("Use AI for"))
            self.assertFalse(checkbox.isHidden())

    def test_album_enricher_inherits_album_consolidator_ai_switch(self) -> None:
        checkbox = self.window._tool_ai_checks["album_consolidator"]
        checkbox.setChecked(False)

        self.assertFalse(self.window._ai_enabled_for("album_consolidator"))
        self.assertFalse(self.window._ai_enabled_for("album_metadata_enricher"))

    def test_jukebox_ai_switch_persists_and_controls_inline_extraction(self) -> None:
        checkbox = self.window._tool_ai_checks["jukebox"]
        checkbox.setChecked(False)

        self.assertFalse(self.window._ai_enabled_for("jukebox"))
        self.assertFalse(self.window.settings.value("ai/tools/jukebox", True, type=bool))

    def test_global_settings_displays_application_data_directory(self) -> None:
        self.assertEqual(
            Path(self.window.settings_data_directory.text()),
            self.data_directory,
        )
        self.assertEqual(
            Path(self.window._metadata_tracker_file),
            self.data_directory / "album_enrichment_tracker.json",
        )

    def test_connected_services_exposes_google_cloud_profile_actions(self) -> None:
        section = self.window.settings_sections["connected_services"]
        labels = {button.text() for button in section.findChildren(QPushButton)}
        self.assertTrue(
            {
                "Sign in with Google",
                "Back up now",
                "Restore",
                "Import YouTube playlist",
                "Disconnect",
            }.issubset(labels),
        )
        self.assertEqual(self.window.google_account_status.text(), "Not connected")
        with patch.object(self.window, "_start_google_cloud_action") as start:
            next(
                button
                for button in section.findChildren(QPushButton)
                if button.text() == "Sign in with Google"
            ).click()
        start.assert_called_once_with("connect")

    def test_settings_categories_show_only_the_selected_right_hand_page(self) -> None:
        self.assertEqual(
            set(self.window.settings_sections),
            {
                "software_updates",
                "connected_services",
                "batch_network",
                "audio_metadata",
                "video_playback",
                "ai_providers",
                "behavior_privacy",
                "storage_appearance",
            },
        )
        self.assertFalse(self.window.settings_sections["software_updates"].body.isHidden())
        self.assertTrue(self.window.settings_sections["batch_network"].isHidden())
        self.assertTrue(self.window.settings_sections["audio_metadata"].isHidden())
        self.assertTrue(self.window.settings_sections["video_playback"].isHidden())
        self.assertIn(
            "Media Playback",
            self.window.settings_sections["video_playback"].toggle.text(),
        )

        self.window.settings_categories.setCurrentRow(3)
        self.assertFalse(self.window.settings_sections["audio_metadata"].isHidden())
        self.assertTrue(self.window.settings_sections["software_updates"].isHidden())
        self.assertFalse(self.window.settings_sections["audio_metadata"].body.isHidden())

    def test_video_playback_settings_are_saved_and_applied_to_the_player(self) -> None:
        self.window.settings_video_seek_seconds.setValue(7)
        self.window.settings_remember_video_display_modes.setChecked(True)

        with (
            patch.object(self.window, "_save_data_directory", return_value=False),
            patch.object(QMessageBox, "information"),
            patch.object(self.window.media_library, "set_video_seek_seconds") as apply_seek,
            patch.object(
                self.window.media_library, "set_remember_video_display_modes"
            ) as apply_mode_memory,
        ):
            self.window._save_defaults()

        self.assertEqual(int(self.window.settings.value("defaults/video_seek_seconds")), 7)
        self.assertTrue(
            self.window.settings.value("defaults/remember_video_display_modes", type=bool)
        )
        apply_seek.assert_called_once_with(7)
        apply_mode_memory.assert_called_once_with(True)

    def test_album_detection_controls_live_only_in_settings_and_feed_jobs(self) -> None:
        self.assertFalse(hasattr(self.window, "album_threshold"))
        album_page_labels = {
            label.text() for label in self.window.pages.widget(4).findChildren(QLabel)
        }
        self.assertNotIn("Silence threshold", album_page_labels)
        self.assertNotIn("Minimum silence", album_page_labels)
        self.assertNotIn("Minimum track", album_page_labels)
        self.assertNotIn("Trim padding", album_page_labels)

        self.window.settings_album_silence_threshold.setValue(-42.0)
        self.window.settings_album_min_silence.setValue(2.25)
        self.window.settings_album_min_track.setValue(72.0)
        self.window.settings_album_trim_padding.setValue(0.4)
        with (
            patch.object(self.window, "_save_data_directory", return_value=False),
            patch.object(QMessageBox, "information"),
        ):
            self.window._save_defaults()

        params = self.window._album_params()
        self.assertEqual(params["silence_threshold_db"], -42.0)
        self.assertEqual(params["min_silence_duration"], 2.25)
        self.assertEqual(params["min_track_duration"], 72.0)
        self.assertEqual(params["trim_silence_padding"], 0.4)

    def test_cloud_restore_refreshes_album_detection_settings_widgets(self) -> None:
        profile = {
            "schema_version": 1,
            "settings": {
                "defaults/album_silence_threshold_db": -48.0,
                "defaults/album_min_silence_duration": 3.0,
                "defaults/album_min_track_duration": 80.0,
                "defaults/album_trim_silence_padding": 0.6,
            },
            "playlists": {},
        }

        with patch.object(QMessageBox, "information"):
            self.window._google_cloud_finished("restore", profile, "")

        self.assertEqual(self.window.settings_album_silence_threshold.value(), -48.0)
        self.assertEqual(self.window.settings_album_min_silence.value(), 3.0)
        self.assertEqual(self.window.settings_album_min_track.value(), 80.0)
        self.assertEqual(self.window.settings_album_trim_padding.value(), 0.6)

    def test_serpapi_key_is_saved_and_applied_without_operation_parameters(self) -> None:
        self.window.settings_serpapi_api_key.setText("serpapi-secret")

        with (
            patch.object(self.window, "_save_data_directory", return_value=False),
            patch.object(QMessageBox, "information"),
        ):
            self.window._save_defaults()

        self.assertEqual(
            self.window.settings.value("defaults/serpapi_api_key"),
            "serpapi-secret",
        )
        self.assertEqual(os.environ.get("SERPAPI_API_KEY"), "serpapi-secret")

    def test_saved_blank_provider_keys_override_launch_environment(self) -> None:
        self.window.settings.setValue("defaults/nvidia_api_key", "")
        self.window.settings.setValue("defaults/serpapi_api_key", "")
        os.environ["NVIDIA_API_KEY"] = "nvapi-from-launch-environment"
        os.environ["SERPAPI_API_KEY"] = "serpapi-from-launch-environment"

        self.window._configure_ai_from_settings()

        self.assertNotIn("NVIDIA_API_KEY", os.environ)
        self.assertNotIn("SERPAPI_API_KEY", os.environ)
        self.assertEqual(
            self.window._saved_secret("defaults/nvidia_api_key", "NVIDIA_API_KEY"),
            "",
        )

    def test_cleared_nvidia_key_remains_cleared_after_save_and_restart(self) -> None:
        self.window.settings_ai_provider.setCurrentIndex(
            self.window.settings_ai_provider.findData("nvidia")
        )
        self.window.settings_nvidia_api_key.setText("")
        os.environ["NVIDIA_API_KEY"] = "nvapi-old-value"

        with (
            patch.object(self.window, "_save_data_directory", return_value=False),
            patch.object(QMessageBox, "information"),
        ):
            self.window._save_defaults()

        self.assertEqual(self.window.settings.value("defaults/nvidia_api_key"), "")
        self.assertNotIn("NVIDIA_API_KEY", os.environ)

    def test_provider_specific_credentials_are_isolated_and_applied(self) -> None:
        self.window.settings_ai_provider.setCurrentIndex(
            self.window.settings_ai_provider.findData("openai")
        )
        self.window.settings_ai_api_key.setText("openai-secret")
        self.window.settings_ai_model.setText("gpt-test")
        self.window.settings_ai_provider.setCurrentIndex(
            self.window.settings_ai_provider.findData("huggingface")
        )
        self.assertNotEqual(self.window.settings_ai_api_key.text(), "openai-secret")
        self.window.settings_ai_api_key.setText("hf-secret")
        self.window.settings_ai_model.setText("org/model:fastest")

        with (
            patch.object(self.window, "_save_data_directory", return_value=False),
            patch.object(QMessageBox, "information"),
        ):
            self.window._save_defaults()

        self.assertEqual(self.window.settings.value("defaults/ai_provider"), "huggingface")
        self.assertEqual(
            self.window.settings.value("defaults/ai_providers/openai/api_key"),
            "openai-secret",
        )
        self.assertEqual(
            self.window.settings.value("defaults/ai_providers/huggingface/api_key"),
            "hf-secret",
        )
        self.assertEqual(os.environ.get("YOUTUBE_MEDIA_STUDIO_AI_PROVIDER"), "huggingface")
        self.assertEqual(os.environ.get("YOUTUBE_MEDIA_STUDIO_AI_API_KEY"), "hf-secret")

        os.environ["NVIDIA_API_KEY"] = "nvapi-restored-by-launch-environment"
        self.window._configure_ai_from_settings()
        self.assertNotIn("NVIDIA_API_KEY", os.environ)

    def test_active_ai_identity_refreshes_saved_groq_settings(self) -> None:
        self.window.settings.setValue("defaults/ai_provider", "groq")
        self.window.settings.setValue("defaults/ai_providers/groq/api_key", "groq-secret")
        self.window.settings.setValue("defaults/ai_providers/groq/model", "openai/gpt-oss-120b")

        self.assertEqual(
            self.window._active_ai_identity(),
            ("Groq", "openai/gpt-oss-120b"),
        )

    def test_track_reorder_clear_resets_folder_list_and_saved_value(self) -> None:
        self.window.track_reorder_folder.set_text("C:/Music/Album")
        self.window.track_reorder_list.addItem("01 Song.mp3")
        self.window.settings.setValue("workspace/track_reorder_folder", "C:/Music/Album")

        self.window._clear_track_reorder()

        self.assertEqual(self.window.track_reorder_folder.text(), "")
        self.assertEqual(self.window.track_reorder_list.count(), 0)
        self.assertIsNone(self.window.settings.value("workspace/track_reorder_folder"))

    def test_restore_silently_discards_missing_track_reorder_folder(self) -> None:
        missing = self.data_directory / "album_tracks" / "Removed Album (2026)"
        self.window.settings.setValue("workspace/track_reorder_folder", str(missing))
        self.window.track_reorder_folder.set_text("")
        self.window._track_folder_load_timer.stop()

        with patch.object(self.window, "_append_log") as append_log:
            self.window._restore_workspace_state()
            self.window._track_folder_load_timer.stop()

        self.assertEqual(self.window.track_reorder_folder.text(), "")
        self.assertIsNone(self.window.settings.value("workspace/track_reorder_folder"))
        self.assertFalse(
            any(
                "Could not load album folder" in str(call.args[0])
                for call in append_log.call_args_list
            )
        )

    def test_window_uses_one_native_frame_and_throttles_resize_animation(self) -> None:
        self.assertFalse(bool(self.window.windowFlags() & Qt.WindowType.FramelessWindowHint))
        self.assertIsNone(self.window.findChild(QWidget, "titleBar"))
        self.assertEqual(self.window.centralWidget().layout().contentsMargins().left(), 0)
        self.window.show()
        self.app.processEvents()
        self.window.resize(self.window.width() + 10, self.window.height() + 10)
        self.app.processEvents()
        self.assertIsNotNone(self.window._background)
        self.assertTrue(self.window._background.is_interactive_resize)
        self.window._set_background_interactive(False)
        self.assertTrue(self.window._background.is_animating)

    def test_edit_file_exposes_offline_trim_as_an_explicit_local_action(self) -> None:
        trim_index = self.window.edit_file_action.findData("trim")

        self.window.edit_file_action.setCurrentIndex(trim_index)

        self.assertFalse(self.window.edit_file_url.isEnabled())
        self.assertFalse(self.window.edit_file_download_start.isEnabled())
        self.assertFalse(self.window.edit_file_download_end.isEnabled())
        self.assertTrue(self.window.edit_file_start.isEnabled())
        self.assertTrue(self.window.edit_file_end.isEnabled())
        self.assertIn("already-downloaded file", self.window.edit_file_action_help.text())
        self.assertEqual(self.window.edit_file_run_button.text(), "Trim local file")
        self.window.edit_file_start.setText("00:10")
        self.window.edit_file_end.setText("01:20")
        params = self.window._edit_file_params()
        self.assertEqual(params["action"], "trim")
        self.assertEqual(params["start_timestamp"], "00:10")
        self.assertEqual(params["end_timestamp"], "01:20")

    def test_edit_file_routes_separate_download_range_to_redownload(self) -> None:
        redownload_index = self.window.edit_file_action.findData("redownload")
        self.window.edit_file_start.setText("00:30")
        self.window.edit_file_end.setText("01:30")
        self.window.edit_file_download_start.setText("02:00")
        self.window.edit_file_download_end.setText("03:00")

        self.window.edit_file_action.setCurrentIndex(redownload_index)

        self.assertTrue(self.window.edit_file_download_start.isEnabled())
        self.assertTrue(self.window.edit_file_download_end.isEnabled())
        self.assertFalse(self.window.edit_file_start.isEnabled())
        self.assertFalse(self.window.edit_file_end.isEnabled())
        params = self.window._edit_file_params()
        self.assertEqual(params["start_timestamp"], "02:00")
        self.assertEqual(params["end_timestamp"], "03:00")

    def test_edit_file_saves_video_playback_crop_and_aspect_profile(self) -> None:
        video = self.data_directory / "movie.mp4"
        video.write_bytes(b"video")
        self.window.edit_file_input.set_text(str(video))
        action_index = self.window.edit_file_action.findData("video_display")
        self.window.edit_file_action.setCurrentIndex(action_index)
        self.window.edit_file_crop_ratio.setCurrentText("2.35:1")
        self.window.edit_file_aspect_ratio.setCurrentText("16:9")

        self.assertTrue(self.window.edit_file_crop_ratio.isEnabled())
        self.assertTrue(self.window.edit_file_aspect_ratio.isEnabled())
        self.assertFalse(self.window.edit_file_mode.isEnabled())
        params = self.window._edit_file_params()
        self.assertTrue(params["overwrite_source"])
        self.assertEqual(params["output_path"], "")
        self.assertEqual(params["crop_ratio"], "2.35:1")
        self.assertEqual(params["aspect_ratio"], "16:9")

        with (
            patch.object(
                QMessageBox,
                "question",
                return_value=QMessageBox.StandardButton.Yes,
            ),
            patch.object(self.window.media_library, "set_video_display_profile") as save_profile,
            patch.object(self.window, "_start_operation") as start_operation,
        ):
            self.window._start_edit_file_operation()

        start_operation.assert_not_called()
        save_profile.assert_called_once_with(video, "2.35:1", "16:9")
        self.assertIn("media file unchanged", self.window.log_view.toPlainText())

    def test_library_display_editor_uses_active_player_modes(self) -> None:
        video = self.data_directory / "movie.mp4"
        video.write_bytes(b"video")

        self.window._edit_library_video_display(str(video), "16:10", "2.39:1")

        self.assertEqual(self.window.edit_file_action.currentData(), "video_display")
        self.assertEqual(self.window.edit_file_crop_ratio.currentText(), "16:10")
        self.assertEqual(self.window.edit_file_aspect_ratio.currentText(), "2.39:1")

    def test_result_reports_are_disabled_by_default_everywhere(self) -> None:
        report_controls = (
            self.window.audio_report,
            self.window.video_report,
            self.window.album_report,
            self.window.jukebox_report,
        )

        self.assertTrue(all(not control.isChecked() for control in report_controls))
        self.assertFalse(self.window._audio_params()["write_report"])
        self.assertFalse(self.window._video_params()["write_report"])
        self.assertFalse(self.window._album_params()["write_report"])
        self.assertFalse(self.window._jukebox_params()["write_report"])

    def test_blank_click_clears_highlights_across_the_application(self) -> None:
        library = self.window.media_library
        library.folder_list.addItem("C:/Music")
        library.folder_list.setCurrentRow(0)
        library.queue_list.addItem("Selected queue song")
        library.queue_list.setCurrentRow(0)
        self.window.track_reorder_list.addItem("Selected reorder song")
        self.window.track_reorder_list.setCurrentRow(0)
        self.window._set_page(13)
        self.window.show()
        self.app.processEvents()

        QTest.mouseClick(library.now_playing, Qt.MouseButton.LeftButton)
        self.app.processEvents()

        self.assertFalse(library.folder_list.selectedItems())
        self.assertFalse(library.queue_list.selectedItems())
        self.assertFalse(self.window.track_reorder_list.selectedItems())

    def test_clicking_an_item_keeps_that_item_and_clears_other_views(self) -> None:
        library = self.window.media_library
        library.folder_list.addItem("C:/Music")
        library.folder_list.setCurrentRow(0)
        library.queue_list.addItem("Queue song")
        self.window._set_page(13)
        library.queue_toggle_button.setChecked(True)
        self.window.show()
        self.app.processEvents()

        queue_rect = library.queue_list.visualItemRect(library.queue_list.item(0))
        QTest.mouseClick(
            library.queue_list.viewport(),
            Qt.MouseButton.LeftButton,
            pos=queue_rect.center(),
        )
        self.app.processEvents()

        self.assertEqual(len(library.queue_list.selectedItems()), 1)
        self.assertFalse(library.folder_list.selectedItems())

    def test_clicking_empty_queue_space_clears_its_selection(self) -> None:
        library = self.window.media_library
        library.queue_list.addItem("Queue song")
        library.queue_list.setCurrentRow(0)
        self.window._set_page(13)
        library.queue_toggle_button.setChecked(True)
        self.window.show()
        self.app.processEvents()

        QTest.mouseClick(
            library.queue_list.viewport(),
            Qt.MouseButton.LeftButton,
            pos=library.queue_list.viewport().rect().bottomRight(),
        )
        self.app.processEvents()

        self.assertFalse(library.queue_list.selectedItems())

    def test_library_song_handoff_opens_edit_file_and_loads_metadata(self) -> None:
        selected = self.data_directory / "selected.mp3"
        selected.write_bytes(b"test media")
        with patch.object(self.window, "_load_edit_file") as load:
            self.window._edit_library_file(str(selected))

        self.assertEqual(self.window.pages.currentIndex(), 7)
        self.assertEqual(self.window.edit_file_input.text(), str(selected))
        load.assert_called_once_with(str(selected))

    def test_library_album_handoffs_preserve_move_destination(self) -> None:
        album = self.data_directory / "Album (2024)"
        album.mkdir()
        self.window.album_consolidator_destination.set_text("D:/Do not change")

        self.window._open_library_album_enricher(str(album))

        self.assertEqual(self.window.pages.currentIndex(), 9)
        self.assertEqual(self.window.album_consolidator_source.text(), str(album))
        self.assertEqual(self.window.album_consolidator_destination.text(), "D:/Do not change")

        self.window._open_library_track_reorder(str(album))
        self.assertEqual(self.window.pages.currentIndex(), 6)
        self.assertEqual(self.window.track_reorder_folder.text(), str(album))

    def test_single_file_enrichment_updates_the_consolidator_source(self) -> None:
        renamed = self.data_directory / "Song - Album (2024) - Artist.mp3"
        renamed.write_bytes(b"media")

        self.window._follow_enriched_album_source({"output_path": str(renamed)})

        self.assertEqual(self.window.album_consolidator_source.text(), str(renamed))
        self.assertEqual(
            self.window.settings.value("workspace/album_consolidator_source"),
            str(renamed),
        )

    def test_library_album_handoff_opens_bulk_album_editor(self) -> None:
        album = self.data_directory / "Album (2024)"
        album.mkdir()
        with patch.object(self.window, "_load_edit_album_folder") as load:
            self.window._edit_library_album(str(album))

        self.assertEqual(self.window.pages.currentIndex(), 8)
        self.assertEqual(self.window.edit_album_folder.text(), str(album))
        load.assert_called_once_with(str(album))

    def test_album_editor_confirms_and_starts_one_bulk_operation(self) -> None:
        album = self.data_directory / "Album"
        album.mkdir()
        summary = AlbumFolderMetadata(
            album,
            (album / "one.mp3", album / "two.flac"),
            "Old Album",
            "2000",
            "Old Artist",
        )
        self.window.edit_album_folder.set_text(str(album))
        self.window.edit_album_name.setText("New Album")
        self.window.edit_album_year.setText("2026")
        self.window.edit_album_artist.setText("New Artist, Guest Artist")
        self.window.edit_album_artwork.set_text("https://example.test/cover.jpg")
        with (
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.inspect_album_folder",
                return_value=summary,
            ),
            patch.object(
                QMessageBox,
                "question",
                return_value=QMessageBox.StandardButton.Yes,
            ),
            patch.object(self.window, "_start_operation") as start,
        ):
            self.window._start_edit_album()

        start.assert_called_once()
        operation, params = start.call_args.args
        self.assertEqual(operation, "edit_album")
        self.assertEqual(
            params["metadata"],
            {
                "album": "New Album",
                "year": "2026",
                "artists": "New Artist, Guest Artist",
            },
        )
        self.assertEqual(params["artwork_path"], "https://example.test/cover.jpg")
        self.assertFalse(params["remove_artwork"])
        self.assertFalse(params["ai_enabled"])

    def test_album_editor_blank_artist_preserves_per_track_artists(self) -> None:
        album = self.data_directory / "Soundtrack"
        album.mkdir()
        summary = AlbumFolderMetadata(
            album,
            (album / "one.mp3", album / "two.flac"),
            "Soundtrack",
            "2006",
            "",
            ("artists",),
        )
        self.window.edit_album_folder.set_text(str(album))
        self.window.edit_album_name.setText("Soundtrack")
        self.window.edit_album_year.setText("2006")
        self.window.edit_album_artist.clear()

        with (
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.inspect_album_folder",
                return_value=summary,
            ),
            patch.object(QMessageBox, "warning") as warning,
            patch.object(
                QMessageBox,
                "question",
                return_value=QMessageBox.StandardButton.Yes,
            ) as question,
            patch.object(self.window, "_start_operation") as start,
        ):
            self.window._start_edit_album()

        warning.assert_not_called()
        self.assertIn("preserve each file's existing artist(s)", question.call_args.args[2])
        start.assert_called_once()
        self.assertEqual(start.call_args.args[1]["metadata"]["artists"], "")

    def test_album_enricher_name_is_used_in_the_workspace(self) -> None:
        labels = {widget.text() for widget in self.window.findChildren(QLabel)}
        buttons = {button.text() for button in self.window.findChildren(QPushButton)}
        self.assertIn("1. Album enricher", labels)
        self.assertIn("Run album enricher", buttons)

    def test_move_enrichment_is_default_on_and_can_be_disabled(self) -> None:
        self.assertTrue(self.window.album_move_perform_enrichment.isChecked())
        self.assertTrue(self.window.album_move_enrich_all_destination.isEnabled())

        self.window.album_move_perform_enrichment.setChecked(False)
        params = self.window._album_consolidator_params()

        self.assertFalse(params["perform_enrichment"])
        self.assertFalse(self.window.album_move_enrich_all_destination.isEnabled())

        self.window._save_workspace_state()
        self.assertFalse(
            self.window.settings.value("workspace/album_move_perform_enrichment", type=bool)
        )

    def test_album_expansion_survives_workspace_restore_even_with_statuses(self) -> None:
        self.window.settings_persist_state.setChecked(True)
        editor = self.window.album_input
        editor.load_data({"The Body": {}, "Hate Story 2": {}, "Ramayana": {}})
        self.window._album_statuses = {
            "The Body": "Needs attention",
            "Hate Story 2": "Completed",
        }
        editor.set_statuses(self.window._album_statuses)
        editor.entries[0]["section"].set_expanded(False)
        editor.entries[1]["section"].set_expanded(True)
        editor.entries[2]["section"].set_expanded(False)
        self.window._save_workspace_state()

        self.window._restore_workspace_state()

        self.assertEqual(
            editor.expansion_state(),
            {"The Body": False, "Hate Story 2": True, "Ramayana": False},
        )
        self.assertEqual(editor.entries[0]["section"].status_label.text(), "NEEDS ATTENTION")
        self.assertEqual(editor.entries[1]["section"].status_label.text(), "COMPLETED")

    def test_reset_restores_move_enrichment_default(self) -> None:
        reset_data = self.data_directory / "portable" / "YouTubeMediaStudioData"
        self.window.album_move_perform_enrichment.setChecked(False)
        self.window.settings_ai_provider.setCurrentIndex(
            self.window.settings_ai_provider.findData("nvidia")
        )
        self.window.settings_nvidia_api_key.setText("nvapi-secret")
        self.window.settings_serpapi_api_key.setText("serpapi-secret")
        self.window.settings_nvidia_model.setText("hosted:model")
        self.window.settings_agentic_model.setCurrentText("local:model")
        self.window.settings_workers.setValue(1)
        self.window.settings_remember_video_display_modes.setChecked(True)
        self.window.audio_input.add_entry("Song", {"ytb_link": "https://example.test"})
        self.window.audio_output.set_text("C:/Music")
        self.window.track_reorder_folder.set_text("C:/Music/Album")
        self.window.edit_file_input.set_text("C:/Music/song.mp3")
        self.window.album_consolidator_source.set_text("C:/Music/Source")
        self.window.media_library.folder_list.addItem("C:/Music")
        self.window.media_library.playlists = {"Saved forever": ["C:/Music/song.mp3"]}
        self.window.media_library._active_playlist = "Saved forever"
        self.window.media_library._save_playlists()

        with (
            patch.object(
                QMessageBox,
                "question",
                return_value=QMessageBox.StandardButton.Yes,
            ),
            patch.object(QMessageBox, "information"),
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.default_data_directory",
                return_value=reset_data,
            ),
            patch(
                "youtube_audio_video_downloader.gui.application.main_window.save_data_directory_choice"
            ),
            patch.object(
                self.window.media_library, "set_remember_video_display_modes"
            ) as apply_mode_memory,
        ):
            self.window._reset_app()

        self.assertEqual(self.window.settings_nvidia_api_key.text(), "")
        self.assertEqual(self.window.settings_serpapi_api_key.text(), "")
        self.assertEqual(self.window.settings_nvidia_model.text(), "")
        self.assertEqual(self.window.settings_ai_provider.currentData(), "ollama")
        self.assertEqual(self.window.settings_agentic_model.currentText(), "")
        self.assertEqual(self.window.settings_workers.value(), machine_parallel_workers())
        self.assertFalse(self.window.settings_remember_video_display_modes.isChecked())
        self.assertFalse(
            self.window.settings.value("defaults/remember_video_display_modes", type=bool)
        )
        apply_mode_memory.assert_called_once_with(False)
        self.assertEqual(self.window.settings_data_directory.text(), str(reset_data))
        self.assertEqual(self.window.audio_input.data(), {})
        self.assertEqual(self.window.audio_output.text(), "")
        self.assertEqual(self.window.track_reorder_folder.text(), "")
        self.assertEqual(self.window.edit_file_input.text(), "")
        self.assertEqual(self.window.album_consolidator_source.text(), "")
        self.assertTrue(self.window.album_move_perform_enrichment.isChecked())
        self.assertEqual(self.window.media_library.folder_list.count(), 0)
        self.assertEqual(
            self.window.media_library.playlists,
            {"Saved forever": ["C:/Music/song.mp3"]},
        )
        self.assertTrue(self.window.settings.value("library/playlists"))
        self.assertIn("STATIC FALLBACK", self.window.ai_status_badge.text())


if __name__ == "__main__":
    unittest.main()

"""Completion behavior shared by all downloader batch editors."""

from __future__ import annotations

import json
import os
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QPointF, Qt  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402
from PyQt6.QtWidgets import QCheckBox  # noqa: E402
from PyQt6.QtWidgets import QPushButton  # noqa: E402

from youtube_audio_video_downloader.gui.components.widgets import (  # noqa: E402
    AlbumMetadataAutoFiller,
    JsonBatchEditor,
)


class BatchEditorCompletionTest(unittest.TestCase):
    def test_failed_album_shows_specific_reason_and_retry_instruction(self):
        editor = JsonBatchEditor("album")
        entry = editor.entries[0]
        entry["fields"]["__name__"].setText("Example")
        editor.disable_completed((), ("Example",), {"Example": "Source video is unavailable"})
        self.assertIn("Source video is unavailable", entry["section"].failure_detail.text())
        self.assertIn("retry", entry["section"].failure_detail.text())
        self.assertFalse(entry["section"].failure_detail.isHidden())
        editor.disable_completed(("Example",))
        self.assertTrue(entry["section"].failure_detail.isHidden())

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_successful_entry_collapses_for_every_downloader(self) -> None:
        for kind in ("audio", "video", "album", "jukebox"):
            with self.subTest(kind=kind):
                editor = JsonBatchEditor(kind)
                entry = editor.entries[0]
                entry["fields"]["__name__"].setText("Example")

                editor.disable_completed(("Example",))

                self.assertFalse(entry["section"].toggle.isChecked())
                self.assertEqual(entry["section"].status_label.text(), "COMPLETED")
                self.assertFalse(entry["fields"]["download"].isChecked())

    def test_video_link_row_precedes_file_name_for_auto_fill(self) -> None:
        editor = JsonBatchEditor("video")
        entry = editor.entries[0]
        form = entry["form"]

        link_row, _link_role = form.getWidgetPosition(entry["fields"]["ytb_link"])
        name_row, _name_role = form.getWidgetPosition(entry["fields"]["__name__"])

        self.assertLess(link_row, name_row)
        self.assertEqual(form.labelForField(entry["fields"]["ytb_link"]).text(), "Ytb Link")
        self.assertEqual(form.labelForField(entry["fields"]["__name__"]).text(), "File name")

    def test_nested_tracks_collapse_individually_then_collapse_parent(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({
            "Album": {
                "ytb_link": "https://youtu.be/example",
                "tracks": [
                    {"First": {"start": "00:00", "end": "01:00", "artists": "Artist"}},
                    {"Second": {"start": "01:01", "end": "02:00", "artists": "Artist"}},
                ],
            }
        })
        entry = editor.entries[0]
        tracks = entry["fields"]["__tracks__"]

        editor.disable_completed(("Album / First",))

        self.assertFalse(tracks[0]["fields"]["download"].isChecked())
        self.assertFalse(tracks[0]["section"].toggle.isChecked())
        self.assertTrue(tracks[1]["section"].toggle.isChecked())
        self.assertTrue(entry["section"].toggle.isChecked())

        editor.disable_completed(("Album / Second",))

        self.assertFalse(tracks[1]["fields"]["download"].isChecked())
        self.assertFalse(entry["fields"]["download"].isChecked())
        self.assertFalse(entry["section"].toggle.isChecked())

    def test_completed_parent_disables_and_collapses_every_nested_track(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({
            "Album": {
                "tracks": [
                    {"First": {"ytb_link": "https://youtu.be/first"}},
                    {"Second": {"ytb_link": "https://youtu.be/second"}},
                ],
            }
        })
        entry = editor.entries[0]

        editor.disable_completed(("Album",))

        self.assertFalse(entry["fields"]["download"].isChecked())
        self.assertFalse(entry["section"].toggle.isChecked())
        for track in entry["fields"]["__tracks__"]:
            self.assertFalse(track["fields"]["download"].isChecked())
            self.assertFalse(track["section"].toggle.isChecked())
            self.assertEqual(track["section"].status_label.text(), "COMPLETED")

    def test_restored_completed_status_repairs_enabled_expanded_album(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({
            "Previously completed": {
                "download": "true",
                "tracks": [{"Song": {"download": "true"}}],
            }
        })
        entry = editor.entries[0]

        editor.set_statuses({"Previously completed": "Completed"})

        self.assertFalse(entry["fields"]["download"].isChecked())
        self.assertFalse(entry["section"].toggle.isChecked())
        self.assertFalse(
            entry["fields"]["__tracks__"][0]["fields"]["download"].isChecked()
        )

    def test_failed_entry_stays_expanded(self) -> None:
        editor = JsonBatchEditor("audio")
        entry = editor.entries[0]
        entry["fields"]["__name__"].setText("Example")

        editor.disable_completed(("Example",), ("Example",))

        self.assertTrue(entry["section"].toggle.isChecked())
        self.assertEqual(entry["section"].status_label.text(), "NEEDS ATTENTION")

    def test_album_failure_preserves_download_selection(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({"The Body": {
            "download": " off ",
            "tracks": [{"Song": {"download": False}}],
        }})

        editor.disable_completed((), ("The Body / 01. Song",))

        values = editor.data()["The Body"]
        self.assertEqual(values["download"], "false")
        self.assertEqual(values["tracks"][0]["Song"]["download"], "false")
        self.assertEqual(editor.entries[0]["section"].status_label.text(), "NEEDS ATTENTION")

    def test_collapsed_album_drag_reorders_layout_and_saved_data(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({"First": {}, "Second": {}, "Third": {"download": False}})
        for record in editor.entries:
            record["section"].set_expanded(False)
        section = editor.entries[2]["section"]
        self.assertFalse(section.drag_handle.isHidden())
        self.assertEqual(section.drag_handle.cursor().shape(), Qt.CursorShape.OpenHandCursor)
        section.set_expanded(True)
        self.assertTrue(section.drag_handle.isHidden())
        section.set_expanded(False)
        section.set_status("Needs attention")
        editor.show()
        self.app.processEvents()
        order_changes = []
        editor.order_changed.connect(lambda: order_changes.append(list(editor.data())))

        event = Mock()
        event.source.return_value = section.drag_handle
        event.position.return_value = QPointF(0, editor.entries[0]["section"].geometry().top())
        editor.dragEnterEvent(event)
        editor.dragMoveEvent(event)
        self.assertFalse(editor._album_drop_marker.isHidden())
        self.assertEqual(list(editor.data()), ["First", "Second", "Third"])
        editor.dropEvent(event)

        self.assertEqual(order_changes, [["Third", "First", "Second"]])
        self.assertEqual(event.acceptProposedAction.call_count, 3)
        self.assertTrue(editor._album_drop_marker.isHidden())
        self.assertIs(editor.entries_layout.itemAt(0).widget(), section)
        self.assertFalse(section.toggle.isChecked())
        self.assertEqual(section.status_label.text(), "NEEDS ATTENTION")
        payload = json.loads(json.dumps(editor.data()))
        editor.load_data(payload)
        self.assertEqual(list(editor.data()), ["Third", "First", "Second"])
        self.assertEqual(editor.data()["Third"]["download"], "false")

    def test_album_drag_sets_a_row_preview_and_closed_hand_cursor(self) -> None:
        editor = JsonBatchEditor("album")
        section = editor.entries[0]["section"]
        section.set_expanded(False)
        editor.show()
        self.app.processEvents()
        handle = section.drag_handle
        press = Mock()
        press.button.return_value = Qt.MouseButton.LeftButton
        press.position.return_value = QPointF(8, 8)
        move = Mock()
        move.buttons.return_value = Qt.MouseButton.LeftButton
        move.position.return_value = QPointF(8, 8 + QApplication.startDragDistance())

        with patch("youtube_audio_video_downloader.gui.components.widgets.QDrag") as drag:
            handle.mousePressEvent(press)
            handle.mouseMoveEvent(move)

        preview = drag.return_value.setPixmap.call_args.args[0]
        self.assertEqual(preview.deviceIndependentSize().toSize(), section.size())
        self.assertEqual(drag.return_value.setHotSpot.call_args.args[0], handle.mapTo(section, press.position().toPoint()))
        cursor, action = drag.return_value.setDragCursor.call_args.args
        self.assertFalse(cursor.isNull())
        self.assertEqual(action, Qt.DropAction.MoveAction)
        drag.return_value.exec.assert_called_once_with(Qt.DropAction.MoveAction, Qt.DropAction.MoveAction)

    def test_length_notice_survives_completion_and_clears_when_link_changes(self) -> None:
        editor = JsonBatchEditor("album")
        notice = "Wikipedia lists 03:29. Matched YouTube audio runs 04:15."
        editor.load_data({"Hate Story 2": {"tracks": [{"Pink Lips": {
            "ytb_link": "https://youtu.be/pink",
            "length_notice": notice,
        }}]}})
        track = editor.entries[0]["fields"]["__tracks__"][0]

        editor.disable_completed(("Hate Story 2",))
        badge = track["section"].length_badge
        self.assertEqual(badge.text(), "Wiki length differs")
        self.assertEqual(badge.toolTip(), notice)
        self.assertFalse(badge.isHidden())
        self.assertEqual(editor.data()["Hate Story 2"]["tracks"][0]["Pink Lips"]["length_notice"], notice)

        track["fields"]["ytb_link"].setText("https://youtu.be/replacement")

        self.assertTrue(badge.isHidden())
        self.assertNotIn("length_notice", editor.data()["Hate Story 2"]["tracks"][0]["Pink Lips"])

    def test_collapsed_track_checkbox_syncs_with_expanded_download_field(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({"Album": {"tracks": [{"Track": {"download": False}}]}})
        track = editor.entries[0]["fields"]["__tracks__"][0]
        section = track["section"]
        header_download = next(box for box in section.findChildren(QCheckBox) if box.text() == "Download")
        self.assertTrue(header_download.isHidden())

        section.set_expanded(False)
        self.assertFalse(header_download.isHidden())
        header_download.click()

        self.assertFalse(section.toggle.isChecked())
        self.assertTrue(track["fields"]["download"].isChecked())
        self.assertEqual(editor.data()["Album"]["tracks"][0]["Track"]["download"], "true")

        section.set_expanded(True)
        track["fields"]["download"].setChecked(False)
        self.assertTrue(header_download.isHidden())
        self.assertFalse(header_download.isChecked())

    def test_collapsed_album_checkbox_controls_album_without_changing_tracks(self) -> None:
        editor = JsonBatchEditor("album")
        editor.load_data({"The Body": {"tracks": [{"Song": {"download": True}}]}})
        entry = editor.entries[0]
        section = entry["section"]
        header_download = next(
            box for box in section.findChildren(QCheckBox, options=Qt.FindChildOption.FindDirectChildrenOnly)
            if box.text() == "Download"
        )
        self.assertTrue(header_download.isHidden())
        section.set_status("Needs attention")
        section.set_expanded(False)
        self.assertFalse(header_download.isHidden())

        header_download.click()

        self.assertFalse(section.toggle.isChecked())
        self.assertEqual(editor.data()["The Body"]["download"], "false")
        self.assertEqual(editor.data()["The Body"]["tracks"][0]["Song"]["download"], "true")
        section.set_expanded(True)
        entry["fields"]["download"].setChecked(True)
        self.assertTrue(header_download.isHidden())
        self.assertTrue(header_download.isChecked())

    def test_audio_file_name_is_generated_instead_of_entered(self) -> None:
        editor = JsonBatchEditor("audio")
        entry = editor.entries[0]
        fields = entry["fields"]
        fields["__name__"].setText("Example")
        fields["title"].setText("Song Title")
        fields["album"].setText("Album Name")
        fields["artists"].setText("Artist One, Artist Two")

        payload = editor.data()["Song Title"]

        self.assertNotIn("file_name", payload)
        self.assertEqual(payload["title"], "Song Title")
        self.assertEqual(payload["album"], "Album Name")
        self.assertEqual(payload["artists"], "Artist One, Artist Two")

    def test_audio_uses_title_without_a_visible_name_field(self) -> None:
        editor = JsonBatchEditor("audio")
        entry = editor.entries[0]
        fields = entry["fields"]
        fields["title"].setText("Only Visible Identity")

        self.assertEqual(entry["form"].indexOf(fields["__name__"]), -1)
        self.assertIn("Only Visible Identity", entry["section"].toggle.text())
        self.assertIn("Only Visible Identity", editor.data())

    def test_audio_mode_shows_only_its_relevant_path_field(self) -> None:
        editor = JsonBatchEditor("audio")
        fields = editor.entries[0]["fields"]
        self.assertFalse(fields["mp3_file_path"].isVisibleTo(editor))

        editor.set_audio_mode("tag-existing")

        self.assertTrue(fields["mp3_file_path"].isVisibleTo(editor))
        self.assertFalse(fields["ytb_link"].isVisibleTo(editor))
        self.assertFalse(fields["start_timestamp"].isVisibleTo(editor))
        self.assertFalse(fields["end_timestamp"].isVisibleTo(editor))

    def test_audio_and_video_entries_serialize_their_own_timestamp_ranges(self) -> None:
        audio = JsonBatchEditor("audio")
        audio_fields = audio.entries[0]["fields"]
        audio_fields["title"].setText("Audio clip")
        audio_fields["start_timestamp"].setText("00:10")
        audio_fields["end_timestamp"].setText("00:45")

        video = JsonBatchEditor("video")
        video_fields = video.entries[0]["fields"]
        video_fields["__name__"].setText("Video clip")
        video_fields["start_timestamp"].setText("01:00")
        video_fields["end_timestamp"].setText("01:30")

        self.assertEqual(audio.data()["Audio clip"]["start_timestamp"], "00:10")
        self.assertEqual(audio.data()["Audio clip"]["end_timestamp"], "00:45")
        self.assertEqual(video.data()["Video clip"]["start_timestamp"], "01:00")
        self.assertEqual(video.data()["Video clip"]["end_timestamp"], "01:30")

    def test_populated_entry_replaces_launch_placeholder(self) -> None:
        editor = JsonBatchEditor("jukebox")
        placeholder = editor.entries[0]

        added = editor.add_entry(
            "Compilation",
            {"ytb_link": "https://youtu.be/abcdefghijk"},
        )

        self.assertEqual(editor.entries, [added])
        self.assertNotIn(placeholder, editor.entries)

    def test_album_accepts_legacy_local_source_alias_as_first_class_source(self) -> None:
        editor = JsonBatchEditor("album")

        entry = editor.add_entry("Local album", {"source_file": "C:/Media/album.mp4"})
        fields = entry["fields"]

        self.assertEqual(fields["ytb_link"].text(), "C:/Media/album.mp4")
        self.assertEqual(fields["__source_mode__"].currentData(), "local")
        self.assertFalse(fields["__extract_button__"].isEnabled())
        self.assertIn("original source file is preserved", fields["__extract_button__"].toolTip())
        self.assertEqual(editor.data()["Local album"]["ytb_link"], "C:/Media/album.mp4")

    def test_jukebox_source_mode_switches_between_browse_and_youtube_search(self) -> None:
        editor = JsonBatchEditor("jukebox")
        entry = editor.add_entry("Compilation", {"ytb_link": "https://youtu.be/abcdefghijk"})
        fields = entry["fields"]
        source_mode = fields["__source_mode__"]

        self.assertEqual(source_mode.currentData(), "youtube")
        self.assertFalse(fields["__source_search__"].isHidden())
        source_mode.setCurrentIndex(source_mode.findData("local"))

        self.assertTrue(fields["__source_search__"].isHidden())
        self.assertFalse(fields["__extract_button__"].isEnabled())

    def test_album_auto_fill_switches_a_local_source_back_to_youtube_mode(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Album", {"local_file": "C:/Media/album.mp4"})
        fields = entry["fields"]

        with patch.object(editor, "_extract_youtube_tracks"):
            editor._apply_album_auto_fill_result(
                "Album",
                {"youtube": {"url": "https://youtu.be/abcdefghijk"}},
                fields,
                entry["section"],
                QPushButton(),
            )
            self.app.processEvents()

        self.assertEqual(fields["__source_mode__"].currentData(), "youtube")
        self.assertTrue(fields["__extract_button__"].isEnabled())
        self.assertEqual(fields["ytb_link"].text(), "https://youtu.be/abcdefghijk")

    def test_each_album_has_default_on_individual_track_search_switch(self) -> None:
        editor = JsonBatchEditor("album")
        first = editor.add_entry("First album")
        second = editor.add_entry("Second album")

        self.assertTrue(first["fields"]["__individual_track_search__"].isChecked())
        self.assertTrue(second["fields"]["__individual_track_search__"].isChecked())
        first["fields"]["__individual_track_search__"].setChecked(False)
        self.assertTrue(second["fields"]["__individual_track_search__"].isChecked())
        self.assertIn(
            "timestamped full-album",
            first["fields"]["__source_search__"].toolTip(),
        )

    def test_individual_track_results_replace_jukebox_source_and_track_rows(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry(
            "Album",
            {
                "ytb_link": "https://youtu.be/oldjukebox",
                "tracks": [{"Old row": {"start": "00:00"}}],
            },
        )
        fields = entry["fields"]
        fields["__individual_track_search__"].setChecked(True)

        editor._apply_album_auto_fill_result(
            "Album",
            {
                "individual_tracks": [
                    {"First song": {"ytb_link": "https://youtu.be/firsttrack"}},
                    {"Second song": {"ytb_link": "https://youtu.be/secondtrk"}},
                ]
            },
            fields,
            entry["section"],
            QPushButton(),
        )

        self.assertFalse(fields["ytb_link"].text())
        self.assertEqual(
            [track["fields"]["__name__"].text() for track in fields["__tracks__"]],
            ["First song", "Second song"],
        )

    def test_default_auto_fill_does_not_fall_back_to_individual_tracks(self) -> None:
        filler = AlbumMetadataAutoFiller("Album", "2001")

        with (
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_release_year",
                return_value={"year": "2001", "album_name": "Album"},
            ),
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_art",
                return_value="cover",
            ),
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_jukebox_video",
                side_effect=LookupError("not found"),
            ),
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_individual_album_tracks"
            ) as individual_search,
        ):
            filler.run()

        individual_search.assert_not_called()

    def test_enabled_auto_fill_searches_individual_tracks_without_jukebox_lookup(self) -> None:
        filler = AlbumMetadataAutoFiller("Album", "2001", individual_tracks=True)

        with (
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_release_year",
                return_value={"year": "2001", "album_name": "Album"},
            ),
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_art",
                return_value="cover",
            ) as cover_search,
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_jukebox_video"
            ) as jukebox_search,
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_individual_album_tracks",
                return_value=[{"Song": {"ytb_link": "https://youtu.be/abcdefghijk"}}],
            ) as individual_search,
        ):
            filler.run()

        individual_search.assert_called_once()
        jukebox_search.assert_not_called()
        self.assertEqual(cover_search.call_args.kwargs["expected_titles"], ("Song",))

    def test_populated_entry_keeps_existing_nonblank_entries(self) -> None:
        editor = JsonBatchEditor("jukebox")
        first = editor.add_entry("First", {"ytb_link": "https://youtu.be/abcdefghijk"})
        second = editor.add_entry("Second", {"ytb_link": "https://youtu.be/lmnopqrstuv"})

        self.assertEqual(editor.entries, [first, second])

    def test_auto_extract_starts_after_jukebox_record_is_constructed(self) -> None:
        editor = JsonBatchEditor("jukebox")
        with patch.object(editor, "_extract_entry_tracks") as extract:
            added = editor.add_entry(
                "Compilation",
                {"ytb_link": "https://youtu.be/abcdefghijk"},
                auto_extract=True,
            )
            self.app.processEvents()

        extract.assert_called_once_with(added)

    def test_extracted_track_auto_enrichment_starts_year_and_cover(self) -> None:
        editor = JsonBatchEditor("jukebox")
        entry = editor.add_entry("Compilation")
        fields = entry["fields"]
        track = editor._add_track(
            fields["__tracks_layout__"],
            fields["__tracks__"],
            "Song",
            {"album": "Movie Album", "artists": "Singer"},
        )

        with (
            patch.object(editor, "_find_release_year") as find_year,
            patch.object(editor, "_find_album_art") as find_cover,
        ):
            editor._auto_enrich_track(track)

        find_year.assert_called_once()
        find_cover.assert_called_once()

    def test_jukebox_track_has_manual_album_and_artist_enrichment_buttons(self) -> None:
        editor = JsonBatchEditor("jukebox")
        entry = editor.add_entry("Compilation")
        fields = entry["fields"]
        track = editor._add_track(
            fields["__tracks_layout__"],
            fields["__tracks__"],
            "Song",
        )

        self.assertEqual(
            track["fields"]["__find_album_button__"].text(),
            "Find album",
        )
        self.assertEqual(
            track["fields"]["__find_artists_button__"].text(),
            "Find artists",
        )

    def test_missing_album_or_artists_starts_track_metadata_enrichment(self) -> None:
        editor = JsonBatchEditor("jukebox")
        entry = editor.add_entry("Compilation")
        fields = entry["fields"]
        track = editor._add_track(
            fields["__tracks_layout__"],
            fields["__tracks__"],
            "Song",
            {"artists": "Unknown"},
        )

        with patch.object(editor, "_find_track_metadata") as enrich:
            editor._auto_enrich_track(track)

        enrich.assert_called_once_with(track, target="all")

    def test_jukebox_artist_field_uses_shared_formatter_when_added_and_saved(self) -> None:
        editor = JsonBatchEditor("jukebox")
        entry = editor.add_entry("Compilation")
        fields = entry["fields"]
        track = editor._add_track(
            fields["__tracks_layout__"],
            fields["__tracks__"],
            "Song",
            {
                "album": "Movie",
                "artists": "Javed Ali & Sonu Nigam and Shreya Ghoshal",
            },
        )

        self.assertEqual(
            track["fields"]["artists"].text(),
            "Javed Ali, Sonu Nigam, Shreya Ghoshal",
        )
        track["fields"]["artists"].setText("Singer One & Singer Two")

        payload = editor.data()["Compilation"]["tracks"][0]["Song"]

        self.assertEqual(payload["artists"], "Singer One, Singer Two")

    def test_album_auto_fill_reports_album_not_found_for_empty_lookup(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Bhoot Bangla")
        logs: list[str] = []
        editor.log_requested.connect(logs.append)

        editor._apply_album_auto_fill_result(
            "Bhoot Bangla",
            {"errors": ["year: not found", "cover: not found"]},
            entry["fields"],
            entry["section"],
            QPushButton(),
        )

        self.assertEqual(entry["section"].status_label.text(), "ALBUM NOT FOUND")
        self.assertTrue(
            any("Album not found" in line for line in logs),
            logs,
        )
        self.assertFalse(entry["fields"]["release_year"].text())
        self.assertFalse(entry["fields"]["album_art"].text())
        self.assertFalse(entry["fields"]["ytb_link"].text())

    def test_album_auto_fill_logs_visible_field_updates(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Album")
        logs: list[str] = []
        editor.log_requested.connect(logs.append)

        editor._apply_album_auto_fill_result(
            "Album",
            {"year": "1999", "album_art": "https://example.test/cover.jpg"},
            entry["fields"],
            entry["section"],
            QPushButton(),
        )

        self.assertEqual(entry["section"].status_label.text(), "METADATA FOUND")
        self.assertEqual(entry["fields"]["release_year"].text(), "1999")
        self.assertEqual(
            entry["fields"]["album_art"].text(),
            "https://example.test/cover.jpg",
        )
        self.assertTrue(any("release year, album art" in line for line in logs), logs)

    def test_album_lookup_warning_is_on_status_and_cleared_by_success(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Dilfek")
        section = entry["section"]
        button = QPushButton()
        warning = 'YouTube jukebox: No YouTube result was found for "Dilfek 2026".'
        editor._apply_album_auto_fill_result(
            "Dilfek", {"year": "2026", "errors": [warning]},
            entry["fields"], section, button,
        )
        self.assertEqual(section.status_label.text(), "PARTIALLY FILLED")
        self.assertEqual(section.status_label.toolTip(), warning)
        editor._apply_album_auto_fill_result(
            "Dilfek", {"year": "2026", "errors": [warning]},
            entry["fields"], section, button,
        )
        self.assertEqual(section.status_label.text(), "PARTIALLY FILLED")
        self.assertEqual(section.status_label.toolTip(), warning)
        editor._apply_album_auto_fill_result(
            "Dilfek", {"album_art": "https://example.test/cover.jpg"},
            entry["fields"], section, button,
        )
        self.assertEqual(section.status_label.text(), "METADATA FOUND")
        self.assertEqual(section.status_label.toolTip(), "")
        self.assertEqual(button.toolTip(), "")

    def test_auto_fill_corrects_album_name_and_serialized_download(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Kaho Naa Pyar Hai")
        editor._apply_album_auto_fill_result(
            "Kaho Naa Pyar Hai",
            {"album_name": "Kaho Naa... Pyaar Hai", "year": "1999",
             "individual_tracks": [{"Song": {"ytb_link": "https://youtu.be/abcdefghijk"}}]},
            entry["fields"], entry["section"], QPushButton(),
        )
        self.assertEqual(entry["fields"]["__name__"].text(), "Kaho Naa... Pyaar Hai")
        self.assertIn("Kaho Naa... Pyaar Hai", editor.data())
        self.assertIn("Kaho Naa... Pyaar Hai", entry["section"].toggle.text())

    def test_corrected_identity_is_used_by_every_auto_fill_search(self) -> None:
        filler = AlbumMetadataAutoFiller("Kaho Naa Pyar Hai", individual_tracks=True)
        completed = []
        filler.completed.connect(lambda name, result: completed.append((name, result)))
        with (
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_release_year",
                return_value={"album_name": "Kaho Naa... Pyaar Hai", "year": "1999"},
            ),
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_individual_album_tracks",
                return_value=[{"Song": {"ytb_link": "https://youtu.be/abcdefghijk"}}],
            ) as tracks,
            patch(
                "youtube_audio_video_downloader.gui.components.widgets.find_album_art",
                return_value="cover",
            ) as cover,
        ):
            filler.run()
        self.assertEqual(tracks.call_args.args[:2], ("Kaho Naa... Pyaar Hai", "1999"))
        self.assertEqual(cover.call_args.args[0], "Kaho Naa... Pyaar Hai")
        # The completion retains the original query for the stale-result guard.
        self.assertEqual(completed[0][0], "Kaho Naa Pyar Hai")
        self.assertEqual(completed[0][1]["album_name"], "Kaho Naa... Pyaar Hai")

    def test_empty_lookup_does_not_treat_supplied_year_as_found_metadata(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Unknown", {"release_year": "2000"})
        editor._apply_album_auto_fill_result(
            "Unknown", {"year": "2000", "year_supplied": True, "errors": ["No match"]},
            entry["fields"], entry["section"], QPushButton(),
        )
        self.assertEqual(entry["section"].status_label.text(), "ALBUM NOT FOUND")

    def test_correction_preserves_duplicate_batch_rows_and_completion_identity(self) -> None:
        editor = JsonBatchEditor("album")
        first = editor.add_entry("Kaho Naa... Pyaar Hai", {"release_year": "1999"})
        second = editor.add_entry("Kaho Naa Pyar Hai", {"release_year": "2000"})
        editor._apply_album_auto_fill_result(
            "Kaho Naa Pyar Hai", {"album_name": "Kaho Naa... Pyaar Hai"},
            second["fields"], second["section"], QPushButton(),
        )
        data = editor.data()
        self.assertEqual(len(data), 2)
        self.assertEqual([row["release_year"] for row in data.values()], ["1999", "2000"])
        self.assertEqual({row["album"] for row in data.values()}, {"Kaho Naa... Pyaar Hai"})
        editor.disable_completed((second["serialized_key"],))
        self.assertFalse(second["fields"]["download"].isChecked())
        self.assertTrue(first["fields"]["download"].isChecked())
        editor.load_data(data)
        self.assertEqual(len(editor.data()), 2)

    def test_title_year_is_not_duplicated_during_correction(self) -> None:
        filler = AlbumMetadataAutoFiller("1920 Evil Returns")
        self.assertEqual(filler.lookup_name, "1920 Evil Returns")
        self.assertEqual(filler.release_year, "")
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("1920 Evil Returns")
        editor._apply_album_auto_fill_result(
            "1920 Evil Returns", {"album_name": "1920: Evil Returns", "year": "2012"},
            entry["fields"], entry["section"], QPushButton(),
        )
        self.assertEqual(entry["fields"]["__name__"].text(), "1920: Evil Returns")

    def test_track_matches_keep_cover_lookup_warning_visible(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Album")
        button = QPushButton()
        editor._apply_album_auto_fill_result(
            "Album", {"individual_tracks": [{"Song": {"ytb_link": "https://youtu.be/abcdefghijk"}}],
                      "errors": ["cover: Connection timed out"], "lookup_failed": True},
            entry["fields"], entry["section"], button,
        )
        self.assertIn("1/1 INDIVIDUAL TRACKS MATCHED", entry["section"].status_label.text())
        self.assertIn("WARNINGS", entry["section"].status_label.text())
        self.assertIn("Connection timed out", entry["section"].status_label.toolTip())
        self.assertIn("Connection timed out", button.toolTip())

    def test_manual_year_lookup_ignores_result_after_auto_fill_starts(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Album", {"release_year": "2000"})
        fields = entry["fields"]
        from youtube_audio_video_downloader.gui.components.widgets import ReleaseYearSearcher
        with patch.object(ReleaseYearSearcher, "start"):
            editor._find_release_year(
                fields["__name__"], fields["release_year"], QPushButton(), entry["section"],
            )
        searcher = next(iter(editor._release_year_searchers))
        fields["release_year"].setProperty("album_lookup_generation", 1)
        fields["release_year"].setProperty("album_auto_fill_busy", True)
        searcher.found.emit("Album", {"year": "2001"})
        self.assertEqual(fields["release_year"].text(), "2000")
        editor._release_year_searchers.clear()

    def test_lookup_failure_is_distinct_from_album_not_found(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Album")
        editor._apply_album_auto_fill_result(
            "Album", {"lookup_failed": True, "errors": ["Connection timed out"]},
            entry["fields"], entry["section"], QPushButton(),
        )
        self.assertEqual(entry["section"].status_label.text(), "LOOKUP FAILED")

    def test_unchanged_success_is_already_up_to_date(self) -> None:
        editor = JsonBatchEditor("album")
        entry = editor.add_entry("Album", {"release_year": "2000"})
        editor._apply_album_auto_fill_result(
            "Album", {"year": "2000"}, entry["fields"], entry["section"], QPushButton(),
        )
        self.assertEqual(entry["section"].status_label.text(), "ALREADY UP TO DATE")


if __name__ == "__main__":
    unittest.main()

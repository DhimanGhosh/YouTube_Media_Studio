"""Tests for local media-library discovery and faceted filtering."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from mutagen import MutagenError

from youtube_audio_video_downloader.services.media.media_library import (
    LibraryItem, _read_item, filter_library, scan_library, split_artists, video_thumbnail_bytes,
)
from youtube_audio_video_downloader.services.media.media_metadata import EditableMediaMetadata


def item(title: str, artist: str, album: str, year: int | None, media_type: str = "audio") -> LibraryItem:
    return LibraryItem(
        path=f"C:/{title}.mp3", title=title, album=album, artists=artist,
        year=year, duration_ms=1000, media_type=media_type, modified_ns=1,
    )


class MediaLibraryTest(unittest.TestCase):
    def test_acquisition_date_prefers_birth_time_and_never_uses_posix_ctime(self):
        for platform, stat, expected in (
            ("win32", SimpleNamespace(st_birthtime_ns=200, st_mtime_ns=100, st_ctime_ns=300), 200),
            ("win32", SimpleNamespace(st_mtime_ns=100, st_ctime_ns=300), 300),
            ("darwin", SimpleNamespace(st_birthtime=2.5, st_mtime_ns=100), 2_500_000_000),
            ("linux", SimpleNamespace(st_mtime_ns=100, st_ctime_ns=300), 100),
        ):
            with self.subTest(platform=platform), patch.object(Path, "stat", return_value=stat), patch(
                "youtube_audio_video_downloader.services.media.media_library.sys.platform", platform,
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.read_media_metadata",
                return_value=EditableMediaMetadata(),
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.MutagenFile",
                return_value=None,
            ):
                result = _read_item(Path("track.mp3"))
            self.assertEqual(result.downloaded_ns, expected)
            self.assertEqual(result.modified_ns, 100)

    def test_case_distinct_paths_remain_separate_on_case_sensitive_platforms(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            upper, lower = root / "Track.mp3", root / "track.mp3"
            upper.write_bytes(b"upper")
            lower.write_bytes(b"lower")
            if upper.samefile(lower):
                self.skipTest("Requires a case-sensitive filesystem")
            with patch(
                "youtube_audio_video_downloader.services.media.media_library.read_media_metadata",
                return_value=EditableMediaMetadata(),
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.MutagenFile",
                return_value=None,
            ):
                self.assertEqual({entry.path for entry in scan_library([root])},
                                 {str(upper.resolve()), str(lower.resolve())})

    def test_album_search_accepts_transliteration_without_matching_kaalia(self):
        songs = [item(title, artist, "Kal Ho Naa Ho (2003)", 2003) for title, artist in (
            ("Kal Ho Naa Ho", "Sonu Nigam"), ("Maahi Ve", "Shankar Mahadevan"),
            ("Pretty Woman", "Shankar Mahadevan"), ("It's the Time to Disco", "KK"),
        )]
        wrong = item("Jahan Teri Yeh Nazar Hai", "Kishore Kumar", "Kaalia (1981)", 1981)
        for query in ("Kaal Ho Na Ho", "Kal Ho Naa Ho", "kal-ho-na-ho", "KAL HO NA HO"):
            with self.subTest(query=query):
                self.assertEqual(filter_library([wrong, *songs], query=query), songs)
        self.assertEqual(filter_library(songs, query="Kaal Ho Na Ho", artists=["KK"]), [songs[3]])
        self.assertEqual(filter_library(songs, query="Kaal Ho Na Ho", year_to=2000), [])

    def test_search_handles_accents_and_small_typos_but_keeps_years_exact(self):
        song = item("Pyaar Mein Sau Uljhane", "Arijit Singh", "Café Music", 2003)
        for query in ("Pyar Uljhanne", "Arjit Singh", "cafe", "Arijti Singh", "Pyaar 2003"):
            with self.subTest(query=query):
                self.assertEqual(filter_library([song], query=query), [song])
        self.assertEqual(filter_library([song], query="Pyaar 2004"), [])
        self.assertEqual(filter_library([song], query="unrelated album"), [])

    def test_disappearing_files_do_not_abort_scan_and_empty_directories_are_watched(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "empty-album").mkdir()
            (root / "gone.mp3").write_bytes(b"temporary")
            directories = []
            with patch("youtube_audio_video_downloader.services.media.media_library._read_item",
                       side_effect=FileNotFoundError("removed while scanning")):
                self.assertEqual(scan_library([root], directories=directories), [])
            self.assertIn(str((root / "empty-album").resolve()), directories)

    def test_query_searches_all_metadata_fields(self) -> None:
        items = [item("Blue Sky", "One Artist", "Colors", 1998), item("Other", "Second", "Later", 2021)]
        self.assertEqual([value.title for value in filter_library(items, query="colors 1998")], ["Blue Sky"])

    def test_multiple_artists_and_year_range_form_one_queue(self) -> None:
        items = [
            item("One", "Alpha", "First", 1995),
            item("Two", "Beta & Guest", "Second", 2002),
            item("Three", "Gamma", "Third", 2015),
        ]
        result = filter_library(items, artists=["Alpha", "Beta"], year_from=1990, year_to=2005)
        self.assertEqual([value.title for value in result], ["One", "Two"])

    def test_artist_splitting_supports_common_separators(self) -> None:
        self.assertEqual(split_artists("One, Two & Three / Four"), ["One", "Two", "Three", "Four"])

    def test_scan_ignores_non_media_and_uses_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            song = root / "track.mp3"
            song.write_bytes(b"placeholder")
            (root / "notes.txt").write_text("no", encoding="utf-8")
            metadata = EditableMediaMetadata(title="Title", album="Album", artists="Artist", year="Released 2001")
            with patch("youtube_audio_video_downloader.services.media.media_library.read_media_metadata", return_value=metadata), patch("youtube_audio_video_downloader.services.media.media_library.MutagenFile", return_value=None):
                result = scan_library([root])
        self.assertEqual(len(result), 1)
        self.assertEqual(
            (result[0].title, result[0].album, result[0].year),
            ("Title", "Album (2001)", 2001),
        )

    def test_scan_does_not_append_an_existing_album_year_twice(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "track.mp3").write_bytes(b"placeholder")
            metadata = EditableMediaMetadata(
                title="Title", album="Album (2001)", artists="Artist", year="2001"
            )
            with patch(
                "youtube_audio_video_downloader.services.media.media_library.read_media_metadata",
                return_value=metadata,
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.MutagenFile",
                return_value=None,
            ):
                result = scan_library([root])

        self.assertEqual(result[0].album, "Album (2001)")

    def test_scan_tolerates_media_being_atomically_replaced(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            movie = Path(temporary) / "movie.mp4"
            movie.write_bytes(b"replacement in progress")
            with patch(
                "youtube_audio_video_downloader.services.media.media_library.read_media_metadata",
                side_effect=MutagenError("not a MP4 file"),
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.MutagenFile",
                side_effect=MutagenError("not a MP4 file"),
            ):
                result = scan_library([movie.parent])

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].title, "movie")
        self.assertEqual(result[0].duration_ms, 0)

    def test_video_thumbnail_prefers_embedded_download_artwork(self) -> None:
        with patch(
            "youtube_audio_video_downloader.services.media.media_library.artwork_bytes",
            return_value=b"embedded-cover",
        ), patch(
            "youtube_audio_video_downloader.services.media.media_library.shutil.which"
        ) as which:
            result = video_thumbnail_bytes("movie.mp4", 60_000)

        self.assertEqual(result, b"embedded-cover")
        which.assert_not_called()

    def test_video_thumbnail_falls_back_to_a_representative_frame(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            movie = Path(temporary) / "movie.mp4"
            movie.write_bytes(b"video")
            completed = Mock(returncode=0, stdout=b"video-frame")
            with patch(
                "youtube_audio_video_downloader.services.media.media_library.artwork_bytes",
                return_value=b"",
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.shutil.which",
                return_value="ffmpeg",
            ), patch(
                "youtube_audio_video_downloader.services.media.media_library.subprocess.run",
                return_value=completed,
            ) as run:
                result = video_thumbnail_bytes(movie, 100_000)

        self.assertEqual(result, b"video-frame")
        command = run.call_args.args[0]
        self.assertIn("10.000", command)
        self.assertIn("0:V:0", command)
        self.assertIn("scale=320:180:force_original_aspect_ratio=decrease", command)


if __name__ == "__main__":
    unittest.main()

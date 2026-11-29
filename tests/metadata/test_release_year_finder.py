"""Tests for Wikipedia album release-year parsing."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from youtube_audio_video_downloader.services.metadata.release_year_finder import (
    extract_release_year,
    find_album_release_year,
    _correction_score,
)


class ReleaseYearFinderTest(unittest.TestCase):
    def test_correction_keeps_title_identity_and_sequel_numbers(self) -> None:
        for requested, candidate, matched in (
            ("Kaho Naa Pyar Hai", "Kaho Naa... Pyaar Hai (soundtrack)", True),
            ("Kal Ho Na Ho", "Kal Ho Naa Ho", True),
            ("Vande Mataram", "Vande Mataram (album)", True),
            ("Dil Chahata Hai", "Dil Chahta Hai", True),
            ("Kaho Naa Pyar Hai", "Kaho Naa... Pyaar Hai (2025 film)", True),
            ("Kaho Naa Pyar Hai", "Kuch Naa Kaho", False),
            ("Dhoom", "Dhoom 2", False),
            ("Dhoom 2", "Dhoom 3", False),
            ("Dil Hai", "Dil To Hai", False),
            ("Hero", "Zero", False),
            ("Highway (Hindi)", "Highway (2014 Bengali film)", False),
            ("Unknown Album", "Rajesh Roshan", False),
        ):
            with self.subTest(requested=requested, candidate=candidate):
                self.assertEqual(bool(_correction_score(requested, candidate)), matched)

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_resolves_spelling_before_returning_canonical_title_and_year(self, api):
        search = {"query": {"search": [
            {"title": "Kaho Naa... Pyaar Hai"},
            {"title": "Kaho Naa... Pyaar Hai (soundtrack)"},
        ]}}
        api.side_effect = [search, search, {"query": {"pages": [{"revisions": [{
            "slots": {"main": {"content": "| released = 1999"}},
        }]}]}}]
        result = find_album_release_year("Kaho Naa Pyar Hai", correct_name=True)
        self.assertEqual(result, {
            "album_name": "Kaho Naa... Pyaar Hai", "year": "1999",
            "page_title": "Kaho Naa... Pyaar Hai (soundtrack)",
        })
        self.assertEqual(api.call_args.args[0]["titles"], result["page_title"])

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_rejects_ambiguous_typo_instead_of_choosing_first_search_result(self, api):
        api.return_value = {"query": {"search": [
            {"title": "Magic Nights (soundtrack)"}, {"title": "Magic Lights (soundtrack)"},
        ]}}
        with self.assertRaisesRegex(LookupError, "Multiple possible albums"):
            find_album_release_year("Magic Rights", correct_name=True)

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_correction_does_not_override_explicit_release_year(self, api):
        search = {"query": {"search": [{"title": "Kaho Naa... Pyaar Hai (soundtrack)"}]}}
        api.side_effect = [search, search, {"query": {"pages": [{"revisions": [{
            "slots": {"main": {"content": "| released = 1999"}},
        }]}]}}]
        result = find_album_release_year("Kaho Naa Pyar Hai", correct_name=True, release_year="2005")
        self.assertEqual(result["album_name"], "Kaho Naa... Pyaar Hai")
        self.assertNotIn("year", result)

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_corrects_name_even_when_page_has_no_release_year(self, api):
        search = {"query": {"search": [{"title": "Kaho Naa... Pyaar Hai (soundtrack)"}]}}
        api.side_effect = [search, search, {"query": {"pages": [{"revisions": [{
            "slots": {"main": {"content": "{{Infobox album|name=Kaho Naa... Pyaar Hai}}"}},
        }]}]}}]
        result = find_album_release_year("Kaho Naa Pyar Hai", correct_name=True)
        self.assertEqual(result["album_name"], "Kaho Naa... Pyaar Hai")
        self.assertNotIn("year", result)

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_year_disambiguates_equally_close_titles(self, api):
        search = {"query": {"search": [
            {"title": "Magic Nights (soundtrack)"}, {"title": "Magic Lights (soundtrack)"},
        ]}}
        def page(year):
            return {"query": {"pages": [{"revisions": [{
                "slots": {"main": {"content": f"| released = {year}"}},
            }]}]}}
        api.side_effect = [search, search, page("2000"), page("2001")]
        result = find_album_release_year("Magic Rights", correct_name=True, release_year="2001")
        self.assertEqual(result["album_name"], "Magic Lights")
        self.assertEqual(result["year"], "2001")

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._api")
    def test_api_error_is_not_reported_as_missing_album(self, api):
        api.return_value = {"error": {"code": "maxlag", "info": "Waiting for replication"}}
        with self.assertRaisesRegex(RuntimeError, "Wikipedia API error"):
            find_album_release_year("Album", correct_name=True)

    def test_extracts_year_from_released_infobox_field(self) -> None:
        text = "{{Infobox album\n| recorded = 2016\n| released = {{Start date|2017|6|3}}\n}}"
        self.assertEqual(extract_release_year(text), "2017")

    def test_does_not_use_unrelated_year(self) -> None:
        self.assertEqual(extract_release_year("Released in prose in 2017"), "")

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_retries_with_exact_film_query_when_soundtrack_search_is_noisy(
        self, api_mock
    ) -> None:
        api_mock.side_effect = [
            {"query": {"search": [{"title": "Rajesh Khanna"}]}},
            {"query": {"search": [{"title": "Aa Ab Laut Chalen"}]}},
            {
                "query": {
                    "pages": [{
                        "revisions": [{
                            "slots": {"main": {"content": "| release_date = 22 January 1999"}}
                        }]
                    }]
                }
            },
        ]

        result = find_album_release_year("Aa Ab Laut Chalen")

        self.assertEqual(result["year"], "1999")

    @patch("youtube_audio_video_downloader.services.metadata.release_year_finder._wikipedia_api")
    def test_find_again_skips_current_year(self, api_mock) -> None:
        api_mock.side_effect = [
            {
                "query": {
                    "search": [
                        {"title": "Example (1999 film)"},
                        {"title": "Example (2001 film)"},
                    ]
                }
            },
            {
                "query": {
                    "pages": [{
                        "revisions": [{
                            "slots": {"main": {"content": "| released = 1999"}}
                        }]
                    }]
                }
            },
            {
                "query": {
                    "pages": [{
                        "revisions": [{
                            "slots": {"main": {"content": "| released = 2001"}}
                        }]
                    }]
                }
            },
        ]

        result = find_album_release_year("Example", exclude_year="1999")

        self.assertEqual(result["year"], "2001")


if __name__ == "__main__":
    unittest.main()

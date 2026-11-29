"""Look up an album's release year from Wikipedia."""

from __future__ import annotations

import re

from youtube_audio_video_downloader.services.albums.wikipedia_tracks import _api
from youtube_audio_video_downloader.services.albums.album_names import normalize_album_name
from youtube_audio_video_downloader.utils.music_text import music_words, one_edit_apart


_YEAR = re.compile(r"\b(19\d{2}|20\d{2})\b")
_RELEASED_FIELD = re.compile(
    r"^\s*\|\s*(?:released|release_date)\s*=\s*(.+(?:\n(?!\s*\|).*)*)",
    re.IGNORECASE | re.MULTILINE,
)


def _wikipedia_api(params: dict[str, str], timeout: float) -> dict:
    payload = _api(params, timeout=timeout)
    if payload.get("error"):
        error = payload["error"]
        raise RuntimeError(f"Wikipedia API error: {error}")
    return payload


def extract_release_year(wikitext: str) -> str:
    """Extract the first year specifically from an infobox release field."""
    match = _RELEASED_FIELD.search(str(wikitext or ""))
    if not match:
        return ""
    year = _YEAR.search(match.group(1))
    return year.group(1) if year else ""


def _title_matches(requested: str, candidate: str) -> bool:
    requested_tokens = re.findall(r"[a-z0-9]+", requested.lower())
    candidate_tokens = re.findall(r"[a-z0-9]+", candidate.lower())
    size = len(requested_tokens)
    return bool(size) and any(
        candidate_tokens[index:index + size] == requested_tokens
        for index in range(len(candidate_tokens) - size + 1)
    )


def _album_title(title: str) -> str:
    return normalize_album_name(re.sub(r"\s*\((?:film|album)\)\s*$", "", title, flags=re.I))


def _correction_score(requested: str, candidate: str) -> int:
    """Keep whole-title identity, numbers, word order, and short words intact."""
    wanted, available = music_words(requested), music_words(_album_title(candidate))
    if not wanted or len(wanted) != len(available):
        return 0
    if wanted == available:
        return 2
    differences = [(left, right) for left, right in zip(wanted, available) if left != right]
    if len(wanted) < 2 or len(differences) != 1:
        return 0
    left, right = differences[0]
    return int(
        min(len(left), len(right)) >= 5
        and not left.isdigit() and not right.isdigit()
        and one_edit_apart(left, right)
    )


def find_album_release_year(
    album_name: str,
    timeout: float = 12.0,
    *,
    exclude_year: str = "",
    correct_name: bool = False,
    release_year: str = "",
) -> dict[str, str]:
    """Find a release year, optionally resolving a unique nearby album title.

    Name correction uses whole-title evidence and respects a supplied release year.
    Ordinary year-only lookups retain their existing exact-title matching behavior.
    """
    name = normalize_album_name(album_name)
    if not name:
        raise ValueError("Enter an album name before searching for its release year.")
    results: list[dict] = []
    seen_titles: set[str] = set()
    for query in (f'{name} soundtrack album', f'"{name}" film'):
        search = _wikipedia_api(
            {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": "8",
                "format": "json",
                "utf8": "1",
            },
            timeout,
        )
        for item in search.get("query", {}).get("search", []):
            title = str(item.get("title") or "").casefold()
            if title and title not in seen_titles:
                seen_titles.add(title)
                results.append(item)
        if not correct_name and any(
            _title_matches(name, str(item.get("title") or "")) for item in results
        ):
            break
    if not results:
        raise LookupError(f'No Wikipedia album page was found for "{name}".')
    if correct_name:
        scores = [_correction_score(name, str(item.get("title") or "")) for item in results]
        best = max(scores, default=0)
        relevant = [item for item, score in zip(results, scores) if score == best and score]
        identities = {music_words(_album_title(str(item["title"]))) for item in relevant}
        if len(identities) > 1 and not release_year:
            raise LookupError(f'Multiple possible albums match "{name}". Enter a more specific title.')
    else:
        relevant = [item for item in results if _title_matches(name, str(item.get("title") or ""))]
    if not relevant:
        raise LookupError(f'No Wikipedia page title matched "{name}" exactly enough.')
    ranked = sorted(
        relevant,
        key=lambda item: (
            "soundtrack" not in str(item.get("title", "")).lower(),
        ),
    )
    resolved = []
    for result in ranked:
        title = str(result.get("title") or "").strip()
        page = _wikipedia_api(
            {
                "action": "query",
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "titles": title,
                "format": "json",
                "formatversion": "2",
            },
            timeout,
        )
        pages = page.get("query", {}).get("pages", [])
        if not pages:
            continue
        revisions = pages[0].get("revisions", [])
        if not revisions:
            continue
        wikitext = str(revisions[0].get("slots", {}).get("main", {}).get("content") or "")
        year = extract_release_year(wikitext)
        if correct_name:
            identity = {"album_name": _album_title(title), "page_title": title}
            if year and year != exclude_year and (not release_year or year == release_year):
                identity["year"] = year
                if len(identities) == 1:
                    return identity
            resolved.append(identity)
            continue
        if year and year != exclude_year and (not release_year or year == release_year):
            return {"year": year, "page_title": title}
    if resolved:
        # A supplied year can disambiguate two equally close title spellings.
        matching_year = [item for item in resolved if item.get("year") == release_year]
        candidates = matching_year or resolved
        identities = {music_words(item["album_name"]) for item in candidates}
        if len(identities) > 1:
            raise LookupError(f'Multiple possible albums match "{name}". Enter a more specific title.')
        return next((item for item in candidates if item.get("year")), candidates[0])
    qualifier = "a different release year" if exclude_year else "a release year"
    raise LookupError(f'Wikipedia did not provide {qualifier} for "{name}".')

# Changelog

All notable changes to YouTube Media Studio are recorded here. Automated releases
promote curated `Unreleased` notes when present; otherwise they add commit subjects and
abbreviated hashes to the next version section.

## [2.24.0] - 2026-12-21

### Added

- Add a saved Latest downloaded library order for songs, videos, and albums, newest first with no date cutoff. Albums use their newest matching track's date, and indexed acquisition dates survive restarts and metadata edits at the same path.

### Fixed

- Restore macOS and Linux installer builds using size-bounded, checksum-pinned static FFmpeg and FFprobe binaries from a GitHub release mirror, replacing unavailable or changed upstream downloads.

## [2.23.3] - 2026-11-30

### Fixed

- Resolve clear album-title spelling and transliteration matches during Auto fill album, correct the editable album name, and use that identity for year, tracks, cover, and downloads. Keep ambiguous names and sequel numbers distinct.
- Replace the empty auto-fill result's No new data badge with Album not found, distinguish lookup failures from missing albums, and label unchanged successful metadata Already up to date.

## [2.23.2] - 2026-11-30

### Fixed

- Fit artist-name review rows to their editors so replacement text remains fully visible with the application theme and larger fonts.
- Restore macOS installer builds with checksum-verified Apple Silicon FFmpeg and FFprobe downloads, replacing unavailable FFmpeg 7.1 archives that blocked release publication.
- Save Crystalness changes immediately so the selected appearance survives closing and reopening the app, including when workspace-state persistence is disabled.

## [2.23.1] - 2026-11-26

### Fixed

- Apply the selected glass transparency to drop-down menus, nested submenus, and media-player context menus. Keep zero Crystalness and unsupported compositors opaque.
- Keep audio, video, jukebox, and other monochrome navigation icons visible on dark and glass backgrounds without requiring hover.

## [2.23.0] - 2026-11-26

### Added

- Add spelling-tolerant local library search for album names, songs, and artists. Queries such as Kaal Ho Na Ho find Kal Ho Naa Ho, handling doubled transliteration letters, accents, punctuation, and small typos while retaining artist, year, and media filters.
- Omit remix and DJ-version rows from individual-song album auto-fill, and reject those versions when matching original tracks.
- Add Find cover, Preview, Find year, and Find artists to Edit File and Edit Album. Suggestions remain editable and are saved only when the edit is applied.
- Start the first album's tracks immediately within the configured parallel worker limit. Each later album uses one shared configurable random delay rather than delaying every track; fully resolved album requests skip redundant AI preflight.
- Group Album Splitter and Jukebox Splitter under Download with the other download workflows.
- Use untinted native Windows glass for real background blur in the main window and Settings, with Desktop Acrylic as a fallback. Crystalness controls background transparency while text stays opaque, with an opaque zero setting and a color-treatment fallback on unsupported platforms.
- Make Crystalness progress smoothly across 0–100%, with a nearly opaque 1% setting and a clearly transparent upper end in both the main window and Settings.
- Jump directly to the clicked Crystalness slider position while preserving handle dragging and keyboard controls.
- Make the top menu bar follow the selected glass transparency instead of retaining an opaque black strip.

### Fixed

- Match small song-title transliteration differences such as Pyar Mein Sau Uljhanne Hai / Pyaar Mein Sau Uljhane when a verified YouTube upload also matches the album, singer credit, and full-song duration.
- Verify plausible Topic recordings using watch-page album, title, artist, and duration metadata; use a shorter identity-based fallback query to find full audio hidden by video-heavy search results.
- Remove quoted storefront album annotations from song titles, keeping Notun Premer Gaan and formatting version labels as Shaajo Shaajao - Female or Shaajo Shaajao - Male.
- Ignore Wikipedia citation markers in track titles, artist credits, and lengths.
- Resolve cover art against the exact release year and soundtrack track list, rejecting unrelated namesake singles and preventing Find cover from cycling through unverified releases.
- Prefer a full catalog album over a namesake Single/EP when Wikipedia is unavailable; keep ambiguity checks between full albums. Search without version qualifiers on fallback while still verifying the requested recording, including Sad and Reprise versions.
- Verify labeled song and singer credits in official descriptions to resolve omitted Reprise labels and catalog-confirmed duration corrections, including all nine Goodbye tracks.
- Reconcile missing track durations and singer-named versions against a verified album release, including Naqaab's Sunidhi Chauhan recording without confusing it with the Sonu Nigam version.
- Detect capitalization-only duplicate artist names in Fix artist names and propose one consistent spelling across the library, including artists outside the known alias list.
- Normalize YO YO Honey Singh and other casing, spacing, or hyphen variants to Yo Yo Honey Singh while preserving initials and acronyms such as KK and AR Rahman.
- Apply reviewed artist-name repairs to both artist and album-artist tags, remove duplicate credits, and keep case variants from blocking unambiguous longer-name suggestions.

## [2.22.0] - 2026-11-26

### Added

- Add Shuffle play, Shuffle play next, and Shuffle queue for playlists, selected songs, albums, and groups of selected albums or artists in the desktop media player.
- Support selecting multiple album cards. Shuffle queue appends the randomized batch after existing tracks; Shuffle play next inserts it immediately after the current track without interrupting playback. Both start playback when Now Playing is empty.

### Fixed

- Match individual album recordings when YouTube omits Wikipedia's male/female labels or uses a different label such as Duet, requiring matching album, song, singer credits, and duration before accepting the recording.
- Recognize catalog remix credits such as Pee Loon (remixed by DJ A-myth) as the corresponding Remix recording, while retaining checks against other versions and shortened uploads.
- Wrap media-player action buttons to keep the expanded playback controls readable.

## [2.21.0] - 2026-11-24

### Removed

- Remove Smart Library Curator from the Media Player and phone client, including AI recommendations, mix generation, and playlist taste processing.
- Retire experimental 3.x built-in AI and the beta update option. Restore main to the latest stable 2.x code and publish stable releases from main.

## [2.20.0] - 2026-11-24

### Added

- Add Queue album to album cards and open album headings to append all album tracks to Now Playing without interrupting playback, alongside Play album next.

## [2.19.6] - 2026-11-24

### Fixed

- Restore album auto-fill for Kabhi Alvida Naa Kehna and other Wikipedia soundtracks with languages formatted as lists.
- Preserve separate singer names and track languages when Wikipedia formats them as list items.
- Show album auto-fill warnings when hovering over the status badge, including Partially filled and No new data, and clear outdated warnings on retry.
- Fall back to an exact album and year match in the Apple Music catalog when Wikipedia has no usable track list, including non-film EPs such as Dilfek.
- Enable individual full-song search by default on album cards; turn it off to search for a full-album jukebox.
- Retry Wikipedia searches without the word soundtrack when it hides a film's track list, including Toolsidas Junior.
- Verify original watch-page titles when YouTube translates an official audio search result, such as Zakhmi appearing as Wounded.

## [2.19.5] - 2026-11-18

### Fixed

- Bundle trusted HTTPS certificates for macOS album lookup, cover previews, artwork embedding, and software updates.
- Reuse album artwork across concurrent track tagging and briefly cache failed requests to avoid repeated network delays.
- Preserve embedded player artwork when a replacement cover cannot be downloaded.
- Clarify the Terminal commands used to launch unsigned macOS releases.

## [2.19.4] - 2026-11-10

### Fixed

- Enable or disable an entire album directly from its collapsed header.

## [2.19.3] - 2026-11-10

### Fixed

- Bundle yt-dlp 2026.10.26 and show its age in diagnostics and logs without interrupting startup.
- Explain that packaged downloader tools are updated through the in-app software updater.
- Show release notes for every eligible version between the installed version and the available update.
- Restore collapsed and expanded album rows when reopening the workspace, including albums that need attention.
- Show a moving album-row preview, a closed-hand cursor, and an insertion line while reordering collapsed albums.

## [2.19.2] - 2026-11-10

### Fixed

- Limit individual-song imports from Wikipedia to Hindi, Bengali, and English when the source labels track languages.

## [2.19.1] - 2026-11-10

### Added

- Drag collapsed albums by the left-hand grip to rearrange the workspace and save the new order.
- Enable or disable a track directly from its collapsed header.
- Show a “Wiki length differs” badge beside tracks with a duration mismatch. Hover to see both lengths.

### Fixed

- Use verified recording credits and catalog durations to find standalone songs when Wikipedia lists a different length.
- Keep disabled albums and tracks out of subsequent downloads, including after a batch reports skipped items.
- Exclude Wikipedia's soundtrack duration totals from imported track lists.

## [2.19.0] - 2026-09-28

### Added

- feat: add per-album individual track search (`5ff2608`)
- feat: repair library sync and add parallel HTTP downloads (`490d591`)
- feat: centralize album split detection defaults (`1225a37`)
- feat: make local splitter sources explicit (`be02baf`)
- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: refresh compact layout after drawer changes (`15178b1`)
- fix: make media player responsive on portrait displays (`939e540`)
- fix: retain enrichment failure reasons and retry selection (`c7c7457`)
- fix: synchronize restored album defaults (`62d0029`)
- fix: right-align the Media Player menu control (`c4a3bc4`)
- fix: sync splitter source mode after auto-fill (`3b34f1b`)
- fix: preserve installer rollback artifacts (`3dbd2ff`)
- fix: make OTA upgrades replace the frozen runtime (`785aec4`)
- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #57 from DhimanGhosh/codex/album-individual-track-search (`96d90e6`)
- chore(release): v2.18.1 [skip ci] (`91e329e`)
- Merge pull request #56 from DhimanGhosh/codex/fix-media-player-portrait-layout (`9c424ff`)
- chore(release): v2.18.0 [skip ci] (`5425cdc`)
- Merge pull request #55 from DhimanGhosh/codex/library-download-ux-fixes (`689453c`)
- docs: explain stable library and download release changes (`ca92d16`)
- chore(release): v2.17.0 [skip ci] (`d5ae256`)
- Merge pull request #54 from DhimanGhosh/codex/album-settings-review-fixes (`4d9e84f`)
- Merge pull request #53 from DhimanGhosh/codex/album-splitter-defaults-in-settings (`37c5f75`)
- chore(release): v2.16.1 [skip ci] (`b2f8213`)
- Merge pull request #52 from DhimanGhosh/codex/right-aligned-media-player-button (`2d32695`)
- chore(release): v2.16.0 [skip ci] (`53e907e`)
- Merge pull request #51 from DhimanGhosh/codex/stable-media-gui-test-batches (`8f2d56b`)
- test: isolate every Qt multimedia lifecycle (`fb04cef`)
- test: isolate Qt multimedia release batches (`f775e4f`)
- Merge pull request #50 from DhimanGhosh/codex/local-file-splitter-source (`3f003f8`)
- chore(release): v2.15.4 [skip ci] (`50d22f6`)
- Merge pull request #49 from DhimanGhosh/codex/persistent-update-dialog (`53dcd3a`)
- test: cover live queue duration summary (`b199785`)
- test: align media player terminology (`67133cf`)
- Merge remote-tracking branch 'origin/release/2.x' into codex/persistent-update-dialog (`77062c9`)
- chore(release): v2.15.3 [skip ci] (`247213f`)
- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.18.1] - 2026-09-17

### Added

- feat: repair library sync and add parallel HTTP downloads (`490d591`)
- feat: centralize album split detection defaults (`1225a37`)
- feat: make local splitter sources explicit (`be02baf`)
- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: refresh compact layout after drawer changes (`15178b1`)
- fix: make media player responsive on portrait displays (`939e540`)
- fix: retain enrichment failure reasons and retry selection (`c7c7457`)
- fix: synchronize restored album defaults (`62d0029`)
- fix: right-align the Media Player menu control (`c4a3bc4`)
- fix: sync splitter source mode after auto-fill (`3b34f1b`)
- fix: preserve installer rollback artifacts (`3dbd2ff`)
- fix: make OTA upgrades replace the frozen runtime (`785aec4`)
- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #56 from DhimanGhosh/codex/fix-media-player-portrait-layout (`9c424ff`)
- chore(release): v2.18.0 [skip ci] (`5425cdc`)
- Merge pull request #55 from DhimanGhosh/codex/library-download-ux-fixes (`689453c`)
- docs: explain stable library and download release changes (`ca92d16`)
- chore(release): v2.17.0 [skip ci] (`d5ae256`)
- Merge pull request #54 from DhimanGhosh/codex/album-settings-review-fixes (`4d9e84f`)
- Merge pull request #53 from DhimanGhosh/codex/album-splitter-defaults-in-settings (`37c5f75`)
- chore(release): v2.16.1 [skip ci] (`b2f8213`)
- Merge pull request #52 from DhimanGhosh/codex/right-aligned-media-player-button (`2d32695`)
- chore(release): v2.16.0 [skip ci] (`53e907e`)
- Merge pull request #51 from DhimanGhosh/codex/stable-media-gui-test-batches (`8f2d56b`)
- test: isolate every Qt multimedia lifecycle (`fb04cef`)
- test: isolate Qt multimedia release batches (`f775e4f`)
- Merge pull request #50 from DhimanGhosh/codex/local-file-splitter-source (`3f003f8`)
- chore(release): v2.15.4 [skip ci] (`50d22f6`)
- Merge pull request #49 from DhimanGhosh/codex/persistent-update-dialog (`53dcd3a`)
- test: cover live queue duration summary (`b199785`)
- test: align media player terminology (`67133cf`)
- Merge remote-tracking branch 'origin/release/2.x' into codex/persistent-update-dialog (`77062c9`)
- chore(release): v2.15.3 [skip ci] (`247213f`)
- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.18.0] - 2026-09-15

### Added

- Parallel byte-range downloads for ordinary HTTP media, with validated ranges,
  bounded connections, transient retries, cancellation cleanup, and safe fallback.
- Automatic library scans after filesystem changes and completed batch items.
- Specific album/track failure reasons with instructions for retrying unfinished work.

### Fixed

- Refresh stays clickable during scans and recovers from scanner errors without an app restart.
- Album artwork updates invalidate cached covers after metadata edits or a forced refresh.
- Deleting an earlier queue item keeps the highlight on the playing song; failed file
  deletions retain their queue and playlist entries.
- Queue time rounds up to whole minutes, including totals greater than an hour.
- Download completion preserves the actual connection mode. Extra bars represent
  measured byte-range progress, and batch results retain each album's individual status.

### Changed

- Updated the README and illustrated beginner guide for the current menus, separate
  Settings window, local splitter sources, download recovery, and Media Player.
- Regenerated the documentation screenshots and repaired broken image links.
- Stable non-built-in-AI improvements continue on 2.x; built-in AI remains on 3.x.

## [2.17.0] - 2026-08-24

### Added

- feat: centralize album split detection defaults (`1225a37`)
- feat: make local splitter sources explicit (`be02baf`)
- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: synchronize restored album defaults (`62d0029`)
- fix: right-align the Media Player menu control (`c4a3bc4`)
- fix: sync splitter source mode after auto-fill (`3b34f1b`)
- fix: preserve installer rollback artifacts (`3dbd2ff`)
- fix: make OTA upgrades replace the frozen runtime (`785aec4`)
- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #54 from DhimanGhosh/codex/album-settings-review-fixes (`4d9e84f`)
- Merge pull request #53 from DhimanGhosh/codex/album-splitter-defaults-in-settings (`37c5f75`)
- chore(release): v2.16.1 [skip ci] (`b2f8213`)
- Merge pull request #52 from DhimanGhosh/codex/right-aligned-media-player-button (`2d32695`)
- chore(release): v2.16.0 [skip ci] (`53e907e`)
- Merge pull request #51 from DhimanGhosh/codex/stable-media-gui-test-batches (`8f2d56b`)
- test: isolate every Qt multimedia lifecycle (`fb04cef`)
- test: isolate Qt multimedia release batches (`f775e4f`)
- Merge pull request #50 from DhimanGhosh/codex/local-file-splitter-source (`3f003f8`)
- chore(release): v2.15.4 [skip ci] (`50d22f6`)
- Merge pull request #49 from DhimanGhosh/codex/persistent-update-dialog (`53dcd3a`)
- test: cover live queue duration summary (`b199785`)
- test: align media player terminology (`67133cf`)
- Merge remote-tracking branch 'origin/release/2.x' into codex/persistent-update-dialog (`77062c9`)
- chore(release): v2.15.3 [skip ci] (`247213f`)
- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.16.1] - 2026-08-23

### Added

- feat: make local splitter sources explicit (`be02baf`)
- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: right-align the Media Player menu control (`c4a3bc4`)
- fix: sync splitter source mode after auto-fill (`3b34f1b`)
- fix: preserve installer rollback artifacts (`3dbd2ff`)
- fix: make OTA upgrades replace the frozen runtime (`785aec4`)
- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #52 from DhimanGhosh/codex/right-aligned-media-player-button (`2d32695`)
- chore(release): v2.16.0 [skip ci] (`53e907e`)
- Merge pull request #51 from DhimanGhosh/codex/stable-media-gui-test-batches (`8f2d56b`)
- test: isolate every Qt multimedia lifecycle (`fb04cef`)
- test: isolate Qt multimedia release batches (`f775e4f`)
- Merge pull request #50 from DhimanGhosh/codex/local-file-splitter-source (`3f003f8`)
- chore(release): v2.15.4 [skip ci] (`50d22f6`)
- Merge pull request #49 from DhimanGhosh/codex/persistent-update-dialog (`53dcd3a`)
- test: cover live queue duration summary (`b199785`)
- test: align media player terminology (`67133cf`)
- Merge remote-tracking branch 'origin/release/2.x' into codex/persistent-update-dialog (`77062c9`)
- chore(release): v2.15.3 [skip ci] (`247213f`)
- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.16.0] - 2026-08-23

### Added

- feat: make local splitter sources explicit (`be02baf`)
- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: sync splitter source mode after auto-fill (`3b34f1b`)
- fix: preserve installer rollback artifacts (`3dbd2ff`)
- fix: make OTA upgrades replace the frozen runtime (`785aec4`)
- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #51 from DhimanGhosh/codex/stable-media-gui-test-batches (`8f2d56b`)
- test: isolate every Qt multimedia lifecycle (`fb04cef`)
- test: isolate Qt multimedia release batches (`f775e4f`)
- Merge pull request #50 from DhimanGhosh/codex/local-file-splitter-source (`3f003f8`)
- chore(release): v2.15.4 [skip ci] (`50d22f6`)
- Merge pull request #49 from DhimanGhosh/codex/persistent-update-dialog (`53dcd3a`)
- test: cover live queue duration summary (`b199785`)
- test: align media player terminology (`67133cf`)
- Merge remote-tracking branch 'origin/release/2.x' into codex/persistent-update-dialog (`77062c9`)
- chore(release): v2.15.3 [skip ci] (`247213f`)
- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.15.4] - 2026-08-23

### Added

- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: preserve installer rollback artifacts (`3dbd2ff`)
- fix: make OTA upgrades replace the frozen runtime (`785aec4`)
- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #49 from DhimanGhosh/codex/persistent-update-dialog (`53dcd3a`)
- test: cover live queue duration summary (`b199785`)
- test: align media player terminology (`67133cf`)
- Merge remote-tracking branch 'origin/release/2.x' into codex/persistent-update-dialog (`77062c9`)
- chore(release): v2.15.3 [skip ci] (`247213f`)
- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.15.3] - 2026-08-23

### Added

- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: carry enriched single tracks into album move (`174fe94`)
- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #48 from DhimanGhosh/codex/single-track-consolidator-move (`c63de16`)
- chore(release): v2.15.2 [skip ci] (`2e94ffc`)
- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.15.2] - 2026-08-23

### Added

- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: replace legacy Windows launcher during upgrade (`41a855b`)
- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #47 from DhimanGhosh/codex/windows-upgrade-executable-hotfix (`0f9acc9`)
- chore(release): v2.15.1 [skip ci] (`36b790c`)
- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.15.1] - 2026-08-23

### Added

- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: bundle Windows desktop runtime with installer (`6287b69`)
- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #46 from DhimanGhosh/codex/windows-python-runtime-hotfix (`45d1ef0`)
- chore(release): v2.15.0 [skip ci] (`b769855`)
- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.15.0] - 2026-08-23

### Added

- feat: add cloud profiles and menu navigation (`e57bd5f`)
- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #45 from DhimanGhosh/codex/google-cloud-profile (`03d8751`)
- chore(release): v2.14.0 [skip ci] (`f13f362`)
- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.14.0] - 2026-08-23

### Added

- feat: brand the Windows installer (`b6bb355`)
- feat: add desktop menus settings and queue actions (`0096377`)
- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: accept tracked album enrichment files (`543196d`)
- fix: enrich a selected album track only (`b5d490a`)
- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #44 from DhimanGhosh/codex/single-file-album-enrichment (`5a2dbaf`)
- chore(release): v2.13.0 [skip ci] (`6f99d22`)
- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.13.0] - 2026-08-23

### Added

- feat: ship resilient downloads and stable update channel (`b473a74`)

### Fixed

- fix: pin Windows FFmpeg release runtime (`f6c648d`)
- fix: clean every failed runtime download (`ea40e3c`)
- fix: clean failed runtime staging and reject ARM (`355da98`)
- fix: pin static Linux FFmpeg runtime (`f051899`)
- fix: use system FFmpeg for Linux releases (`bbc3908`)
- fix: enforce stable channel and queue position (`97b8fea`)
- fix: retry tagging and sync update channel status (`8aee164`)
- fix: open complete albums from player links (`eabc74a`)
- fix: retain prepared download paths (`07d1228`)
- fix: address release review edge cases (`6463ddb`)

### Changed

- Merge pull request #43 from DhimanGhosh/codex/windows-release-runtime-fix (`c7284f2`)
- Merge pull request #42 from DhimanGhosh/codex/linux-release-runtime-fix (`38405fb`)
- test: exercise staged FFmpeg media pipeline (`c178517`)
- Merge pull request #41 from DhimanGhosh/codex/download-recovery-v2.13.0 (`994fc40`)
- style: normalize new file endings (`17b748e`)
## [2.12.0] - 2026-08-17

### Added

- feat: add parallel download telemetry and library deletion (`fe02a1c`)
## [2.11.5] - 2026-08-17

### Fixed

- fix: make playback profiles non-destructive (`070c827`)

### Changed

- Merge pull request #38 from DhimanGhosh/codex/center-fullscreen-controls (`bc748e8`)
- refactor: centralize video display profile resolution (`da0c76c`)
## [2.11.4] - 2026-08-17

### Changed

- docs: publish complete annotated user guide (#37) (`e4cee11`)
## [2.11.3] - 2026-08-17

### Changed

- chore: clean optional config inputs and refresh docs (#36) (`390dc9d`)
## [2.11.2] - 2026-08-17

### Fixed

- fix: refine media library playback controls (#35) (`c0c9d4c`)
## [2.11.1] - 2026-08-17

### Changed

- test: organize suite by application area (#34) (`bb98f7c`)
## [2.11.0] - 2026-08-17

### Added

- feat: enhance Media Library organization and playback (#33) (`a11b1b6`)
## [2.10.2] - 2026-08-17

### Fixed

- fix: stop phone playback on disconnect (`90af2c3`)
## [2.10.1] - 2026-08-16

### Fixed

- fix: add persistent phone access switch (`9f33ccb`)
## [2.10.0] - 2026-08-16

### Added

- feat: add LAN mobile Media Library (`9e32784`)
## [2.9.6] - 2026-08-16

### Changed

- Improve playlist ordering and media filters (#29) (`960e3df`)
## [2.9.5] - 2026-08-13

### Changed

- Merge pull request #28 from DhimanGhosh/codex/fix-frozen-queue-overlay (`64f711a`)
- Fix frozen queue row after drag deletion (`0ea1c22`)
## [2.9.4] - 2026-08-12

### Fixed

- fix(package): add MIT and project metadata (`ba47599`)

### Changed

- Merge pull request #27 from DhimanGhosh/codex/package-metadata (`02fdef5`)
## [2.9.3] - 2026-08-12

### Fixed

- fix(package): include Python library guide in sdist (`ff8ea05`)

### Changed

- Merge pull request #26 from DhimanGhosh/codex/package-python-library-guide (`0dddc6a`)
## [2.9.2] - 2026-08-12

### Changed

- Merge pull request #25 from DhimanGhosh/codex/python-library-guide (`cf51aa0`)
- docs: add complete Python library guide (`d7c06d7`)
## [2.9.1] - 2026-08-12

### Fixed

- fix: version wheel filenames and verify upgrades (`3e13586`)

### Changed

- Merge pull request #24 from DhimanGhosh/codex/versioned-wheel-upgrades (`f13b5c1`)
## [2.9.0] - 2026-08-12

### Added

- feat: expose GUI workflows as a Python API (`4b058c5`)

### Changed

- Merge pull request #23 from DhimanGhosh/codex/python-library-api (`0d06a49`)
## [2.8.0] - 2026-08-12

### Added

- feat: run workspace jobs concurrently (#22) (`a0586b8`)
## [2.7.2] - 2026-08-12

### Fixed

- fix: preserve per-track artists in album editor (#21) (`2275401`)
## [2.7.1] - 2026-08-12

### Fixed

- fix: contain cropped video within playback area (#20) (`a641a0d`)
## [2.7.0] - 2026-08-12

### Added

- feat: add advanced video browsing and playback controls (#19) (`3ee400c`)
## [2.6.0] - 2026-08-12

### Added

- feat: separate media modes and add fullscreen video (#18) (`08b6fb6`)
## [2.5.4] - 2026-08-11

### Fixed

- fix: make library refresh and outputs reliable (#17) (`516641a`)
## [2.5.3] - 2026-08-11

### Changed

- Let the configured AI model semantically decide which saved playlist themes match a
  curator request, without fixed keyword mappings, and admit their member tracks as
  personal taste matches even when public catalogs do not carry the same descriptive tag.

## [2.5.2] - 2026-08-11

### Changed

- Personalize Smart Library Curator with playlist taste (#15) (`e92cfcd`)
## [2.5.1] - 2026-08-11

### Added

- Let Smart Library Curator learn bounded taste context from saved playlist names and
  their indexed tracks when ranking local suggestions or preparing a YouTube search.
- Add persistent path-based Media Library playlists with create, rename, delete,
  play, queue, and track removal controls; add tracks from track, album, artist, and
  playlist context menus or the main track/album action rows.
- Warn when a destination playlist already contains a selected file and let the user
  either skip duplicate paths while adding the remaining selection or add them anyway.

### Changed

- Give Edit File separate download-range and local-file trim-range fields, with an
  explicit offline trim action and action-specific controls so the ranges cannot mix.
- Present the desktop interface as one native window by removing the redundant inner
  title header and rounded outer inset while preserving native all-edge resizing.

## [2.5.0] - 2026-08-11

### Added

- Add album-wide artwork replacement and removal controls to Edit Album, including
  embedded-artwork coverage reporting and preserved-artwork behavior when unchanged.

### Fixed

- Restore native edge and corner window resizing on Windows, macOS, and Linux, and pause
  animated background effects during resize to prevent Windows flicker and UI stalls.

## [2.4.3] - 2026-08-11

### Added

- Add a public privacy policy covering local storage, credentials, optional diagnostics,
  third-party network services, retention, deletion, and user controls.

## [2.4.2] - 2026-08-11

### Fixed

- Keep overlapping background jobs from restoring output streams owned by deleted Qt
  workers, preventing album auto-fill track extraction from failing with an
  `OperationWorker has been deleted` error.

## [2.4.1] - 2026-08-10

### Added

- Add full-project high-level and low-level architecture documentation with Mermaid
  context, class, sequence, state, flowchart, deployment, and release views.

### Changed

- Move Audio Downloader and Video Downloader start/end timestamps into each individual
  batch entry so every song or video can select a different source interval.
- Make the Media Library album wheel advance one visual row per notch and let the main
  search field consume available width while the remaining controls fit their labels.

## [2.4.0] - 2026-08-10

### Added

- Add optional start and end timestamps to Audio Downloader and Video Downloader,
  using one validated native download range for both video and optional MP3 output.
- Add compact removable Media Library folder chips, explicit track-filter navigation,
  a clear-search action, and a resizable track/album browser with more album space.

### Changed

- Move Edit File trim timestamps into Song metadata, collapse Smart Library Curator
  until needed, and move library refresh to the page header.
- Remove the Duplicate links tab from desktop Utilities while preserving the existing
  command-line compatibility tool.

### Fixed

- Let the curator accept a semantic synonym only when its verifier cites an exact phrase
  from that song's bounded public evidence, avoiding false empty results for requests
  such as `Arijit sad Bengali` without weakening strict language validation.
- Rank query tokens as whole words, give every semantic candidate the same bounded
  evidence opportunity, and describe an empty result as inconclusive verification
  instead of claiming the local library contains no matching track.
- Preserve an artist selection when a user selects or plays a track, and apply that
  artist filter to both the track table and album browser until explicitly cleared.
- Skip the macOS symlink-only DMG assertion on Windows, where creating that alias
  requires an unrelated elevated developer privilege.

## [2.3.3] - 2026-08-10

### Fixed

- Use Agno's bounded DuckDuckGo evidence tool to promote recovered language requests
  into strict catalog-backed validation, reject conflicting language results, and
  collapse duplicate recordings indexed at different file paths.

## [2.3.2] - 2026-08-10

### Fixed

- Recover meaningful natural-language constraints omitted by the Smart Library Curator
  planning model and require independent evidence for them, preventing artist-only
  results from bypassing requested language, mood, tempo, genre, or activity filters.

## [2.3.1] - 2026-08-10

### Added

- Add a visible Smart Library Curator result-count control, natural-language count
  overrides, and Start mix playback that continues with verified same-language tracks.

### Changed

- Simplify Global Settings section labels and remove the generic Runtime requirements
  accordion from that page.
- Make Edit Album replace album, year, and the normal track Artist(s) across every song
  in the selected folder, then safely rebuild filenames from the preserved titles and
  new shared identity.

### Fixed

- Display and invoke the saved hosted provider and model in Smart Library Curator instead
  of incorrectly reporting the Ollama fallback identity.
- Reject curator language matches that conflict with or lack independent catalog/web
  evidence, preventing Hindi tracks from being labeled as Bengali by model assertion.
- Require the same independent corroboration for requested mood, activity, style, energy,
  and tempo filters, preventing upbeat tracks from being asserted as slow and suppressing
  unrequested model-invented traits from result explanations.
- Pass the configured library suggestion count into the curator instead of silently using
  its internal eight-result default.
- Replace Qt mnemonic ampersands in Global Settings titles so section names no longer
  render with stray underscores.

## [2.3.0] - 2026-08-10

### Added

- Add Agno-powered Smart Library Curator, which decomposes natural-language requests,
  searches only the indexed local library, verifies semantic music qualities with
  bounded public evidence, and ranks validated local tracks without automatic YouTube
  redirection.
- Add selectable Ollama, NVIDIA NIM, OpenAI, Anthropic, Google Gemini, Groq, Hugging
  Face Inference, OpenRouter, OpenCode Zen, and custom OpenAI-compatible providers with
  independent saved credentials and local Ollama fallback.
- Add Edit Album for album-wide metadata editing, including album-level Media Library
  context actions.

### Changed

- Organize Global Settings into focused persistent collapsible sections with clearer
  save/reset actions and provider-specific controls.
- Let Album Consolidator skip a repeated enrichment pass while still routing files and
  applying verified track indexing.

### Fixed

- Preserve an explicitly cleared hosted-provider key after save and restart.
- Use the configured local Ollama model through Agno and retry it directly when the
  selected hosted model cannot complete a request.
- Cap application Ollama requests at a 16K context window so models do not allocate an
  unused 262K KV cache and spill inference onto CPU on common GPUs.

## [2.2.4] - 2026-08-10

### Changed

- fix Ollama preflight timeout (#2) (`d20a54a`)
## [2.2.3] - 2026-08-10

### Changed

- fix AI provider settings and Ollama requests (`7d0512b`)
## [2.2.2] - 2026-08-04

### Fixed

- Prefer verified official YouTube audio jukeboxes during Album Splitter auto-fill,
  including chapter-backed uploads where the track list is not in the description.
- Normalize YouTube radio/playlist URLs to the selected video before extracting tracks,
  skip only out-of-range timestamp rows instead of rejecting the whole list, and keep
  numbered title variants such as `Tum Mile (2)` distinct.
- Log Album Splitter track-extraction failures and album-art preview outcomes in
  Live Logs.

## [2.2.1] - 2026-08-04

### Fixed

- Report Album Splitter auto-fill outcomes in Live Logs and show **No new data** when
  metadata lookup does not update any visible album fields or track rows.

### Documentation

- Document the per-Mac quarantine removal and optional ad-hoc signing commands needed
  to launch unsigned macOS DMG builds without an Apple Developer Program membership.

## [2.2.0] - 2026-08-04

### Added

- Add optional macOS Developer ID signing and Apple notarization for release builds so
  CI can publish Gatekeeper-trusted drag-and-drop DMGs when signing secrets are present.

## [2.1.1] - 2026-08-04

### Fixed

- fix: make macOS DMG drag-and-drop install (`d89b967`)
## [2.1.0] - 2026-08-03

### Added

- Add an optional Windows **Create a desktop shortcut** installer component while
  retaining the standard Start-menu shortcut, preserving the choice during maintenance,
  and removing both shortcuts during uninstall.

### Fixed

- Preserve conventional commits with empty bodies while parsing Git history so scoped
  `feat(...)` commits correctly trigger an automatic minor release.

## [2.0.9] - 2026-08-03

### Changed

- Replace the README banner's approximate waveform/play emblem with the exact packaged
  application logo and identify YouTube Media Studio consistently as AI-powered.
- Explain how hosted NVIDIA NIM, local Ollama, deterministic processing, and the
  separate SerpApi credential help users while preserving evidence-based safety gates.

## [2.0.8] - 2026-08-03

### Fixed

- Search SerpApi with the natural full `Title - Artist` filename context instead of an
  over-constrained keyword query that can suppress Google's song knowledge panel.
- Read nested album and movie cards from SerpApi knowledge-graph results and accept an
  exact title when Google credits at least one artist from a multi-artist filename.

## [2.0.7] - 2026-08-03

### Fixed

- Record automated release dates in the project timezone (`Asia/Kolkata`) rather than
  the GitHub runner's UTC calendar date.
- Correct the 2.0.6 changelog date to match its August 3 release time in India.

## [2.0.6] - 2026-08-03

### Changed

- Switch Setup into maintenance mode when an installed desktop copy is detected, with
  explicit Upgrade, Repair with fresh binaries, and Uninstall choices plus an optional
  application-data removal control.
- For upgrades and repairs, detect the registered location, close only a running process
  with the exact installed executable path, remove old program files and operating-system
  registration, then install and register the selected release automatically.
- Preserve settings, history, and application data during automatic upgrades.

### Removed

- Remove the Intel macOS installer from GitHub Actions, release artifacts, native build
  tooling, workflow tests, download instructions, and release-pipeline documentation.
  macOS desktop releases now target Apple silicon only, and the release tool rejects
  accidental Intel macOS builds.

### Fixed

- Prevent Windows upgrades from failing with `WinError 5: Access is denied` when the
  installed YouTube Media Studio executable is still running.
- Keep the Windows installer simulation isolated from the host operating system so the
  cross-platform release gate does not import Windows-only registry modules on Linux.

## [2.0.5] - 2026-08-02

### Changed

- Automated release with no new commit messages.

## [2.0.4] - 2026-08-02

### Added

- Display the installed application version persistently beneath the desktop sidebar
  and expose the same value through Qt application metadata and the native window title.
- Add an optional password-masked SerpApi key field to Global Settings so each user
  can supply their own Google Search API access without placing the credential in
  operation parameters or logs.
- Add conservative SerpApi song-metadata evidence for Album Enricher when the built-in
  Wikipedia and Apple catalog lookup cannot identify a usable album.
- Extract exact title, artist, film/album, and release-year relationships from
  structured Google knowledge data or independently agreeing search results, then use
  the resolved album with the existing artwork lookup.
- Add authenticated Google Images artwork fallback through SerpApi, accepting only
  safe square original images when the Apple catalog has no suitable cover.

### Changed

- Resolve the runtime version from installed package metadata with packaged and source
  fallbacks, and include distribution metadata in PyInstaller desktop builds so the GUI
  always follows the version selected by GitHub Actions.
- Centralize production identity values—including product, organization, distribution,
  executable, CLI, desktop, and Windows registration names—and derive every outbound
  service user-agent from the same runtime version instead of a hard-coded `2.0` value.
- Treat SerpApi as an optional third verification source for both deterministic and
  AI-assisted enrichment while continuing to protect populated local album metadata.
- Use paid Google searches only as a fallback when the Apple catalog did not produce a
  usable album, avoiding unnecessary SerpApi quota consumption.

### Fixed

- Remove the Media Library's hidden 250-row display cap so every scanned song and
  video remains visible, sortable, selectable, queueable, and playable.
- Promote curated `Unreleased` notes into the automatically selected release version
  so detailed user-facing changes are not left behind when GitHub Actions publishes a
  successful `main` build.

### Security

- Mask the SerpApi credential in the GUI and suppress request URLs and exception text
  that could expose the API key when a SerpApi request fails.

## [2.0.3] - 2026-08-02

### Changed

- Automated release with no new commit messages.
## [2.0.2] - 2026-08-02

### Changed

- Automated release with no new commit messages.
## [2.0.1] - 2026-08-02

### Changed

- Automated release with no new commit messages.
## [2.0.0] - 2026-08-02

### Added

- Native graphical installers for Windows, macOS, and Linux with an optional CLI component.
- Platform-integrated uninstallers for Windows Installed Apps, macOS, and Linux application menus.
- A CLI-only installer archive for 64-bit Raspberry Pi OS.
- A `youtube-media-studio-uninstall` removal command for Raspberry Pi installations.
- Native cross-platform build, test, checksum, and GitHub Release automation.

### Changed

- Limited the product to desktop GUI/CLI and Raspberry Pi CLI operation.
- Replaced the project guide with clean installation, development, build, and release instructions.
- Made Windows Start-menu shortcut creation robust for paths containing spaces.
- Remove private installer staging folders from `dist/` after a successful build.

### Fixed

- Allow year-qualified album folders to repair embedded album years and legacy
  multi-artist separators even when external metadata evidence is unavailable.

### Removed

- Non-desktop interfaces, services, dependencies, assets, tests, build tooling, and CI jobs.
- The Windows Linux-compatibility-layer build fallback.

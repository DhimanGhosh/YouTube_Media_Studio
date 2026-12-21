# YouTube Media Studio user guide

This is the complete desktop-application guide for a first-time user. It covers every
menu-accessible workspace, the controls inside each workspace, automatic internet and AI
assistance, the local Media Player, phone access, playback, and the checks to perform
before changing files. No Python or command-line knowledge is required.

For installation packages and platform requirements, see the
[main README](../README.md#download).

## Contents

- [Read the screenshots](#read-the-screenshots)
- [First-time setup](#first-time-setup)
- [How the interface works](#how-the-interface-works)
- [Screen reference](#screen-reference)
- [Configure application Settings](#configure-application-settings)
- [How AI and internet evidence work](#how-ai-and-internet-evidence-work)
- [Use Dashboard](#use-dashboard)
- [Find and download a song](#find-and-download-a-song)
- [Use Audio Downloader](#use-audio-downloader)
- [Use Video Downloader](#use-video-downloader)
- [Split an album or jukebox](#split-an-album-or-jukebox)
- [Reorder an album](#reorder-an-album)
- [Edit a local media file](#edit-a-local-media-file)
- [Edit an album folder](#edit-an-album-folder)
- [Enrich and organize an existing music folder](#enrich-and-organize-an-existing-music-folder)
- [Use Utilities](#use-utilities)
- [Use the local media player](#use-the-local-media-player)
- [Read Live Logs](#read-live-logs)
- [File-safety rules](#file-safety-rules)
- [Troubleshooting](#troubleshooting)

> [!IMPORTANT]
> Download only media you are authorized to use. Keep a backup before running metadata,
> editing, consolidation, or duplicate-removal operations over a
> valuable library. Test each workflow on a small copy first.

## Read the screenshots

Every screenshot in this guide was captured from the real desktop application at a
standard 1440 × 900 window size with an isolated empty profile. No personal library
paths, API keys, or user settings are present.

The cyan borders divide a screen into functional areas. Cyan numbers sit outside those
borders so the application's own labels remain visible. The numbered table immediately
after an image explains the matching area. A screenshot shows where a control is; the
text remains the authoritative description of what it does.

## Your first album in five steps

1. Open **Download → Album Splitter** from the menu at the top.
2. Enter the album name and use **Auto fill album**; review the songs it finds. For a
   jukebox URL, choose **YouTube URL** under Source media. For a file already on your
   computer, choose **Local file** and use **Browse**.
3. Choose an output folder with **Browse**. Check the songs you want and start the job
   with **Start album split**. You can open another workspace while it works.
4. Click **Media Player** at the top right. Add the output folder with **+** (add folder)
   if it is not already listed. Completed songs appear automatically; **Refresh**
   forces another scan at any time.
5. Open an album, select songs, and use the play or queue actions. The queue drawer
   lets you reorder songs while the current song continues playing.

If an album says **Needs attention**, read the error shown directly below that album's header.
It means one or more downloads or processing steps failed. Successful songs remain
available. Fix the named link or setting, leave unfinished songs checked, then run
again. **View → Live Logs** contains the detailed error and recovery attempts.

## First-time setup

1. Install and start **YouTube Media Studio** from the Windows Start menu, macOS
   Applications, or the Linux application menu.
2. Open **File → Settings…**. Select the application data directory, output quality,
   worker count, network retry behavior, and playback seek interval.
3. Decide whether AI should be enabled by default. Ordinary deterministic downloading,
   editing, timestamp parsing, and playback do not require AI.
4. If AI is needed, choose a provider and model. Hosted providers require the user's own
   key; local Ollama does not. Optionally add a SerpApi key for additional Google Search
   and Google Images evidence.
5. Select **Save and apply defaults**.
6. Choose **Download → Search Song** when only a plain-language description is known.
   Open a downloader or splitter directly from **Download** when the
   source URL is already known.
7. Use **View → Dashboard** for overall progress and **View → Live Logs** for the result
   of each individual item.

The installer bundles the desktop runtime and required media tools. Normal desktop use
does not require a separate Python, FFmpeg, FFprobe, Deno, or yt-dlp installation.
Upgrade and Repair replace program files while retaining settings, history, and
application data. Uninstall separately asks whether that data should also be removed.

On Windows, the Start-menu shortcut is always installed and **Create a desktop
shortcut** is optional. Upgrade and Repair preserve that choice unless it is changed.

### macOS unsigned builds

If macOS blocks an unsigned public DMG on first launch, drag the app to Applications and
run:

```sh
xattr -dr com.apple.quarantine /Applications/YouTubeMediaStudio.app
open /Applications/YouTubeMediaStudio.app
```

If needed, apply a local ad-hoc signature and remove quarantine again:

```sh
codesign --force --deep --sign - /Applications/YouTubeMediaStudio.app
xattr -dr com.apple.quarantine /Applications/YouTubeMediaStudio.app
open /Applications/YouTubeMediaStudio.app
```

## How the interface works

The standard top menu bar opens every workspace. **Download** contains search and
download tools and splitters; **Organize** contains reorder, consolidation, and utilities;
**Edit** contains file and album editors; **View** contains Dashboard and Live Logs; and
the dedicated **Media Player** action opens playback directly. Menu icons mirror each tool, and logical separators divide related
commands. A selected workspace remains available while other jobs run in the background.
The application disables only the run button for a workspace that already has a job,
preventing that same task from being started twice.

- **Browse** selects a local file or folder without typing its path.
- **Use AI for this task** is saved separately for each supported workspace.
- **Off = internet search + deterministic verification only** means internet/catalog
  helpers can still be used; only language-model calls are disabled.
- **Open output** opens the latest completed output folder.
- The bottom **Stop** button requests cancellation of every active workspace job. Wait
  for the cancellation result in Live Logs before changing or deleting involved files.
- **Version x.y.z** below the compact visualizer in the bottom status area is the
  installed application version. Include it in a bug report.
- Form state, output folders, statuses, and history are restored after restart when
  workspace persistence is enabled in **File → Settings…**.

## Screen reference

| Menu workspace | Primary purpose | Detailed section |
| --- | --- | --- |
| **Dashboard** | Monitor session activity and open common workspaces. | [Use Dashboard](#use-dashboard) |
| **Search Song** | Turn a plain-language request into previewable YouTube matches. | [Find and download a song](#find-and-download-a-song) |
| **Audio Downloader** | Download tagged MP3s or retag existing MP3 files. | [Use Audio Downloader](#use-audio-downloader) |
| **Video Downloader** | Scan qualities and download full or timestamp-bounded video/audio. | [Use Video Downloader](#use-video-downloader) |
| **Album Splitter** | Auto-fill or manually define one album and split it into tagged tracks. | [Album Splitter](#album-splitter) |
| **Jukebox Splitter** | Split a mixed compilation with per-track metadata. | [Jukebox Splitter](#jukebox-splitter) |
| **Track Reorder** | Drag album tracks into order and rewrite only track-number tags. | [Reorder an album](#reorder-an-album) |
| **Edit File** | Retag, trim, redownload, or save non-destructive video playback framing. | [Edit a local media file](#edit-a-local-media-file) |
| **Edit Album** | Apply shared album metadata/artwork behavior to a folder. | [Edit an album folder](#edit-an-album-folder) |
| **Album Consolidator** | Enrich metadata, then route verified tracks to album folders. | [Enrich and organize](#enrich-and-organize-an-existing-music-folder) |
| **Utilities** | Format artist credits and parse timestamp text into JSON. | [Use Utilities](#use-utilities) |
| **Live Logs** | Inspect, copy, clear, or save detailed operation output. | [Read Live Logs](#read-live-logs) |
| **Media Player** | Scan, filter, play, queue, playlist, and serve local media. | [Use the local media player](#use-the-local-media-player) |

## Configure application Settings

Choose **File → Settings…** or press `Ctrl+,` to open the separate, resizable Settings
window. Select a category on the left, edit its controls on the right, then select
**Save and apply defaults**. The processing workspaces remain available behind this
non-modal window. **Reset app** clears tool forms,
saved provider credentials/models, saved state, and restored defaults; it does not act as
a media-player deletion command. Saved playlists and media files are preserved even
when configured library folders are cleared.

The category list contains Software updates, Connected services, Batch processing and
network, Audio and metadata, Media playback, AI providers and online evidence,
Application behavior and privacy, and Storage and appearance.

### Settings screen tour

The left category list switches between these screens. In every Settings screenshot,
**1** is the reset/save area and **2** is the selected category's controls. Choose
**Save and apply defaults** after editing. Close the window to return to your job.

| Category | What to use it for |
| --- | --- |
| Software updates | Check the installed version, choose the stable 2.x channel, and install an update. |
| Connected services | Optional Google sign-in, backup, restore, and playlist import. |
| Batch processing and network | Parallel workers, per-download connections, delays, and retries. |
| Audio and metadata | Sound quality, album ordering, and silence-splitting defaults. |
| Media playback | Seek distance and remembered video framing. |
| AI providers and online evidence | Optional provider, model, and credentials. |
| Application behavior and privacy | Save workspace state and control optional diagnostics. |
| Storage and appearance | Application data location and appearance preferences. |

![Batch processing and network](media/user-guide/workspaces/global-settings-processing.png)

![Audio and metadata](media/user-guide/workspaces/global-settings-audio-playback.png)

![Media playback](media/user-guide/workspaces/global-settings-playback.png)

![AI providers](media/user-guide/workspaces/global-settings-ai.png)

![Application behavior and privacy](media/user-guide/workspaces/global-settings-behavior-storage.png)

![Storage and appearance](media/user-guide/workspaces/global-settings-storage.png)

![Connected services](media/user-guide/workspaces/global-settings-services.png)

![Software updates](media/user-guide/workspaces/global-settings-updates.png)

### Google Cloud Profile

Google sign-in is optional and is not used for application updates. Under **Connected
services**, select the Google OAuth desktop-client JSON supplied for the application,
then choose **Sign in with Google**. Authorization opens in the system browser; the
refresh token is kept in the operating-system credential vault.

- **Back up now** writes portable settings and playlist identities to the application's
  private Google Drive app-data area.
- **Restore** applies those settings and matches playlist identities against media
  indexed on this machine. Restart to apply every restored preference.
- **Automatically back up** syncs later playlist and saved-setting changes.
- **Import YouTube playlist** lists the signed-in user's playlists and imports locally
  matched songs into the player.
- **Disconnect** revokes the account token and removes it from this device.

The backup never contains media files, local paths, API/provider keys, OAuth tokens, or
crash reports. Tracks unavailable in the current machine's library are reported and are
not downloaded automatically. Consequently, users may use the same Google account on
multiple machines while keeping each machine's media storage independent.

### Batch processing and network

- **Parallel workers** controls how many independent items can run together, up to the
  safe machine-specific maximum shown by the control.
- **Connections per download** sets the maximum connections for each source (1–32,
  default 8). Ordinary HTTP media uses parallel byte ranges after the server proves
  it supports them; DASH/HLS uses parallel fragments. Small files, live streams,
  timestamp-only downloads, and servers that reject ranges can use one connection.
  The transfer panel explains a range fallback. Parallel workers controls separate
  albums/tracks; connections controls pieces of each source. For example, 3 workers
  and 4 connections can transfer 3 independent items with up to 12 connections.
  Separate workspace jobs each have their own worker pool.
- **Minimum delay / Maximum delay** define randomized pacing between download requests.
- **Retries** is the bounded number of attempts for retryable work.
- **Retry delay** is the normal wait between failed attempts.
- **Rate-limit wait** is the longer pause used when a service asks the app to slow down.
- **Downloader diagnostics…** reports yt-dlp age, FFmpeg, FFprobe, Deno, and
  detected browser-cookie support. Source checkouts can update yt-dlp directly.
  Packaged installations receive downloader updates through app releases.

### Audio, metadata, and playback

- **Default MP3 bitrate** offers 320, 256, 192, or 128 kbps.
- **Default sample rate** offers 44.1 or 48 kHz.
- **Album track ordering** uses verified Wikipedia ordering and compresses a downloaded
  subset to `1..N` when enabled.
- **Album silence threshold**, **Album minimum silence**, and **Album minimum track**
  control fallback silence detection when explicit timestamps are unavailable.
- **Album trim padding** retains a small amount around detected boundaries. These four
  saved defaults apply to every Album Splitter job and are no longer repeated in its
  workspace form.
- **Seek interval** is used by the `<<` and `>>` player buttons and the Left/Right keys.
  Shift+Left/Right seeks twice this number.
- **Crop/aspect memory** off means each newly loaded video starts at Default. On carries
  the last display choices to the next video and the next application session.

Supported primary providers are Ollama, NVIDIA NIM, OpenAI, Anthropic, Google Gemini,
Groq, Hugging Face Inference, OpenRouter, OpenCode Zen, and a custom
OpenAI-compatible endpoint. Each provider retains its own draft key, model, and base
URL when the provider selector changes. Keys are password-masked and never printed in
operation logs.

- **Provider base URL** is normally filled automatically. Enter it for a custom
  OpenAI-compatible endpoint.
- **Ollama local / fallback** is the local model used directly when Ollama is primary or
  after a hosted provider fails.
- **SerpApi key** does not run a language model. It supplies optional Google Search and
  Google Images evidence when built-in catalog sources are insufficient.

Changing the application-data folder safely copies existing application data and takes
effect on the next start. Crash reporting is local and opt-in. **Open data folder** opens
the exact active location.

**Crystalness** controls the background transparency without fading text. On Windows 11
22H2 or newer, the app and Settings use untinted native glass blur, with Desktop Acrylic
as a fallback. Higher values expose
more of the blurred desktop; zero restores an opaque background. Windows transparency
settings and compositor availability can affect the effect. Other platforms retain the
glassy color treatment and report that native desktop blur is unavailable. Click anywhere
on the slider to jump directly to that level, or drag its handle to adjust it gradually.
Crystalness changes are saved automatically and restored when the app reopens, even
when workspace-state persistence is disabled. Use **Save and apply defaults** to persist
other edited global defaults.

Application updates use public GitHub Releases and require no Google sign-in. The
stable 2.x channel is used for all updates.
Use the dedicated, expanded **Software updates** section or choose **Help → Check for
Updates…** from the application menu bar. Every normal application launch also starts
the same check on a background thread. It stays silent when the installed version is
current and automatically opens the update dialog when a newer release exists on the
selected channel.

## How AI and internet evidence work

AI is optional and never replaces the application's evidence and safety rules.

1. A workspace with **Use AI for this task** enabled may ask the selected provider to
   understand, preflight, extract, rank, or verify information.
2. A hosted-provider failure falls back to the configured Ollama model when available.
3. If neither model is usable, the workflow continues with deterministic rules and
   supported internet/catalog evidence where possible.
4. Ambiguous or conflicting identity evidence leaves a file unchanged for review.

The per-workspace switch controls model calls, not all network use. For example, Album
Splitter can still search Wikipedia, catalogs, cover sources, and YouTube when AI is
off. The footer and Live Logs identify the effective path:

- `[AI-PROVIDER]` — selected model provider used;
- `[AI-PROVIDER-FALLBACK]` — hosted provider failed and Ollama was tried;
- `[AI-NOT-USED]` — no model call was necessary;
- `[AI-STATIC-FALLBACK]` — deterministic processing continued without a model;
- `[AI-REVIEW]`, `[METADATA-REVIEW]`, or `[AGENT-REVIEW]` — safety rules left the
  item unchanged.

Provider and SerpApi requests may count against the user's own plan or quota.

## Use Dashboard

![Dashboard](media/user-guide/workspaces/dashboard.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Readiness card | Shows whether the application is ready and summarizes AI-assisted background workflows. |
| 2 | Jobs started | Count of tasks started in this session. |
| 3 | Completed | Count of completed tasks. |
| 4 | Failed | Count of failed tasks. |
| 5 | Default workers | Current shared parallel-worker value. |
| 6 | Quick launch | Opens Media Player, Search Song, downloaders, splitters, Track Reorder, Edit File, Album Consolidator, or Utilities. |
| 7 | Session history | Shows time, workflow, status, item count, and detail. **Clear** removes displayed session history and counters, not media. |

Dashboard is a monitor and launcher. It does not contain media-job inputs. A background
job remains active if another page is opened.

## Find and download a song

![Search Song workspace](media/user-guide/workspaces/search-song.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Enable model-assisted request understanding or use deterministic internet search only. |
| 2 | Request | Describe a song, artist, album, film, video, or jukebox and choose 1–12 results. |
| 3 | Understood request | Review the interpreted title, artist, collection, and intended media type. |
| 4 | YouTube matches and routing | Preview a match, select one row, choose its destination workspace, then use the selected result. |

From scratch:

1. Enter identifying text such as song title, singers, film/album, language, or the fact
   that the request is a full jukebox.
2. Choose the maximum result count and select **Understand and search**.
3. Confirm the **Understood request**. If the identity is wrong, make the request more
   specific and search again.
4. In **YouTube matches**, compare title, channel, duration, and view count. Use **Play
   preview** when available.
5. Select exactly one row.
6. Choose **Audio Downloader (MP3 + metadata)**, **Video Downloader**, **Album
   Splitter**, or **Jukebox Splitter** under **Send selected result to**.
7. Select **Use selected result**, then verify every populated field on the destination
   page before starting work.

## Use Audio Downloader

![Audio Downloader workspace](media/user-guide/workspaces/audio-downloader.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Enables optional preflight and post-download metadata verification. |
| 2 | Audio job | Add/import songs, select download or retag mode, choose output, optional reporting, overwrite policy, and start. |
| 3 | Song editor | Expand/collapse or remove one song and edit all fields belonging to that item. |

### Download MP3 files

1. Select **Add song** for each item, or **Import JSON** for an existing batch.
2. Enter **Ytb Link**, **Title**, **Album**, comma-separated **Artists**, cover URL,
   release year, and optional track number.
3. Use **Start Timestamp** and **End Timestamp** to download a range. Accepted forms are
   seconds, `MM:SS`, or `HH:MM:SS`; a blank end means the end of the source.
4. Leave **Download · Enabled** on for items that should run. Disable it to keep a row in
   the batch without processing it.
5. Use **Preview** to inspect a cover URL, **Find cover** to search for a square image,
   and **Find year** to search release evidence.
6. Choose an optional output folder. Otherwise the saved default is used.
7. Leave **Write result report** off unless a machine-readable JSON summary is needed.
8. Decide whether an existing destination MP3 may be overwritten, then select **Start
   audio job**.

The output filename is generated from `Title - Album - Artists`. The saved MP3 receives
title, album, normalized artists, year, artwork, and track numbering. Download pacing,
retries, bitrate, sample rate, worker count, and connections come from **File → Settings…**.
The activity card and Live Logs update during transfer; fragment lines include the
segment position when the source exposes it.

### Tag existing MP3 files

Change **Mode** to **Tag existing MP3 files**. The YouTube and download-range controls
are replaced by **MP3 File Path**. The app updates tags and the normalized filename
without downloading media. Review **Overwrite existing MP3 files** carefully when a
normalized destination already exists.

## Use Video Downloader

![Video Downloader workspace](media/user-guide/workspaces/video-downloader.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Optional operation preflight and consistency checks. |
| 2 | Video job | Add/import video rows, select audio behavior, output folders, merge container, report, and overwrite policy. |
| 3 | Video editor | Paste the URL; title and available qualities are scanned automatically. Set optional range and enable/disable the row. |

1. Select **Add video** or **Import JSON**.
2. Paste **Ytb Link**. After a short pause the app scans the source, fills the file name
   when blank, and enables the available **Quality** choices.
3. Enter optional **Start Timestamp** and **End Timestamp** for a partial download.
4. If an MP3 format is selected, choose **MP3 only when selected** or **Selected video
   and MP3**.
5. Choose separate optional video and audio output folders.
6. Select the merge container: MP4, MKV, or WebM.
7. **Write result report** is disabled by default. Enable it only when a machine-readable
   batch result is useful.
8. Enable overwrite only when replacing an existing output is intentional.
9. Select **Start video job** and confirm the final path in Live Logs.

The connection strip represents actual yt-dlp transfer capability. Several blocks are
active for segmented DASH/HLS media; one block is active for a progressive source that
does not publish independently downloadable fragments. The app never invents per-part
percentages.

### Monitor downloads

![Download activity panel](media/user-guide/workspaces/download-activity.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Download activity | Read overall percentage, downloaded/total size, speed, ETA, and active/available connection blocks. |

Audio Downloader, Video Downloader, Album Splitter, Jukebox Splitter, and the Edit File
replacement action use the same activity panel. **Live Logs** simultaneously receives
compact `[DOWNLOAD]` lines with the same values and a segment index/count when yt-dlp
exposes fragmented progress. There is one main bar for the source download. Thin bars
appear only for real HTTP byte ranges and show each range's own progress. The bottom
application bar describes the overall job, which can still be splitting or tagging
after the source download reaches 100%. Completion keeps the actual transfer mode;
it no longer replaces parallel-transfer information with a generic single-stream message. Live Logs also show yt-dlp version age, selected
player client, browser-cookie fallback, 403 recovery, and exponential backoff.

### Local files and errors, illustrated

![Local album source](media/user-guide/workspaces/album-local-file.png)

Choose **Local file** in **Source media**, then **Browse** to select audio or video
already on your computer. You do not need a YouTube URL. In this screenshot, **1** is
the optional AI switch, **2** is the job/output area, and **3** is the album editor.

![An album needing attention](media/user-guide/workspaces/album-needs-attention.png)

This example shows an unavailable local source. The same numbered areas apply; the
reason and retry instruction appear directly under the album header in **3**. Choose
a valid source with Browse, then select **Start album split**. Your successful downloads
are unchecked automatically, so you can concentrate on the unfinished items.

### Parallel albums and individual-song links

Album Splitter shares one worker pool across the submitted batch. A full jukebox album
occupies one worker while it downloads, splits, and tags. Individual-song albums put
each selected song into that same pool, so several songs—even from different albums—
can run together. **File → Settings… → Batch processing and network → Parallel workers**
sets this limit. The UI runs separately from these workers.

The first album starts its track downloads immediately within the worker limit;
one album has no configured startup wait. Each later album shares one random start
delay across its tracks, using the existing minimum/maximum delay settings. Fully
resolved per-track album links skip redundant AI preflight; service validation,
existing-file checks, and download retry/backoff still run.

## Split an album or jukebox

Use **Album Splitter** for one release whose tracks share album metadata. Use **Jukebox
Splitter** for a mixed compilation in which each track may have a different album,
artist, year, and cover.

### Album Splitter

![Album Splitter workspace](media/user-guide/workspaces/album-splitter.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | AI on adds track-list extraction/validation; off keeps internet search and deterministic parsing. |
| 2 | Album extraction job | Add/import albums, choose output and silence controls, report/temp/overwrite behavior, then start. |
| 3 | Album editor | Enter the album identity; use full auto-fill or individual lookup buttons; add, import, extract, and review tracks. |

#### Automatically fill an album

This is the complete **Auto fill album** workflow:

1. Enter the album name. Include a four-digit year in the name when two releases share
   the same title; an explicitly entered year is treated as strong evidence.
2. Select **Auto fill album**. A clear spelling or transliteration match automatically
   corrects the album name before looking up its tracks and cover—for example,
   `Kaho Naa Pyar Hai` can resolve to `Kaho Naa... Pyaar Hai`. Ambiguous near matches
   are not automatically selected; use a more specific title or release year.
3. **Search individual full songs** is enabled by default. It reads Wikipedia's track
   list, or an exact album/year match in the Apple Music catalog when Wikipedia has no
   usable list, and finds a separate full-length YouTube audio source for every song.
   Turn it off to find a timestamped full-album/jukebox source.
   Remix and DJ-version rows are omitted. Shared matching rules handle spelling and
   transliteration differences, using album, singer, duration, and version evidence
   before accepting a recording. A second, shorter search helps locate full Topic audio.
4. The app also searches online release evidence for the year and square cover art.
5. When a full-album source is found, the app immediately extracts timestamped tracks
   and singer credits from its description. With the workspace AI switch on, the
   configured model assists extraction and the result is independently validated. With
   AI off, internet metadata and deterministic parsing are used.
6. In individual-song mode, the single source field is cleared and the app builds one
   row per Wikipedia track. Only close-duration audio/lyrical matches are enabled.
7. The album row reports the stage—finding metadata, extracting tracks, completed, or a
   specific failure. **Album not found** means no usable album match was found;
   **Lookup failed** identifies a service or connection error. A successful lookup
   that repeats existing metadata shows **Already up to date**. Live Logs lists each source.
8. Review every populated value. Auto-fill is a starting point, not permission to skip
   identity, boundary, artist, and artwork checks.

Auto-fill can populate **Release Year**, **Album Art**, **Source media**, and **Tracks**.
Storefront release annotations such as `(From "Ballabhpurer Roopkotha")` are removed
from song titles. Gender labels are retained as `Shaajo Shaajao - Female` or
`Shaajo Shaajao - Male`; titles without a version remain simply `Notun Premer Gaan`.
It does not select the final output/overwrite policy or approve the job on the user's
behalf.

#### Correct one field manually

- Choose **YouTube URL** in **Source media** to paste or find an online source.
- Choose **Local file** and **Browse…** to select audio/video already downloaded by
  another tool. The source is never deleted or replaced.
- With individual-song search disabled, **Find on YouTube** finds a timestamped
  full-album result and starts track extraction. Repeated presses exclude every result
  already returned for that album.
- Leave **Search individual full songs (Wikipedia or music catalog)** on when using
  **Find on YouTube** or **Auto fill album** to populate separate full-song links instead
  of searching for a jukebox. This switch is on by default on every album card.
- **Find year** searches Wikipedia release evidence.
- **Find cover** verifies a square cover against the release year and available
  track evidence. If the verified cover is already selected, it reports that instead
  of rotating through unrelated releases with the same name.
- **Preview** downloads at most the preview limit and opens the current HTTP(S) cover in
  a dialog without writing it to a media file.
- **Import timestamps** opens a preview-required parser dialog and adds all accepted
  rows.
- **Extract tracks** reads timestamp and singer information from the current YouTube
  description.
- **Add track** creates a blank row for manual title, source link, start/end, and artist.
- **Remove** deletes only that editor row, not a downloaded file.

If the extracted first track does not start at `00:00:00`, the app shows a warning.
Verify it manually because an incorrect first boundary shifts the entire album.

#### Album job controls

- **Download** disables an album or track without deleting its entered data.
- **Track numbering** writes sequential track tags when enabled.
- Silence detection and trim behavior use the saved values under **File → Settings… →
  Audio and metadata**.
- **Keep temporary source audio** is useful for diagnosis but consumes extra disk space.
- **Write result report** records batch outcomes when explicitly enabled; it is disabled
  by default in every downloader and splitter.
- **Overwrite existing tracks** permits replacement; leave it off for the safest first
  run.

### Jukebox Splitter

![Jukebox Splitter workspace](media/user-guide/workspaces/jukebox-splitter.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Controls AI-assisted mixed-track extraction and metadata validation. |
| 2 | Jukebox extraction job | Add/import compilations, choose output/temp/report/overwrite behavior, and start. |
| 3 | Jukebox editor | Name the compilation, find/paste its link, enable numbering, then add or extract tracks. |
| 4 | Shared defaults reminder | Worker, retry, delay, bitrate, and sample-rate values come from **File → Settings…**. |

Jukebox track rows contain **Start**, **End**, **Album**, **Artists**, **Album Art**, and
**Release Year** because the values may differ for every song. After extraction, each
track can use **Find album**, **Find artists**, **Find year**, **Find cover**, and cover
**Preview**. A catalog metadata lookup updates album, artists, year, and art as one
consistent unit instead of mixing unrelated results.

The Jukebox **Source media** row offers the same explicit **YouTube URL** and **Local
file** choices. Local sources use manual track timings and are never deleted or replaced.

Mashup, remix, and lo-fi titles are not blindly auto-enriched as ordinary releases.
Review all boundaries and identities before selecting **Start jukebox split**.

### Timestamp import dialog

![Timestamp import dialog](media/user-guide/dialogs/timestamp-import.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Timestamp text | Paste one timestamped track per line. Add `by Artist` when known. |
| 2 | JSON preview | Inspect the exact structured tracks after selecting **Preview JSON**. |
| 3 | Dialog actions | **Add parsed tracks** stays disabled until a successful preview; Cancel leaves the album unchanged. |

The title-case option controls whether the parser normalizes casing. **Unknown artist**
is used only where a line supplies no artist. In Utilities, choose an `end` field for a
jukebox or `stop` for an album according to the destination JSON format.

## Reorder an album

![Track Reorder workspace](media/user-guide/workspaces/track-reorder.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Optional preflight; reordering itself changes only deterministic track-number tags. |
| 2 | Reorder form | Browse an album folder, drag rows, reload/clear, and apply the order. |
| 3 | Safety summary | Confirms what remains unchanged. |

1. Browse to one album folder. Supported media files load automatically.
2. Drag tracks into the intended order. The displayed `01`, `02`, and so on update as
   rows move.
3. Use **Reload folder** to discard the unsaved arrangement and read the folder again.
4. Use **Clear** to clear the selected folder and list without touching files.
5. Select **Reorder track numbers**.

Only the track-number tag changes to 1, 2, 3, and so on. An existing track total such as
`/8` is preserved. Files are not renamed, moved, decoded, or re-encoded, and title,
artist, album, year, and artwork remain unchanged.

## Edit a local media file

![Edit File workspace](media/user-guide/workspaces/edit-file.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Optional preflight/verification for supported edit operations. |
| 2 | File operation | Select the action, source file, source/download ranges, crop/aspect, and save behavior. |
| 3 | Song metadata | Review loaded tags and artwork behavior, then run the action. |

Browse to an existing audio or video file. Duration and current metadata load
automatically.

### Update metadata only

Edit title, album, comma-separated artists, year/date, track number/total, and artwork.
**Find year** and **Find artists** fill editable suggestions. **Find cover** verifies
the album's year and track evidence; **Preview** supports both local images and URLs.
Finding a value does not write tags: review the result and apply the edit to save it.
An empty metadata field removes that tag. A blank artwork input preserves the current
cover; **Remove existing artwork** deletes it. Metadata changes are written to a
temporary copy and atomically replace the source. Edited audio is renamed safely as
`Title - Album - Artists`.

### Trim the selected local file

Set **Local trim start/end** inside **Song metadata**. This trims the already-downloaded
file and does not use YouTube. Choose **Save an edited copy** and a destination, or
**Replace the existing source file**. Trimming uses stream copy where supported, then
applies the edited metadata.

### Replace media from YouTube

Enter the link and choose Automatic, Audio only, Video only, or Audio and video. The
upper **Download start/end** range limits the replacement download and is independent of
the lower local-trim range. Choose copy or replacement behavior and verify the proposed
destination before selecting **Redownload and edit**.

### Save a video playback crop / aspect profile

Choose **Playback crop ratio**, **Playback aspect ratio**, or both, then select **Save
playback settings**. These values are application metadata stored by the Media Player
for that video path. The video is not re-encoded, cropped, renamed, or written to in any
way, and its encoded dimensions and original pixels remain unchanged.

Every time that video plays, the saved crop/aspect is applied by the player to control
how it fills the available viewing area. Other videos keep their own profiles or use the
normal defaults. Opening this action from the active player copies its current Crop and
Aspect selections into the editor. Saving both values as **Default** removes the profile.

The Media Player can open a selected track directly in Edit File. A video context menu
also exposes the playback crop/aspect profile action.

## Edit an album folder

![Edit Album workspace](media/user-guide/workspaces/edit-album.png)

Use **Find year**, **Find artists**, **Find cover**, and **Preview** to prepare editable
suggestions before applying changes. Find artists fills the optional shared artist
override; leave it blank to preserve each track's own credits. Cover search verifies
the release against the loaded folder's tracks and does not rotate to unrelated
albums with the same name when you retry.

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Album edit form | Browse the folder, review status, enter shared values/artwork behavior, clear, or apply. |
| 2 | Bulk-edit contract | Explains preserved tags, per-track artists, renaming, and atomic writes. |

1. Browse one album folder and select **Load album** if it has not loaded automatically.
2. Review the detected file count, artwork coverage, and current album/year/artist
   values. Mixed values are shown as mixed instead of silently choosing one.
3. Enter the required album name and an optional four-digit year.
4. Leave **Artist(s) override** blank for soundtracks, compilations, or albums with
   different track artists. Each file keeps its own artist. Enter artists only when the
   same replacement should be written to every track.
5. For artwork, choose a local JPEG/PNG or HTTPS URL, select **Remove artwork from every
   album file**, or leave both blank to preserve each existing cover.
6. Select **Apply to all album files** and confirm the folder-level change.

Titles and track numbers remain unchanged. The dedicated album-artist tag is preserved.
Each filename is safely rebuilt from the updated album identity and resulting per-track
artist. Each file is written through a temporary copy; failures are listed individually.

## Enrich and organize an existing music folder

![Album Consolidator workspace](media/user-guide/workspaces/album-consolidator.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | AI policy | Enables optional metadata and pre-move identity verification. |
| 2 | Album enricher | Repair one audio file or a folder recursively without moving files. |
| 3 | Move into album folders | Choose destination and enrichment scope, then route approved files. |
| 4 | Consolidation rules | On-screen summary of matching, naming, duplicate, skip, and ordering rules. |

Album Consolidator has two intentionally separate stages.

### Stage 1: Album enricher

1. Select a single audio file to enrich only that track, or select a source folder to
   enrich supported tracks recursively. Pasted file paths are accepted in the same field.
2. **Enable destination path for enrichment** only when the destination should also be
   part of the enrichment scan.
3. Enable **Recheck files already marked complete** to repair a previously accepted but
   wrong value such as year. Otherwise the tracker avoids repeating completed work.
4. Select **Run album enricher**.
5. Inspect `[ENRICHED]`, `[METADATA-REVIEW]`, and `[ENRICH-SKIPPED]` lines. Correct an
   unresolved file in Edit File or rerun when better evidence is available.

Single-file enrichment does not run album-wide Wikipedia ordering, so sibling tracks in
the selected file's folder are not modified.

Enrichment searches built-in sources such as Wikipedia and Apple's catalog. With a
SerpApi key, Google Search and Images are fallbacks when built-in evidence is
insufficient. AI can verify identity but cannot override missing or conflicting required
metadata. Artist names are canonicalized during downloads and enrichment: dotted
initials lose periods (`K.K.` → `KK`, `A. R. Rahman` → `AR Rahman`) and a shortened name
expands only when the identity is known or unambiguous.

### Stage 2: Move into album folders

1. Select the destination library folder.
2. Leave **Perform album enrichment before and after moving** enabled when this stage
   should verify/enrich metadata. Disable it after a completed stage 1 to route existing
   tags without repeating enrichment. Track indexing still runs.
3. Enable **Include all destination files in enrichment** only when enrichment is on and
   the complete destination tree should be included.
4. Select **Move into album folders**.

Approved files go to `Album (Year)` folders. Existing album folders are reused and
existing files are not overwritten. Unresolved files remain in the source. A source
file whose normalized title already exists in the matching destination is treated as a
duplicate and may be deleted, so keep a backup until matching has been verified.

### Why a track may remain in the source

- album, title, artist, year, or required artwork is blank;
- catalog/internet candidates conflict or duration evidence does not match;
- a model or deterministic verifier requested review;
- SerpApi was missing, rejected, quota-limited, or returned no independently agreeing
  exact result;
- the album value contains an artist credit or invalid placeholder;
- the file or metadata could not be read.

The final per-file Live Logs message is authoritative.

## Use Utilities

Utilities contains two tabs and an independent AI policy switch. Formatting and parsing
are deterministic; AI may be used only by supported preflight/review paths.

### Artist formatter

![Artist formatter](media/user-guide/workspaces/utilities-artist.png)

Callout 1 contains the complete tab. Paste raw credits such as comma-, `and`-, or
separator-delimited names, select **Format artist names**, then **Copy result**. Initials
are normalized without periods and known naming rules are applied without treating every
bare given name as a specific person.

### Timestamp parser

![Timestamp parser](media/user-guide/workspaces/utilities-timestamps.png)

Callout 1 contains the complete tab:

1. Optionally browse to a text file or paste timestamp lines directly.
2. Choose `end (jukebox)` or `stop (album)` for the generated boundary field.
3. Set the placeholder artist for lines without credits.
4. Choose whether to preserve the supplied title casing.
5. Optionally choose an output JSON path.
6. Select **Parse timestamps** and review **Generated JSON** before importing it into a
   splitter.

## Use the local media player

Media Player scans user-selected folders, derives a local index, browses artists and
albums, filters all media, plays audio/video, manages a persistent queue and playlists,
and optionally serves a phone client over trusted same-Wi-Fi access.

### Add, scan, search, and browse

![Media Player overview](media/user-guide/media-library/overview.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Library folders | Add folders with `+`; chips scroll horizontally and each `×` removes that folder from the index. |
| 2 | Search and filters | Search any indexed text, choose All media/Music/Videos, enter numeric From/To years, clear text/years, or search online. |
| 3 | Artists and matching tracks | Multi-select artists, sort/select tracks, switch video view, add/play/queue selected items, play matches, or shuffle. |
| 4 | Albums | Browse all or selected-artist albums, open one, add it to a playlist, and use album actions. |
| 5 | Player | Artwork/video, title, queue status, timeline, transport controls, volume, and video-only display controls. |

1. Select `+` and add one or more library folders. Folder chips use 30% of the compact
   top row and scroll horizontally; the search area uses the remaining 70%.
2. Additions, deletions, and metadata edits automatically request a background scan.
   **Refresh** stays clickable during scanning: click it to restart a scan of all
   configured folders. Playback continues and the current queue is retained. A failed
   scan displays an error and can be retried without restarting the app. A backup scan
   runs every 15 seconds for changes missed by the filesystem watcher.
   The scan updates titles and column
   widths from the current metadata rather than preserving stale long values.
3. Search across title, album, artist, year, and filename. **From year** and **To year**
   accept digits only, and To must be greater than or equal to From. From starts at the
   earliest indexed release year; To cannot exceed the current calendar year.
4. **Clear** resets search text and both year fields but preserves the explicitly chosen
   All media/Music/Videos filter.
5. Selecting one or several artists filters tracks and albums. Use **All tracks** or
   **All albums** to clear that specific selection.
6. Drag the divider between Artists and Tracks, between the browser and Albums, and
   between the library browser and player. Sizes are remembered.
7. Table columns recalculate to the largest visible value whenever the album, artist,
   search, or filter result changes.

Choose **Latest downloaded** above the matching tracks to browse songs, videos, and
albums in descending download/addition date order. Albums use the newest matching
track's date. There is no time cutoff: reopening after ten days still shows the last
download first, then the previous one, and so on. Search, artist, media-type, and
release-year filters still apply. The choice and indexed dates survive restarts;
metadata edits at the same path do not make old downloads appear new. Choose
**Default order** to return to normal table-column sorting and alphabetical albums.
For existing files, the initial date comes from local file creation time when the
filesystem provides it, otherwise the modification time captured on the first scan.
Replacing a file at an already indexed path retains that path's original date.

Right-click an album card or the open album's heading and choose **Queue album** to
append its tracks to the end of Now Playing without interrupting playback. Tracks
already queued are skipped, matching the existing song and playlist Queue actions.
**Play album next** places the album directly after the current track instead.
Queue album follows the current shuffle setting, just like other Queue actions.

In Videos mode the album browser hides so the video list and cinema player receive the
space. **Thumbnails view** displays larger 16:9 preview tiles; **List view** shows Title,
Artwork, Artist, Album, Year, Type, and Length. Selection and actions persist when
switching views. A preview uses embedded artwork first, otherwise a representative frame
is extracted without modifying the video.

### Repair artist names

The main library search tolerates common spelling differences. For example,
`Kaal Ho Na Ho` finds the tracks and album cards for `Kal Ho Naa Ho`. Search also
handles accents, punctuation, doubled transliteration letters, and a small typo in a
longer word. Short words in multiword queries must match whole words, so unrelated
names such as Kishore and Nazar do not satisfy `Ho` and `Na`. Year and artist facets
continue to apply, and search does not rename the stored metadata.

Select **Fix artist names** to scan all configured library tracks. Placeholder Unknown
credits are ignored. The app proposes period-free initials, known aliases,
capitalization-only duplicates, and unambiguous longer identities, then waits for
review. For example, `YO YO Honey Singh` becomes `Yo Yo Honey Singh`. Other case-only
duplicates use the most common formatted spelling in the library, with a stable
tie-break. Reviewed changes update both artist and album-artist tags.

![Artist-name review](media/user-guide/dialogs/artist-name-review.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Detected repairs | Review source spelling, editable replacement, and affected-track count. |
| 2 | Add replacement | Add a complete credit the automatic pass missed. |
| 3 | Apply or cancel | Apply all reviewed mappings or leave every file unchanged. |

`Vishal, Shekhar` can safely map as a complete credit to `Vishal Dadlani, Shekhar
Ravjiani`; bare `Vishal` is not automatically changed because it may refer to Vishal
Mishra or another artist. User-added mappings show their match count before application.
After **Apply fixes**, affected metadata is updated and the library refreshes.

### Playlists

![Playlist drawer](media/user-guide/media-library/playlists.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Playlist drawer | Create, rename, delete, filter, select, and close playlists. |
| 2–6 | Main library areas | Search/browse while the resizable drawer remains open. |

Create a playlist, then use track/album/artist context menus or **Add to playlist**.
When a path is already present, choose **Skip duplicates** to add only new selections or
**Add anyway** to keep another occurrence.

- Drag playlist tracks to reorder them. The exact order is persisted immediately.
- The filter searches title, artist, album, year, filename, and other indexed text.
- **Search all playlists** returns matching tracks across every created playlist.
- Right-click a playlist track to Edit File, add it elsewhere, or remove it.
- Play, queue, and remove actions operate on the selected playlist rows.
- **Play next** on a song, selection, or album moves it directly after the current
  track. Existing queue copies are moved into the requested order instead of duplicated.
- **Shuffle play** replaces Now Playing with the selected songs in random order and
  starts playback. In the playlist drawer, it uses the whole visible playlist when
  no tracks are selected.
- **Shuffle play next** inserts the shuffled selection immediately after the current
  song. **Shuffle queue** appends it after all queued songs. Both preserve current
  playback and start playing the selection when Now Playing is empty. Shuffle queue
  skips songs already queued; Shuffle play next moves existing copies into the batch.
- Use these shuffle actions on selected songs, open album tracks, or right-click an
  album or artist. Ctrl-click or Shift-click album cards or artists to select a group,
  then right-click a selected item to shuffle songs from the whole group. Batch queue
  actions turn off the global shuffle toggle to preserve the exact insertion order.
- Drag the divider beside the drawer to resize it; the width is remembered.

### Permanently delete library media

Right-click a song, video, table selection, playlist track, or currently playing item
and choose **Permanently delete file(s)…**. The confirmation lists the selected files,
states that deletion cannot be undone, and defaults to **No**. After confirmation the
app stops an affected current item, removes deleted paths from the queue and every
playlist, removes saved video-display profiles, deletes the files from disk, and
refreshes the library.

Right-click an album and choose **Permanently delete album songs…** to delete every
indexed media item whose album tag matches that album—not merely the rows currently
visible under a search/year filter. When those tracks span multiple physical folders,
the confirmation becomes a prominent warning and lists the folders before allowing the
operation. Only indexed album media files are deleted; the app does not recursively
delete folders, cover art, or unrelated files. Any failed file remains on disk and is
reported separately.

### Now Playing queue

![Now Playing queue](media/user-guide/media-library/now-playing-queue.png)

| Callout | Area | Use |
| --- | --- | --- |
| 1 | Current queue | Read total minutes, drag tracks into playback order, play a selection, remove it, or clear the queue. |
| 2–6 | Main library | Browse and add more media without stopping playback. |

The total time rounds **up to the next whole minute**: 4:00 shows 4 min, 4:07 shows
5 min, and 28:59 shows 29 min. Totals above an hour stay in minutes (61:01 shows
62 min). Unknown lengths are marked separately. Deleting a song before the currently
playing song keeps the highlight on the song you are actually hearing.

The queue order is independent of playlist order. Previous/Next follow the queue. Drag
its divider to resize the drawer; the width is remembered. Select one or several queue
rows and press **Delete** to remove them from the queue only; no media file is deleted.
In the Now Playing heading, select the album to open its tracks, an individual artist
to show every solo/collaboration credit containing that artist, or the year to set both
year filters to that exact year.

### Player controls

Transport controls are ordered **Shuffle, Backward, Previous, Play/Pause, Next,
Forward, Stop, Repeat**. Backward and Forward use solid double-triangle icons and the
the **File → Settings… → Media playback** seek interval. Video adds **Aspect**, **Crop**, and **Full screen**;
those controls are hidden for audio.

- Clicking anywhere on the seek slider jumps/animates to that position.
- Clicking anywhere on the volume slider sets that volume rather than moving by a small
  step. The percentage appears after the slider.
- In embedded video, Aspect and Crop open dropdown menus for a direct choice.
- In full screen, each Aspect or Crop click cycles to the next option.
- Repeating/restarting the same video preserves its current crop/aspect until another
  track is loaded or playback is explicitly stopped and started.

**Aspect** options: Default, 16:9, 4:3, 1:1, 16:10, 2.21:1, 2.35:1, 2.39:1, 5:4.

**Crop** options: Default, 16:10, 16:9, 4:3, 1.85:1, 2.21:1, 2.35:1, 2.39:1,
5:3, 5:4, 1:1.

Double-click video or select **Full screen** for a borderless monitor-sized surface.
Controls slide up when the mouse moves and hide while watching. Crop-to-fill uses the
complete screen while the overlay is hidden. Double-click, select **Exit full screen**,
or press Esc to return. Full-screen controls use the same theme and behavior as embedded
controls. The transport controls remain horizontally centered against the complete
screen, while the volume controls stay aligned to the right.

![Full-screen video player](media/user-guide/media-library/fullscreen-player.png)

| Callout | Area | What it does |
| --- | --- | --- |
| 1 | Video surface | Uses the complete borderless playback area while the overlay is hidden. |
| 2 | Playback heading and timeline | Shows the active title, elapsed time, duration, and clickable seek position. |
| 3 | Centered transport controls | Keeps Shuffle through Exit full screen centered in every full-screen layout. |
| 4 | Volume controls | Changes volume independently at the right edge and shows the current percentage. |

| Key | Action |
| --- | --- |
| `F` | Enter or leave full screen. |
| `Esc` | Leave full screen. |
| `Space` | Play or pause. |
| `M` | Mute or unmute. |
| `S` | Stop. |
| `N` / `P` | Next / previous queue track. |
| `A` / `C` | Cycle aspect / crop. |
| `Right` / `Left` | Seek by the configured interval. |
| `Shift+Right` / `Shift+Left` | Seek by twice the interval. |
| `Home` or `0` | Jump to the beginning. |
| `1` through `9` | Jump to 10% through 90%. |

Keyboard playback controls activate only when playback—not a search/edit field—has
focus.

### Use the Media Player from a phone

1. Connect PC and phone to the same trusted Wi-Fi.
2. Turn **Phone access** on. Select **Details**, open a displayed address in a current
   iOS or Android browser, and enter the six-digit PIN.
3. Browse Songs, Albums, and Playlists. Broad text/year/type filters run on that phone.
4. **Phone** streams a selected local file to the phone. **PC** starts it on desktop.
   **Queue** appends it to the desktop queue.
5. Create playlists, add/remove tracks, and drag or use arrow controls to reorder. Every
   mutation is saved by the desktop immediately and synchronized to other clients.
6. Turn Phone access off to stop the LAN server and disconnect clients. Active phone
   playback is terminated rather than continuing until the browser closes.

The server prefers port 8765 and selects a fallback when needed. It is PIN/token
protected, rate-limits failed PIN attempts, never exposes local paths, and serves only
files in the published library snapshot. It is plain HTTP for a trusted private LAN;
do not port-forward it or use it on an untrusted network.

## Read Live Logs

![Live Logs workspace](media/user-guide/workspaces/live-logs.png)

Callout 1 contains the no-wrap log viewer and **Copy all**, **Clear**, and **Save log**
actions. Clear affects displayed log text only.

| Marker | Meaning |
| --- | --- |
| `[START]` / `[PROGRESS]` | A task began or is still processing. |
| `[COMPLETE]` | The task ended; compare processed and skipped counts. |
| `[ENRICHED]` / `[MOVED]` | Metadata was written or a file was routed. |
| `[SKIPPED]` / `[ENRICH-SKIPPED]` | No change was intentionally made; the line says why. |
| `[AI-VERIFIED]` | Model evidence supported identity; completeness rules still apply. |
| `[AI-REVIEW]` / `[METADATA-REVIEW]` | Evidence was ambiguous or incomplete. |
| `[AGENT-REVIEW]` | An AI-enabled safety gate did not approve the file. |
| `[AI-PROVIDER-FALLBACK]` | The selected provider failed and fallback was attempted. |
| `[SERPAPI-MATCH]` / `[SERPAPI-NO-MATCH]` | Google evidence met or failed exact rules. |
| `[SERPAPI-UNAVAILABLE]` | Optional SerpApi request failed; the key is not printed. |
| `[ERROR]` / `[FAILED]` | The item could not finish; preserve surrounding lines. |

`[COMPLETE]` is the end of a task, not a guarantee that every input changed.

## File-safety rules

- Existing destination files are not overwritten unless the relevant overwrite option
  is explicitly enabled.
- Unresolved Album Consolidator inputs stay in their source folder.
- A confirmed duplicate in an existing destination album may cause the incoming source
  duplicate to be deleted; keep backups while validating matches.
- Folder names and generated filenames are sanitized for the current operating system.
- Metadata edits use temporary files and atomic replacement where the workflow promises
  it.
- Video playback crop/aspect profiles are app metadata; they never crop, re-encode, or
  replace the media file.
- Changing pages does not cancel work. Use **Stop** and confirm the log result.
- Do not close the app or edit/delete active input files until cancellation or completion
  is recorded.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| A completed download is missing from Media Player | Add its output folder to the player, clear search/year filters, then click Refresh. |
| A scan reports an error | Check that the folder or external drive is accessible, then click Refresh. No restart is needed. |
| Old album artwork | Save the album edit and let the scan finish, or click Refresh. Artwork is reloaded when the file changes. |
| Needs attention | Read the reason directly below the album header; open View → Live Logs for details, correct the problem, and retry unfinished items. |
| Download is at 100% but the job is still running | Source transfer is complete; splitting, conversion, or tagging may still be running. Read the bottom job status. |
| Only one download connection | Check Connections per download. Some sources cannot support ranges, and timestamp-only transfers use FFmpeg. Read the panel's fallback reason. |


1. Open Live Logs and copy the block from `[START]` through `[COMPLETE]` or `[FAILED]`.
2. Distinguish an intentional skip/review from an actual error.
3. Confirm source and destination paths exist and are writable.
4. Load a suspect file in Edit File and inspect title, album, artists, year, track data,
   artwork, and duration.
5. If AI was enabled, retry with it off to compare deterministic behavior. If a hosted
   provider failed, verify its key/model or the configured Ollama fallback.
6. For an online lookup failure, confirm connectivity and any SerpApi quota without
   publishing the key.
7. Include the displayed application version, operating system, complete log block,
   current metadata, and expected result in a report. Do not publish credentials,
   unwanted private paths, or copyrighted media.

For command-line diagnostics and installer development, see the
[README troubleshooting section](../README.md#troubleshooting).

Documentation maintainers must update affected text and screenshots whenever a UI
change makes an image or explanation inaccurate. See the
[screenshot maintenance rule](SCREENSHOT_MAINTENANCE.md).

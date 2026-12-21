# Third-party runtime notices

Desktop packages of YouTube Media Studio include these command-line runtimes so media workflows can run without separate installation:

- **FFmpeg and FFprobe** are invoked as separate processes. Windows x64 packages use the checksum-pinned 8.1.1 Essentials build from Gyan Doshi. macOS Apple Silicon and Linux x64 packages use self-contained binaries mirrored in <https://github.com/eugeneware/ffmpeg-static/releases/tag/b6.1.1>, each pinned to its GitHub-published SHA-256 digest. The mirror's release tag is not the version of every platform binary. Build sources and licenses are documented at <https://github.com/eugeneware/ffmpeg-static#sources-of-the-binaries>; FFmpeg source and licensing information are available from <https://ffmpeg.org/>, and the Windows build source is available from <https://github.com/GyanD/codexffmpeg>. The selected builds are distributed under GNU GPL v3.
- **Deno** is invoked as a separate process by yt-dlp for JavaScript challenge support. Deno is MIT licensed and its source is available from <https://github.com/denoland/deno>.
- **yt-dlp and yt-dlp-ejs** provide extraction and JavaScript challenge components. Their source and applicable notices are available from <https://github.com/yt-dlp/yt-dlp> and <https://github.com/yt-dlp/ejs>.

The Python application and all other dependencies retain their respective licenses. This notice does not change the license of YouTube Media Studio.

The Python dependency bundle also includes **Agno** for model/provider orchestration,
and the provider SDKs used by its Ollama, OpenAI-compatible, NVIDIA, and Anthropic
adapters, plus **DDGS** for bounded public web evidence in metadata verification.
These libraries retain their upstream licenses and notices; their inclusion does not grant
access to any hosted service or bundle any provider API key.

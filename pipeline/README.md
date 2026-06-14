# Pipeline — the clip engine

Turns one song into many publish-ready 9:16 clips. Local-first, free, runs on this machine
(ffmpeg 7.1 imageio arm64 + Python Whisper). **Always prefix the shell:**

```sh
export PATH="$HOME/.local/bin:$HOME/.deno/bin:$PATH"
```

First run only — link the macOS fonts the captions use:
```sh
bash pipeline/link_fonts.sh
```

## One command (recommended)
```sh
python3 pipeline/build.py --song-dir songs/free-the-entangle --cap 6
#   --words PATH   word timings (default <song>/input/lyrics.words.json)
#   --dry-run      show the render plan without rendering
#   --force        rebuild master.wav + moments.json
```
Outputs: `songs/<song>/clips/*.mp4` + `clips/manifest.json`; intermediates in `songs/<song>/work/`.

## Stages (each is a standalone module)
| # | Module | Does |
|---|---|---|
| 1 | `normalize.py` | loudness-normalize source → `work/master.wav` (−14 LUFS, same volume every clip) |
| 2 | `moments.py` | energy envelope + silencedetect → `work/moments.json` (strongest ~18s windows) |
| 3 | `transcribe.py` | Whisper → `input/lyrics.{txt,srt,words.json}` (large-v3; see CLAUDE.md) |
| 3b | `align_lyrics.py` | map corrected `lyrics.corrected.txt` onto Whisper timings → `lyrics.aligned.words.json` (accurate captions; general, stdlib only) |
| 4 | `captions.py` | word-timed animated ASS, one line at a time, per-word karaoke, safe-zone aware |
| 5 | — | visual bed is built inside compose (audiogram or Ken Burns) |
| 6 | `compose.py` | composite bed + burn captions → H.264 yuv420p High@4.2 +faststart MP4 |
| 7 | `build.py` | orchestrates 1→6 over moments × style rotation, capped; writes manifest |
| — | `ffx.py` | shared ffmpeg helpers (incl. duration probe — **no ffprobe** in this build) |

## Caption templates (`captions.py` `TEMPLATES`)
- `hook_top` — Avenir Next, white→amber karaoke, upper hook zone (Y≈420)
- `bold_bottom` — Impact, white→magenta, lower third (marginV 360)
- `clean_lower` — Helvetica Neue, white→mint, lower third (marginV 330)

## Visual beds (`compose.py --viz`)
`cqt` (musical bars — default), `waves` (mirrored waveform), `freqs` (EQ bars), `kenburns` (slow zoom, no audiogram).

## Notes / gotchas
- **No `whisper` CLI, no `ffprobe`** in this environment — both handled in code.
- Captions default to `lyrics.aligned.words.json` (corrected text on Whisper timings) when present, else raw `lyrics.words.json`. To refresh wording: edit `input/lyrics.corrected.txt` → re-run `align_lyrics.py` → rebuild.
- Cover art is only 640×640 — fine for v1; swap in higher-res master art when available.
- **Lyric accuracy:** on-screen text must get a human glance before any lyric clip publishes (D-012/D-020).
- SQLite system-of-record (D-015) + the human review surface land in Phase 2; v1 writes a JSON manifest.

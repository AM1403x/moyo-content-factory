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
| 5a | `ai_bg.py` | **fal.ai** footage (Seedance 2 / FLUX) — `abstract` / `natural` → `work/bg_*.mp4` (D-021/D-022) |
| 5b | `stem.py` | isolate the lead **vocal stem** (fal Demucs) → `work/vocal.wav` — the lip-sync driver (D-026) |
| 5c | `ai_singer.py` | **singing character**: OmniHuman 1.5 (± sync.so lipsync-2-pro) on the vocal stem → `work/singer.mp4` (D-026) |
| 6 | `compose.py` | composite bed/footage + burn captions → H.264 yuv420p High@4.2 +faststart MP4 (`compose_bgvideo` = the footage/singer seam) |
| 7 | `build.py` | orchestrates 1→6 over moments × style rotation, capped; writes manifest |
| — | `ffx.py` | shared ffmpeg helpers (incl. duration probe — **no ffprobe** in this build) |

## Caption templates (`captions.py` `TEMPLATES`)
- `hook_top` — Avenir Next, white→amber karaoke, upper hook zone (Y≈420)
- `bold_bottom` — Impact, white→magenta, lower third (marginV 360)
- `clean_lower` — Helvetica Neue, white→mint, lower third (marginV 330)

## Visual beds (`compose.py --viz`)
`cqt` (musical bars — default), `waves` (mirrored waveform), `freqs` (EQ bars), `kenburns` (slow zoom, no audiogram).

## Singing character (D-026 — `stem.py` + `ai_singer.py`)
A lip-synced singer is just another footage source for `compose_bgvideo` — the seam is unchanged.
Needs `FAL_KEY` and `work/master.wav` (run `normalize.py` first). Full rationale + the top-notch-sync
checklist + the brand call: [`research/singing-lipsync-brief.md`](../research/singing-lipsync-brief.md).

```sh
# one hero soloist over the strongest window (auto from work/moments.json):
python3 pipeline/ai_singer.py --song-dir songs/free-the-entangle --still input/persona_sing.png --cap 5
#   --start / --end   explicit window (else strongest moment)
#   --polish          re-drive the mouth via sync.so lipsync-2-pro (hero quality)
#   --cap N           abort if estimated generation $ exceeds N (default 5)
# -> work/singer.mp4, then feed compose_bgvideo exactly like a bg.mp4:
python3 pipeline/compose.py --bg-video songs/free-the-entangle/work/singer.mp4 \
    --audio songs/free-the-entangle/work/master.wav --start S --end E \
    --ass <captions.ass> --cta 'Listen — link in bio' --out clip.mp4
```
- **`--still` must be a frontal, eyes-open singing portrait** (a `persona_a.png` derivative) — `persona_a.png`
  itself is eyes-closed profile (great for B-roll, breaks sync). Generated fallback lands in `work/persona_sing.png`.
- Sync is driven on the **isolated vocal stem** (`stem.py`), never the full mix — the single biggest sync lever.
- **Brand gate:** one sincere, contemplative, non-glamour soloist; judged on **saves**; killed on views-not-saves
  or any "exploiting the sacred" read (D-011/D-026). A literal many-face choir is deferred to composited soloists.
- Verify the live fal arg schemas/prices (OmniHuman 1.5, Demucs) before the first paid run; the per-clip `--cap` guards spend.

## Notes / gotchas
- **No `whisper` CLI, no `ffprobe`** in this environment — both handled in code.
- Captions default to `lyrics.aligned.words.json` (corrected text on Whisper timings) when present, else raw `lyrics.words.json`. To refresh wording: edit `input/lyrics.corrected.txt` → re-run `align_lyrics.py` → rebuild.
- Cover art is only 640×640 — fine for v1; swap in higher-res master art when available.
- **Lyric accuracy:** on-screen text must get a human glance before any lyric clip publishes (D-012/D-020).
- SQLite system-of-record (D-015) + the human review surface land in Phase 2; v1 writes a JSON manifest.

# Moyo Growth Engine

Agentic, human-in-the-loop growth engine for the music of **Moyo** — it turns each release into short-form video that reroutes attention to streaming, and is built to generalize to every future release.

- **First release:** *Free the Entangle (Original)* — https://open.spotify.com/track/2brz2epYULMAi7WNJA0llp (Moyo, with Surbhi Suri)
- **Origin:** brainstorm by Kavin Bharti Mittal (artist: Moyo); build led by Anish Moonka.
- **Docs:** [`CLAUDE.md`](CLAUDE.md) (agent manual) · [`decisions.md`](decisions.md) (D-001→D-025) · [`NEXT-STEPS.md`](NEXT-STEPS.md) · research in [`research/`](research/).

## North Star
Automate discovery → creation → distribution → relationships → learning, so the only real bottleneck is making great music — not marketing it. **Success = saves / repeat-listens / stream lift, NOT views.**

## What we've learned (the hard-won stuff)
1. **Clips are a volume game to reroute to streaming** — curiosity → click → listen, measured by saves/retention (Spotify weights these ~3×), not vanity views.
2. **Audiogram/visualizers don't convert.** A cover + waveform is the weakest format — it doesn't make anyone *feel* something and hit play.
3. **AI video doesn't convert *better* — it converts *worse* for retention.** Use it for cost/volume, never as a conversion edge. (The Velvet Sundown AI "band": 1.5M→594k listeners once outed as AI.)
4. **The winning visual lanes:** (a) **abstract** — the cover art *coming alive* (light, embers, sunrise); (b) **organic/natural** — real-world texture B-roll (feather, misty trail, candle, grass), no synthetic humans. Both **de-AI'd** with a film/handheld+grain finish. A **tasteful human presence** can lift save-intent — but **never glamour-AI** (it taints a devotional brand).
5. **Hyper-real AI-woman UGC = views, not saves** + real brand-taint risk for a devotional artist. Tested only as a contained, tasteful A/B challenger, judged on saves (D-025).
6. **The sound is the viral unit** — virality comes from many small creators using the same sound (volume-seeding), a <2s hook, and original audio so every reuse loops back to the artist.
7. **Attribution is honest, not magic** — no deterministic clip→stream exists. Optimize **intent-per-reach** (click-outs/reach via a smart link) and correlate to Spotify's "External" bucket.
8. **Human owns every outward send** — the engine generates + queues; a human posts/approves; no autonomous strategy changes; no spam.
9. **Brand guardrails are hard vetoes** — devotional/conscious voice, **no political content**, respect the sacred (`brand/guardrails.md`).

## Current state (2026-06-15)
Engine works end-to-end. For *Free the Entangle* (in `songs/free-the-entangle/clips/`, media gitignored):
- **`natural_v1.mp4`** (~18s) — organic hero Reel (feather → trail → candle → sunrise grass)
- **`natural_short.mp4`** (~9s) — cold-reach cut
- **`canvas_natural.mp4`** (6s) — Spotify Canvas (highest-confidence conversion asset)
- **`presence_v1.mp4`** (8s) — tasteful human-presence A/B challenger
- + abstract hooks + the audiogram baseline

**Credits:** ~$9 held for the proven winner. **Pushed to** `AM1403x/moyo-content-factory` (private).

## The pipeline (`pipeline/`)
`source → loudness-normalize → moment-detect → [AI footage gen | audiogram] → karaoke captions → composite + film finish → on-spec MP4`. One song → a few hero clips → many posts (reuse footage for free).

| Module | Does |
|---|---|
| `transcribe.py` | Whisper large-v3 → lyrics + word timings |
| `align_lyrics.py` | map corrected lyrics onto Whisper timings (accurate captions) |
| `moments.py` | energy + silencedetect → strongest song windows |
| `ai_bg.py` | **fal.ai generation** (Seedance 2 / FLUX) — `abstract` / `natural` / persona footage → `bg.mp4` |
| `stem.py` | isolate the lead **vocal stem** (fal Demucs) — the lip-sync driver, not the full mix (D-026) |
| `ai_singer.py` | **fal.ai singing character** (D-026) — OmniHuman 1.5 (± sync.so lipsync-2-pro) driven by the vocal stem → `singer.mp4` |
| `captions.py` | animated word-timed karaoke ASS, safe-zone aware |
| `compose.py` | composite footage (or audiogram) + burn captions + film/handheld finish + CTA → 1080×1920 H.264 (`compose_bgvideo` = the AI-footage seam) |
| `build.py` | batch driver (audiogram path) |
| `ffx.py` · `link_fonts.sh` | ffmpeg helpers · macOS font setup |

**Run:** `export PATH="$HOME/.local/bin:$HOME/.deno/bin:$PATH"` → `bash pipeline/link_fonts.sh` once → put `FAL_KEY=...` in `.env` → see `pipeline/README.md`.

## Tech / environment (macOS, no Homebrew)
ffmpeg 7.1 (imageio arm64), Python OpenAI-Whisper (large-v3), yt-dlp + deno, **fal.ai** (`FAL_KEY` in gitignored `.env`) for video gen (Seedance 2 + OmniHuman 1.5 singing wired; Veo 3.1 / sync.so lipsync-2-pro / Demucs available). No `ffprobe` and no `whisper` CLI in this env — both handled in code.

## Repo structure
```
moyo/
  CLAUDE.md  decisions.md  NEXT-STEPS.md  README.md  .gitignore
  brand/guardrails.md          # voice + hard rules (no political content, respect the sacred)
  agents/roster.md             # multi-agent roster
  research/                    # brief.md · video-gen-brief.md · ugc-hyperreal-brief.md · singing-lipsync-brief.md · architecture-review.md
  pipeline/                    # the engine (see table) + README
  songs/free-the-entangle/
    input/                     # audio, cover, keyart, persona, lyrics (raw + corrected + aligned)
    clips/                     # finished MP4s (gitignored) + manifest.json + _review.png
    work/                      # build intermediates (gitignored)
  analytics/  outreach/        # (later phases)
  assets/fonts/                # local font symlinks (gitignored; recreate via pipeline/link_fonts.sh)
```

## Next
See [`NEXT-STEPS.md`](NEXT-STEPS.md). Critical chain: **ship the A/B → measure saves → scale the winner.** The one real blocker: a **feature.fm smart link** + the human posting the clips, before anything is measurable.

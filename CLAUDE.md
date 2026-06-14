# CLAUDE.md — Moyo Growth Engine

> Operating manual for this project. Claude Code auto-loads this file for any agent working in this repo. Read it (plus `decisions.md` and `brand/guardrails.md`) before acting. Deep facts live in `research/brief.md`; the design rationale + critique in `research/architecture-review.md`. Log every non-obvious decision in `decisions.md`.
>
> **Current state (2026-06-15):** the visual layer pivoted from audiogram → **AI-generated video** (Seedance 2 / FLUX via `pipeline/ai_bg.py` → `compose.compose_bgvideo`, with a film/handheld de-AI finish) — see D-021…D-025. First A/B is ready to ship: `natural_v1` (organic) vs `presence_v1` (tasteful human-presence), judged on **saves**. **Start at `README.md`; live action items in `NEXT-STEPS.md`.**

## What this is
An agentic, mostly-hands-off **growth engine for the music of Moyo**. It discovers opportunities, manufactures short-form content at volume, queues it for human-approved publishing, builds relationships (draft-only), and learns from results — so the only real bottleneck is making great music, not marketing it.

- **First release in flight:** *Free the Entangle (Original)* — https://open.spotify.com/track/2brz2epYULMAi7WNJA0llp (Moyo with **Surbhi Suri**)
- **Origin:** brainstorm spec by Kavin Bharti Mittal (artist: Moyo). Build led by Anish Moonka.
- **Built to generalize** to all future Moyo releases — every pipeline is "song in → clips/queue out."

## North Star
> Automate discovery, creation, distribution, relationship-building, and learning so the primary bottleneck becomes creating exceptional music — not promoting it.

## Thesis
Short-form **clips are a volume game** whose only job is to spike curiosity and **reroute attention to streaming**. The edge is (a) volume × hook-variation and (b) a 3-stream content mix that's hard to copy:

| Stream | Share | Examples |
|---|---|---|
| **Music** | 40% | songs, chants, live, acoustic |
| **Philosophy** | 40% | consciousness, meaning, relationships, spiritual inquiry, life lessons |
| **Creation journey** | 20% | building with AI, process, behind-the-scenes |

## Current focus (v1)
- **Comprehensive, quality-maxed MVP** — every layer represented; core layers deep. Quality > speed; cost accepted, **but accounted for** (see Cost).
- **Instagram Reels first.** Prove it, then scale to TikTok / YT Shorts / FB / Pinterest / X.
- **Human-in-the-loop publishing.** The engine generates + queues; Anish reviews + posts. **Zero auto-posting in v1.**
- **Subject:** the real single, *Free the Entangle*.

## Operating principles
1. **Quality bar is best-in-class** — enforced by a bounded multi-agent Quality Panel with a hard brand-safety veto.
2. **Brand-safe, always.** Devotional/conscious voice. **No political content.** No spam. See `brand/guardrails.md`.
3. **Human owns every outward-facing send** — posting, comments, outreach are AI-drafted, human-approved. Also: **the human approves strategy changes** (brief rewrites), not just posts.
4. **Reusable by default** — pipelines work for any release with new inputs.
5. **Generate broad, render narrow** — ideation is ~free; render + review is the expensive part. Cap what we actually produce.
6. **Don't hard-code platform constants** — IG limits/caps shift; read them at runtime, keep claims in `research/brief.md` with their "unsettled" flags.
7. **Log decisions** in `decisions.md`.

## Architecture — multi-agent system (hardened)
Specialized agents orchestrated deterministically via the Claude Code **Workflow** tool, over a **single SQLite system of record** (see Persistence). Multi-agent is kept where judgment adds value; deterministic code is used where it's cheaper and 100% reliable. Roster: `agents/roster.md`.

**Pipeline — song → publish-ready:**
1. **Trend Scout** (L1) → weekly trend brief.
2. **Atomizer** (L2) → content map of **30+ angles** (cheap text ideation — generate broad).
3. **Clip Director** (L3a) → per-clip creative spec: format, 2–3 hook variants, visual concept, on-screen text, caption, hashtags, CTA. **Render only ~10–15 candidates/release** (render narrow).
4. **Renderer** (L3b) → 9:16 1080×1920 MP4 (audio + animated ASS captions + visual bed).
5. **Quality gate** (cross-cutting) — **bounded, veto-first:**
   - **Brand-safety = hard VETO pre-filter** (single blocking check). Any fail → reject, regardless of other lenses. Explicitly includes **no-politics** + **sacred-imagery/cultural-sensitivity** + **no real identifiable person's likeness/voice**.
   - **Technical lens = deterministic** ffmpeg/python check (resolution, safe zones, loudness, caption presence, faststart) — **not** an LLM.
   - **Hook + copy/CTA = multi-agent judgment** (the subjective lenses where the panel earns its cost).
   - **Max 2 re-routes** to stage 3/4, then auto-divert to a **"needs human"** bucket — never loop.
6. **Queue Builder** (L4) → idempotent enqueue into the human review queue + posting calendar.
7. **Analytics Panel** (L8, cross-cutting, multi-agent) → ingest metrics, attribute clip→stream (correlational), rank, **propose** next-batch brief changes (human-gated).
8. **Relationship agents** (L5/L6/L7) → **draft-only**; human sends. **Kept entirely out of the v1 codebase.**

## Persistence & state (the system of record)
A single **SQLite** DB is the backbone — without it the analytics join and idempotency break.
- Tables: `clips`, `renders`, `queue`, `posts`, `weekly_metrics`.
- Every clip has a **stable ID** and moves through a state machine:
  `generated → passed_qa → queued → approved → posted → measured` (plus `needs_human`, `rejected`).
- **Enqueue is idempotent on clip ID** (re-runs never double-post).
- The human **"posted" action records the IG permalink/media-id + the assigned `utm_content`** — this row is the seam between the posting side and the analytics side.

## Human review surface (the product seam)
v1 is human-in-the-loop, so this surface is the product. For each queued clip the human sees: **video preview · the 2–3 hook variants · caption · hashtags · assigned `utm_content` · scheduled slot · AI-content flag (if any)**. Actions: **approve / reject / edit**, and on post, **paste the permalink** (stamps the `posts` row). Start as a simple local review view over the queue table; richen later.

## Cost & budget
Multi-agent review × Atomizer fan-out × retries makes LLM spend the dominant variable cost.
- **Per-batch token/cost ceiling**; stop and report if exceeded.
- **Cost-per-approved-clip** is a first-class logged metric.
- Generate broad / render narrow + the retry cap are the main cost controls.

## The 8 layers — build status
| # | Layer | v1 status |
|---|---|---|
| 1 | Listener Intelligence | Build (lite) — weekly brief |
| 2 | Content Atomization | Build (core) — broad ideation |
| 3 | Video Creation | Build (core) — narrow render |
| 4 | Distribution | **Scheduler-based** human-in-loop queue (no hand-rolled API in v1) |
| 5 | Community | Draft-only (out of v1 code) |
| 6 | Collaboration | Draft-only (out of v1 code) |
| 7 | Spotify Growth | Defer to v2 |
| 8 | Learning | Build (panel; human-gated brief rewrite) |
| — | Quality | Build (bounded, veto-first) |

## Tech stack & local environment (macOS, no Homebrew) — verified 2026-06-14
- **ffmpeg 7.1** (`~/.local/bin`, imageio arm64) — libass/loudnorm/showcqt/showwaves all present. **No `ffprobe`** in this build → probe via ffmpeg/python.
- **Whisper** (openai-whisper 20250625, torch 2.8.0, Python 3.9.6) — **no `whisper` CLI**, drive from Python (see `pipeline/transcribe.py`). **Lyric-draft transcription uses `large-v3`** (highest accuracy for sung vocals; `medium` verified as the fast fallback). For Moyo's own tracks the **official lyrics are source-of-truth — inject + force-align** rather than trusting any transcription (do NOT add WhisperX/stable-ts/lyrics-transcriber in v1 — Python-3.9 dependency risk / EOL).
- **yt-dlp** + **deno** (`~/.deno/bin`, JS-challenge solver). YouTube needs `player_client=android` (or `ios,android,tv`); for this single only the progressive `format 18` exposed audio.
- **Render target:** 9:16 1080×1920, H.264 `yuv420p` High@4.2 `+faststart`, AAC 192k. **Visual beds v1: audiogram (`showcqt`/`showwaves`) + Ken Burns cover.** Defer generative motion (Runway).
- Reuse the installed **`youtube-subtitle-burn` skill** as the caption-burn sub-step.
- Full pipeline + commands: `research/brief.md` §3.

## Captions & lyric integrity (gate before render)
Burned-in captions are a ranking factor **and**, for sacred/lyric text, a correctness + respect issue. **Mandatory:** for Moyo's own tracks, use the **official lyrics** (not raw Whisper) and a **human caption glance** before any lyric clip renders. Raw transcript stays in the input pack for provenance; corrections tracked in `<release>/input/lyrics-review.md`.

## Instagram Reels spec (v1)
- 9:16 1080×1920; hook text at **Y≈200–600px**; keep clear of margins (top ~150, **bottom ~320**, right ~90–120).
- **Hook in frame 1**, value-stating text (watched on mute); open mid-performance/on the drop in ~1.5s — **no logo/"new music out" intro**.
- **Length by format:** 6–10s loopable quote/affirmation; **12–22s default** lyric reveals/performance/call-and-response; 45–90s story-behind only (warm audience).
- **Captions = discovery:** searchable line 1, repeat one topic keyword across audio+on-screen+caption, **CTA built for a SEND** + save, "full track – link in bio". 3–5 hashtags (1-2-2 mix, 50K–500K volume). Keyword in display name + alt text.
- **Cadence:** 5 Reels/week + daily non-promo Stories. Format→stream ranking and full detail in `research/brief.md` §1.

## Analytics & learning loop
- **No deterministic Reel→stream attribution exists.** Two-stage: Stage 1 *deterministic* (Reel → smart link → DSP click-out, we own it); Stage 2 *correlational* (S4A **"External"** bucket movement + timing).
- **Smart link:** never link straight to Spotify. **feature.fm** (server-side Meta CAPI + TikTok Events). **Own the `utm_content` scheme ourselves** (unique per Reel = the join key); **manual CSV-export fallback** so the Monday loop survives a provider hiccup; Linkfire = migration target.
- **Optimize on `intent-per-reach` = click-outs / reach** (the best signal we fully own); validate **directionally** against S4A External. IG watch-time fields are **ms — divide by 1000**; pull profile taps from the post UI, link clicks from the smart-link dashboard.
- **Weekly loop (Mondays, 24–72h lag):** one row per Reel keyed by `utm_content`. The panel **proposes** brief changes with evidence; **a human approves** before they become required. Guards: **min 3–4 data points** before acting; **never drop below the 40/40/20 mix or kill a format on one week's data.** Detail in `research/brief.md` §4.

## Distribution (v1)
- **Use a Meta-approved scheduler** (Metricool / Later / Buffer) — official API, negligible ban risk. **Do not hand-roll the Graph API container flow in v1** (App-Review / Business-Verification / Page-linkage uncertainty isn't worth it at 5/wk).
- Professional (Creator) account required. **Verify the Facebook-Page requirement on Moyo's real account** before assuming any "no-Page" path. Read `content_publishing_limit` at runtime; never hard-code the cap.
- **Original audio is the strategy** — it's the stream engine, the attribution loop, *and* the only auto-publishable path. ~60–80% of the calendar can be scheduled; reserve the manual reminder path for trending-audio/sticker/collab clips.
- **Never** use credential/private-API growth tools (auto-follow/comment/mass-DM) — shadowban/ban risk that kills For-You reach.

## Rights gate (executable, per release)
Each release carries a small **rights checklist that must be GREEN before the engine queues any clip** for that track:
- Moyo controls **both master + composition** (or splits permit social use)?
- Track **not** already auto-delivered to platform libraries (duplicate "original sound" risk)?
- Only **public-domain** chant text in **original** arrangements (no sampled recordings)?
- Any **AI visual** flagged for the platform AI-label; **no real person's likeness/voice**.
Seed: `<release>/input/sources.md`. `[LEGAL]` items in `research/brief.md` §6 go to an attorney.

## Release calendar mechanic
Singles want a **6–8 week pre-launch** with partial-reveal teasers; single-post launches are fading. Every clip is tagged **pre-release teaser** vs **post-release**, with a release date driving sequencing. (v1 target release is *Free the Entangle*, already out 2026-04-25 — treat as an evergreen catalog push + any remix/anniversary beat.)

## Observability
Every batch writes a run log + a **"N clips produced, M failed, why"** summary. Define what happens when an unattended stage fails (Whisper/yt-dlp/ffmpeg/feature.fm) — surface it to the human, don't fail silent.

## Conventions for agents
- Read `CLAUDE.md` + `decisions.md` + `brand/guardrails.md` + `research/brief.md` first.
- Write outputs to the right folder (clips → `clips/`, drafts → `outreach/`, metrics → `analytics/`); record state in SQLite.
- Use the multi-agent Workflow for ideation + the subjective quality lenses + analytics; keep technical checks deterministic.
- **Never publish or send outward-facing content, and never change strategy autonomously** — produce, queue, and propose for a human.

## Roadmap / status (2026-06-15)
- **Phase 0 — scaffold + docs + grounding** ✅
- **Phase 0.5 — input pack for *Free the Entangle*** ✅
- **Phase 1 — clip engine + proof clips** ✅ — then **pivoted the visual layer audiogram → AI-generated video** (D-021…D-025): `ai_bg.py` (fal Seedance 2 / FLUX) → `compose.compose_bgvideo` (footage + karaoke captions + film finish + CTA). Audiogram path (`build.py`) is the fallback. Lanes: abstract, organic/natural, tasteful human-presence.
- **NOW — ship + measure the A/B:** `natural_v1` (organic) vs `presence_v1` (human-presence), judged on **saves**. Blocked on a feature.fm smart link + the human posting — see `NEXT-STEPS.md`.
- **Phase 3 — analytics loop:** feature.fm smart link + `utm_content` + the weekly saves / intent-per-reach loop (D-018).
- **Phase 2 (parallel, when needed) — system hardening:** bounded Quality gate (D-011) + SQLite state + human review surface (D-015).
- **Phase 4 — scheduler** (Metricool/Later). **Phase 5 — more platforms + next tracks + draft-only community/collab/curator.**

## Key links
- Single: https://open.spotify.com/track/2brz2epYULMAi7WNJA0llp · YouTube audio: `Xi6uJuMZN-w`
- **Start here:** `README.md` · **Action items:** `NEXT-STEPS.md`
- Research: `research/brief.md` · `research/video-gen-brief.md` (AI-video pivot) · `research/ugc-hyperreal-brief.md` (AI-woman honest read) · `research/architecture-review.md`

# Decisions Log — Moyo Growth Engine

ADR-style log. Newest at top within each section. Every non-obvious call gets an entry: decision, rationale, implications. Later agents: append here when you decide something that future-you would want to know.

---

## Accepted decisions

### D-001 — Thesis: clips are a volume game that reroutes to streaming
**Decided:** 2026-06-14. **Why:** The whole machine exists to manufacture high-volume, native-feeling short clips that spike curiosity and drive clicks to Spotify/Apple/YT Music. Validated with Kavin (👍). **Implication:** Success is measured by clip→stream lift, not vanity views.

### D-002 — MVP scope: comprehensive & quality-maxed (not a lean slice)
**Decided:** 2026-06-14 (Anish). **Why:** Anish wants the most comprehensive MVP possible with best-in-class output quality. **Implication:** Every layer is represented; core layers (atomize/render) go deep; a multi-agent Quality Panel gates output. Cost is accepted in service of quality.

### D-003 — First platform: Instagram Reels only
**Decided:** 2026-06-14 (Anish). **Why:** Start narrow, prove the engine, then scale to TikTok / YT Shorts / FB / Pinterest / X. **Implication:** v1 render + caption specs are tuned for IG Reels (9:16, 1080×1920); other platforms deferred until proven.

### D-004 — Posting model: human-in-the-loop
**Decided:** 2026-06-14 (Anish). **Why:** Auto-posting at volume via unofficial means risks shadowban/ban and is brand-damaging for a devotional artist; the ROI of building it first is low. **Implication:** Engine generates + queues; Anish reviews + posts. True auto-posting (via official APIs) is a later phase.

### D-005 — Multi-agent architecture, especially for quality & analytics
**Decided:** 2026-06-14 (Anish). **Why:** Anish wants top-level quality and explicitly wants multi-agent for quality control and analytics; accepts higher cost. **Implication:** Quality and Analytics are multi-agent *panels* (distinct lenses + adversarial review), not single passes. Orchestrated via the Workflow tool.

### D-006 — Layer triage
**Decided:** 2026-06-14. **Why:** Focus build effort where leverage and safety are highest. **Implication:** Build core = L1 (lite), L2, L3, Quality Panel, Queue, Analytics Panel. Draft-only = L5, L6. Defer to v2 = L4 true-auto, L7 curator CRM.

### D-007 — Brand guardrails: devotional/conscious voice, NO political content
**Decided:** 2026-06-14. **Why:** Brand safety + Anish's standing rule to skip politics/DEI/elections/policy. **Implication:** All content + engagement is filtered for this; see `brand/guardrails.md`. Business/craft/life-lesson angles are fine.

### D-008 — Build a reusable pipeline (song-in → clips/queue-out)
**Decided:** 2026-06-14. **Why:** Kavin's original ask included "learnings for all future projects." The real asset is the reusable stack, not this one promo. **Implication:** No hardcoding to *Free the Entangle*; releases live under `songs/<release>/`.

### D-009 — First single
**Decided:** 2026-06-14. **What:** *Free the Entangle (Original)* by Moyo — https://open.spotify.com/track/2brz2epYULMAi7WNJA0llp (2026). Lyrics flagged by Kavin as "powerful."

### D-010 — Project location & version control
**Decided:** 2026-06-14. **What:** Repo at `/Users/ishita/moyo`, git-initialized. CLAUDE.md is the canonical entry doc (auto-loaded by Claude Code for in-repo agents).

---

## Decisions from the grounding run + adversarial review (2026-06-14)
Backed by `research/brief.md` (facts) and `research/architecture-review.md` (critique + disposition).

### D-011 — Quality gate is bounded and veto-first (not a 4-way vote)
**Why:** Critique C4/C5 — an unbounded re-route loop is an infinite-cost risk, and a majority vote lets brand-safety be outvoted 3-1 on sacred material. **What:** Brand-safety = **hard veto pre-filter** (incl. no-politics, sacred-imagery sensitivity, no real person's likeness/voice); technical lens = **deterministic** ffmpeg/python (not LLM); hook + copy = multi-agent judgment; **max 2 re-routes → "needs_human"**; per-batch cost ceiling + cost-per-approved-clip metric. **Reconciles** Anish's multi-agent-quality ask (D-005) with cost/latency: keep the panel for subjective lenses, make the rest deterministic/blocking.

### D-012 — Transcription: plain Whisper medium + known-lyric injection
**Why:** C3 — WhisperX/stable-ts/lyrics-transcriber are fragile on Python 3.9.6 (version pins / EOL / token deps), and sung/sacred vocals mis-transcribe. **What:** v1 uses plain Whisper — **`large-v3` for lyric-draft accuracy** (`medium` verified working in-process as the fast fallback); for Moyo's **own** tracks the **official lyrics** are source-of-truth (inject + force-align); **mandatory human caption glance before render**. Fancy stack (WhisperX/stable-ts/lyrics-transcriber) deferred behind an isolated venv spike if ever needed. *(Model tier bumped medium→large-v3 at Anish's request, 2026-06-14.)*

### D-013 — Distribution: scheduler-first, no hand-rolled Graph API in v1
**Why:** C1/C2 — the "Instagram-Login needs no Facebook Page" claim contradicts Meta's live doc, and App-Review/Business-Verification isn't worth it at 5 Reels/wk. **What:** Use a Meta-approved scheduler (Metricool/Later/Buffer). Verify the FB-Page requirement on Moyo's real account before any API work. Never hard-code the publish cap — read `content_publishing_limit` at runtime. Original audio is the auto-publishable + correct commercial path.

### D-014 — Attribution is two-stage and correlational; feature.fm smart link
**Why:** `research/brief.md` §4 — there is **no deterministic Reel→stream** signal (UTMs stripped at Spotify; S4A has only an "External" bucket; Web API locked down). **What:** Stage 1 deterministic (Reel → smart link → click-out); Stage 2 correlational (S4A External movement + timing). Use **feature.fm** (server-side Meta CAPI + TikTok Events); **own the `utm_content` scheme** (unique per Reel = join key) with a **CSV-export fallback**; Linkfire = migration target. Optimize on **intent-per-reach (click-outs/reach)**. Distrust any tool claiming deterministic attribution.

### D-015 — Single SQLite system of record + clip state machine
**Why:** C8 + missing-pieces — without it, idempotency and the analytics join break. **What:** Tables `clips/renders/queue/posts/weekly_metrics`; per-clip stable ID; states `generated→passed_qa→queued→approved→posted→measured` (+`needs_human/rejected`); **idempotent enqueue**; the human "posted" action records **permalink + utm_content** (the seam between posting and analytics).

### D-016 — Generate broad, render narrow
**Why:** C9 — 30+ angles × render variants exceeds a 5/wk calendar and inflates cost. **What:** Atomizer keeps the 30+ angle MAP (cheap text), but **render + QA is capped to ~10–15 candidates/release.**

### D-017 — Rights gate is executable, per release
**Why:** Missing-pieces + legal flags. **What:** A per-track checklist must be **GREEN before the engine queues** any clip: Moyo controls master + composition; track not already in platform libraries (duplicate "original sound" risk); only public-domain chant text in original arrangements; AI visuals labeled, no real person's likeness/voice. `[LEGAL]` items → attorney.

### D-018 — Strategy changes are human-gated
**Why:** C7 — an autonomous brief-rewrite loop over-fits noisy small-N weekly data and drifts the brand voice the guardrails protect. **What:** The Analytics Panel **proposes** brief changes with evidence; **a human approves**. Guards: min 3–4 data points before acting; never drop below the 40/40/20 mix or kill a format on one week's data.

### D-019 — v1 scope guards (avoid over-engineering)
**Why:** Over-engineering list. **What:** v1 visual beds = **audiogram + Ken Burns only** (defer Runway/generative motion until a format proves out); community/collab/curator agents stay **out of the v1 codebase**; release-week teaser mechanic (pre- vs post-release tagging) is in scope.

### D-020 — No official lyrics for *Free the Entangle*; corrected large-v3 transcript is the working source
**Decided:** 2026-06-14 (Anish — Kavin won't provide lyrics for now). **What:** The **human-corrected Whisper `large-v3` transcript** is the canonical lyric source for this track, not a placeholder for official lyrics. **Implication:** the human caption-review gate (D-012) is now the only accuracy backstop — there is no ground-truth fallback — so on-screen lyric text must get Anish's eyes before any lyric clip publishes. **Confidence heuristic:** where `medium` and `large-v3` agree = high confidence; divergences get flagged in `input/lyrics-review.md`. **Optional refinement:** a themed `initial_prompt` pass (seeding the song's spiritual vocabulary) if shaky lines remain after large-v3.

### D-021 — Pivot the visual layer from audiogram to AI-generated video
**Decided:** 2026-06-14 (Anish). **Why:** cover + audiogram visualizers don't convert — 2026 rewards raw/human/real footage that makes a viewer *feel* something and click to listen. **What:** the visual bed becomes **model-generated video**, produced in **two directions and A/B-tested** (UGC-authentic + cinematic-spiritual), winner chosen by the analytics loop. The existing engine (loudnorm, moments, karaoke captions, encode, batch/manifest) is **retained as the compositing layer** — generated footage replaces the cover background (`compose.compose_bgvideo`). **Access:** recommend the best model + easiest single-key path (likely fal.ai/Replicate); Anish creates the account + key. Audiogram/cover layout demoted to fallback. **Supersedes D-019's** "defer generative motion." Model + content recipe + integration grounded by run `wuyeepib4`.

### D-022 — Abstract/stylized lane via fal.ai (Kling O1 + Wan 2.5); fresh key art
**Decided:** 2026-06-14 (Anish, after run `wuyeepib4`). **Why:** evidence shows realistic/UGC AI video *under-converts* (uncanny valley + authenticity penalty + Spotify's retention weighting); abstract/stylized motion (key art coming alive) dodges both traps, fits the devotional brand, and is ~7× cheaper. **What:** generate via **fal.ai** (single `FAL_KEY`; Replicate fallback) — **Kling O1** hero shots + **Wan 2.5** filler, **silent** video (real master overlaid). Animate from a **freshly generated high-res key frame** (the 640px cover is too small). v1 = 4 hero loops → one ~24s `bg.mp4` + a **Spotify Canvas** loop → many free posts via `compose_bgvideo`. **Budget:** per-clip generation cap **$1.50**. **Disclose** AI visuals (audio is the real track). **Success metric = saves / repeat-listen / Canvas continued-listening, NOT views.** Stage: `pipeline/ai_bg.py`; basis: `research/video-gen-brief.md`.

### D-023 — Natural is the v1 hero; film finish + AI-disclosure + CTA are standard
**Decided:** 2026-06-15 (Anish: "Let's go"). **Why:** the natural/organic Seedance lane (feather / misty trail / candle / grass — no synthetic humans) best satisfied "very natural, less-AI"; the abstract cut stays available to A/B later. **What:** v1 hero = `natural_v1.mp4` (~18s) + `natural_short.mp4` (~9s) + `canvas_natural.mp4` (6s Spotify Canvas), all composited from one ~$4.30 hero footage (`bg_natural.mp4`) reused for free via `compose_bgvideo`. **Standard finish:** gentle handheld drift + light film grain + vignette (de-AIs the look), a persistent "AI-generated visuals" label (top-right), and an end-card CTA. Output bitrate-capped (~9 MB / 18s). **Spend ≈ $7.7 / $10.** **Success metric = saves + Spotify Canvas continued-listening, not views.**

### D-024 — No AI disclosure on social (goal is reach, not monetization)
**Decided:** 2026-06-15 (Anish). **Why:** this project optimizes for **reach**, not monetization — so demonetization/compliance concerns do not apply, and the burned-in "AI-generated visuals" text just hurts the look. **What:** `natural_v1` / `natural_short` are rendered without the label (CTA kept). The platform AI toggle is reach-neutral (platforms state it isn't a ranking signal), so it's left to discretion, not required. `compose.py --disclosure` is retained as an option if ever needed.

### D-025 — AI-woman UGC test = tasteful contemplative human-presence A/B challenger (not glamour); judged on saves
**Decided:** 2026-06-15 (Anish delegated "whatever you think is right"). **Why:** research (`research/ugc-hyperreal-brief.md`, run `w4ik2fvva`) found hyper-real AI-woman UGC wins views but loses conversion/retention AND risks brand taint for a devotional artist (trips D-011 sacred veto). The only defensible test is a **quiet contemplative presence** (`input/persona_a.png`), emotion/lyric-led — never glamour-bait. **What:** `clips/presence_v1.mp4` (8s) — persona still (FLUX) → Seedance i2v (breath → eyes open to light) → `compose_bgvideo` (song + captions + FILMIFY + CTA). **Budget discipline:** spent ~$3 of the +$10; **~$9 deliberately held** — validate on **saves + Canvas continued-listening vs the natural/abstract control** before scaling (do NOT spray budget on a cautioned lane). **Kill criteria:** views-not-saves. Scale/boost only a proven converter; route any boosted commercial AI-persona use through the D-017 legal gate.

### D-026 — Singing-character lane: contained, saves-judged soloist first; choir deferred
**Decided:** 2026-06-20 (Anish — Kavin feedback: "bring characters in singing, see ingarosemusic, ideally a choir, top-notch lip-sync"). **Why:** singing lip-sync (sustained vowels, wide mouth) is now solved for a SINGLE character at top-notch quality and slots into our existing `compose_bgvideo` seam unchanged — but a multi-AI-woman gospel choir over devotional music is the D-011 "exploiting the sacred" flashpoint, and our own research (D-021/D-022/D-025) shows realistic AI-human under-converts on **saves** (our metric, not views — ingarose is gospel-POP chasing likes). Basis: `research/singing-lipsync-brief.md` (5-stream research + adversarial verification; 11 prior-research claims corrected). **What:** new `pipeline/ai_singer.py` (+ `pipeline/stem.py`) — Demucs vocal stem → **OmniHuman 1.5** (`fal-ai/bytedance/omnihuman/v1.5`, ~$0.16/s) **[± sync.so lipsync-2-pro** (`fal-ai/sync-lipsync/v2/pro`) for hero polish] → existing `compose_bgvideo`/FILMIFY. Drive sync on the **isolated vocal stem**, near-frontal framing, face 20–40% of frame; per-clip $ cap enforced. **Persona:** needs a frontal, **eyes-open** derivative of `persona_a.png` (current still is eyes-closed profile — fine for B-roll, wrong for sync). **Ship ONE sincere, contemplative, non-glamour soloist of the real lyric first** as a contained A/B challenger; **choir deferred** to a tasteful *composited* small ensemble (single-subject renders + DoF/intercut framing — a true many-face one-shot choir is an unsolved research frontier, AnyTalker Nov 2025) **only IF** the soloist beats control on saves. **Kill criteria:** views-not-saves, or any "exploiting the sacred"/inauthentic read (D-011 override). **Excluded from the sync layer:** Veo 3.1 / Sora 2 (native-audio-bonded, desync our master), Tavus Hummingbird (fal: "not ideal for singing"); **Hedra excluded** (not a callable fal endpoint — breaks single-key). **Corrected prior research:** Hedra-on-fal, Tavus-for-singing, Kling-LipSync per-second pricing.

---

## Open questions (resolve as we go)
**Nice-to-have from Kavin (we proceed without):**
- ~~Official lyrics~~ — **waived (D-020)**; the corrected large-v3 transcript is our source.
- **Song meaning / story** — `input/meaning.md` is AI-inferred from the lyrics and stands as the working version; Kavin's words would sharpen it.
- **Master audio / stems** — current audio is a scratch YouTube rip (fine for drafts; ideal for final renders).
- **Who is Surbhi Suri** in the project (co-artist credit + cross-promo)?

**Setup / verification:**
- **IG account:** confirm Moyo IG is a Creator/Business account; **does the chosen scheduler/API path require a linked Facebook Page?** (verify on the real account — D-013).
- **Rights checklist (D-017):** confirm Moyo controls master + composition; is the track already auto-delivered to IG/TikTok libraries (duplicate "original sound" risk)?
- **Scheduler choice:** Metricool vs Later vs Buffer — pick at Phase 4.

**Resolved:** smart-link tool → feature.fm (D-014) · Whisper availability → `medium` works in-process · distribution direction → scheduler-first (D-013).

# Research Brief — AI Video for Conversion (2026)

From grounding run `wuyeepib4`. Honest assessment; sources cited in the run output. This brief informs D-021's execution.

## Headline (the uncomfortable finding)
**AI video does NOT convert better — it converts WORSE for retention,** the metric Spotify 2026 weights ~3× over raw streams. AI's defensible value is **cost / volume**, not conversion uplift. The conversion engine stays: **hook + sound + clear CTA**, not the render.
- AI-music listener sentiment net-negative and falling (−13% → −20%, 2025).
- The Velvet Sundown (AI band): 1M → ~550K monthly listeners once AI origin exposed (novelty spike, no retention).
- ~52% of people reduce engagement with content they *believe* is AI; ~73% say they can spot/reject it; **emotional content penalized hardest** (music is emotional).
- Platform AI label isn't a *direct* ranking penalty, but **non-disclosure penalties are severe** (demonetization, forced labels) and "AI-slop" viewer flags feed quality ranking → back-door reach loss.

## The two traps, and the safe lane
- **Cinematic-realistic AI** → uncanny valley (faces/hands/emotional close-ups — music's staples, AI's weakest, polish penalized).
- **"UGC-style AI"** → convincing = undisclosed-deepfake territory; unconvincing = loses authenticity. Both lose.
- ✅ **SAFE LANE — ABSTRACT / STYLIZED motion:** the cover/master art coming alive (light, particles, sunrise, drifting threads, a chain dissolving into embers). Dodges both traps, on-brand for devotional, ~7× cheaper. Doubles as a Spotify Canvas.
- **"Room singing back" can't be faked authentically** — evoke it symbolically (light filling space, particles converging), or shoot it **real on a phone**. Real footage out-converts AI.

## Spotify Canvas = highest-confidence conversion asset
Spotify's own data: **+5% continued listening, +20% playlist adds, +145% shares, ~4× saves** (Now Playing open). An abstract 3–8s loop is a legit, low-uncanny Canvas — **make this first.**

## Recommended stack (fal.ai, single key)
- **Access:** standardize on **fal.ai** (`FAL_KEY`, `pip install fal-client`), pay-as-you-go, per-second video billing, `subscribe()` blocks until render done + returns a hosted URL. **Replicate** (`REPLICATE_API_TOKEN`) as a drop-in fallback behind the same interface.
- **Hero shots:** **Kling O1** (`fal-ai/kling-video/o1/image-to-video`) — first+last-frame control chains shots into one continuous move. ~$0.029/s.
- **Filler / texture:** **Wan 2.5 I2V** (`fal-ai/wan-i2v`) — $0.05/s, cheapest credible.
- **Do NOT** pay for native-audio models (Veo / Seedance-audio / Sora 2) — we overlay the real master; request **silent** video.

## Integration (mostly already built — only the generator is new)
> The run wrongly concluded our compose pipeline didn't exist (it read `clip-harvester/cut.py`, not the `moyo` repo). It exists: `pipeline/{moments,captions,compose}.py` + the **`compose_bgvideo` seam**. Only `ai_bg.py` is new.

- **`ai_bg.py`:** moments → shot plan → fal.ai I2V (cover/master art as init image; **reuse the hosted URL across shots** = free coherence + the biggest cost lever) → normalize each shot to 1080×1920 → **xfade-concat on beat times** → `bg.mp4`.
- Then **`compose.compose_bgvideo(bg.mp4, master.wav, captions.ass)`** → finished, on-spec, captioned clip. (Already works.)
- **Cost control:** generate FEW heroes, reuse across MANY caption/CTA variants for free (1 generation → 10+ posts via local ffmpeg). Cache by `sha256(model+prompt+init+dur+aspect)`; download immediately (provider URLs expire ~1h); abort before any API call if over a per-clip cap (e.g. $1.50).
- **Disclosure (required):** flip each platform's AI-content toggle + a standing on-clip "AI-generated visuals" line (audio is the real track). Re-encode strips C2PA, so self-declare.

## v1 proposal — Free the Entangle
4 hero backgrounds, abstract, animated from the cover art:
1. **Non-attachment** — threads/dust releasing upward, weightless (Wan 2.5, ~6s)
2. **Breaking chains** — a link dissolving into embers/light, slow dolly-in (Kling O1 hero, ~6s)
3. **Sunrise** — warm rim-light blooming, gentle push-in (Kling O1, chained from #2's last frame, ~6s)
4. **Surrender** — flame settling to embers, slow pull-out (Wan 2.5, ~6s)

→ assemble into one ~24s narrative `bg.mp4` (xfades on beats) **+ a 3–8s Spotify Canvas loop** from the sunrise shot → then **8–12 posts** from these 4 heroes for free (different 3s hooks, lyric lines, CTAs).

**Est. generation cost: ~$1.00–1.50 total** (vs ~$10+ on Veo). Each extra post: $0.

**Success metric to watch:** saves + repeat-listen / Canvas continued-listening lift — **NOT views.** If abstract loops don't move saves, the fix is a better hook/CTA, not a fancier render.

## Open decisions
fal.ai account + `FAL_KEY`; per-clip budget cap (~$1.50) + monthly ceiling; high-res square cover/master art for the init image (current cover is only 640px); confirm the abstract lane; accept symbolic-or-real (not faked) for "room singing back"; disclosure handling; target platforms (X / TikTok / IG Reels / YT Shorts / Spotify Canvas).

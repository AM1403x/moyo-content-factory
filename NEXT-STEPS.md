# Next Steps — Moyo Growth Engine

As of 2026-06-15. The engine + first assets are done; what's missing is the **loop that turns clips into measured listeners.** Critical chain: **Ship → Measure → Pick winner → Scale → Systematize → Expand.**

> Honest bottleneck: we can make clips but can't yet *measure conversion*. So the link + posting + analytics come before making more content.

## Owner: Anish (the human-in-the-loop pieces)
1. **Post the A/B** — `natural_v1` + `presence_v1` to IG Reels (original audio); `natural_short` as a cold-reach cut. Pin "full song" + the link.
2. **Upload `canvas_natural`** in Spotify for Artists (Spotify's own data shows the biggest conversion lift).
3. **Set up feature.fm** (free) → create the smart link / pre-save for the track → hand me the link. **This is the real blocker** — "link in bio" is dead and nothing is trackable without it.
4. **Confirm the Moyo IG is a Creator/Business account** (needed for insights/API).
5. **AI toggle** at upload for `presence_v1` is your call (D-024 — reach-neutral; we don't care about monetization).
6. **From Kavin** (not blocking, unlocks quality + the sound mechanic): master/stems (broadcast audio), hi-res art, and the rights check — does Moyo control **master + composition**, and is the track already auto-delivered to the TikTok/IG sound libraries? Plus: who is Surbhi Suri (co-credit/cross-promo).

## Owner: Me (on your go)
7. **Wire the smart link + per-clip UTMs** into the pipeline CTA so every post is trackable (D-014).
8. **Stand up the weekly measurement loop** (manual-first: Spotify-for-Artists "External" + saves, IG insights, feature.fm clicks → *intent-per-reach*) to pick the A/B winner on **saves, not views** (D-018, min 3–4 data points).
9. **Free variant multiplier** — cut many hook/lyric/CTA variants from the existing heroes to seed *sound volume* (the viral mechanic: the sound is the unit).
10. **Scale the winner** with the held ~$9 (more beats/variants of whichever lane converts).
11. **Phase-2 system (when you want it)** — bounded Quality gate (D-011), SQLite state + the human review surface (D-015): the "comprehensive MVP" infra around the engine.
12. **Expand** — TikTok / YouTube Shorts, then point the engine at the **next track** (it generalizes).
13. **Singing-character challenger (D-026, on your go)** — `stem.py` + `ai_singer.py` are wired (Demucs vocal → OmniHuman 1.5 ± sync.so lipsync-2-pro → existing `compose_bgvideo`). To run it I need: a fal.ai `FAL_KEY` in `.env`, and a **frontal, eyes-open** singing still derived from `persona_a.png` (current one is eyes-closed profile → breaks sync). Then I cut **2–3 sincere, non-glamour soloist clips** of the "Free the Entangle" hook and we A/B them on **saves** vs the natural/abstract control. **Choir is deferred** to composited soloists *only if* the soloist wins. Rationale + tool stack + brand call: `research/singing-lipsync-brief.md`.

## Gates / decisions pending
- **Winner** = data decides (needs #1–#3 live first).
- **Rights gate GREEN** before any heavy push (Kavin) — D-017.
- **Scheduler** choice (Metricool / Later) when we automate posting — Phase 4.
- **Legal** — route any *boosted* commercial AI-persona use through an attorney (D-017); we're organic-first, so not blocking now.

## The single next move
**You:** post the two clips + set up feature.fm. **Me:** wire tracking + the measurement loop. Then the held ~$9 goes to whatever actually pulls **saves**.

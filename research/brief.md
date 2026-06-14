# Research Brief — 2026, Reels-First Devotional Music Growth

Synthesized from a 6-angle grounding run + adversarial review (2026-06-14). This is the factual basis for `CLAUDE.md`. Where sources disagreed or claimed false certainty, that's flagged — don't treat flagged items as settled.

## Hard truths to design around
- **There is NO deterministic "this Reel → this stream."** UTMs are stripped at the Spotify app handoff; Spotify for Artists (S4A) lumps all off-platform into one **"External"** bucket with no per-source split; the Spotify Web API was locked down (Nov-2024 + Feb-2026). Build a **two-stage** model: Stage 1 *deterministic* (Reel → smart-link → DSP click-out, you own it); Stage 2 *correlational* (click-out → stream, inferred from S4A "External" movement + timing). **Distrust any tool claiming deterministic Reel→stream attribution.**
- **Unsettled (do not hard-code):** (a) IG hashtag cap — one source says a Dec-2025 5-tag cap, another says the 30 limit stands → **use 3–5, safe under both**; (b) Graph API publish rate limit — 25 / 50 / 100 all cited → **read `content_publishing_limit` at runtime, never hard-code** (irrelevant at 5/wk anyway); (c) whether the Instagram-Login API path needs a linked Facebook Page — **Meta's live doc implies it may; verify on Moyo's real account before building**.

## 1. Instagram Reels playbook
**Ranking signals, in order:** (1) **watch time / completion**, (2) **sends-per-reach** (DM shares, weighted ~3–5× a like; push content to non-followers — ~55% of music-Reel views are non-followers), (3) likes-per-reach.

**Length by format** (not one number):
- **6–10s seamless loop** → quote cards / affirmation-declaration clips. Cheap watch-time multiplier (re-plays); best cold-reach + shares.
- **12–22s (default), up to 30s** → lyric/mantra reveals, performance, crowd call-and-response. The music sweet spot.
- **45–90s** → "story behind the song" *only*, for warm audience. **>90s hurts non-follower reach.** A 15s clip at 80% completion beats a 3-min clip at 20%. Targets: ~10s avg watch on a 15s clip, ~18s on a 30s.

**First 1 second** (distribution decided in ~1.7s; ~85% watch on mute; target 60%+ 3s-hold; `reels_skip_rate` = % skipped in first 3s): open **mid-performance on the most intense moment** (vocal swell, the drop, a tabla hit). **No "hey guys" / logo / "new music out" card** (ranks Very Low for streams). Because it's muted, **a large value-stating line in frame 1 is mandatory** — for lyric content the lyric *is* the hook.

**Safe zones** (canvas 1080×1920): keep critical text/faces in centered ~1080×1350. Margins — top ~150px, **bottom ~320px (danger zone: handle, caption, scrubber)**, left ~60px, right ~90–120px (action icons). **Primary hook text at Y≈200–600px.** Always **burn in captions/lyrics** (raises completion + indexed for search). Reveal lyrics **one line at a time synced to the vocal** — highest save rate of any music format. Slightly imperfect/handwritten hook text out-tests clean corporate text.

**Captions = the primary discovery surface** (keyword-rich captions ~+30% reach vs hashtag-first): (1) line 1 = searchable hook written how a listener would *type* it ("mantra for anxiety and sleep"); (2) 2–3 lines repeating the same topic keyword used in audio + on-screen text (triple-naming = strong classification); (3) a **CTA engineered for a SEND** ("send this to someone who needs to hear it today") + a save; (4) soft stream CTA "full track – link in bio"; (5) hashtags last.

**SEO > hashtags:** put the primary keyword in the **display name** ("Moyo | Devotional Music & Mantras"); 3–5 hashtags via a **1-2-2 mix** (1 broad #devotionalmusic, 2 sub-topic #mantrameditation #bhajan, 2 community #consciousmusic #spiritualawakening) at **50K–500K post volume** (avoid 10M+ mega-tags); add keyworded alt text.

**Cadence:** **5 Reels/week** + 3–5 daily non-promo Stories. Consistency > timing (Reels surface 24–72h later); default early-morning in the primary market. **Batch** one shoot (5–7 concepts) + one edit session.

**Format → stream-conversion ranking** (build the calendar top-down): **Very High** = lyric/mantra reveals w/ original audio; **High** = live-performance + "story behind the song" with track playing; **Medium** = studio/production breakdowns; **Low** = day-in-the-life; **Very Low** = gear, generic "new music out".

## 2. Adjacent-artist patterns (Trevor Hall / Krishna Das / Snatam Kaur / Ajeet / Nahko / Satsang)
**Biggest tailwind:** the **communal-chanting / "spiritual nightlife" wave** (kirtan nightlife in India, kirtan + ecstatic dance in the West), explicitly credited to viral Reels. Framing that converts = devotion as a substance-free "clean high," collective catharsis, antidote to loneliness/burnout — **not religion-as-tradition.**

**The money-shot format: "THE ROOM SINGING BACK"** — crowd / call-and-response footage where strangers harmonize. Sells the belonging/goosebumps feeling; inherently shareable + saveable.

**Formats getting traction:** (1) crowd-as-choir / call-and-response; (2) one-take raw vocal / stripped acoustic ("watch it build live" — 2026 rewards raw over polished); (3) **mantra/affirmation as a SOUND others build on** (make the audio the spreading unit; 432/528Hz / "nervous-system reset" surfaces); (4) story-behind-the-song / spoken-word over one take; (5) recovery/transformation arc (serialized vulnerability); (6) anniversary/legacy "concert-arc" series (built-in serialized calendar); (7) community micro-content.

**Carousels are the standout 2026 climber** (highest engagement of any format, ~0.55–0.72%, +~31% YoY) → lyric/translation carousels, "5 mantras for X," affirmation slides, "what this chant means" explainers (also fits mute-SEO).

**Cross-artist lever:** this genre is one collaborative network — **collab/duet clips** are a low-cost reach multiplier across overlapping audiences.

**Fading:** long Reels for cold reach (>90s), polished/staged performance, static talking-head intros, single-post launches, infrequent posting.

**No-politics caveat:** several "conscious music" sources frame around social-change messaging. Mine only craft/devotion/recovery/belonging/life-lesson; skip politics/policy/DEI framing even from the same artist.

## 3. Production toolchain (verified on this machine, local-first)
Verified 2026-06-14: ffmpeg 7.1 (`~/.local/bin`, imageio arm64) with libass/libfreetype/fontconfig + showwaves/showcqt/showfreqs/zoompan/ass/loudnorm/silencedetect; openai-whisper 20250625 + torch 2.8.0 (Python 3.9.6); yt-dlp; deno 2.7.14; system fonts (Avenir Next, Helvetica Neue, Impact). **Two gotchas:** (1) **no `whisper` CLI** → drive Whisper from Python; (2) imageio build ships **ffmpeg only, no ffprobe** → probe via ffmpeg/python, never call ffprobe.

Prefix every shell: `export PATH="$HOME/.local/bin:$HOME/.deno/bin:$PATH"; FF="$HOME/.local/bin/ffmpeg"`

**Pipeline:** song → (1) loudnorm → (2) moment detection → (3) word-timed transcript → (4) per-clip ASS captions → (5) visual bed → (6) composite + burn → (7) batch loop.

- **(1) Normalize** (same perceived volume every clip): `"$FF" -y -i in -vn -ac 2 -ar 48000 -af "loudnorm=I=-14:TP=-1.0:LRA=11" master.wav`
- **(2) Moments:** `silencedetect=noise=-30dB:d=0.4` for cut points + a Python energy-envelope peak picker → top non-overlapping 12–30s windows, snapped to silence boundaries.
- **(3) Transcript:** in-process Whisper medium, `word_timestamps=True`. **For Moyo's own released tracks, inject the known official lyrics and force-align** rather than re-transcribing sung vocals (see review — skip WhisperX/lyrics-transcriber in v1).
- **(4) Captions:** libass ASS, PlayRes 1080×1920. "Active-word pop" style (each word scales/recolors when sung — the reliable CapCut look) or karaoke `\k` sweep. A few rotating templates (hook_center, bold_bottom, clean_lower); respect safe zones (Y200–600 / bottom marginV≥300).
- **(5) Visual bed:** **AUDIOGRAM is the strongest free differentiator for a music account** — `showcqt=s=1080x520:count=2:bar_g=2` (bars track notes), `showwaves=mode=cline`, or `showfreqs=mode=bar`. Plus **Ken Burns** on the cover (`zoompan` slow zoom). Generative motion (Runway) deferred (see review).
- **(6) Composite + burn** (the core per-clip command):
  ```
  "$FF" -y -ss $S -to $E -i master.wav -loop 1 -i cover.jpg -filter_complex \
   "[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[bg];\
    [0:a]showcqt=s=1080x520:count=2:bar_g=2:fontcolor=0x00000000,format=rgba[viz];\
    [bg][viz]overlay=(W-w)/2:H-h-120[bgv];\
    [bgv]ass=clip_01.ass:fontsdir=$HOME/Library/Fonts[v]" \
   -map "[v]" -map 0:a -af "loudnorm=I=-14:TP=-1.0:LRA=11" \
   -r 30 -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -profile:v high -level 4.2 -g 60 \
   -c:a aac -b:a 192k -movflags +faststart clip_01.mp4
  ```
  `force_original_aspect_ratio=increase + crop` = true fill (no pillarbox); `yuv420p + High@4.2 + faststart` = safe IG/TikTok/Shorts/X upload profile.
- **(7) Batch:** loop moments × templates × visual-bed. **v1: generate broad (30+ text angles) but render narrow (~10–15 candidates/release)** — render+QA is the expensive part.
- Reuse the installed **`youtube-subtitle-burn` skill** as the captioning sub-step rather than rebuilding it.

## 4. Analytics & attribution
**KPI stack (read as a funnel, fix the first leak first):**
- **A — Reels performance:** reach (denominator only); **avg watch time / completion** (#1 signal — normalize by length); **`reels_skip_rate`** (first-3s hook diagnostic); **saves** (highest intent); **shares / DM sends** (precede stream spikes).
- **B — conversion intent:** **profile taps** (the bridge; high reach + low taps = entertained but not curious); follows-from-Reel; **link clicks on the smart link** (the most important on-platform number — the handoff into the trackable funnel).
- **C — streaming outcome** (S4A, track-level, weekly, 24–72h lag): **"External" bucket movement** (best causal signal — rises time-aligned with a Reel + click-out spike); save rate (saves/streams); stream velocity WoW; listener→follower. (Benchmarks like save-rate ≥15% are 3rd-party opinion — calibrate to your own baseline.)

**Smart link:** NEVER link a Reel straight to open.spotify.com (you lose the only measurable stage). **feature.fm** recommended for a solo artist — its Meta Conversions API + TikTok Events API fire **server-side** (survive iOS/cookie breakage); free tier, ~$9.99/mo. Define "conversion" honestly = the **click-out to a DSP**, not a stream. **utm scheme** (for your link analytics only — Spotify won't ingest): `utm_source=instagram`, `utm_medium=bio|reel|story`, `utm_campaign=track-jun2026`, **`utm_content`=unique per Reel** — this is the **join key the whole learning loop depends on.**

**IG data:** Graph API `GET /{ig-media-id}/insights` (needs `instagram_manage_insights`) → reach, views, shares, saved, `ig_reels_avg_watch_time` (**ms — divide by 1000**), `reels_skip_rate` (added Dec-2025/Apr-2026). **Deprecated** (breaks old dashboards): `profile_views`/`website_clicks`/`*_clicks` (Jan-2025) → pull **profile taps from the post UI**, **link clicks from the smart-link dashboard**. S4A has **no public API** → Layer C comes from S4A UI/CSV into your own sheet.

**Weekly loop (Mondays, 24–72h lag):** one row per Reel keyed by `utm_content` joining IG insights + feature.fm (clicks/click-outs) + S4A (External delta, save rate). Compute **intent-per-reach = click-outs / reach** (best signal you fully own). Rank, diagnose the leak per cluster, **propose** next-week brief changes. (Review: brief rewrite is **human-gated**, min 3–4 data points, never drop below the 40/40/20 mix — see architecture-review.)

## 5. Distribution reality
Fully automated Reel publishing **is** officially supported — **only** via the **Instagram Graph API**, **only** for **Business/Creator** accounts, and (to post for others) only after Meta App Review + Business Verification. Credential/private-API tools = shadowban/ban.

**Container model:** (1) `POST /<IG_ID>/media` (`media_type=REELS` + a **publicly reachable** video_url); (2) poll `GET /<CONTAINER_ID>?fields=status_code` until FINISHED; (3) `POST /<IG_ID>/media_publish`. **API cannot:** attach **trending/licensed audio** (original/royalty-free only), text-only posts, filters, shopping tags. Rate limit: **read `content_publishing_limit` at runtime** (cited figures conflict).

**Account gate:** professional account required; personal = zero publishing. Instagram-Login path (`graph.instagram.com`) vs Facebook-Login path (needs a Page) — **verify the Page requirement on Moyo's real account** (Meta's live doc suggests a Page may be needed either way). Posting to your **own** account works under Standard Access (no full review).

**Schedulers (Meta-approved, official API, negligible ban risk):** Later, Buffer, **Metricool**, Meta Business Suite. Auto-publish standard Reels with original audio; anything the API can't do → a **reminder** you finish in-app.

**The decision for Moyo:** the API can't attach trending audio — but for a devotional artist promoting their **own master**, **original audio is both the goal (stream engine + attribution) and the only auto-publishable path.** So ~60–80% of the calendar can be fully scheduled with zero ban risk. **v1: use a scheduler (Metricool/Later/Buffer), not a hand-rolled API integration** (review: defer the custom build). Reserve the manual reminder path for occasional trending-sound/sticker/collab clips.

## 6. Rights & brand-safety (info, not legal advice; [LEGAL] = attorney before relying)
- **Own master:** a song = **two copyrights** — the master (recording) AND the composition (lyrics/melody/arrangement). Owning the master ≠ controlling the composition. **[CHECK]** co-writer/producer/featured-performer/distributor splits; **a distributor may already deliver the track into the IG/TikTok library — uploading it separately as "original sound" can create a duplicate/Content-ID conflict (pick one path).**
- **"Original sound" on a business account:** business/pro accounts are restricted to the **Commercial Music Library** (~14k tracks); general/distributed music triggers a "Not Licensed for Commercial Use" block. **Your own master as original audio is the explicit exception and the correct monetizing path** — but confirm Moyo's track clears the business-account music check before scaling.
- **AI visuals/likeness:** purely AI-generated material is **not copyrightable** (US CO, Jan-2025) — document human creative input; **never generate a real identifiable person's face/voice** (right-of-publicity; the federal NO FAKES Act is **pending, not law**) — **[LEGAL]**. **Platforms require labeling realistic AI visuals/audio** → toggle the AI-generated label; non-disclosure is itself a violation.
- **Traditional chants/mantras:** ancient **text is public domain** — free to sing in your **own** original arrangement. Protected: someone else's **recording** of a chant, and modern arrangements/translations. Cultural-sensitivity is a real reputational risk for monetized sacred content — **[HUMAN] editorial review**.
- **Automated engagement:** both platforms **prohibit** bot likes/comments/follows/mass-DM (enforcement tightened late-2025). Allowed: official-API scheduling + official Graph-API DM automation (contact only users who engaged first).

**Priority for human/legal review:** (1) [LEGAL] any AI voice/likeness of a real person; (2) [CONTRACT] does Moyo control both master + composition; is the track already in platform libraries; (3) [LEGAL] sampling another artist's chant recording vs singing public-domain text; (4) [ACCOUNT] business-vs-personal + own-master music-check; (5) [EDITORIAL] sacred-imagery sensitivity; (6) [ACTION] AI-disclosure labels + human-authorship docs.

## Top 10 recommendations (synthesized)
1. **Ship the local batch engine first** (free, runs as-is): loudnorm → moment detect → Whisper medium (inject known lyrics for own tracks) → animated ASS → audiogram + Ken-Burns composite → H.264 yuv420p High@4.2 +faststart.
2. **Make every clip a "send-to-one-person" object** — frame-1 burned-in hook, open on the drop in ~1.5s, seamless loop, CTA built for a SEND + save, "full track – link in bio" as the soft stream CTA.
3. **Lead with the highest-converting formats:** lyric/mantra reveals (highest save + #1 stream conversion) and **crowd call-and-response** ("the room singing back"); add **carousels** (highest 2026 engagement) for lyric-translation / "what this chant means" / affirmation slides.
4. **Original audio is the whole strategy** — ~60–80% of clips on Moyo's own master (stream engine + attribution + only auto-publishable + correct commercial path). Release week: own track on ~80% of clips; 3–4 partial-reveal teasers the week before.
5. **Cadence:** 5 Reels/week + daily non-promo Stories, batch-produced. Keyword in display name; repeat one topic keyword across audio + on-screen + caption line 1; 3–5 hashtags (1-2-2 mix, 50K–500K volume); keyworded alt text.
6. **Automate publishing the safe way:** professional account + a Meta-approved **scheduler** for the ~80% original-audio clips; human tap only for trending-audio/sticker/collab. Never use credential/private-API growth tools.
7. **Instrument Stage 1 fully, accept Stage 2 as inference.** Never link straight to Spotify; use feature.fm with a unique `utm_content` per Reel; accept no deterministic Reel→stream link exists.
8. **Run a weekly learning loop** (Mondays, 24–72h lag) keyed by `utm_content`; optimize on **intent-per-reach**; validate directionally against S4A "External"; **propose** brief changes for human approval.
9. **Prioritize format intelligence, not topic, and hold the no-politics line.**
10. **Add paid tools surgically + clear legal flags before scaling** (defer Runway motion until a format proves out; resolve master+composition control and the duplicate-original-sound risk first).

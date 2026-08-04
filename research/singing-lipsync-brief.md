# Research Brief — Singing Characters & Top-Notch Lip-Sync (2026)

From a multi-agent research + adversarial-verification run (5 research streams, 36 tool-claims fact-checked, 11 corrected). Informs **D-026**. Honest assessment; model ids/prices verified against fal.ai/Replicate pages where marked, hedged where not.

> Trigger: Kavin's feedback — *"bring characters in and show them singing (see ingarosemusic on IG), ideally a choir, with very top-notch lip-sync."*

## Headline
**Top-notch singing lip-sync of a SINGLE character is achievable today** on our fal.ai single-key stack, and it drops straight into the `compose_bgvideo` seam — **zero changes** to `compose.py`/`captions.py`/`moments.py`. **A literal many-voice choir all synced in one shot is NOT productizable at quality yet** (multi-identity audio-binding is an open research problem — AnyTalker, arXiv 2511.23475, Nov 2025). A believable choir is reachable only by **compositing several single-singer renders** + depth-of-field/intercut framing. **Recommendation:** ship ONE sincere, contemplative, non-glamour soloist first as a contained, **saves-judged** A/B challenger (D-025 logic); earn the choir only if the soloist beats control — a polished multi-AI-woman gospel choir over devotional music is exactly the D-011 "exploiting the sacred" flashpoint.

## The architecture split (why it matters for us)
We **always overlay the real master**, so the visual layer must be *driven by* our audio (fed the isolated vocal stem), never generate its own. That **disqualifies Veo 3.1 and Sora 2 as the sync layer** — their lip-sync is bonded to their own generated audio; swap in our master and the mouths desync. They are silent-B-roll only.

- *Audio-to-performance* (generates the singer) → wins on **singing realism**: mouth fully opens on held vowels, head/breath move with the phrase.
- *Lip-sync-onto-footage* → wins on **mouth/teeth fidelity + zero identity drift**, but can look static on a song.
- **The hybrid (generate the performer, then re-drive the mouth) captures both** — our hero path.

## Recommended stack — single top-notch singing clip (all on fal, one key)
| Rank | Tool | fal model id | Cost (verified) | Why |
|---|---|---|---|---|
| **#1 hero** | ByteDance OmniHuman 1.5 | `fal-ai/bytedance/omnihuman/v1.5` | **$0.16/s** (1080p ≤30s, 720p ≤60s) | Confirmed singing leader from a still; real wide-mouth articulation + emotive head motion; strong identity from a persona still. 20s ≈ **$3.20**. Single image + single audio = single subject (multi-subject routing is NOT on the fal endpoint). |
| **#2 best sync (hybrid)** | OmniHuman 1.5 → sync.so lipsync-2-**pro** | `fal-ai/sync-lipsync/v2/pro` | **$5/min** (~$0.083/s, ~15s min); std v2 = $3/min | Generate the moving performer, then re-drive the mouth up to 4K with diffusion super-res that "preserves natural teeth and unique facial features." **Most reliable route to "very top-notch."** `sync_mode` (cut_off/loop/bounce/silence/remap) handles length mismatch. Drive with the vocal stem. |
| **#3 singing-native alt** | Kling AI Avatar v2 Pro | `fal-ai/kling-video/ai-avatar/v2/pro` | **$0.115/s** (1080p), **$0.0562/s** (720p std) | Purpose-built for singing (claims >90% accuracy across 375 singing tests), holds identity ~5min, 1080p/48fps. Caveat: possible auto-smile tendency (**unverified** — watch against a worship tone). |

**Excluded from the sync layer:** Veo 3.1 (`fal-ai/veo3.1`) + Sora 2 (native-audio only; Sora API also being discontinued 2026-09-24); **Tavus Hummingbird-0** (fal's own blog: "not ideal for singing or music").

**Corrected from prior repo research:**
- **Hedra Character-3 is NOT a callable fal endpoint** — fal *powers* Hedra Studio, not vice-versa. Needs Hedra's native API → breaks our single-key rule. Off-fal experiment only (~$0.033/s, 720p cap).
- **Kling LipSync** = **$0.014 per 5-second block** (~$0.0028/s), not $0.014/s.
- **sync.so lipsync-2 over a Demucs stem** (our D-025 note) is still right, but it was untested for *singing* and needs a **moving** input — a static portrait yields a dead-eyed puppet (documented "still-frame limitation").

## The choir question — straight answer
**A real 10–30-voice choir, all in top-notch sync, in one shot? No — not at quality, today.** Past ~2 faces you get identity/audio mis-binding (wrong mouth moves to wrong voice) + sync drift.

What ships reliably:
- **Soloist** — fully solved (OmniHuman 1.5 / Kling Avatar v2 Pro).
- **True 2-person duet in one shot** — **InfiniteTalk Multi** (`fal-ai/ai-avatar/multi`, ~$0.20/s; WaveSpeed `wavespeed-ai/infinitetalk/multi` ~$0.03/s 480p): one image of two people + two audio tracks, supports singing. Hard-capped at two.

**The only quality path to a "choir" (staged):**
1. **Composite single-subject renders** — render each singer *separately* (per-face sync is always best when the model drives one face), same vocal stem, assemble in ffmpeg into a front arc.
2. **Framing does the rest** — only the front 1–3 faces are sharp + need real sync; back rows = bokeh / low-detail / real stock choir footage (out-of-focus mouths need no sync). Stagger clips 5–15ms + micro position/scale variation so it doesn't read as cloned. **FILMIFY grain + shared grade fuses separately-rendered people into one believable space** (genuine asset here).
3. Optional **Veo 3.1 silent wide** establishing shot for scale, then cut to the sharp composited soloist for the lip-sync moments.

**Do NOT attempt yet:** one generated shot of 5+ distinct people all correctly singing — identity and sync both fall apart.
**Rough cost (~30s):** composited 3-voice front line ≈ **$11–20** generation; back rows free from stock.

## How ingarosemusic gets that quality (copyable recipe)
ingarose is a confirmed fully-AI act (audio via Suno, attributed to producer Dallas Little). The "secret" is **four craft factors + one mask trick**, all copyable:
1. **Consistency-locked face** — *we skip this; we already have `persona_a.png`.*
2. **Head-on / slight-¾ tight close-up, mouth centred, face at 20–40% of frame.** Profiles break sync (face detection needs near-frontal within ~30°).
3. **Drive sync on the ISOLATED VOCAL STEM, not the full mix** — the single biggest lever (sync.so's own guidance). We already plan Demucs.
4. **Per-line / short clips (10–30s)** — fast vocal runs are where sync breaks; segment around them.
5. **The album-cover overlay over the lower-centre is almost certainly an artifact MASK** — it hides the hands + mic-handling zone (where models fail worst: extra fingers, melting mic), so the viewer only judges a clean singing face. Doubles as branding + CTA. *(Inference, not confirmed by the creator — but the hand/object-failure premise is well-documented, and it costs us nothing: we'd composite the "Free the Entangle" cover lockup there anyway.)*

## The "top-notch sync" checklist — do these or it looks AI
Sync quality is ~80% input prep, ~20% model choice.
1. **Isolate the lead vocal (`fal-ai/demucs`) and drive sync on THAT, not the full mix.** Keep the stem frame-locked to `master.wav` (no trim/stretch) or it drifts from the song you composite back.
2. **Feed a SINGING performance, never a static portrait.** OmniHuman generates motion; if you route through sync.so, give it a moving i2v bed (breath, head sway, eyes open).
3. **Frame near-frontal (≤30°), face at 20–40% of frame, mouth unobstructed, minimal fast head motion.** ⚠️ `persona_a.png` is **eyes-closed profile** → need an eyes-open frontal derivative for singing (the profile stays fine for B-roll/Canvas).
4. **Generate per-phrase off `lyrics.aligned.words.json`, frame-lock fps** across i2v → lip-sync → final (lock to compose.py's 30fps). Cut on phrase/breath boundaries (mouth-closed moments hide seams).
5. **Hero close-ups: use lipsync-2-pro** (its diffusion super-res replaces a separate face-restore step; a per-frame restorer flickers on video).
6. **FILMIFY grain/handheld is the FINAL layer** — it genuinely hides AI tells (mouth-edge warp, plastic skin, shimmer). Restore first, grain last.

## Pipeline integration — `pipeline/ai_singer.py` (+ `pipeline/stem.py`)
A sibling to `ai_bg.py`, sharing `fal_client` plumbing + `FAL_KEY`. **The lip-synced singer mp4 is consumed exactly like any `bg.mp4` → no changes to the compose seam.**
- **New:** `stem.py` (`master.wav → fal-ai/demucs → work/vocal.wav`, one-time per song); `ai_singer.py` = consistency-locked frontal singing still (from `persona_a`) → OmniHuman 1.5 (± lipsync-2-pro) on the window's vocal slice → normalize → `work/singer.mp4`.
- **Reused unchanged:** `compose_bgvideo(singer.mp4, master.wav, captions.ass)` — overlays the REAL full mix + karaoke captions + FILMIFY/CTA. The stem is ONLY a sync driver, never output audio.
- **Consistency-persona lock:** reference-consistent generation first (Nano Banana Pro / FLUX Kontext, cheapest); character LoRA second (strongest, for long-term); face-swap (InsightFace) only as a post-render drift net, never over the mouth. All keep the persona synthetic → satisfies D-011 (no real likeness).

## Cost table (fal, verified rates where available)
| Deliverable | Est. cost |
|---|---|
| Soloist 8–10s hook | ~$1.40 raw / ~$2.65 lipsync-2-pro polished |
| Soloist 20s | ~$3.20 raw / ~$4.90 polished |
| 3–5 voice composite choir (~30s) | ~$11–20 gen (3 sharp voices) |
| Per song (~10 soloist clips) | ~$8–25 |
| Shared per song: Demucs stem | ~$0.02–0.05, one-time |

Cost levers (priority): (1) generate-few-reuse-many (still + stem are fixed costs); (2) per-line vs whole-song (sync only the hook — cheaper, matches the reroute-to-streaming goal); (3) 720p + let FILMIFY hide softness, skip upscale unless mouths look mushy; (4) choir = composited soloists, never multi-person generation.

## Strategic / brand call (the honest part)
This **partially conflicts with our own documented strategy, and the conflict is real:**
- We found **realistic AI-human video UNDER-converts on saves** (our metric) — abstract/natural/real footage beat it.
- **Hyper-real AI-woman + worship risks the D-011 "exploiting the sacred" read.**
- **ingarose optimizes views on a gospel-POP act** — different brand, different permission. Copying their playbook imports *their* metric (likes/comments), the one we reject.

But the conflict is with **glamour + choir + view-chasing — NOT with a character singing the lyric.**
- ✅ **On-brand:** ONE singer in the contemplative `persona_a` register — serene, modest, natural light, sincere restrained performance of the real lyric. Devotion *embodied*. Closer to Krishna Das / Snatam Kaur than an AI influencer. The character is a **vessel for the lyric**, not a product.
- ❌ **Off-brand:** stylized glamour choir, pinup framing, multiple polished AI women, performance-as-spectacle. Same tech, opposite read — the taint flashpoint, and exactly where "choir first" drifts.
- **De-risk:** soft faces, eyes-often-closed where the shot allows, lean on the real master's harmonies for the "choir feeling," consider a slightly painterly grade so it reads as "devotional art," not a fake influencer.

**Responsible A/B (contained challenger, NOT a pivot):** 2–3 single-soloist clips vs the current best abstract/natural/real-footage control for the same song. **Primary metric = saves** (+ repeat-listen / Canvas continued-listening); ignore ingarose-style likes/comments. **Kill if** it wins views but loses/ties on saves; **hard qualitative kill** if any meaningful share reads it as inauthentic/exploiting the song (D-011 override). **Never the choir first** — if a sincere soloist can't beat control on saves, the choir won't either, and it carries more taint risk.

**For Kavin (verbatim suggestion):** *"Top-notch singing sync is here and cheap (~$3–5/clip) and slots straight into our pipeline. But a choir is the wrong first move — a polished multi-AI-woman gospel choir reads as spectacle, and for a sincere devotional act that risks using the sacred for clicks (our one hard veto). ingarose works because it's gospel-pop chasing likes; we win on saves, and our own tests show realistic AI-human under-converts on saves for us. So let's test the on-brand version first: ONE sincere singer in our contemplative register, singing the real lyric — A/B 2–3 of those, judged strictly on saves. If a single sincere singer beats control, we've earned a tasteful small ensemble. If it only wins views, we kill it. That gives you characters singing on camera, honestly."*

## Next 3 steps
1. **Scaffold done** — `pipeline/stem.py` + `pipeline/ai_singer.py` wired (Demucs → OmniHuman 1.5 [± lipsync-2-pro] → `compose_bgvideo`). Verify the live fal arg schemas (OmniHuman/Demucs) on first run.
2. **Generate the consistency-locked singing still** — near-frontal, eyes-open, mouth-centred derivative of `persona_a.png` (Nano Banana Pro / FLUX Kontext). The one asset that unblocks everything and resolves the profile→frontal conflict.
3. **Cut 2–3 hero soloist clips of the "Free the Entangle" hook** (OmniHuman 1.5 ± polish, cover lockup over lower-centre, FILMIFY finish) → launch the contained, saves-judged A/B against the current best control.

## Confidence
**Verified:** OmniHuman 1.5 id/price/singing; sync.so lipsync-2-pro id/price/4K/sync_mode; Kling Avatar v2 pricing; InfiniteTalk Multi pricing; Demucs-on-fal; framing/vocal-isolation best practices; multi-face-is-frontier. **Corrected:** Hedra-not-on-fal; Tavus-not-for-singing; Kling LipSync billing. **Low-confidence (reasoned, unverified):** album-cover-as-artifact-mask intent; Kling auto-smile caveat. Verify all live fal arg schemas/prices before the first paid run (per-clip cap is enforced in `ai_singer.py`).

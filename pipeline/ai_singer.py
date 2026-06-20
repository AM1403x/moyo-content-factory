"""Visual stage (D-026) — generate a SINGING character clip with top-notch lip-sync, via fal.ai.

Sibling to ai_bg.py. Produces a singer .mp4 that compose_bgvideo consumes EXACTLY like any bg.mp4
(the real master + karaoke captions + FILMIFY/CTA get layered downstream — that seam is unchanged).

Pipeline:
  persona still (frontal, eyes-open, mouth-centred)             <- consistency-locked from persona_a
    + isolated vocal stem sliced to the clip window (stem.py)   <- the sync DRIVER (not the full mix)
  -> OmniHuman 1.5 (image + audio -> singing video)             fal-ai/bytedance/omnihuman/v1.5
  [-> sync.so lipsync-2-pro re-drive for hero polish]           fal-ai/sync-lipsync/v2/pro
  -> normalize 1080x1920 -> work/singer.mp4
  -> compose_bgvideo(singer.mp4, master.wav, captions.ass)      (existing seam, unchanged)

Why these choices (see research/singing-lipsync-brief.md):
  - Singing (sustained vowels, wide mouth, vibrato) breaks speech-only lip-sync; OmniHuman 1.5
    generates real singing motion from a still.
  - Driving on the ISOLATED VOCAL is the single biggest sync lever (sync.so's own guidance).
  - Near-frontal framing + face at 20-40% of frame keeps face/mouth detection solid; eyes OPEN
    (persona_a.png is eyes-closed profile — fine for B-roll, wrong for sync; use a frontal derivative).

BRAND (D-011/D-025/D-026): one sincere, contemplative, NON-glamour soloist of the real lyric —
judged on SAVES, killed on views-not-saves or any "exploiting the sacred" read. Not a choir-first lane.

Requires FAL_KEY (env/.env).

Usage:
  # one hero clip over the strongest window (auto from work/moments.json):
  python3 pipeline/ai_singer.py --song-dir songs/free-the-entangle --still input/persona_sing.png --cap 5
  # explicit window + hero polish:
  python3 pipeline/ai_singer.py --song-dir songs/free-the-entangle --still input/persona_sing.png \
      --start 28.4 --end 46.4 --polish --cap 8
"""
import argparse, json, os, sys
from ffx import FF, check
from ai_bg import load_key, _fal, _download, gen_image, normalize_shot
from stem import stem_for_song

OMNIHUMAN = "fal-ai/bytedance/omnihuman/v1.5"   # verify arg schema (image_url/audio_url/resolution) on fal
LIPSYNC_PRO = "fal-ai/sync-lipsync/v2/pro"
OMNI_RATE = 0.16          # $/s, 1080p <=30s / 720p <=60s per call (verify live)
LIPSYNC_PRO_RATE = 0.083  # $/s == $5/min, ~15s minimum billing (verify live)

# Fallback singing-portrait prompt. PREFER deriving a frontal, eyes-open still from persona_a.png with a
# reference-consistent edit (Nano Banana Pro / FLUX Kontext) so the face matches the locked persona.
STILL_PROMPT = (
    "Portrait of a serene young woman singing, eyes open, looking toward the camera, mouth gently open "
    "mid-note, head-on three-quarter view, face filling the upper-middle of a vertical 9:16 frame, warm "
    "golden side-light, calm devotional expression, modest natural styling, soft film grain, "
    "photorealistic, shot on 35mm, no text, no watermark"
)


def _video_url(r):
    """Schema-tolerant video URL extractor for fal responses."""
    if isinstance(r, dict):
        v = r.get("video")
        if isinstance(v, dict) and isinstance(v.get("url"), str):
            return v["url"]
        if isinstance(v, str) and v.startswith("http"):
            return v
        for val in r.values():
            hit = _video_url(val)
            if hit:
                return hit
    elif isinstance(r, list):
        for val in r:
            hit = _video_url(val)
            if hit:
                return hit
    return None


def slice_audio(src, start, end, out):
    """Accurate vocal-stem slice for the clip window (the sync driver, frame-locked to the master)."""
    check([FF, "-y", "-i", src, "-ss", f"{float(start):.3f}", "-to", f"{float(end):.3f}",
           "-c:a", "pcm_s16le", out])
    return out


def gen_omnihuman(image, audio, out, resolution="1080p"):
    fal = _fal()
    r = fal.subscribe(OMNIHUMAN, arguments={
        "image_url": fal.upload_file(image),
        "audio_url": fal.upload_file(audio),
        "resolution": resolution,
    })
    url = _video_url(r)
    if not url:
        sys.exit(f"OmniHuman response had no video url; raw: {list(r) if isinstance(r, dict) else type(r)}")
    return _download(url, out)


def lipsync_pro(video, audio, out, sync_mode="cut_off"):
    """Re-drive the mouth at higher fidelity on the SAME vocal stem (hero polish)."""
    fal = _fal()
    r = fal.subscribe(LIPSYNC_PRO, arguments={
        "video_url": fal.upload_file(video),
        "audio_url": fal.upload_file(audio),
        "sync_mode": sync_mode,   # cut_off | loop | bounce | silence | remap
    })
    url = _video_url(r)
    if not url:
        sys.exit(f"lipsync-pro response had no video url; raw: {list(r) if isinstance(r, dict) else type(r)}")
    return _download(url, out)


def strongest_window(song_dir, clip_len=18.0):
    """Reuse moments.json (energy + silencedetect) to pick the hook window — same source as ai_bg."""
    mj = os.path.join(song_dir, "work", "moments.json")
    if os.path.exists(mj):
        ms = json.load(open(mj))
        if ms:
            best = max(ms, key=lambda m: m.get("score", 0))
            return float(best["start"]), float(best["end"])
    return 0.0, clip_len


def ensure_still(song_dir, still):
    if still:
        p = still if os.path.isabs(still) else os.path.join(song_dir, still)
        if os.path.exists(p):
            return p
        print(f"[still] {p} not found — generating a fallback (prefer a persona_a-derived frontal still)")
    out = os.path.join(song_dir, "work", "persona_sing.png")
    if os.path.exists(out):
        return out
    print("[still] generating fallback singing portrait ->", out)
    return gen_image(STILL_PROMPT, out, size="portrait_16_9")


def est_cost(dur, polish):
    c = dur * OMNI_RATE
    if polish:
        c += max(15.0, dur) * LIPSYNC_PRO_RATE   # ~15s minimum billing on lipsync-pro
    return c


def build(song_dir, still=None, start=None, end=None, resolution="1080p", polish=False, cap=5.0):
    load_key()
    if start is None or end is None:
        start, end = strongest_window(song_dir)
    start, end = float(start), float(end)
    dur = round(end - start, 2)
    cost = est_cost(dur, polish)
    print(f"[cost] ~${cost:.2f} (cap ${cap:.2f}) — {dur:.1f}s singer @ {resolution}{' + lipsync-pro' if polish else ''}")
    if cost > cap:
        sys.exit(f"estimated ${cost:.2f} > cap ${cap:.2f}; raise --cap, trim the window, or drop --polish")

    work = os.path.join(song_dir, "work")
    os.makedirs(work, exist_ok=True)

    # 1) isolated vocal stem, sliced to the window (the sync driver)
    vocal = stem_for_song(song_dir)
    win_vocal = os.path.join(work, f"vocal_{start:.0f}_{end:.0f}.wav")
    slice_audio(vocal, start, end, win_vocal)

    # 2) consistency-locked singing still
    image = ensure_still(song_dir, still)

    # 3) OmniHuman 1.5: image + vocal -> singing video
    raw = os.path.join(work, f"singer_{start:.0f}_{end:.0f}_raw.mp4")
    print(f"[omnihuman] {dur:.1f}s @ {resolution}")
    gen_omnihuman(image, win_vocal, raw, resolution)

    # 4) optional hero polish — re-drive the mouth on the same vocal at higher fidelity
    if polish:
        pol = os.path.join(work, f"singer_{start:.0f}_{end:.0f}_pro.mp4")
        print("[lipsync-pro] re-driving mouth")
        lipsync_pro(raw, win_vocal, pol)
        raw = pol

    # 5) normalize to the 9:16 render target -> ready for compose_bgvideo (identical to a bg.mp4)
    singer = os.path.join(work, "singer.mp4")
    normalize_shot(raw, singer)
    print(f"\nDONE -> {singer}")
    print(f"Next: compose_bgvideo(singer.mp4, master.wav, captions.ass)  # window {start:.2f}-{end:.2f}")
    print(f"  e.g. python3 pipeline/compose.py --bg-video {singer} --audio {work}/master.wav "
          f"--start {start:.2f} --end {end:.2f} --ass <captions.ass> --cta 'Listen — link in bio' --out clip.mp4")
    return singer


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--song-dir", required=True)
    ap.add_argument("--still", help="frontal eyes-open singing still (prefer a persona_a derivative)")
    ap.add_argument("--start", type=float, help="window start s (default: strongest moment)")
    ap.add_argument("--end", type=float, help="window end s")
    ap.add_argument("--resolution", default="1080p", choices=["480p", "720p", "1080p"])
    ap.add_argument("--polish", action="store_true", help="re-drive mouth via sync.so lipsync-2-pro (hero)")
    ap.add_argument("--cap", type=float, default=5.0, help="max generation $ before aborting")
    a = ap.parse_args()
    build(os.path.abspath(a.song_dir), a.still, a.start, a.end, a.resolution, a.polish, a.cap)

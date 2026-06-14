"""Visual stage (D-021) — generate ABSTRACT AI background footage via fal.ai, stitch to bg.mp4.

Lane (per research/video-gen-brief.md): abstract/stylized motion — the key art coming alive
(light, particles, sunrise, dissolving chains). NO faces / fake people / fake crowds. We overlay
the REAL song later (compose_bgvideo), so we request SILENT video.

Flow:  key art (FLUX) -> per-shot image-to-video (init = key art, hero shots chain via last frame)
       -> normalize each to 1080x1920 -> beat-synced xfade concat -> work/bg.mp4 (+ a Canvas loop)

Requires FAL_KEY (env var, or a gitignored .env at the repo root: FAL_KEY=...).
Models on fal.ai: Kling O1 (hero, first+last-frame), Wan 2.5 I2V (cheap filler).

NOTE: fal model arg schemas move — verify against fal docs on first run; the calls are isolated in
gen_image()/gen_shot() so fixes are localized. Everything else is plain ffmpeg.

Usage:
  python3 ai_bg.py build --song-dir songs/free-the-entangle [--cap 1.5] [--regen-art]
  python3 ai_bg.py build --song-dir songs/free-the-entangle --keyart-only
"""
import argparse, os, sys, json, urllib.request
from ffx import FF, check, probe_duration

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEG = "text, watermark, subtitles, letterbox, faces, people, hands, deformed, extra limbs, logo"

# High-res, on-brand key frame to animate from (no text, no literal person straining).
KEYART_PROMPT = (
    "Cinematic devotional key art, vertical 9:16: a lone calm silhouette standing with arms "
    "gently open on a mountain path at sunrise, broken chain links dissolving into drifting "
    "light motes and birds, warm golden volumetric haze, painterly, serene, high detail, no text"
)

# v1 shot plan: 4 abstract heroes mapped to the song's themes. init: 'keyart' or 'prev' (last frame).
SHOTS_V1 = [
    {"name": "non-attachment", "model": "fal-ai/wan-i2v",                       "dur": 5, "init": "keyart",
     "prompt": "barely drifting, fine threads and dust releasing slowly upward, soft volumetric haze, weightless, slow, same palette as reference, film grain, cinematic"},
    {"name": "breaking-chains", "model": "fal-ai/kling-video/o1/image-to-video", "dur": 5, "init": "keyart",
     "prompt": "a single chain link slowly dissolving into drifting embers and light motes, energy rising, slow dolly-in, cinematic, same palette as reference"},
    {"name": "sunrise",         "model": "fal-ai/kling-video/o1/image-to-video", "dur": 5, "init": "prev",
     "prompt": "warm sunrise rim-light blooming across the frame, lens bloom, light flares igniting, gentle push-in, euphoric, cinematic, same palette as reference"},
    {"name": "surrender",       "model": "fal-ai/wan-i2v",                       "dur": 5, "init": "keyart",
     "prompt": "flame settling to glowing embers, particles fading, slow pull-out, calm exhale, cinematic, same palette as reference"},
]

RATES = {"fal-ai/kling-video/o1/image-to-video": 0.029, "fal-ai/wan-i2v": 0.05}  # $/s (verify live)


def load_key():
    if os.environ.get("FAL_KEY"):
        return
    envf = os.path.join(REPO, ".env")
    if os.path.exists(envf):
        for line in open(envf):
            if line.strip().startswith("FAL_KEY="):
                os.environ["FAL_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not os.environ.get("FAL_KEY"):
        sys.exit("FAL_KEY not set. Create a gitignored .env at the repo root with: FAL_KEY=your_key")


def _fal():
    try:
        import fal_client
    except ImportError:
        sys.exit("fal-client missing — run: pip install fal-client")
    return fal_client


def _download(url, out):
    urllib.request.urlretrieve(url, out)
    return out


def gen_image(prompt, out, model="fal-ai/flux/dev", size="portrait_16_9"):
    """Text-to-image key art via FLUX on fal. (verify arg names against fal docs)"""
    r = _fal().subscribe(model, arguments={"prompt": prompt, "image_size": size, "num_images": 1})
    return _download(r["images"][0]["url"], out)


def gen_shot(prompt, init_path, out, model, duration):
    """Image-to-video shot (silent). init image uploaded; returns hosted video, downloaded to out."""
    fal = _fal()
    img_url = fal.upload_file(init_path)
    args = {"prompt": prompt, "image_url": img_url, "duration": str(duration),
            "aspect_ratio": "9:16", "negative_prompt": NEG}
    r = fal.subscribe(model, arguments=args)
    video = r.get("video") or (r.get("videos") or [{}])[0]
    return _download(video["url"], out)


def normalize_shot(src, out):
    check([FF, "-y", "-i", src,
           "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", out])
    return out


def last_frame(src, out):
    check([FF, "-y", "-sseof", "-0.1", "-i", src, "-frames:v", "1", "-q:v", "2", out])
    return out


def stitch(shots, out, xfade=0.4):
    if len(shots) == 1:
        check([FF, "-y", "-i", shots[0], "-c", "copy", out])
        return out
    inputs, filt, prev, cum = [], [], "0:v", probe_duration(shots[0])
    for s in shots:
        inputs += ["-i", s]
    for i in range(1, len(shots)):
        off = max(0.1, cum - xfade)
        lbl = f"x{i}"
        filt.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={xfade}:offset={off:.3f}[{lbl}]")
        prev, cum = lbl, cum + probe_duration(shots[i]) - xfade
    check([FF, "-y", *inputs, "-filter_complex", ";".join(filt), "-map", f"[{prev}]",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-r", "30", "-movflags", "+faststart", out])
    return out


def est_cost(shots):
    return sum(RATES.get(s["model"], 0.05) * s["dur"] for s in shots)


def build(song_dir, cap=1.5, regen_art=False, keyart_only=False):
    load_key()
    inp = os.path.join(song_dir, "input")
    work = os.path.join(song_dir, "work")
    os.makedirs(work, exist_ok=True)

    keyart = os.path.join(inp, "keyart.png")
    if regen_art or not os.path.exists(keyart):
        print("[keyart] generating ->", keyart)
        gen_image(KEYART_PROMPT, keyart)
    else:
        print("[keyart] exists (skip; --regen-art to redo)")
    if keyart_only:
        return keyart

    cost = est_cost(SHOTS_V1)
    print(f"[cost] estimated generation ~${cost:.2f} (cap ${cap:.2f})")
    if cost > cap:
        sys.exit(f"estimated ${cost:.2f} exceeds cap ${cap:.2f} — raise --cap or trim the shot plan")

    norm_shots, prev_video = [], None
    for i, shot in enumerate(SHOTS_V1):
        init = keyart if shot["init"] == "keyart" or prev_video is None else \
            last_frame(prev_video, os.path.join(work, f"last_{i}.png"))
        raw = os.path.join(work, f"shot_{i}_{shot['name']}_raw.mp4")
        norm = os.path.join(work, f"shot_{i}_{shot['name']}.mp4")
        print(f"[shot {i+1}/{len(SHOTS_V1)}] {shot['name']} ({shot['model'].split('/')[-1]}, {shot['dur']}s)")
        gen_shot(shot["prompt"], init, raw, shot["model"], shot["dur"])
        normalize_shot(raw, norm)
        norm_shots.append(norm)
        prev_video = norm

    bg = os.path.join(work, "bg.mp4")
    stitch(norm_shots, bg)
    # Spotify Canvas loop from the sunrise shot (3-8s, 9:16)
    sunrise = next((s for s in norm_shots if "sunrise" in s), norm_shots[0])
    canvas = os.path.join(work, "canvas.mp4")
    check([FF, "-y", "-i", sunrise, "-t", "6", "-an", "-c:v", "libx264", "-crf", "18",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", canvas])
    print(f"\nDONE -> {bg}  (+ Canvas {canvas})\nNext: compose_bgvideo(bg.mp4, master.wav, captions.ass) per clip.")
    return bg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build"])
    ap.add_argument("--song-dir", required=True)
    ap.add_argument("--cap", type=float, default=1.5, help="max generation $ before aborting")
    ap.add_argument("--regen-art", action="store_true")
    ap.add_argument("--keyart-only", action="store_true")
    a = ap.parse_args()
    build(os.path.abspath(a.song_dir), a.cap, a.regen_art, a.keyart_only)

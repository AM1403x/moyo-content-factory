"""Visual stage (D-021/D-022) — generate crafted AI background footage via fal.ai Seedance 2.

Two deliberate, second-by-second concepts (every shot is a beat, not a generic loop):
  abstract — the key art coming alive (light, embers, sunrise); animate keyart, chain last frames.
  natural  — photoreal organic B-roll (feather, misty trail, candle, grass); each shot gets its own
             FLUX still then Seedance motion. NO synthetic faces/hands/crowds (where AI breaks).

We overlay the REAL song later (compose_bgvideo) -> generate_audio=False. Requires FAL_KEY (env/.env).

Usage:
  python3 ai_bg.py abstract --song-dir songs/free-the-entangle --shots 1 --cap 2   # cheap A/B hook
  python3 ai_bg.py natural  --song-dir songs/free-the-entangle --shots 1 --cap 2
  python3 ai_bg.py abstract --song-dir songs/free-the-entangle --cap 6             # full 4-shot build
"""
import argparse, os, sys, urllib.request
from ffx import FF, check, probe_duration

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDANCE = "bytedance/seedance-2.0/image-to-video"
RATE = {"480p": 0.18, "720p": 0.3034, "1080p": 0.682}  # $/s (verify live)
TAIL = ", no text, no watermark, no captions, subtle natural film grain"   # Seedance has no negative-prompt field

KEYART_PROMPT = (
    "Cinematic devotional key art, vertical 9:16: a lone calm silhouette standing with arms "
    "gently open on a mountain path at sunrise, broken chain links dissolving into drifting "
    "light motes and birds, warm golden volumetric haze, painterly, serene, high detail, no text"
)

# Each shot: name, init ('keyart' | 'prev' | 'generate:<flux still prompt>'), dur (s), prompt (motion).
CONCEPTS = {
    "abstract": [
        {"name": "hook",   "init": "keyart", "dur": "5",
         "prompt": "slow cinematic push-in along the mountain path toward the distant silhouette at sunrise; the broken chain links on the ground begin to glow and dissolve into drifting embers and light motes rising upward; warm golden volumetric light; elegant subtle motion"},
        {"name": "lift",   "init": "prev",   "dur": "5",
         "prompt": "the sun blooms brighter behind the silhouette, warm rim-light igniting around them, soft lens flares blooming, a few birds lifting into the light; gentle continued push-in; euphoric, cinematic"},
        {"name": "open",   "init": "prev",   "dur": "5",
         "prompt": "light and particles release outward and upward across the valley, the whole frame brightening and warming, posture opening; slow expansive motion; transcendent, cinematic"},
        {"name": "settle", "init": "prev",   "dur": "4",
         "prompt": "embers and light slowly settle into a calm warm glow; a gentle slow pull-back revealing the path stretching to the horizon; serene, cinematic"},
    ],
    "natural": [
        {"name": "hook",  "init": "generate: macro photograph, a single delicate feather resting on a dewy stone path at golden-hour sunrise, soft natural backlight, shallow depth of field, handheld, photorealistic, shot on film", "dur": "5",
         "prompt": "a gentle breath of wind lifts the feather and it drifts slowly upward and away; soft golden-hour light, subtle handheld camera; photorealistic, documentary"},
        {"name": "trail", "init": "generate: first-person POV, walking on a misty forest trail at sunrise, warm sun flaring through tall trees ahead, shot on 35mm film, documentary, handheld, natural light, photorealistic, soft grain", "dur": "5",
         "prompt": "slow first-person handheld walk forward along the misty trail toward the rising sun, light flaring through the trees, natural footstep sway; documentary, photorealistic"},
        {"name": "flame", "init": "generate: extreme close-up, a single candle flame and a thin curl of incense smoke rising in a warm shaft of morning light, dark soft background, shot on film, intimate, shallow focus, photorealistic", "dur": "5",
         "prompt": "the candle flame flickers gently and the incense smoke curls and rises slowly through the warm light; calm, meditative; photorealistic, subtle handheld"},
        {"name": "crest", "init": "generate: wide photograph, tall golden grass on a hillside bending in the wind at sunrise, warm backlight, gentle lens flare, shot on 35mm film, natural, photorealistic, soft grain", "dur": "4",
         "prompt": "the tall grass sways and ripples toward the light as the sun crests the ridge, warm light washing over the lens; serene exhale; photorealistic, documentary"},
    ],
}


def load_key():
    if os.environ.get("FAL_KEY"):
        return
    envf = os.path.join(REPO, ".env")
    if os.path.exists(envf):
        for line in open(envf):
            if line.strip().startswith("FAL_KEY="):
                os.environ["FAL_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not os.environ.get("FAL_KEY"):
        sys.exit("FAL_KEY not set (env or repo .env).")


def _fal():
    try:
        import fal_client
    except ImportError:
        sys.exit("fal-client missing — run: python3 -m pip install --user fal-client")
    return fal_client


def _download(url, out):
    urllib.request.urlretrieve(url, out)
    return out


def gen_image(prompt, out, model="fal-ai/flux/dev", size="portrait_16_9"):
    r = _fal().subscribe(model, arguments={"prompt": prompt, "image_size": size, "num_images": 1})
    return _download(r["images"][0]["url"], out)


def gen_shot(prompt, init_path, out, resolution="720p", duration="5"):
    fal = _fal()
    img_url = fal.upload_file(init_path)
    r = fal.subscribe(SEEDANCE, arguments={
        "prompt": prompt + TAIL, "image_url": img_url, "resolution": resolution,
        "duration": str(duration), "aspect_ratio": "9:16", "generate_audio": False})
    return _download(r["video"]["url"], out)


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
        filt.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={xfade}:offset={off:.3f}[x{i}]")
        prev, cum = f"x{i}", cum + probe_duration(shots[i]) - xfade
    check([FF, "-y", *inputs, "-filter_complex", ";".join(filt), "-map", f"[{prev}]",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-r", "30", "-movflags", "+faststart", out])
    return out


def est_cost(shots, resolution):
    sec = sum(float(s["dur"]) for s in shots)
    stills = sum(1 for s in shots if str(s["init"]).startswith("generate")) * 0.03
    return sec * RATE.get(resolution, 0.3034) + stills


def build(concept, song_dir, resolution="720p", shots_limit=None, cap=2.0, regen_art=False):
    load_key()
    plan = CONCEPTS[concept][:shots_limit] if shots_limit else CONCEPTS[concept]
    cost = est_cost(plan, resolution)
    print(f"[cost] ~${cost:.2f} (cap ${cap:.2f}) — {len(plan)} '{concept}' shot(s) @ {resolution}")
    if cost > cap:
        sys.exit(f"estimated ${cost:.2f} > cap ${cap:.2f}; raise --cap or use --shots to limit")

    inp, work = os.path.join(song_dir, "input"), os.path.join(song_dir, "work")
    os.makedirs(work, exist_ok=True)
    keyart = os.path.join(inp, "keyart.png")
    if any(s["init"] == "keyart" for s in plan) and (regen_art or not os.path.exists(keyart)):
        print("[keyart] generating ->", keyart)
        gen_image(KEYART_PROMPT, keyart)

    norm_shots, prev = [], None
    for i, s in enumerate(plan):
        norm = os.path.join(work, f"{concept}_{i}_{s['name']}.mp4")
        if os.path.exists(norm) and os.path.getsize(norm) > 1000:
            print(f"[shot {i+1}/{len(plan)}] {s['name']} — cached, skip")
            norm_shots.append(norm); prev = norm
            continue
        if s["init"] == "keyart":
            init = keyart
        elif s["init"] == "prev" and prev:
            init = last_frame(prev, os.path.join(work, f"{concept}_last_{i}.png"))
        elif str(s["init"]).startswith("generate"):
            init = os.path.join(work, f"{concept}_{i}_still.png")
            print(f"[shot {i+1}/{len(plan)}] {s['name']} — generating still")
            gen_image(s["init"].split(":", 1)[1].strip(), init)
        else:
            init = keyart
        raw = os.path.join(work, f"{concept}_{i}_{s['name']}_raw.mp4")
        print(f"[shot {i+1}/{len(plan)}] {s['name']} — Seedance {resolution} {s['dur']}s")
        gen_shot(s["prompt"], init, raw, resolution, s["dur"])
        normalize_shot(raw, norm)
        norm_shots.append(norm); prev = norm

    bg = os.path.join(work, f"bg_{concept}.mp4")
    stitch(norm_shots, bg)
    print(f"\nDONE ({concept}) -> {bg}\nNext: compose_bgvideo(bg, master.wav, captions.ass).")
    return bg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("concept", choices=["abstract", "natural"])
    ap.add_argument("--song-dir", required=True)
    ap.add_argument("--resolution", default="720p", choices=["480p", "720p", "1080p"])
    ap.add_argument("--shots", type=int, default=None, help="limit to first N shots (A/B hook = 1)")
    ap.add_argument("--cap", type=float, default=2.0, help="max generation $ before aborting")
    ap.add_argument("--regen-art", action="store_true")
    a = ap.parse_args()
    build(a.concept, os.path.abspath(a.song_dir), a.resolution, a.shots, a.cap, a.regen_art)

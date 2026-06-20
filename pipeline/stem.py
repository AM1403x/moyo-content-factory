"""Stage 1b (D-026) — isolate the lead VOCAL stem from the master, for lip-sync driving.

Top-notch singing lip-sync is driven on the ISOLATED VOCAL, not the full mix — the instrumental
confuses phoneme/mouth detection (sync.so's own guidance: "isolate and upload just the vocals
track, as the instrumental sounds can interfere"). Split once per song, reuse the vocal across
every singer clip. The stem is ONLY a sync driver — the finished clip still gets the REAL full
master overlaid by compose_bgvideo.

Uses fal Demucs (htdemucs). Cached: re-runs skip if work/vocal.wav already exists.

Usage:
  python3 pipeline/stem.py --song-dir songs/free-the-entangle
  python3 pipeline/stem.py --audio path/to/master.wav --out work/vocal.wav
"""
import argparse, os, sys
from ai_bg import load_key, _fal, _download

DEMUCS = "fal-ai/demucs"  # verify the live model id/schema on fal.ai before first run


def _find_url(obj, want=("vocals", "vocal")):
    """Walk the fal response for the vocals-stem URL (schema-tolerant — Demucs returns several stems)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = str(k).lower()
            if any(w in key for w in want):
                if isinstance(v, str) and v.startswith("http"):
                    return v
                if isinstance(v, dict) and isinstance(v.get("url"), str):
                    return v["url"]
            hit = _find_url(v, want)
            if hit:
                return hit
    elif isinstance(obj, list):
        for v in obj:
            hit = _find_url(v, want)
            if hit:
                return hit
    return None


def isolate_vocal(audio, out):
    load_key()
    fal = _fal()
    r = fal.subscribe(DEMUCS, arguments={"audio_url": fal.upload_file(audio)})
    vocal = _find_url(r)
    if not vocal:
        sys.exit(f"Demucs response had no 'vocals' stem URL; raw: {list(r) if isinstance(r, dict) else type(r)}")
    return _download(vocal, out)


def stem_for_song(song_dir):
    """master.wav -> work/vocal.wav (cached). Returns the vocal-stem path."""
    work = os.path.join(song_dir, "work")
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, "vocal.wav")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print(f"[stem] cached -> {out}")
        return out
    master = os.path.join(work, "master.wav")
    if not os.path.exists(master):
        sys.exit(f"no master at {master} — run normalize.py first")
    print(f"[stem] isolating vocal: {master} -> {out}")
    return isolate_vocal(master, out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--song-dir")
    ap.add_argument("--audio")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.audio:
        out = a.out or os.path.splitext(a.audio)[0] + ".vocal.wav"
        print("vocal ->", isolate_vocal(a.audio, out))
    elif a.song_dir:
        print("vocal ->", stem_for_song(os.path.abspath(a.song_dir)))
    else:
        ap.error("need --song-dir or --audio")

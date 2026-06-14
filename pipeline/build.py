"""Stage 7 — batch driver: song -> normalized master -> moments -> captioned clips + manifest.

Generate broad, render narrow (D-016): many (moment x style x look) pairs are possible, but we
render only --cap of them (default 6) — render + QA is the expensive part. Per-clip failures are
caught and summarized (observability), never abort the batch. Each clip gets a distinct colour
"look" so a batch doesn't read as copies of one cover.

Usage:
  PATH="$HOME/.local/bin:$PATH" python3 build.py --song-dir songs/free-the-entangle \
       [--words PATH] [--cap 6] [--clip-len 18] [--k 8] [--force] [--dry-run]
"""
import argparse, json, os
import normalize, moments as moments_mod, captions, compose

# style rotation (caption template, visual bed)
PLAN = [("hook_top", "cqt"), ("bold_bottom", "waves"), ("clean_lower", "kenburns"),
        ("hook_top", "waves"), ("clean_lower", "cqt"), ("bold_bottom", "kenburns")]

# per-clip colour looks (ffmpeg colour filter + matching audiogram colour) for batch variety
LOOKS = [
    {"name": "golden",     "grade": "eq=brightness=-0.18:saturation=1.18,colorbalance=rm=0.10:gm=0.03:bm=-0.10", "viz": "0xFFC857"},
    {"name": "cool",       "grade": "eq=brightness=-0.22:saturation=1.06,colorbalance=rm=-0.06:bm=0.12",          "viz": "0x6EC6FF"},
    {"name": "tealorange", "grade": "eq=brightness=-0.20:saturation=1.12,colorbalance=rs=-0.08:bs=0.10:rh=0.10:bh=-0.08", "viz": "0xFF9E5E"},
    {"name": "purple",     "grade": "eq=brightness=-0.24:saturation=1.12,colorbalance=rm=0.05:gm=-0.03:bm=0.12",  "viz": "0xC58AFF"},
    {"name": "mono",       "grade": "eq=contrast=1.12:brightness=-0.16:saturation=0.0",                            "viz": "0xE6E6E6"},
    {"name": "sunset",     "grade": "eq=brightness=-0.16:saturation=1.22,colorbalance=rm=0.12:gm=0.04:bm=-0.12",   "viz": "0xFF7E6B"},
]


def find_source(input_dir):
    for name in ("source-audio.m4a", "source-media.mp4", "source.wav"):
        p = os.path.join(input_dir, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"no source audio found in {input_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--song-dir", required=True)
    ap.add_argument("--words", help="Whisper words JSON (default <song>/input/lyrics.aligned.words.json)")
    ap.add_argument("--cap", type=int, default=6, help="max clips to render this batch")
    ap.add_argument("--clip-len", type=float, default=18.0)
    ap.add_argument("--k", type=int, default=8, help="moments to detect")
    ap.add_argument("--force", action="store_true", help="rebuild master/moments")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    song = os.path.abspath(a.song_dir)
    slug = os.path.basename(song.rstrip("/"))
    inp, work, clips = (os.path.join(song, d) for d in ("input", "work", "clips"))
    assdir = os.path.join(work, "ass")
    os.makedirs(assdir, exist_ok=True)
    os.makedirs(clips, exist_ok=True)
    default_words = os.path.join(inp, "lyrics.aligned.words.json")   # corrected text on real timings
    if not os.path.exists(default_words):
        default_words = os.path.join(inp, "lyrics.words.json")        # fall back to raw transcript
    words = a.words or default_words

    master = os.path.join(work, "master.wav")
    if a.force or not os.path.exists(master):
        print("[1/3] loudness-normalizing ->", master)
        normalize.normalize(find_source(inp), master)
    else:
        print("[1/3] master.wav exists (skip; --force to rebuild)")

    mpath = os.path.join(work, "moments.json")
    if a.force or not os.path.exists(mpath):
        print("[2/3] detecting moments ...")
        ms = moments_mod.detect(master, a.clip_len, a.k)
        json.dump(ms, open(mpath, "w"), indent=2)
    else:
        ms = json.load(open(mpath))
    print(f"      {len(ms)} moments")

    plan = []
    for i, m in enumerate(sorted(ms, key=lambda x: -x["score"])):
        tpl, viz = PLAN[i % len(PLAN)]
        look = LOOKS[i % len(LOOKS)]
        plan.append((m, tpl, viz, look))
        if len(plan) >= a.cap:
            break

    print(f"[3/3] rendering {len(plan)} clips (cap={a.cap}); captions from {os.path.basename(words)}")
    if a.dry_run:
        for i, (m, tpl, viz, look) in enumerate(plan, 1):
            print(f"  - {slug}-{i:02d} {m['start']:6.2f}-{m['end']:6.2f}  {tpl}/{viz}/{look['name']}")
        return

    cover = os.path.join(inp, "cover.jpg")
    rows, ok, fail = [], 0, 0
    for i, (m, tpl, viz, look) in enumerate(plan, 1):
        cid = f"{slug}-{i:02d}-{tpl}-{viz}"
        ass = os.path.join(assdir, cid + ".ass")
        out = os.path.join(clips, cid + ".mp4")
        row = {"id": cid, "start": m["start"], "end": m["end"], "score": m["score"],
               "template": tpl, "viz": viz, "look": look["name"], "ass": ass, "clip": out,
               "words": os.path.basename(words), "status": "rendered"}
        try:
            _, nlines = captions.build(words, m["start"], m["end"], tpl, ass)
            row["caption_lines"] = nlines
            compose.compose(master, cover, m["start"], m["end"], ass, viz, out,
                            grade=look["grade"], viz_color=look["viz"])
            ok += 1
            print(f"  ok   {cid}  [{look['name']}]  ({nlines} lines)")
        except Exception as e:
            row["status"], row["error"] = "failed", str(e)[-400:]
            fail += 1
            print(f"  FAIL {cid}: {str(e)[:160]}")
        rows.append(row)

    json.dump({"slug": slug, "words": words, "rendered": ok, "failed": fail, "clips": rows},
              open(os.path.join(clips, "manifest.json"), "w"), indent=2)
    print(f"\nDONE — {ok} rendered, {fail} failed -> {os.path.join(clips, 'manifest.json')}")


if __name__ == "__main__":
    main()

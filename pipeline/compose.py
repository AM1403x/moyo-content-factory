"""Stage 6 — composite a single 9:16 clip: visual bed + burned-in animated captions.

Layout (v1): a blurred + darkened cover fills the frame (clean canvas, hides the cover's
baked-in title), with the sharp cover floated in the upper-middle. Then a visual bed and the
burned-in captions.

Visual beds:
  cqt / waves / freqs  -> audiogram strip below the cover (the free music-account differentiator)
  kenburns             -> the floated cover slowly zooms (no audiogram); lyric-focus

Output: 1080x1920 H.264 yuv420p(limited) High@4.2 +faststart, AAC 192k — safe for IG/TikTok/Shorts/X.

Usage: python3 compose.py --audio M --image cover.jpg --start S --end E --ass A.ass --viz cqt --out clip.mp4
"""
import argparse, os
from ffx import FF, check

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")

# blurred, darkened cover as the full-frame canvas (shared by all beds)
BG = ("[bgsrc]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
      "setsar=1,boxblur=20:1,eq=brightness=-0.24:saturation=1.10[bg];")
OUT = ",scale=1080:1920:in_range=full:out_range=tv,format=yuv420p[v]"


def filtergraph(viz, ass_path, clip_len):
    fonts = f":fontsdir={FONTS}" if os.path.isdir(FONTS) else ""
    burn = f"ass={ass_path}{fonts}"
    if viz in ("cqt", "waves", "freqs"):
        bed = {
            "cqt":   "showcqt=s=1080x300:count=2:bar_g=2,format=rgba",
            "waves": "showwaves=s=1080x260:mode=cline:colors=0x8AE7FF,format=rgba",
            "freqs": "showfreqs=s=1080x280:mode=bar:ascale=log:colors=0xFF7AD9,format=rgba",
        }[viz]
        return (
            "[1:v]split=2[bgsrc][cardsrc];" + BG +
            "[cardsrc]scale=900:-1,setsar=1[card];"
            "[bg][card]overlay=(W-w)/2:250[base];"
            f"[0:a]{bed}[viz];"
            "[base][viz]overlay=(W-w)/2:1180:shortest=1[bgv];"
            f"[bgv]{burn}{OUT}"
        )
    frames = max(1, int(round(clip_len * 30)))
    return (
        "[1:v]split=2[bgsrc][cardsrc];" + BG +
        f"[cardsrc]scale=1000:-1,zoompan=z='min(zoom+0.0006,1.14)':d={frames}:s=920x920:fps=30,setsar=1[card];"
        "[bg][card]overlay=(W-w)/2:250[base];"
        f"[base]{burn}{OUT}"
    )


def compose(audio, image, start, end, ass_path, viz, out):
    clip_len = round(float(end) - float(start), 2)
    cmd = [
        FF, "-y",
        "-ss", str(start), "-i", audio,
        "-loop", "1", "-i", image,
        "-filter_complex", filtergraph(viz, ass_path, clip_len),
        "-map", "[v]", "-map", "0:a",
        "-t", f"{clip_len:.2f}",
        "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
        "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2", "-g", "60",
        "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out,
    ]
    check(cmd)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--ass", required=True)
    ap.add_argument("--viz", default="cqt", choices=["cqt", "waves", "freqs", "kenburns"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    compose(a.audio, a.image, a.start, a.end, a.ass, a.viz, a.out)
    print("rendered ->", a.out)

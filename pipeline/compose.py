"""Stage 6 — composite a single 9:16 clip: visual bed + burned-in animated captions.

Layout: a blurred cover fills the frame (clean canvas, hides the baked-in title), the sharp cover
floats upper-middle, a per-clip colour GRADE unifies the look, then a visual bed + burned captions.

Visual beds:
  cqt / waves / freqs  -> audiogram strip below the cover (the free music-account differentiator)
  kenburns             -> the floated cover slowly zooms (no audiogram); lyric-focus

A `grade` (ffmpeg colour filter) + `viz_color` give each clip in a batch a distinct identity so
6 clips don't read as 6 copies of one cover.

Output: 1080x1920 H.264 yuv420p(limited) High@4.2 +faststart, AAC 192k — safe for IG/TikTok/Shorts/X.

Usage: python3 compose.py --audio M --image cover.jpg --start S --end E --ass A.ass --viz cqt \
         [--grade "eq=..."] [--viz-color 0xRRGGBB] --out clip.mp4
"""
import argparse, os
from ffx import FF, check

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
OUT = ",scale=1080:1920:in_range=full:out_range=tv,format=yuv420p[v]"
DEFAULT_GRADE = "eq=brightness=-0.22:saturation=1.10"
VIZ_DEFAULT = {"cqt": "0x8AE7FF", "waves": "0x8AE7FF", "freqs": "0xFF7AD9"}


def filtergraph(viz, ass_path, clip_len, grade, viz_color):
    fonts = f":fontsdir={FONTS}" if os.path.isdir(FONTS) else ""
    burn = f"ass={ass_path}{fonts}"
    g = grade or DEFAULT_GRADE
    bgb = ("[bgsrc]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
           "setsar=1,boxblur=20:1[bgb];")
    if viz in ("cqt", "waves", "freqs"):
        col = viz_color or VIZ_DEFAULT[viz]
        bed = {
            "cqt":   "showcqt=s=1080x300:count=2:bar_g=2,format=rgba",
            "waves": f"showwaves=s=1080x260:mode=cline:colors={col},format=rgba",
            "freqs": f"showfreqs=s=1080x280:mode=bar:ascale=log:colors={col},format=rgba",
        }[viz]
        return (
            "[1:v]split=2[bgsrc][cardsrc];" + bgb +
            "[cardsrc]scale=900:-1,setsar=1[card];"
            "[bgb][card]overlay=(W-w)/2:250[comp];"
            f"[comp]{g}[base];"
            f"[0:a]{bed}[viz];"
            "[base][viz]overlay=(W-w)/2:1180:shortest=1[bgv];"
            f"[bgv]{burn}{OUT}"
        )
    frames = max(1, int(round(clip_len * 30)))
    return (
        "[1:v]split=2[bgsrc][cardsrc];" + bgb +
        f"[cardsrc]scale=1000:-1,zoompan=z='min(zoom+0.0006,1.14)':d={frames}:s=920x920:fps=30,setsar=1[card];"
        "[bgb][card]overlay=(W-w)/2:250[comp];"
        f"[comp]{g}[base];"
        f"[base]{burn}{OUT}"
    )


def compose(audio, image, start, end, ass_path, viz, out, grade=None, viz_color=None):
    clip_len = round(float(end) - float(start), 2)
    cmd = [FF, "-y", "-ss", str(start), "-i", audio, "-loop", "1", "-i", image,
           "-filter_complex", filtergraph(viz, ass_path, clip_len, grade, viz_color),
           "-map", "[v]", "-map", "0:a", "-t", f"{clip_len:.2f}",
           "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
           "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2", "-g", "60",
           "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    check(cmd)
    return out


VIDEO_OUT = ",format=yuv420p[v]"
# "shot on something real" finish: gentle handheld drift + film grain + vignette — kills the AI sheen
FILMIFY = ("crop=iw*0.965:ih*0.965:'(iw-ow)/2+5*sin(2*PI*t/3)':'(ih-oh)/2+4*cos(2*PI*t/2.6)',"
           "scale=1080:1920,vignette=PI/5,noise=alls=4:allf=t,eq=contrast=1.03")


def filtergraph_bgvideo(ass_path, clip_len, grade, film=True, cta=None, disclosure=False):
    fonts = f":fontsdir={FONTS}" if os.path.isdir(FONTS) else ""
    g = grade or DEFAULT_GRADE
    fx = f",{FILMIFY}" if film else ""
    fontf = os.path.join(FONTS, "Arial.ttf")
    extras = ""
    if disclosure:  # required AI label, top-right, clear of bottom captions + IG UI
        extras += (f",drawtext=fontfile='{fontf}':text='AI-generated visuals':fontsize=30:"
                   "fontcolor=white@0.55:x=w-tw-30:y=110:box=1:boxcolor=black@0.25:boxborderw=8")
    if cta:  # end-card, last 3s
        t0 = max(0.0, float(clip_len) - 3.0)
        extras += (f",drawtext=fontfile='{fontf}':text='{cta}':fontsize=56:fontcolor=white:"
                   f"borderw=3:bordercolor=black@0.85:x=(w-tw)/2:y=h*0.72:enable='gte(t\\,{t0:.2f})'")
    return ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"setsar=1,fps=30,{g}{fx},ass={ass_path}{fonts}{extras}{VIDEO_OUT}")


def compose_bgvideo(bg_video, audio, start, end, ass_path, out, grade=None, film=True, cta=None, disclosure=False):
    """Composite the song audio + karaoke captions over GENERATED footage (model-agnostic).

    The background video is looped/trimmed to the clip length and its own audio is discarded —
    we always use the master. This is the integration seam for D-021: whatever model (or hand-made
    web-UI clip) produces the footage, this turns it into a finished, on-spec, captioned clip.
    `film` adds the handheld/grain finish that de-AIs the look.
    """
    clip_len = round(float(end) - float(start), 2)
    cmd = [FF, "-y", "-stream_loop", "-1", "-i", bg_video, "-ss", str(start), "-i", audio,
           "-filter_complex", filtergraph_bgvideo(ass_path, clip_len, grade, film, cta, disclosure),
           "-map", "[v]", "-map", "1:a", "-t", f"{clip_len:.2f}",
           "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
           "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
           "-maxrate", "12M", "-bufsize", "18M",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2", "-g", "60",
           "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    check(cmd)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--image")
    ap.add_argument("--bg-video", help="generated footage to composite over (overrides --image/--viz)")
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--ass", required=True)
    ap.add_argument("--viz", default="cqt", choices=["cqt", "waves", "freqs", "kenburns"])
    ap.add_argument("--grade")
    ap.add_argument("--viz-color")
    ap.add_argument("--no-film", action="store_true", help="disable the handheld/grain finish (bg-video mode)")
    ap.add_argument("--cta", help="end-card CTA text (last 3s)")
    ap.add_argument("--disclosure", action="store_true", help="persistent 'AI-generated visuals' label")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.bg_video:
        compose_bgvideo(a.bg_video, a.audio, a.start, a.end, a.ass, a.out, a.grade,
                        film=not a.no_film, cta=a.cta, disclosure=a.disclosure)
    else:
        compose(a.audio, a.image, a.start, a.end, a.ass, a.viz, a.out, a.grade, a.viz_color)
    print("rendered ->", a.out)

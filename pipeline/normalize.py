"""Stage 1 — loudness-normalize a source to a clean master.wav (same perceived volume every clip).

Usage: python3 normalize.py <src_audio_or_video> <out_master.wav>
"""
import sys
from ffx import FF, check

# IG/TikTok/Shorts target ~ -14 LUFS integrated, -1 dBTP, LRA 11.
LOUDNORM = "loudnorm=I=-14:TP=-1.0:LRA=11"


def normalize(src, out):
    check([FF, "-y", "-i", src, "-vn", "-ac", "2", "-ar", "48000", "-af", LOUDNORM, out])
    return out


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    normalize(src, out)
    print("normalized ->", out)

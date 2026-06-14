"""Stage 2 — find the strongest ~clip_len windows (choruses/drops = hook material).

Combines two free signals: an energy envelope (loud/dense = hook) and silencedetect
(natural cut points to snap to). Writes moments.json.

Usage: python3 moments.py <audio> <out.json> [clip_len=18] [k=8]
"""
import sys, json, re, subprocess
import numpy as np
from ffx import FF, run, probe_duration

SR = 16000


def decode_mono(path, sr=SR):
    p = subprocess.run([FF, "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if p.returncode != 0:
        raise RuntimeError((p.stderr or b"").decode()[-600:])
    return np.frombuffer(p.stdout, dtype=np.float32)


def silence_points(path, noise="-30dB", d=0.4):
    r = run([FF, "-hide_banner", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"])
    s = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", r.stderr or "")]
    e = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", r.stderr or "")]
    return sorted(set([0.0] + s + e))


def envelope(samples, frame=0.1, sr=SR):
    n = max(1, int(sr * frame))
    pad = (-len(samples)) % n
    s = np.concatenate([samples, np.zeros(pad, dtype=np.float32)]).reshape(-1, n)
    return np.sqrt((s ** 2).mean(axis=1) + 1e-9), frame


def pick(rms, frame, dur, clip_len=18.0, k=8, min_gap=4.0):
    w = max(1, int(round(clip_len / frame)))
    if w >= len(rms):
        return [{"start": 0.0, "end": round(min(dur, clip_len), 2), "score": 1.0}]
    csum = np.concatenate([[0.0], np.cumsum(rms)])
    score = csum[w:] - csum[:-w]                 # window energy, len = len(rms)-w+1
    occupied = np.zeros(len(rms), dtype=bool)
    gap = int(round(min_gap / frame))
    chosen = []
    for i in np.argsort(-score):
        if len(chosen) >= k:
            break
        a, b = int(i), int(i) + w
        if occupied[a:b].any():
            continue
        chosen.append((a, float(score[i])))
        occupied[max(0, a - gap):min(len(occupied), b + gap)] = True
    out = []
    for a, sc in sorted(chosen):
        start = a * frame
        out.append({"start": round(start, 2), "end": round(min(dur, start + clip_len), 2), "score": round(sc, 4)})
    return out


def nearest(points, t, max_shift=1.5):
    best, bd = t, max_shift
    for p in points:
        if abs(p - t) < bd:
            bd, best = abs(p - t), p
    return best


def snap(moments, points, dur, clip_len):
    out = []
    for m in moments:
        s = nearest(points, m["start"])
        e = nearest(points, m["end"])
        if e - s < 6:                            # too short after snapping -> restore length
            e = min(dur, s + clip_len)
        out.append({"start": round(s, 2), "end": round(e, 2), "score": m["score"]})
    return out


def detect(audio, clip_len=18.0, k=8):
    dur = probe_duration(audio)
    rms, frame = envelope(decode_mono(audio))
    moments = pick(rms, frame, dur, clip_len=clip_len, k=k)
    return snap(moments, silence_points(audio), dur, clip_len)


if __name__ == "__main__":
    audio, out = sys.argv[1], sys.argv[2]
    clip_len = float(sys.argv[3]) if len(sys.argv) > 3 else 18.0
    k = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    moments = detect(audio, clip_len, k)
    json.dump(moments, open(out, "w"), indent=2)
    print(f"{len(moments)} moments -> {out}")
    for i, m in enumerate(moments, 1):
        print(f"  {i:2d}. {m['start']:6.2f}-{m['end']:6.2f}  score={m['score']}")

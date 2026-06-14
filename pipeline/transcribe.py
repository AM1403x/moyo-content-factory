#!/usr/bin/env python3
"""Transcribe a track with OpenAI Whisper (medium) -> lyrics.txt + lyrics.srt + lyrics.words.json.

Usage: python3 transcribe.py <audio_path> <out_dir> [model] [lang]
Notes:
- Sung vocals are harder than speech; expect to human-correct. Word timings feed caption animation.
- lang defaults to 'en'. Pass '' (empty) to let Whisper auto-detect (use if the track has Sanskrit/other-language chant lines).
"""
import sys, json, whisper

audio = sys.argv[1]
outdir = sys.argv[2].rstrip("/")
model_name = sys.argv[3] if len(sys.argv) > 3 else "medium"
lang = sys.argv[4] if len(sys.argv) > 4 else "en"
lang = lang or None  # empty string -> auto-detect

print(f"[transcribe] loading model={model_name} (downloads on first run)...", flush=True)
model = whisper.load_model(model_name)
print(f"[transcribe] transcribing {audio} lang={lang or 'auto'}...", flush=True)
result = model.transcribe(audio, word_timestamps=True, language=lang, fp16=False, verbose=False)
segs = result["segments"]


def ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = int(t % 60); ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


with open(f"{outdir}/lyrics.txt", "w") as f:
    f.write("\n".join(s["text"].strip() for s in segs) + "\n")

with open(f"{outdir}/lyrics.srt", "w") as f:
    for i, s in enumerate(segs, 1):
        f.write(f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text'].strip()}\n\n")

with open(f"{outdir}/lyrics.words.json", "w") as f:
    json.dump({"language": result.get("language"), "duration": segs[-1]["end"] if segs else 0, "segments": segs}, f, indent=2)

print(f"[transcribe] DONE — {len(segs)} segments, detected language={result.get('language')}", flush=True)

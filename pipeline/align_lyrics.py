"""Map a corrected lyric (plain text, one lyric line per line) onto Whisper word timings.

Whisper gets the *timing* right but the *words* wrong on sung vocals. This aligns Whisper's
tokens to the corrected tokens (stdlib difflib): matched spans keep their timings; replaced/
inserted corrected tokens get time distributed proportionally; Whisper-only tokens (e.g. "oh oh
oh" backing not in the lyric) are dropped. Output is a words.json (segments = corrected lines)
that captions.py consumes — so captions show the RIGHT words at the right time.

Usage: python3 align_lyrics.py <corrected.txt> <whisper.words.json> <out.words.json>
"""
import sys, json, re
from difflib import SequenceMatcher


def norm(t):
    return re.sub(r"[^a-z0-9']", "", t.lower())


def flat_whisper(words_json):
    data = json.load(open(words_json))
    out = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            if "start" in w and "end" in w:
                out.append({"word": w["word"].strip(), "start": float(w["start"]), "end": float(w["end"])})
    return out


def align(corrected_txt, whisper_json, out_json):
    lines = [ln.strip() for ln in open(corrected_txt) if ln.strip()]
    corr = [(li, tok) for li, ln in enumerate(lines) for tok in ln.split()]
    ww = flat_whisper(whisper_json)
    a, b = [norm(w["word"]) for w in ww], [norm(t) for _, t in corr]
    n = len(ww)
    timed = [None] * len(corr)

    for tag, i1, i2, j1, j2 in SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(j2 - j1):
                timed[j1 + k] = (ww[i1 + k]["start"], ww[i1 + k]["end"])
        elif tag == "replace":
            t0 = ww[i1]["start"]
            t1 = ww[i2 - 1]["end"]
            span = max(0.25, t1 - t0)
            m = j2 - j1
            for k in range(m):
                timed[j1 + k] = (t0 + span * k / m, t0 + span * (k + 1) / m)
        elif tag == "insert":
            if j1 > 0 and timed[j1 - 1]:
                base = timed[j1 - 1][1]
            elif i1 < n:
                base = ww[i1]["start"]
            else:
                base = ww[-1]["end"] if ww else 0.0
            for k in range(j2 - j1):
                timed[j1 + k] = (base + 0.14 * k, base + 0.14 * (k + 1))
        # tag == "delete": Whisper-only tokens, dropped

    for idx in range(len(timed)):
        if timed[idx] is None:
            prev = timed[idx - 1][1] if idx > 0 and timed[idx - 1] else 0.0
            timed[idx] = (prev, prev + 0.2)

    seg_words = {}
    for (li, tok), (s, e) in zip(corr, timed):
        seg_words.setdefault(li, []).append({"word": tok, "start": round(s, 3), "end": round(max(e, s + 0.05), 3)})

    segments = []
    for li in sorted(seg_words):
        ws = seg_words[li]
        for k in range(1, len(ws)):                      # enforce monotonic within a line
            if ws[k]["start"] < ws[k - 1]["end"]:
                ws[k]["start"] = ws[k - 1]["end"]
                ws[k]["end"] = max(ws[k]["end"], ws[k]["start"] + 0.05)
        segments.append({"start": ws[0]["start"], "end": ws[-1]["end"],
                         "text": " ".join(w["word"] for w in ws), "words": ws})

    json.dump({"language": "en", "segments": segments}, open(out_json, "w"), indent=2)
    print(f"aligned {len(corr)} corrected tokens across {len(segments)} lines -> {out_json}")


if __name__ == "__main__":
    align(sys.argv[1], sys.argv[2], sys.argv[3])

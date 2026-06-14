# Sources & Provenance — Free the Entangle (Original)

Documents where each asset came from and the rights posture. Keep accurate — later agents and any rights review depend on it.

## Provenance
| Asset | Source | Method | Date pulled |
|---|---|---|---|
| `source-media.mp4` + audio | YouTube `Xi6uJuMZN-w` (*Moyo - Topic*, DistroKid auto-upload) | yt-dlp, format 18 | 2026-06-14 |
| `source-16k.wav` | derived from above | ffmpeg (mono 16 kHz) | 2026-06-14 |
| `cover.jpg` | Spotify CDN (`i.scdn.co/...0000b273...`) | curl, 640×640 | 2026-06-14 |
| `source-media.webp` | YouTube thumbnail | yt-dlp | 2026-06-14 |
| `lyrics.*` | derived from audio | OpenAI Whisper (medium) | 2026-06-14 |

## Rights posture
- The recording is **Moyo's own master** (℗ Lumi). Using it in promo clips for the artist is the intended use — no third-party clearance needed for the audio.
- **Co-artist Surbhi Suri** must be credited; confirm any split/approval expectations before large pushes.
- The YouTube file is a **convenience rip of the artist's own track**, used only to bootstrap this pack — replace with the master for production.
- **Cover art** is the official single artwork; reuse for promo is intended. If we generate AI variations, keep them on-brand and flag derivative art for human review.
- **Lyrics transcript** is a machine-derived draft; verify against official lyrics before publishing any lyric-based clip.

## Reproduce
```sh
export PATH="$HOME/.local/bin:$HOME/.deno/bin:$PATH"
# audio source (only progressive fmt 18 exposes audio for this video)
yt-dlp --extractor-args "youtube:player_client=ios,android,tv" -f 18 \
  --write-thumbnail --write-info-json \
  -o "source-media.%(ext)s" "https://youtu.be/Xi6uJuMZN-w"
ffmpeg -i source-media.mp4 -vn -acodec copy source-audio.m4a
ffmpeg -i source-media.mp4 -vn -ac 1 -ar 16000 source-16k.wav
# cover (640px): swap scdn prefix to ab67616d0000b273
python3 ../../pipeline/transcribe.py source-16k.wav . medium en
```

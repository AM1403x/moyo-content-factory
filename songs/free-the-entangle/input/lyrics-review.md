# Lyrics — Merged Working Version (no official lyrics; D-020)

Two machine transcripts exist; **neither is uniformly better**, so the canonical lyric below is a **judgment merge** of both. Raw files kept for provenance:
- `lyrics.txt` / `.words.json` — **large-v3** (caption timings come from here)
- `lyrics.medium.txt` — medium

**Action:** Anish gives the merged version below a final glance before any lyric clip publishes (the human caption gate). `[?]` = still uncertain.

## Where the two transcripts diverged (and the call)
| Line | medium | large-v3 | Taken |
|---|---|---|---|
| Intro | "could the die to let it go…" (garbled) | **"Cut the ties and let it go / feel the light start to flow"** | large-v3 ✓ |
| Chorus | "I act with **hard** release control" | **"I act with heart, release control"** | large-v3 ✓ |
| Bridge | "where you go? **our eyes**" | **"where you go? I will rise"** | large-v3 ✓ |
| Hook | **"Free the entangle"** | "free the entire world" (error) | medium ✓ |
| Verse | **"No more chasing what I hold"** | "No more chains in what I hold" | medium ✓ (lean) |
| Verse | **"I just move, I just give"** | "I just know I'm free…" | medium ✓ |
| Outro | "Let it **flow**, I let it guide" | "Let it float…" | medium ✓ |
| V2 | "every chain I thought was **fake**" | same ("fake") | both agree — but may be "real" `[?]` |
| V3 | "No more **grass**, no more **clean**" | same | both agree literally; likely **"grasp / cling"** `[?]` |

## Canonical working lyric (merged)
**Intro**
Hey yo, hey yo — cut the ties and let it go
Hey yo, feel the light start to flow
Hey yo, hey yo…

**Verse 1**
Walking roads I chose before / carried weight I can[']t no more
Every step I see it clear / I was holding on to fear
Threads I wore bit tight, so tight `[?]` / now I see them in the light
Every chain I thought was real `[?]` / was a door I didn't break

**Pre-chorus**
I release, I realign / what is yours is not mine
I step back into my soul / I remember I'm whole

**Chorus**
Free the entangle — let it fall away / I choose my path, I walk my way
No more chasing what I hold / I act with heart, release control
Free the entangle, feel the flow / what I am I've always known
Do the work and let it be / I am action, I am free

**Verse 3**
Familiar pain I used to know / safe in places I won't grow
Now I step where I can't see / that's the path that's calling me
Heaven's strange but I will go / leave the hell I used to know
Every fear along the way / is the price I choose to pay
No more grasp, no more cling `[?]` / I don't own a single thing
I just move, I just give / this is how I'm meant to live

*(Chorus)*

**Bridge (call & response)**
Who decides? — I decide / what you hold? — I release
Where you go? — I will rise / what you choose? — new life
Leave the dark, step into the light `[?]` / I'm free

**Build**
Even when it feels not right / walk the fire just the way
That's the price we choose to pay / do your work and let it go
You don't own the seeds you sow / move with love, don't control
That's the way to free your soul

**Outro (over "oh-oh"s)**
Free the entangle, rise above / only action, only love
No more fearing what will be / I give my all, then I'm free
Free the entangle, feel the light / everything is turning right
I remember, I can see / who I am is always free

**Final bridge**
Free the entangle — there's a power I don't control
Beating heart and breathing slow `[?]` / every breath that moves through me
Silent force I cannot see / if I try to run this life
I'll be gone in just one night / so I trust what moves inside / let it flow, I let it guide
What's the mind? — just the way / what's beneath? — what we are
What's the truth? — we are free / what's within? — infinity
Beyond the senses I can see / there's an endless part of me
Not the body, not the mind / something deeper, undefined
Let it move and let it be / that's the truth inside of me
I don't force, I don't fight / I just flow with what is right
There's an infinite in me

## Note for the caption pipeline
Captions currently use **large-v3 word timings** (`lyrics.words.json`), so on-screen text shows large-v3's raw words (incl. "entire world" / "grass…clean"). To ship lyric-accurate clips, the merged text above must be mapped onto those timings (edit word strings, keep timings) — a quick pass before the lyric-clip batch.

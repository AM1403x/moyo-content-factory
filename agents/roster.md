# Agent Roster — Moyo Growth Engine

The engine is a set of specialized agents orchestrated deterministically (Claude Code `Workflow` tool). Each agent has a single job, reads/writes structured data, and respects `CLAUDE.md` + `brand/guardrails.md`. **Quality** and **Analytics** are multi-agent *panels* — several agents with distinct lenses + adversarial review — because that's where output quality is won.

> Orchestration note: prefer `pipeline()` so a concept can render + get reviewed while the next is still being atomized. Use a barrier (`parallel()`) only when a stage genuinely needs all prior results (e.g. dedup a content map, or rank a full metrics set).

## Creation pipeline

### 1. Trend Scout — Layer 1
- **In:** adjacent artists, niche keywords. **Out:** weekly trend brief (growing/fading formats, viral sounds, audience language, content opportunities).
- **Tools:** web search/fetch. **Cadence:** weekly. Feeds the Clip Director's format choices.

### 2. Atomizer — Layer 2
- **In:** song + lyrics + meaning + story. **Out:** content map of 30+ angles, tagged by stream (music / philosophy / journey), emotion, and format.
- Dedup + rank angles (barrier step) before handing the best to the Clip Director.

### 3. Clip Director — Layer 3a
- **In:** one content-map angle + trend brief. **Out:** a creative spec per clip — format, **2–3 hook variants**, visual concept, on-screen text, caption, hashtags, CTA.
- Enforces the hook-variant rule and brand voice.

### 4. Renderer — Layer 3b
- **In:** creative spec + source audio/visuals. **Out:** 9:16 1080×1920 MP4 with captions (Whisper + libass), audio, and visuals.
- Deterministic scripts in `pipeline/`; the agent assembles + verifies, not free-hands encoding.

## Cross-cutting panels

### 5. Quality Panel (multi-agent) — gate before queue
Independent reviewers, each one lens; majority gate; failures route back to step 3/4.
- **Brand-safety lens** — guardrails, no political content, sacred-respect, rights.
- **Hook lens** — does the first 1s stop the scroll? Are variants meaningfully different?
- **Copy/CTA lens** — caption strength, clarity, CTA, hashtag fit.
- **Technical lens** — safe zones, legibility, a/v sync, encoding, duration.
- Output: pass/fail per lens + specific fixes. Adversarial: reviewers try to reject, not rubber-stamp.

### 6. Analytics Panel (multi-agent) — Layer 8
Runs after results come in.
- **Ingest agent** — pulls metrics (IG insights, link clicks, Spotify for Artists) into `analytics/`.
- **Attribution agent** — ties clip → stream via smart-link UTMs; isolates what drove listens.
- **Strategy agent** — ranks what worked (format / hook / emotion / platform), proposes next-batch changes, updates `decisions.md`.

## Distribution & relationships

### 7. Queue Builder — Layer 4
- **In:** approved assets. **Out:** posting calendar + review queue in `songs/<release>/queue/`. v1 = human posts. (Phase 4: official-API semi-auto.)

### 8. Community Agent — Layer 5 (draft-only)
- Finds spirituality/yoga/meditation/conscious creators; **drafts** thoughtful comments + replies. Human sends. Never mass-posts.

### 9. Collaboration Agent — Layer 6 (draft-only)
- Finds podcast hosts, yoga/breathwork teachers, retreat/ecstatic-dance communities; **drafts** outreach + proposals. Human approves + sends.

### 10. Spotify Growth Agent — Layer 7 (v2)
- Discovers devotional/yoga/ceremony/medicine-music/consciousness playlists; maintains curator CRM (name, contact, last outreach, status, history); **drafts** pitches. Human sends.

## Conventions
- One job per agent; pass structured data (use schemas in workflows).
- Read project docs first; write to the correct folder; log decisions.
- Cost is acceptable for quality — prefer more review over less.
- No agent publishes or sends outward-facing content in v1.

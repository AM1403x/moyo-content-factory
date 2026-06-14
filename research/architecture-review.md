# Architecture Review — Adversarial Critique & Disposition

From the grounding run's stress-test agent (2026-06-14), reviewing the v1 architecture in `CLAUDE.md`. Each item has a **disposition**: ✅ applied to `CLAUDE.md`/`decisions.md`, ⏳ deferred (tracked), or 📝 noted. The critique was strong; most items are applied.

## Corrections
| # | Sev | Issue | Disposition |
|---|---|---|---|
| C1 | 🔴 High | "Instagram-Login needs no Facebook Page" contradicts Meta's live content-publishing doc — a build-foundational claim that may be false. | ✅ v1 uses a **Meta-approved scheduler** (Metricool/Later/Buffer), not a hand-rolled Graph API integration. Don't design onboarding around "no Page"; verify on Moyo's real account first. (D-013) |
| C2 | 🟠 Med | Publish rate-limit cited as "100/24h" is actually unsettled (25/50/100 all in current docs). | ✅ Never hard-code the cap; **read `content_publishing_limit` at runtime**. Irrelevant at 5/wk. (D-013) |
| C3 | 🔴 High | WhisperX / stable-ts / lyrics-transcriber aren't the "runs as-is" story on Python 3.9.6 (version-pin hell; lyrics-transcriber is EOL on PyPI + needs Genius/Spotify tokens). | ✅ v1 = **plain Whisper medium only** (verified) + **inject known official lyrics + force-align** for Moyo's own tracks. Fancy stack dropped. (D-012) |
| C4 | 🔴 High | Quality Panel "route back" has no bound → infinite-loop + uncapped LLM cost; technical checks shouldn't be an LLM. | ✅ **Max 2 re-routes → "needs human" bucket**; **technical lens = deterministic ffmpeg/python** (not LLM); per-batch cost ceiling + cost-per-approved-clip logged. (D-011) |
| C5 | 🔴 High | "Majority gate" lets brand-safety be outvoted 3-1 — worst place for voting given sacred material + no-politics rule. | ✅ **Brand-safety is a hard VETO pre-filter** (any fail = reject); other lenses use majority for quality. Sacred-imagery/cultural-sensitivity added as an explicit veto item. (D-011) |
| C6 | 🟠 Med | Smart-link (feature.fm) is an un-redundant single point of failure for the only deterministic analytics stage. | ✅ **Own the `utm_content` scheme independently** of the provider; **manual CSV-export fallback** for the Monday loop; Linkfire documented as the migration target. |
| C7 | 🟠 Med | Autonomous brief-rewrite loop has no human gate → over-fits noisy small-N weekly signal, drifts brand voice. | ✅ Brief-rewrite is **human-gated** (propose + evidence → human approves); **min 3–4 data points** before acting; **diversity floor** (never drop below 40/40/20 or kill a format on one week). (D-014) |
| C8 | 🟠 Med | No idempotency / state model for the queue → re-runs double-enqueue; no seam linking a posted clip back to its `utm_content`. | ✅ **Per-clip stable ID + state machine** (generated → passed-QA → queued → approved → posted[+permalink+utm_content] → measured); idempotent enqueue; the "posted" action records permalink + utm_content. (D-015) |
| C9 | 🟡 Low | Atomizer "30+ angles" × render variants vs the 5/wk + quality ceiling manufactures more than the calendar can absorb. | ✅ **Generate broad (30+ text angles, ~free), render narrow (~10–15 candidates/release).** (D-016) |
| C10 | 🟡 Low | AI-disclosure + likeness handling is in prose, not wired into the pipeline. | ✅ Clips using SD/Runway get an **AI-content flag** surfaced in the queue (label reminder at post time); **"no real identifiable person's likeness/voice" is a brand-safety veto**. |

## Missing pieces (now added to the design)
| Piece | Disposition |
|---|---|
| **Cost/compute budget + per-clip cost accounting** (multi-agent panel × fan-out × retries = dominant variable cost). | ✅ Per-batch token/cost ceiling + cost-per-approved-clip as a first-class metric. (D-011) |
| **Idempotent state model + persistence (single SQLite system-of-record: clips, renders, queue, posts, weekly_metrics).** | ✅ Added as the v1 system of record. Closes C8 and most high-sev gaps at once. (D-015) |
| **The actual human review surface** (the product seam — what the human sees, how they approve/reject/edit + record the permalink). | ✅ Specified in `CLAUDE.md` → "Human review surface". |
| **Whisper caption QA / human proofread before render** for sung/Sanskrit vocals (correctness + respect for sacred text). | ✅ Mandatory **known-lyric injection + human caption glance** gate before render. (D-012) |
| **Failure/observability + alerting** for unattended stages (Whisper/yt-dlp/ffmpeg/feature.fm). | ✅ Per-batch run log + "N produced, M failed, why" summary. |
| **Asset provenance / rights ledger as an executable gate** (per-track checklist GREEN before the engine will queue). | ✅ Added; lives in each release's input pack (`sources.md` seed) + a release rights checklist. (D-017) |
| **Pre-launch / release-week calendar mechanic** (6–8wk pre-launch, teaser sequencing, pre-vs-post-release). | ✅ Added "Release calendar" to the design. (D-018) |

## Over-engineering (trimmed from v1)
- **4-agent voting Quality Panel** → keep multi-agent for the *subjective* lenses (per Anish's quality bar) but **bound it**: technical = deterministic code, brand-safety = single blocking veto, hook+copy can be one structured-rubric call. True multi-agent debate is reserved for where quality demands it. *(Reconciles Anish's "multi-agent for quality" ask with the cost/latency reality — D-011.)*
- **Hand-rolled Graph API publishing** → scheduler for v1 (C1).
- **WhisperX/stable-ts/lyrics-transcriber** → plain Whisper + known-lyric injection (C3).
- **Curator CRM / community / collab agents** → stay entirely out of the v1 codebase (already v2/draft-only — keep it that way).
- **Three visual-bed axes** → v1 uses **audiogram + Ken Burns** only; defer generative motion.
- **Paid Runway motion** → defer until the learning loop identifies a format worth dressing up.

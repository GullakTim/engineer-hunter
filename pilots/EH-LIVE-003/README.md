# EH-LIVE-003 — DIY 80s audio player (Ukrainian parts)

Research archive for a build of the Studio0305 "ЗЫРЬ" three-display player on ESP32-S3, with Ukrainian procurement.

## Decision

- **DEC-EH-LIVE-003**, status **PRELIMINARY**, outcome **undecided**
- leading option **O-001** (bench prototype), purchase-ready
- action gate **requires_owner_decision**; no purchase was made
- full build **O-002** is a lower bound and not purchase-ready (case unknown)
- do nothing **O-003** is the honest baseline

## Numbers

- Bench BOM: **3 393,36 UAH**; with 200 UAH delivery allowance: **3 593,36 UAH**
- Known full-build lower bound: **4 332,28 UAH**; case unpriced
- Planning range for a finished build: **5 300–6 800 UAH**

## Files

| Path | Purpose |
|---|---|
| brief.json | scope, constraints, owner inputs, R2/E2 |
| plan.md | questions, method, stop rules |
| tool-preflight.json | tool availability and access failures |
| sources.jsonl | 21 sources, 20 usable, Cloud Mail error |
| evidence.jsonl | 30 quotes/offers/specs |
| claims.jsonl | 40 claims; 36 verified, 4 hypotheses |
| unknowns.jsonl | 12 unknowns with impact/next step |
| coverage.json | question coverage, Q-002/Q-006 partial |
| options.json | O-001/O-002/O-003 with itemized procurement |
| decision.json | preliminary owner-gated decision |
| report.md | owner-facing document and framework assessment |
| analysis/ | BOM, interface audit, cost model, framework notes |
| raw/inputs/ | verbatim owner requests |
| raw/sources/ | exact captured excerpts |
| reviews/ | one review per verified claim + decision review |

## Validate

From the repository root:

    python skills/engineer-hunter/scripts/validate_research.py pilots/EH-LIVE-003 --refresh-manifest
    python skills/engineer-hunter/scripts/validate_research.py pilots/EH-LIVE-003

Then read validation-report.json. Exit 0 = PASS, 1 = PARTIAL/BLOCKED, 2 = validator error.

## Honest limits

The sketch was never downloaded; YouTube transcript unavailable; no purchase or physical build; prices are page observations; case has no STL/quote; 36 "verified" claims were reviewed by the same agent in a source-reopening pass, not by an independent laboratory.

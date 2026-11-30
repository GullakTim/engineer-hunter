# EH-LIVE-002 — GPS/LoRa/GSM cat tracker: engineering analysis

Status: **PRELIMINARY / PARTIAL**. This is a pure engineering analysis (`decision.mode=analysis`, support scope `P2_ENGINEERING_ANALYSIS`), not a purchase recommendation and not a validated prototype.

Research ID: `EH-LIVE-002`  
Decision: `DEC-EH-LIVE-002`  
Archive created: 2026-11-30  
Object: a cat-mounted tracker for a cat that roams and sometimes returns after a day; the imported case mentions a 1–3 km radius. The case is an imported project record, not an owner-verbatim transcript.

## What is here

- [report.md](report.md) — engineering explanation, practical value, limits and one next step.
- [analysis/architectures.md](analysis/architectures.md) — five architecture families plus RF homing and GSM-only alternatives.
- [analysis/subsystems.md](analysis/subsystems.md) — navigation, MCU/firmware, radio/antennas, cellular/LoRa, power, enclosure/mass, server/software.
- [analysis/bom.md](analysis/bom.md) — preliminary technical BOM; no price is stated because no current price was verified.
- [analysis/calculations.md](analysis/calculations.md) — link budget and autonomy scenarios with explicit inputs and assumptions.
- [analysis/experiment-plan.md](analysis/experiment-plan.md) — bench, RF, collar and endurance tests with pass/fail criteria.
- [analysis/portfolio-audit.md](analysis/portfolio-audit.md) — read-only inspection of prior cat-tracker artifacts and the no-reuse decision.
- [analysis/provenance.md](analysis/provenance.md) — source capture, historical/current separation and the M2 archive check.
- [diagrams/architecture.svg](diagrams/architecture.svg) — signal, data and energy flows.
- [sources.jsonl](sources.jsonl), [evidence.jsonl](evidence.jsonl), [claims.jsonl](claims.jsonl), [unknowns.jsonl](unknowns.jsonl) — traceable records.
- [reviews/](reviews/) — fresh-context review artifacts for verified claims and the engineering review.

## Decision contract

- `mode=analysis`, `status=PRELIMINARY`, `outcome=inform`
- `chosen_option_id=null`, `leading_option_id=null`, `no_action_reason=analysis`
- `action_gate=blocked`, `action.type=no_action`, no currency, zero upfront cost
- `options.json` is empty with `comparison_not_applicable_reason`: architectures are not purchasable offers and no verified price comparison exists.

## Source policy

Public manufacturer/project/network documentation was captured as served. Two PDFs were captured as text extracted through `r.jina.ai` rather than as byte-identical PDFs; this is recorded in `source.capture_policy` and `scope_limitations`. Direct Tractive HTML returned a Cloudflare challenge (HTTP 403); the text extraction is stored and labeled.

## Important limits

- No physical measurement, teardown, range test, battery test or collar trial was performed.
- No current price, availability, cellular service or country-specific regulatory determination was verified.
- Historical prices/models/conclusions from `EH-LIVE-001` and prior portfolio archives are **not** current evidence.
- R2/E2 electronics/radio analysis only; R3 safety/legal and universal engineering-domain support are out of scope.


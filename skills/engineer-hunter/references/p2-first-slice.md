# P2 first vertical slice: operational reference

This is the short executable companion to `BRIEF-AND-INTERVIEW-SPEC.md`. It covers two narrow P2 profiles: (1) a ready-made consumer-device choice/action; (2) engineering analysis of electronics/radio with no purchase or action. Both are risk class R2, evidence regime E2, with no required R3 competence, safety or legal decision.

## Supported scope

- `profile = "P2"`
- `support_scope = "P2_READY_DEVICE_PILOT"` for action, or `support_scope = "P2_ENGINEERING_ANALYSIS"` for pure analysis
- `risk.class = "R2"`, `risk.evidence_regime = "E2"`, `risk.safety_or_legal = false`
- `thresholds.status = "unconfigured"` and all threshold values `null` unless the owner explicitly configured them
- Action-mode `fields.budget` may remain `null` until the owner sets a budget. Require market currency and region, but do not block research on a missing budget or demand irrelevant domain fields such as `has_pets` for an audio device.
- P0 and P1 are not active in this slice
- purchase and payment remain owner-only (`D2`); analysis never authorizes either
- analysis is limited to electronics/radio explanation, not a claim of universal engineering-domain support

Anything outside this scope must fail closed with a plain explanation. Do not silently weaken an R3, safety or legal requirement into R2.

## First response sequence

1. Preserve the owner's message byte-for-byte in `raw/inputs/IN-001.txt`; compute SHA-256 and byte length. Set `language` from the actual input (BCP-47, or `und` when unknown), not from the assistant's default language. Set `verbatim=true` only for the exact owner text. For summaries, OCR, ASR, translations or imported context set `verbatim=false` and provide extraction `method`, `source`, and `limitations`.
2. Create `brief.json` v2 with an `owner_inputs[]` entry. Use `scripts/owner_input.py` for the append so the update is atomic and idempotent.
3. State normalized understanding in three layers: owner's words; agent conclusions; assumptions/unknowns.
4. Start research immediately. Do not ask a questionnaire and do not wait for a separate command.
5. Ask at most one `waiting` question, and only when the answer materially changes the result. If work can continue, continue.
6. Record the question once in `coverage.owner_questions[]`; set `manifest.progress.waiting_for_user = {"question_id": "Q-..."}`. `pending_questions` is derived, never stored.
7. When the owner answers, store the answer as a new `owner_inputs[]` item, append a new Brief revision, and write an `IMP-*` ImpactReport.

## Minimal archive

```text
<archive>/
  README.md
  brief.json
  plan.md
  tool-preflight.json
  coverage.json
  sources.jsonl
  evidence.jsonl
  claims.jsonl
  unknowns.jsonl
  options.json
  decision.json
  report.md
  manifest.json
  raw/inputs/IN-001.txt
  reviews/C-001.json          # only for VERIFIED claims
  analysis/object-model.md     # optional but recommended
  brief/revisions/             # prior Brief versions
  impacts/IMP-001.json         # if the owner answered
```

`validation-report.json` is produced by the validator and is not part of the manifest artifact list.

## Brief v2 essentials

```json
{
  "schema_version": "2.2",
  "brief_version": 1,
  "research_id": "EH-PILOT-001",
  "story_raw": {"input_id": "IN-001"},
  "owner_inputs": [
    {
      "input_id": "IN-001",
      "kind": "initial_brief",
      "received_at": "2026-11-29T19:00:00+02:00",
      "language": "ru",
      "raw_path": "raw/inputs/IN-001.txt",
      "raw_sha256": "<sha256 of exact bytes>",
      "bytes": 123,
      "verbatim": true,
      "delegation": {"level": "D1", "scope": "choose_model", "bounds": ["purchase remains D2"], "owner_input_id": "IN-001"},
      "affected_ids": ["need_statement"],
      "impact_id": null
    }
  ],
  "fields": {"budget": 15000, "currency": "UAH", "region": "UA"},
  "constraints": ["quiet operation"],
  "success_criteria": ["compare at least three active options", "show 1y and 3y TCO"],
  "risk": {"class": "R2", "rationale": "Ready-made device; no safety/legal decision.", "evidence_regime": "E2", "safety_or_legal": false, "risk_authority": "owner", "confirmed_by": "owner"},
  "thresholds": {"status": "unconfigured", "p0_purchase": null, "p1_purchase": null, "r2_financial": null, "r3_financial": null},
  "status": "decision_ready"
}
```

Only `delegation.level=D1` with `scope=choose_model` can justify `chosen_option_id`. Without that delegation use `leading_option_id` and a PRELIMINARY decision. D1 never authorizes purchase.

For schema 2.1, schema 2.2, and legacy 2.0 archives, a `decision_relevant` claim in regime E2 may be `VERIFIED` only after a genuinely fresh-context or subagent review (`reviews/<claim-id>.json`). An ordinary adversarial second pass is not enough for this stricter gate; if that review is unavailable, keep the claim `PARTIALLY_VERIFIED` and keep the decision `PRELIMINARY`.

Schema 2.2 additionally requires exactly six canonical checks in both `claims.jsonl.verification.checks` and `reviews/<claim-id>.json.checks`: `source_reopened`, `exact_locator_checked`, `scope_version_checked`, `quote_or_observation_matches`, `counter_evidence_search`, `numbers_units_rechecked`. Every value must be JSON boolean `true`; missing, extra, false, null, string, number, array or object values block the gate. Schema 2.1 keeps its prior review path and is not migrated to this stricter shape. Independently of the review contract, `manifest.json`, `brief.json`, `coverage.json`, `options.json`, and `decision.json` must all declare the same `schema_version`; mixed labels are rejected and `BLOCKED`.

Schema 2.2 also requires a closed research trace per `coverage.questions[]` entry (question → Claim → Evidence → Source) and one canonical Unknowns table in `report.md`; both are described under "Traceability and Unknowns (schema 2.2)" below. Schema 2.1 and 2.0 keep their prior path.

## Decision and action gate

- `chosen_option_id` means the owner explicitly delegated that choice (D1 scope covers it). It is set only for `FINAL`/`CONDITIONAL`; `leading_option_id` is the recommendation for `PENDING`/`PRELIMINARY` and is never a choice. The two fields are never both set.
- Schema 2.1 introduced, and schema 2.2 retains, the separation of `price_leader_option_id` (cheapest active buy option, even if unavailable) from `leading_option_id` (procurement-ready recommendation). `leading_option_id`, `chosen_option_id`, and a procurement-bearing `buy`/`build`/`hybrid`/`adapt`/`repair` action target must have `purchase_readiness.purchase_ready=true`; every mandatory item in a Build/Hybrid BOM must have current in-stock evidence. An OutOfStock item may remain in the comparison but cannot support a ready option. If no option is ready, use `INSUFFICIENT` with `no_action`.
- `PRELIMINARY` needs `chosen_option_id=null`, `outcome=undecided`, and `no_action_reason=preliminary`. `PENDING`, `INSUFFICIENT`, and `BLOCKED` follow the same no-choice rule with their own reason; `FINAL`/`CONDITIONAL` must have a decided outcome matching the chosen option class.
- The canonical action object is `{"type": ACTION, "option_id": "O-...", "currency": "UAH", "upfront_action_cost": N, "description": "..."}`. `target` and `upfront_cost` are rejected aliases. `action.option_id` must match the chosen or leading option and its cost model.
- A purchase `action` must be `D2`, `action_authority.authority = "owner"`, and `action_gate = "requires_owner_decision"`. No purchase is ever `allowed` in this pilot.
- `FINAL`/`CONDITIONAL` in `mode=action` require a chosen option. `FINAL` in `mode=analysis` instead requires `chosen_option_id=null`, `leading_option_id=null`, `outcome=inform`, and `action_gate=blocked`. Both require verified/accepted decision claims, no open blocking unknowns, and complete conditions. `CONDITIONAL` always has `action_gate=allowed_with_conditions`.
- `BLOCKED` means a genuine blocker. `INSUFFICIENT` means the evidence cannot support a decision. A request outside the supported scope must be refused explicitly rather than forced into a misleading decision status.

## Analysis profile

`P2_ENGINEERING_ANALYSIS` is for explaining an engineering object, architecture or technical idea when the task is understanding, not choosing or buying. It keeps the same archive, Claims, Evidence, Unknowns, hashes and review discipline.

- `decision.mode = "analysis"`, `outcome = "inform"`, `chosen_option_id = null`, `leading_option_id = null`, `no_action_reason = "analysis"`, `action_gate = "blocked"`. Use `PRELIMINARY` when no physical measurement/prototype exists; `FINAL` closes the analysis, not the engineering validation.
- `decision.action = {"type":"no_action","option_id":null,"currency":null,"upfront_action_cost":0}`.
- `decision_right.level = "D0"` is allowed only here. A `FINAL` analysis means the explanation is complete; it is not permission to buy/build/deploy.
- `options.json` may be empty with a non-empty `comparison_not_applicable_reason`. Do not invent options, currency, price, purchase components, TCO or `do_nothing`. Technical alternatives may be listed and are checked structurally without commercial fields.
- `brief.fields.budget`, `currency`, `region` and `has_pets` are optional in analysis; if present, their types are checked. No purchase-readiness or TCO checks are applied.
- Claims, Evidence, source freshness, Unknowns, hashes, provenance, `D0`/D1/D2 rules and decision-review rules are not relaxed.

Anything requiring R3, certification, legal/medical/structural safety, or universal engineering coverage must fail closed and use a different profile.

## TCO rules (action only)

Use UAH and a stated observation date. Each `tco_components[]` item has `name`, `kind`, `period` (`once` or `per_year`), `basis`, and either a non-negative `amount` or an `unknown_id`. Each active option has exactly one aggregate `kind=purchase` component, with `period=once`. For active Build/Hybrid/Adapt/Repair options, `procurement_items[]` is also mandatory: item ID/name, quantity/unit, unit and line price (or `unknown_id`), seller/offer locator, Source/Claim links, stock state/freshness/check time/availability Claims, mandatory flag and notes. Known item totals must reconcile to the aggregate purchase amount; unknown items must be linked bidirectionally to `unknown_cost_ids` and `unknowns.jsonl`. A procurement-ready option requires every mandatory item in stock with current verified/accepted availability evidence. `unknown_cost_ids` and component `unknown_id` values are bidirectional; each must exist in `unknowns.jsonl`, and an unknown component carries no amount. The validator recomputes `tco_1y`, `tco_3y`, `price_uah`, and `upfront_action_cost`; hand-edited totals are rejected. `tco_completeness` is `complete`, `lower_bound`, or `unknown`; an explicit unknown forces `tco_1y`/`tco_3y` to null and the result is never ranked as a numeric zero. A `do_nothing` option has zero device cash outlay but must use an actual unknown component and `tco_completeness=unknown` unless its full cost and performance are measured; it must not claim 0 dB, guaranteed silence, or a zero total cost.

## Questions

Each `coverage.owner_questions[]` item has: `question_id`, `class` (`blocking` or `advisory`), `round` (`R0`–`R3`), `status`, `text`, `why_now`, `impact_if_unanswered`, `resume_action`, `basis_event_ids`, `linked_unknown_ids`, `linked_field_ids`, `linked_decision_question_ids`, `linked_option_ids`, `blocks_ids`, `answer_input_ids`, `batch_id`, `fingerprint`, `can_continue_meanwhile`, `blocking_scope` (`none`, `research`, `option`, `decision`, `action`), `information_value` (`uncertainty`, `impact_weight`, `irreversibility_weight`, `score`), `default`, `created_at`.

Allowed statuses: `draft`, `queued`, `presented`, `waiting`, `answered`, `deferred`, `withdrawn`, `superseded`, `not_needed`. At most one `waiting`. If `waiting_for_user` is set, the referenced question must exist and be `waiting`. A waiting question may set `can_continue_meanwhile=true`; this is expected when research can continue.

## Traceability and Unknowns (schema 2.2)

Schema 2.2 makes the provenance trace provable, not only syntactically present:

- For each `coverage.questions[]` entry, every Evidence of a linked Claim must appear in the question's `evidence_ids`; every Evidence in the question must point to a Source listed in its `source_ids`; every `ok`/`empty` Source in `source_ids` must have Evidence in that question, and an `empty` Source needs a `kind=empty_result` Evidence. `error`/`skipped` Sources may stay without Evidence as failed attempts.
- Evidence that belongs to no question, and Claims used only by the decision, remain valid.
- Owner-question links are typed: `linked_unknown_ids` (U-), `linked_decision_question_ids` (Q-), `linked_option_ids` (O-), `answer_input_ids` (IN-). `linked_field_ids`, `basis_event_ids`, `blocks_ids` are not checked yet.
- `report.md` keeps one canonical Unknowns table under a heading mentioning Unknowns: one row per `unknowns.jsonl` entry, same question text (formatting/whitespace normalisation only) and same status (case-insensitive). Duplicates, missing rows and unregistered `U-...` IDs are structural errors.

Schema 2.1 and legacy 2.0 archives are not retro-blocked by these rules.

## Validation

```powershell
python <skill-root>/scripts/validate_research.py <archive> --refresh-manifest
python <skill-root>/scripts/validate_research.py <archive>
```

Exit codes: 0 PASS, 1 PARTIAL/BLOCKED, 2 validator/input error. Do not hand-edit hashes or `validation-report.json`.

## Legacy

Schema `1.0` archives stay read-only under the old contract. Do not add v2 fields, provenance, `options.json`, `decision.json`, or a `FINAL` status automatically. Migration is a deliberate separate operation.

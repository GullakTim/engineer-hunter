# P2 first vertical slice: operational reference

This is the short executable companion to `BRIEF-AND-INTERVIEW-SPEC.md`. It covers only the supported pilot profile: a ready-made consumer device, risk class R2, evidence regime E2, no required R3 competence, no safety or legal decision.

## Supported scope

- `profile = "P2"`
- `support_scope = "P2_READY_DEVICE_PILOT"`
- `risk.class = "R2"`, `risk.evidence_regime = "E2"`, `risk.safety_or_legal = false`
- `thresholds.status = "unconfigured"` and all threshold values `null` unless the owner explicitly configured them
- P0 and P1 are not active in this slice
- purchase and payment remain owner-only (`D2`)

Anything outside this scope must fail closed with a plain explanation. Do not silently weaken an R3, safety or legal requirement into R2.

## First response sequence

1. Preserve the owner's message byte-for-byte in `raw/inputs/IN-001.txt`; compute SHA-256 and byte length.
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
  "schema_version": "2.0",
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

For schema 2.0, a `decision_relevant` claim in regime E2 may be `VERIFIED` only after a genuinely fresh-context or subagent review (`reviews/<claim-id>.json`). An ordinary adversarial second pass is not enough for this stricter gate; if that review is unavailable, keep the claim `PARTIALLY_VERIFIED` and keep the decision `PRELIMINARY`.

## Decision and action gate

- `chosen_option_id` means the owner explicitly delegated that choice (D1 scope covers it).
- `leading_option_id` is a recommendation, not a delegated choice.
- A purchase `action` must be `D2`, `action_authority.authority = "owner"`, and `action_gate = "requires_owner_decision"`.
- `FINAL` and `CONDITIONAL` require a chosen option, verified/accepted decision claims, no open blocking unknowns, and complete conditions.
- `PRELIMINARY` is valid when a recommendation exists but an open unknown or unresolved evidence item remains; it cannot be presented as final.
- `BLOCKED` means a genuine blocker. `INSUFFICIENT` means the evidence cannot support a decision. A request outside the supported scope must be refused explicitly rather than forced into a misleading decision status.

## TCO rules

Use UAH and a stated observation date. Include purchase price and known consumables/service for 1 and 3 years. Do not turn an unknown into zero: list it in `unknown_cost_ids`, explain it in `tco_assumptions`, and call the numeric result a lower bound. A `do_nothing` option has explicit zero purchase/action cost but still lists its own assumptions and unknown service costs.

## Questions

Each `coverage.owner_questions[]` item has: `question_id`, `class` (`blocking` or `advisory`), `round` (`R0`–`R3`), `status`, `text`, `why_now`, `impact_if_unanswered`, `resume_action`, `basis_event_ids`, `linked_unknown_ids`, `linked_field_ids`, `linked_decision_question_ids`, `linked_option_ids`, `blocks_ids`, `answer_input_ids`, `batch_id`, `fingerprint`, `can_continue_meanwhile`, `blocking_scope` (`none`, `research`, `option`, `decision`, `action`), `information_value` (`uncertainty`, `impact_weight`, `irreversibility_weight`, `score`), `default`, `created_at`.

Allowed statuses: `draft`, `queued`, `presented`, `waiting`, `answered`, `deferred`, `withdrawn`, `superseded`, `not_needed`. At most one `waiting`. If `waiting_for_user` is set, the referenced question must exist and be `waiting`. A waiting question may set `can_continue_meanwhile=true`; this is expected when research can continue.

## Validation

```powershell
python <skill-root>/scripts/validate_research.py <archive> --refresh-manifest
python <skill-root>/scripts/validate_research.py <archive>
```

Exit codes: 0 PASS, 1 PARTIAL/BLOCKED, 2 validator/input error. Do not hand-edit hashes or `validation-report.json`.

## Legacy

Schema `1.0` archives stay read-only under the old contract. Do not add v2 fields, provenance, `options.json`, `decision.json`, or a `FINAL` status automatically. Migration is a deliberate separate operation.

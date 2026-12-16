# Archive schema 2.2 (P2 pilot)

Schema 2.2 is current: new archives set `schema_version = "2.2"` in `manifest.json`, `brief.json`, `coverage.json`, `options.json`, and `decision.json`. Those five values must match exactly for schema 2.0, 2.1 and 2.2; a mixed-label archive is `BLOCKED` before any gate. The validator also accepts historical schema 2.1 and legacy 2.0 archives without migration; both route to `scripts/protocol_v2.py`. Legacy schema 1.0 remains read-only under `references/archive-schema.md`. Historical archives are not rewritten to 2.2.

## Required root files

`README.md`, `brief.json`, `plan.md`, `tool-preflight.json`, `coverage.json`, `sources.jsonl`, `evidence.jsonl`, `claims.jsonl`, `unknowns.jsonl`, `options.json`, `decision.json`, `report.md`, `manifest.json`.

`raw/inputs/` contains immutable owner inputs. `reviews/` contains one JSON review per VERIFIED claim. `brief/revisions/`, `impacts/`, `analysis/`, and `logs/` are optional unless referenced.

## Claim Review (schema 2.2)

For every `VERIFIED` claim, `reviews/<claim-id>.json` and `claims.jsonl.verification` must each contain a non-empty `checks` object whose key set is exactly:

`source_reopened`, `exact_locator_checked`, `scope_version_checked`, `quote_or_observation_matches`, `counter_evidence_search`, `numbers_units_rechecked`.

Every value must be the JSON boolean `true`. A missing key, any extra key, `false`, `null`, a string, number, array or object is rejected.

`review.checks` and `verification.checks` must agree key-for-key and value-for-value. The review must also identify the same `claim_id`, `claim_statement`, `claim_scope` and `evidence_ids`; the same `reviewer_id`; `reviewer_session_id` must equal `review_session_id`; and `reviewer_mode=internal_reviewer`, `reviewer_relationship=internal`, `execution_mode` and `checked_at` must agree with the verification record. These exact-set rules apply only to schema 2.2. Schema 2.1 keeps its prior review path: `review.checks` must still be a JSON object, but historical structured check keys, false/missing historical values, and the absence of `verification.checks`, `reviewer_session_id` or `checked_at` are not new schema 2.2 errors. Legacy schema 1.0 and 2.0 archive shapes also continue through their prior validation paths.

## Brief v2

Required top-level fields: `schema_version`, `brief_version`, `research_id`, `created_at`, `updated_at`, `story_raw`, `owner_inputs`, `need_statement`, `target`, `objective`, `fields`, `constraints`, `success_criteria`, `risk`, `thresholds`, `status`.

- `story_raw.input_id` references an owner input.
- `owner_inputs[]` is append-only. Each item has a unique `input_id`, unique raw SHA-256, exact `raw_path`, `bytes`, BCP-47 `language` (or `und`), and explicit `verbatim`. When `verbatim=false`, `extraction` must describe `method`, `source`, and `limitations`; when `verbatim=true`, `extraction=null`. The helper must never infer language or mark extracted text verbatim.
- Duplicate input IDs or duplicate raw SHA-256 values are rejected.
- D1 delegation must have `scope`, `bounds`, and `owner_input_id`.
- For this pilot `status` is `brief_ready`, `research_ready`, `compare_ready`, or `decision_ready`; all cited source/evidence/claim objects must exist for `research_ready` and above.
- `thresholds.status = "unconfigured"` keeps every value `null`; no inferred financial or risk thresholds.
- In action mode, `fields.budget` may be `null` until the owner sets a budget; `currency` and `region` remain required for market research. Domain-specific fields such as `has_pets` are optional and must not be demanded for unrelated device classes.

## Options

For `decision.mode=action` (`P2_READY_DEVICE_PILOT`), `options.json` requires `schema_version`, `research_id`, `currency`, `observed_at`, `options[]`. Each option requires `option_id` (`O-...`), `class`, `label`, `summary`, `status`, `key_claim_ids`, `unknown_ids`, and `cost_model` for active options. Optional `attributes[]` uses `{name, value, unit, status: known|unknown|not_applicable, explanation}`; a `do_nothing` option cannot claim a known numeric performance value.

For `decision.mode=analysis` (`P2_ENGINEERING_ANALYSIS`), `options[]` may be empty. An empty array requires a non-empty `comparison_not_applicable_reason`; it is a declaration that comparison is not needed, not a hidden missing analysis. Do not invent options, currency, prices, purchase components, cost models, TCO, purchase-readiness or a synthetic `do_nothing`. If technical alternatives are listed, they are validated structurally (IDs, labels, summaries, class/status, claim/unknown links, attributes) but do not need commercial fields. Action-mode options retain every rule below unchanged.

Schema 2.1 introduced `purchase_readiness`, and schema 2.2 retains it, for every active `buy` option and for active `build`, `hybrid`, `adapt`, or `repair` options that procure parts. It separates technical fit, price, availability and permission to buy:

```json
"purchase_readiness": {
  "availability": "in_stock | out_of_stock | unknown",
  "availability_checked_at": "2026-11-30T10:53:33Z",
  "availability_freshness": "current | stale | unknown",
  "availability_claim_ids": ["C-033"],
  "mandatory_requirements": "pass | fail | unknown",
  "mandatory_requirement_claim_ids": ["C-012"],
  "purchase_ready": true,
  "rationale": "why this state follows from the cited evidence"
}
```

A known availability state needs at least one availability claim and a checked-at time. `purchase_ready=true` requires `availability=in_stock`, `availability_freshness=current`, `mandatory_requirements=pass`, verified/accepted cited claims, and a checked-at time no more than 168 hours before `decision.updated_at` (and not after it). `out_of_stock`, `unknown`, `stale`, or `fail` cannot be purchase-ready. An older observation must be marked `stale`; it must not be presented as current.

Action-mode active classes: `buy`, `do_nothing`, `repair`, `build`, `adapt`, `process_change`. In action mode at least three active options are required, including a genuine `do_nothing` and at least one non-`do_nothing` shortlisted option. These minima do not apply to analysis.

Action-mode `cost_model`: `currency`, `price_uah`, `upfront_action_cost`, `tco_1y`, `tco_3y`, `tco_completeness`, `tco_components[]`, `tco_assumptions[]`, `tco_basis`, `unknown_cost_ids[]`. For active `build`, `hybrid`, `adapt`, and `repair` options, it also requires itemized `procurement_items[]` and `procurement_completeness`. Each item records `item_id`, `name`, `quantity`, `unit`, `unit_price_uah`/`line_total_uah` or `unknown_id`, `seller`, `offer_locator`, `source_ids`, `price_claim_ids`, availability state/freshness/check time/claim IDs, `mandatory`, and `notes`. Known item line totals must equal the aggregate once-only purchase component; unknown-priced items must reference `unknowns.jsonl` and be declared in `unknown_cost_ids`. A ready Build/Hybrid/Adapt/Repair option requires every mandatory item to be currently in stock with verified/accepted availability evidence. Analysis options do not require a cost model.

- Every component has `name`, `kind`, `period` (`once` or `per_year`), `basis`, and exactly one of non-negative `amount` or `unknown_id`.
- Each active option must contain **exactly one** component with `kind=purchase`, and that component must have `period=once`. Missing, duplicate, or recurring purchase components are rejected.
- `unknown_cost_ids` and component `unknown_id` values are bidirectional: every declared ID must have a component, every component ID must be declared, and every ID must exist in `unknowns.jsonl`. An unknown component has `amount=null` and contributes nothing to known totals.
- `do_nothing` must have an actual component with an `unknown_id`; listing an ID only in `unknown_cost_ids` is insufficient.
- `tco_completeness` is `complete`, `lower_bound`, or `unknown`. Unknown costs are explicit, never silently folded into zero.
- The validator recomputes 1-year/3-year totals, `price_uah` (once purchase component), and `upfront_action_cost` (all once components); mismatches are rejected.
- If completeness is `unknown`, both totals must be `null`. A `do_nothing` option must use `unknown` with an explicit unknown component unless its full ownership cost and performance are actually measured.

## Decision

`decision.json` requires `schema_version`, `decision_id` (`DEC-...`), `created_at`, `updated_at`, `status`, `mode`, `outcome`, `summary`, `chosen_option_id`, `leading_option_id`, `decision_right`, `action_authority`, `action`, `action_gate`, `conditions[]`, `blocking_unknown_ids[]`, `claim_ids[]`, `residual_risks[]`, `no_action_reason`. Schema 2.1 introduced, and schema 2.2 retains, the `price_leader_option_id` requirement when active buy options exist; in analysis it may be `null` because no buy options exist. `decision_right.level=D0` is accepted only for analysis; action mode retains D1/D2/D3 and D3 is outside the pilot.

Analysis contract: `mode="analysis"`, `outcome="inform"`, `chosen_option_id=null`, `leading_option_id=null`, `no_action_reason="analysis"`, `action_gate="blocked"`, and `action={"type":"no_action","option_id":null,"currency":null,"upfront_action_cost":0}`. `PRELIMINARY` is valid for analysis when the explanation is provisional and no physical measurement exists; it still has no leading option. `FINAL` means the analysis is closed, not that the design was validated. A `FINAL` analysis decision is complete understanding, not permission to buy, build or deploy. It cannot reference an option as chosen/leading, cannot set `action_gate=allowed`, and cannot carry a purchase action. The validator also requires `manifest.support_scope="P2_ENGINEERING_ANALYSIS"`; action mode requires `P2_READY_DEVICE_PILOT`.

Canonical names only. `selected_option_id` and `unresolved_unknown_ids` are rejected aliases. `FINAL`/`CONDITIONAL` set only `chosen_option_id` (leading must be null) and a decided outcome. `PENDING`/`PRELIMINARY` set only `leading_option_id` (chosen null), `outcome=undecided`, and the matching `no_action_reason`; `INSUFFICIENT`/`BLOCKED` set both to null.

The action object is `{"type": ..., "option_id": "O-...", "currency": "UAH", "upfront_action_cost": N, "description": ...}`. `target` and `upfront_cost` are rejected aliases; `option_id` must match the chosen or leading option and its cost model. A `no_action` action must reference the option that is both an **active** option and class `do_nothing`; an inactive or nonexistent option is rejected.

Availability-aware decision rule (schema 2.1+, including 2.2): `price_leader_option_id` must reference the cheapest active buy option. `leading_option_id`, `chosen_option_id`, and the target of a procurement-bearing `buy`, `build`, `hybrid`, `adapt`, or `repair` action may reference only an option with `purchase_readiness.purchase_ready=true`. An `out_of_stock`, `unknown`, `stale`, or mandatory-failure option may retain its comparison role but cannot be a procurement/action target or the automatic recommendation. If no option is procurement-ready, use `INSUFFICIENT` (or `BLOCKED` where appropriate) with `no_action`, not a preliminary action.

A decision may include `review` with `review_artifact_path`; the artifact must confirm the same `decision_id`, use a reviewer different from the researcher, and identify an internal reviewer with fresh-context/subagent execution. Omit it when no such review exists; do not fabricate one.

- `chosen_option_id` needs an explicit D1 owner delegation with `scope=choose_model`. Without it use `leading_option_id`.
- `FINAL` in `mode=action` and `CONDITIONAL` need a chosen option; `FINAL` in `mode=analysis` uses `chosen_option_id=null`, `outcome=inform`, and `action_gate=blocked`. Both need verified/accepted decision claims, no open blocking unknowns, and conditions where applicable.
- A purchase is always `D2`, `action_authority.authority=owner`, `action_gate=requires_owner_decision` in this pilot.
- `PRELIMINARY` can carry a recommendation but must not claim the owner's final action or a chosen option. It is still allowed to recommend a purchase-ready leader; the purchase itself remains D2 and `requires_owner_decision`.

## Coverage and questions

`coverage.questions[]` is the research-coverage journal (PASS/PARTIAL/BLOCKED per research question). `coverage.owner_questions[]` is the canonical owner-question journal. At most one owner question may be `waiting`; `manifest.progress.waiting_for_user` must reference it by `question_id`, not duplicate its text. `pending_questions` is derived and must not be stored.

Every source/evidence/claim ID referenced by a coverage question must exist. A PASS question must cite at least one `VERIFIED` or `ACCEPTED` claim.

### Traceability closure (schema 2.2)

For schema 2.2 the links of each `coverage.questions[]` entry must form one consistent trace **question → Claim → Evidence → Source**. Existence checks stay as they are; these additional agreements are enforced:

- every `evidence_id` of every Claim listed in `claim_ids` must also be listed in the question's `evidence_ids`;
- every Evidence listed in the question must have a `source_id` present in that question's `source_ids`;
- every Source in `source_ids` with `retrieval_status` `ok` or `empty` must have at least one Evidence in that same question; an `empty` Source additionally needs an Evidence with `kind=empty_result`; a Source with `retrieval_status` `error` or `skipped` may stay without Evidence as a record of the failed attempt (its required `reason` still applies).

Not required: that every Evidence of the archive belongs to a question (standalone observations are legitimate) or that every Claim appears in Coverage (Claims used only by the decision are legitimate). Evidence that is relevant but not yet used by a Claim stays listed in the question.

`schema 2.2 coverage.owner_questions[]` typed links must resolve: `linked_unknown_ids` → `unknowns.jsonl.unknown_id`, `linked_decision_question_ids` → `coverage.questions[].question_id`, `linked_option_ids` → `options.json.options[].option_id`, `answer_input_ids` → `brief.json.owner_inputs[].input_id`. `linked_field_ids`, `basis_event_ids` and `blocks_ids` have no typed contract yet and are not checked. Errors name the path plus Q-/C-/E-/S-/U-ID. Schema 2.0 and 2.1 keep their previous behaviour and are not retro-blocked.

### Canonical Unknowns table (schema 2.2)

`report.md` must contain one canonical Unknowns table. It is the first pipe table under a Markdown heading whose text mentions Unknowns (case-insensitive `unknown` or `неизвест`); the section number is irrelevant. The header must contain a column whose name contains `id`, a column whose name contains `вопрос`/`unknown`/`неизвестность`, and a column whose name contains `статус`/`status`; matching tolerates surrounding spaces and `**bold**`, and extra columns are allowed.

Each `unknowns.jsonl` entry must appear in exactly one data row with the same `question` (after removing Markdown emphasis/code marks, collapsing whitespace and case-insensitive comparison — no paraphrase, no stemming) and the same `status` (case-insensitive; the value is still the canonical enum). A duplicated row, a missing row, an unregistered `U-...` ID, or a mismatched question/status is a structural error. An empty registry still requires the heading and header with no data rows. Repeated mentions of a registered `U-...` in ordinary report prose are allowed; an unregistered `U-...` anywhere in `report.md` is an error. The parser does not judge the surrounding prose.

## Manifest

`manifest.json` requires `schema_version`, `validator_version`, `skill_version`, `research_id`, `researcher_id`, `target`, timestamps, `research_status`, `profile`, `support_scope`, `progress`, `pipeline`, `artifacts`. New archives record `validator_version = "2.5.0"` and `skill_version = "1.8.0"` (schema 2.2 traceability closure); historical archives keep their recorded versions.

`progress` is the sole progress truth. `pipeline` is a journal/projection. Before validation run `--refresh-manifest` to record path/SHA-256/size for every file except `manifest.json` and `validation-report.json`.

Timestamps are timezone-aware ISO-8601. `updated_at` cannot precede `created_at`; `progress.updated_at` must lie between them; every source `captured_at` must lie inside that window. If the reconnaissance stage has a known start/finish, captures must also lie inside it. Pipeline stages default to `time_precision=exact`; `approximate` uses known times and `unknown` requires both times to be `null`. Known stage times must be ordered, non-overlapping, and inside the manifest window. Never invent a stage or capture time; record `unknown` with a note instead.

## Validation outcomes

- exit 0: PASS
- exit 1: PARTIAL or BLOCKED
- exit 2: validator/input error

Do not hand-edit SHA-256 values or `validation-report.json`. A stale artifact list is a validation error, not a warning.

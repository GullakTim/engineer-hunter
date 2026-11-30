# Archive schema 2.0 (P2 pilot)

Schema 2.0 is opt-in: `manifest.json.schema_version = "2.0"`. The validator routes it to `scripts/protocol_v2.py`. Legacy schema 1.0 remains read-only under `references/archive-schema.md`.

## Required root files

`README.md`, `brief.json`, `plan.md`, `tool-preflight.json`, `coverage.json`, `sources.jsonl`, `evidence.jsonl`, `claims.jsonl`, `unknowns.jsonl`, `options.json`, `decision.json`, `report.md`, `manifest.json`.

`raw/inputs/` contains immutable owner inputs. `reviews/` contains one JSON review per VERIFIED claim. `brief/revisions/`, `impacts/`, `analysis/`, and `logs/` are optional unless referenced.

## Brief v2

Required top-level fields: `schema_version`, `brief_version`, `research_id`, `created_at`, `updated_at`, `story_raw`, `owner_inputs`, `need_statement`, `target`, `objective`, `fields`, `constraints`, `success_criteria`, `risk`, `thresholds`, `status`.

- `story_raw.input_id` references an owner input.
- `owner_inputs[]` is append-only. Each item has a unique `input_id`, unique raw SHA-256, exact `raw_path`, `bytes`, `verbatim=true`, and either an answer/delegation/risk acceptance/directive or `extraction`.
- Duplicate input IDs or duplicate raw SHA-256 values are rejected.
- D1 delegation must have `scope`, `bounds`, and `owner_input_id`.
- For this pilot `status` is `brief_ready`, `research_ready`, `compare_ready`, or `decision_ready`; all cited source/evidence/claim objects must exist for `research_ready` and above.
- `thresholds.status = "unconfigured"` keeps every value `null`; no inferred financial or risk thresholds.

## Options

`options.json` requires `schema_version`, `research_id`, `currency`, `observed_at`, `options[]`. Each option requires `option_id` (`O-...`), `class`, `label`, `summary`, `status`, `key_claim_ids`, `unknown_ids`, and `cost_model` for active options. Optional `attributes[]` uses `{name, value, unit, status: known|unknown|not_applicable, explanation}`; a `do_nothing` option cannot claim a known numeric performance value.

Active classes: `buy`, `do_nothing`, `repair`, `build`, `adapt`, `process_change`. At least three active options are required, including a genuine `do_nothing` and at least one non-`do_nothing` shortlisted option.

`cost_model`: `currency`, `price_uah`, `upfront_action_cost`, `tco_1y`, `tco_3y`, `tco_completeness`, `tco_components[]`, `tco_assumptions[]`, `tco_basis`, `unknown_cost_ids[]`.

- Every component has `name`, `kind`, `period` (`once` or `per_year`), `basis`, and exactly one of non-negative `amount` or `unknown_id`.
- Each active option must contain **exactly one** component with `kind=purchase`, and that component must have `period=once`. Missing, duplicate, or recurring purchase components are rejected.
- `unknown_cost_ids` and component `unknown_id` values are bidirectional: every declared ID must have a component, every component ID must be declared, and every ID must exist in `unknowns.jsonl`. An unknown component has `amount=null` and contributes nothing to known totals.
- `do_nothing` must have an actual component with an `unknown_id`; listing an ID only in `unknown_cost_ids` is insufficient.
- `tco_completeness` is `complete`, `lower_bound`, or `unknown`. Unknown costs are explicit, never silently folded into zero.
- The validator recomputes 1-year/3-year totals, `price_uah` (once purchase component), and `upfront_action_cost` (all once components); mismatches are rejected.
- If completeness is `unknown`, both totals must be `null`. A `do_nothing` option must use `unknown` with an explicit unknown component unless its full ownership cost and performance are actually measured.

## Decision

`decision.json` requires `schema_version`, `decision_id` (`DEC-...`), `created_at`, `updated_at`, `status`, `mode`, `outcome`, `summary`, `chosen_option_id` or `leading_option_id`, `decision_right`, `action_authority`, `action`, `action_gate`, `conditions[]`, `blocking_unknown_ids[]`, `claim_ids[]`, `residual_risks[]`, `no_action_reason`.

Canonical names only. `selected_option_id` and `unresolved_unknown_ids` are rejected aliases. `FINAL`/`CONDITIONAL` set only `chosen_option_id` (leading must be null) and a decided outcome. `PENDING`/`PRELIMINARY` set only `leading_option_id` (chosen null), `outcome=undecided`, and the matching `no_action_reason`; `INSUFFICIENT`/`BLOCKED` set both to null.

The action object is `{"type": ..., "option_id": "O-...", "currency": "UAH", "upfront_action_cost": N, "description": ...}`. `target` and `upfront_cost` are rejected aliases; `option_id` must match the chosen or leading option and its cost model. A `no_action` action must reference the option that is both an **active** option and class `do_nothing`; an inactive or nonexistent option is rejected.

- `chosen_option_id` needs an explicit D1 owner delegation with `scope=choose_model`. Without it use `leading_option_id`.
- `FINAL` in `mode=action` and `CONDITIONAL` need a chosen option; `FINAL` in `mode=analysis` uses `chosen_option_id=null`, `outcome=inform`, and `action_gate=blocked`. Both need verified/accepted decision claims, no open blocking unknowns, and conditions where applicable.
- A purchase is always `D2`, `action_authority.authority=owner`, `action_gate=requires_owner_decision` in this pilot.
- `PRELIMINARY` can carry a recommendation but must not claim the owner's final action or a chosen option.

## Coverage and questions

`coverage.questions[]` is the research-coverage journal (PASS/PARTIAL/BLOCKED per research question). `coverage.owner_questions[]` is the canonical owner-question journal. At most one owner question may be `waiting`; `manifest.progress.waiting_for_user` must reference it by `question_id`, not duplicate its text. `pending_questions` is derived and must not be stored.

Every source/evidence/claim ID referenced by a coverage question must exist. A PASS question must cite at least one `VERIFIED` or `ACCEPTED` claim.

## Manifest

`manifest.json` requires `schema_version`, `validator_version`, `skill_version`, `research_id`, `researcher_id`, `target`, timestamps, `research_status`, `profile`, `support_scope`, `progress`, `pipeline`, `artifacts`.

`progress` is the sole progress truth. `pipeline` is a journal/projection. Before validation run `--refresh-manifest` to record path/SHA-256/size for every file except `manifest.json` and `validation-report.json`.

Timestamps are timezone-aware ISO-8601. `updated_at` cannot precede `created_at`; `progress.updated_at` must lie between them; every source `captured_at` must lie inside that window. If the reconnaissance stage has a known start/finish, captures must also lie inside it. Pipeline stages default to `time_precision=exact`; `approximate` uses known times and `unknown` requires both times to be `null`. Known stage times must be ordered, non-overlapping, and inside the manifest window. Never invent a stage or capture time; record `unknown` with a note instead.

## Validation outcomes

- exit 0: PASS
- exit 1: PARTIAL or BLOCKED
- exit 2: validator/input error

Do not hand-edit SHA-256 values or `validation-report.json`. A stale artifact list is a validation error, not a warning.

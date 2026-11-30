# EH-LIVE-001-M2 — internal fresh-context review

**Scope:** new claims **C-030, C-031, C-032, C-033** and migrated decision **DEC-001-M2** only. The original `pilots/EH-LIVE-001` archive was read-only and was not edited. The reviewer wrote only the six files under `pilots/EH-LIVE-001-M2/reviews/`; the operator, not the reviewer, updated the M2 data files during integration.

**Reviewer identity:** `reviewer:deepseek-v4.1-flash:m2-fresh-2026-11-30T11:12:35Z`; session `cf1ab972-f776-4bc7-9d63-e79350abfd97`; model `deepai/deepseek-v4.1-flash`; mode `internal_reviewer`; relationship `internal`; execution `fresh_context`.

**Environment:** DeepAI Code / DSH harness; Windows 10 Pro; PowerShell 5.1 and Node.js; new session with no researcher history copied; local archive-only inspection; SHA-256 recomputed with PowerShell `Get-FileHash`; raw HTML parsed locally with JavaScript. No live web fetch, no checkout, no reservation, no purchase, no buyer identity.

> **This is an internal fresh-context review, not external expertise and not a buyer action.** It verifies what the saved artifacts and archive metadata record. It does not prove the live retailer state, delivery, warranty service, noise, consumables cost or long-hair performance.

## Artifact integrity

| Artifact | SHA-256 recomputed | Result |
|---|---|---|
| `raw/availability/2026-11-30T105333Z-citrus-q7-white.html` | `5a27f112f1a09a15d81e80f51e292432906666e6544893732269e29e49a11bde` | match `sources.jsonl` S-006 and manifest |
| `raw/availability/2026-11-30T105333Z-enko-h40.html` | `620a0c4e044ebdc4356de46be76dba76ffc3dc28ccf3351ad55a149ee23b98ed` | match `sources.jsonl` S-007 and manifest |
| `raw/sources/S-001.html` | `91da2a887849b0323cf7bbf164a52415f33946711361fc92cab4025f032a5e01` | match (historical capture) |
| `reviews/C-010.json` | `8783315095c710e703e961ffa028ff8d9080a6d1c42cd80bf90b0f1b8bea7293` | match the original EH-LIVE-001 artifact |

Both current availability files are **exactly 100,000 UTF-16 code units** when read as text: Citrus is 117,395 UTF-8 bytes and Enko is 101,913 bytes. Both end mid-element / mid-CSS, consistent with the stated 100,000-character truncation. A byte-count check alone would be misleading because of Cyrillic UTF-8 content.

**Provenance limit:** the exact `2026-11-30T10:53:33Z` time and `HTTP 200` are **not embedded in either HTML body**. They are recorded in `sources.jsonl` S-006/S-007 and in the filenames as archive metadata. No live re-fetch was performed, so those two facts are accepted from the archive record, not independently reproduced. The bodies prove identity, listed price, schema.org availability and the truncation.

**Manifest status:** the operator regenerated `manifest.json` at `2026-11-30T11:19:12Z` with 38 artifacts, including both raw availability captures, `MIGRATION.md` and `analysis/availability.md`. All data artifacts match their recorded hashes and sizes. The review files finalized after that regeneration still need one final manifest refresh; this is review-artifact bookkeeping, not a missing or altered source. `validation-report.json` now reports `structural_status: PASS`, `errors: []`, `final_gate: PARTIAL` for legitimate reasons: S-005 is stale, C-010/C-031 are partial, and the decision is PRELIMINARY.

## Claim verdicts

| Claim | Verdict | Basis |
|---|---|---|
| **C-030** | **confirm** (identity/price only) | Citrus Product JSON-LD names `Робот-пилосос Roborock Q7 TF+ 1141767 White`; Offer `price 8499`, `priceCurrency UAH`, seller `Цитрус`. Availability is deliberately excluded. `1141767` is a name-level retailer identifier; JSON-LD `sku`/`mpn` is `794399`. |
| **C-031** | **confirm as historical observation only** | Sole support is `reviews/C-010.json`, which records schema.org/OutOfStock at `2026-11-30T09:26:26Z`. No raw body, no preserved HTTP status, no response hash. It remains **PARTIALLY_VERIFIED and must not be upgraded**; it is not a page capture and cannot support current availability or purchase authorization. |
| **C-032** | **confirm with metadata caveat** | Saved Citrus HTML: JSON-LD `OutOfStock`, `8,499` UAH, Q7 TF+ White 1141767; exactly 100,000 code units; hash match. The body does not literally contain `OUT_OF_STOCK` or `Немає в наявності`; E-006 was corrected during review to say so. HTTP 200 and the exact time are S-006 metadata. Listed price, not a checkout price. |
| **C-033** | **confirm with metadata caveat** | Saved Enko HTML: JSON-LD `InStock`, `10,212` UAH, Xiaomi Robot Vacuum H40; exactly 100,000 code units; hash match. HTTP 200 and the exact time are S-007 metadata. InStock is a snapshot, not a reservation or checkout confirmation. The JSON-LD suction value `10 000 Вт` is an evident unit error (Xiaomi declares 10,000 Pa) and is outside the claim. |

### C-030 identity/price
C-030 is the correctly split price/identity component of the old composite C-010. The 8,499 UAH figure is reproduced in both the historical S-001 capture and the current S-006 capture. The current Offer carries `priceValidUntil: 2026-11-30`, so the listed price has no guaranteed validity beyond the capture date. This claim supports **price leadership only**; it does not support availability or a buy action.

### C-031 historical observation
C-031 is honest about its limitation: it says the raw HTML and HTTP status were not preserved. `sources.jsonl` S-005 has `http_status: null`, `artifact_path: reviews/C-010.json`, and (after the operator's 11:14:39Z correction) an explicit `http_status_provenance` saying HTTP 200 exists only in C-010 prose. The C-010 text reports `curl HTTP 200` and 480,513 bytes, but that is a reported observation, not a preserved response. C-031 is confirmed only as a record of what that reviewer observed. It is corroborated in direction by C-032, not independently verified. **Do not upgrade C-031.**

### C-032 / C-033 current saved captures
Both raw bodies parse cleanly as schema.org Product/Offer JSON-LD. Citrus has exactly one `OutOfStock` and zero `InStock` occurrences in the captured slice; Enko has exactly one `InStock` and zero `OutOfStock`. Both bodies end mid-document at exactly 100,000 code units. The expected hashes match. The exact times and HTTP statuses are metadata-only.

## Decision verdict: DEC-001-M2

**Decision: confirm on content and decision logic, with the residual risks preserved.** This is not an unconditional integration approval and not a purchase authorization. The archive's own validator correctly keeps `final_gate: PARTIAL`.

| Check | Result | Finding |
|---|---|---|
| Price leader | pass | `price_leader_option_id=O-001` at 8,499 UAH, the cheapest active buy option. O-001 is `out_of_stock`, `purchase_ready=false` (C-032). Price leadership is not treated as availability. |
| Leading option | pass | `leading_option_id=O-002` at 10,212 UAH, `in_stock`, `purchase_ready=true`. `chosen_option_id=null`; status `PRELIMINARY`; leading is not a final choice. |
| Action target | pass | `action.type=buy`, `option_id=O-002`, 10,212 UAH; `action_gate=requires_owner_decision`; `action_authority=D2 owner`. K-003 forbids silently substituting the OutOfStock Q7. |
| Purchase readiness | pass with caveat | Supported by C-033 plus C-012/C-013; C-033 is now `VERIFIED`. Readiness means availability plus declared mandatory requirements, not noise, consumables, service or checkout. |
| H40 not automatic | pass | The summary says H40 is not an automatic winner; `chosen=null`; PRELIMINARY; K-001 owner approval; K-002 fresh stock/checkout check. No noise or complete-TCO advantage is claimed. |
| Mandatory requirements | pass with caveat | Budget 10,212 <= 12,000; C-013 declares anti-tangle and mop hardware; C-012/C-013 are declarations, not measured long-hair performance in the owner's flat. |
| Unknowns | pass | U-001 (noise), U-002 (consumables/repair) and U-005 (H40 Ukrainian warranty/service) are open and are exactly the decision's `blocking_unknown_ids`; `unknowns.jsonl` now uses `blocking.scope='decision'` for those three. U-003/U-004 stay non-blocking. TCO remains `lower_bound`; no unknown is zeroed. |
| Owner authority | pass | D1 `choose_model` from IN-001; purchase remains D2 owner; action gate requires owner decision. The agent did not convert model choice into purchase authority. |
| TCO honesty | pass | 1y/3y figures equal the list price for O-001/O-002 and are labelled lower bounds; do-nothing TCO is null/unknown, not zero. |
| Noise honesty | pass | 65 dB (Q7, manufacturer/storefront) and 70 dB (H40, retailer) are not like-for-like; no noise advantage is established. |

### Is H40 only preliminary?
**Yes.** H40 is the preliminary purchase-ready leader and the buy-action target, not the chosen option. `chosen_option_id` is null, status is `PRELIMINARY`, and the action is gated on explicit owner approval plus a fresh stock/checkout check. H40 is **not an automatic overall winner**: noise, consumables/repair and Ukrainian service remain material Unknowns; its InStock state is a saved-page snapshot, not a reservation; and no complete TCO or noise advantage is claimed. The correct reading is “only purchase-ready active option on the declared requirements,” not “already chosen.”

## Operator changes during this review

The operator applied the review-driven fixes while the review was in progress: S-005 HTTP-status provenance (11:14:39Z); E-006 page-state wording (11:14:49Z); U-005 for H40 warranty/service; blocking-scope reconciliation; C-030/C-032/C-033 status upgrades to VERIFIED; `manifest.json` regeneration (11:19:12Z); and a validator rerun (structural PASS). These changes improve the archive but mean the review artifacts themselves post-date the last manifest generation. One final manifest refresh after `reviews/DECISION.json` and `reviews/M2-REVIEW.md` is the only remaining bookkeeping item.

## What this review does not prove

- No live re-fetch of Citrus or Enko; the retailer state after `2026-11-30T10:53:33Z` is unknown.
- No checkout, payment, order, reservation or delivery test; InStock is not a reservation.
- No home noise measurement; 65 dB and 70 dB remain non-comparable declarations.
- No consumables, energy, repair or service pricing; the 1y/3y figures remain lower bounds and H40 service terms remain U-005.
- No home long-hair performance test; anti-tangle is a declaration.
- No external expert, laboratory, buyer or independent second retailer source. `independent_source_ids` and `independent_evidence_ids` are empty by design.

## Artifacts

- `reviews/C-030.json` — confirm, identity/price only.
- `reviews/C-031.json` — confirm as historical observation only; remains PARTIALLY_VERIFIED.
- `reviews/C-032.json` — confirm with metadata-only time/HTTP caveat.
- `reviews/C-033.json` — confirm with metadata-only time/HTTP caveat.
- `reviews/DECISION.json` — DEC-001-M2 confirm on content; H40 preliminary, not final; owner gate preserved.
- `reviews/M2-REVIEW.md` — this note.

**Review finished (UTC):** `2026-11-30T11:24:54Z`.

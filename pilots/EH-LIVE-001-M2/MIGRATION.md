# Migration EH-LIVE-001 → EH-LIVE-001-M2

## Provenance

- Source archive: `pilots/EH-LIVE-001` (preserved, not edited).
- Source ZIP: `pilots/EH-LIVE-001.zip`.
- Source ZIP SHA-256: `a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744`.
- Source `decision.json` SHA-256: `888866ccfca5b753de093fe09146e31deaaace7dc64c6163281d8ffc93fc6aac`.
- Source C-010 review artifact SHA-256: `8783315095c710e703e961ffa028ff8d9080a6d1c42cd80bf90b0f1b8bea7293`.
- M2 archive: `pilots/EH-LIVE-001-M2`.
- Original archive ZIP, review artifacts and C-010 remain byte-for-byte unchanged. M2 does not rewrite their timestamps or hashes.

## Defect

`C-010` combined price/identity with availability. The only archived Citrus capture said InStock at 8,499 UAH, while the same-day fresh-context review observed OutOfStock. `decision.json` still used `leading_option_id=O-001` and `action.option_id=O-001`, treating price leadership as purchase readiness.

## Migration

- Kept historical `C-010` and `reviews/C-010.json` unchanged.
- Added `C-030` (Q7 identity/price only), `C-031` (historical OutOfStock observation without a saved raw body), `C-032` (current saved Q7 OutOfStock capture) and `C-033` (current saved H40 InStock capture).
- Added `S-005..S-007` and `E-005..E-007`; exact UTC times, URLs, HTTP status only for S-006/S-007, raw bodies and SHA-256 only where actually saved. No old approximate timestamp or old page hash is reused as a new observation.
- Added `purchase_readiness` to O-001/O-002. O-001 is `out_of_stock`, not purchase-ready; O-002 is `in_stock`, purchase-ready against declared mandatory requirements.
- Added `price_leader_option_id=O-001`; set `leading_option_id=O-002` and `action.option_id=O-002` with 10,212 UAH. `chosen_option_id` stays null; status stays PRELIMINARY; owner D2 remains.
- Added explicit decision review artifact `reviews/DECISION.json`; new claim review artifacts are in `reviews/`.

## Review and corrections

- Fresh-context internal review: `reviewer:deepseek-v4.1-flash:m2-fresh-2026-11-30T11:12:35Z`, session `cf1ab972-f776-4bc7-9d63-e79350abfd97`, `fresh_context`, relationship `internal`; artifacts `reviews/C-030.json`, `reviews/C-031.json`, `reviews/C-032.json`, `reviews/C-033.json`, `reviews/DECISION.json`, `reviews/M2-REVIEW.md`.
- Reviewer confirmed C-030/C-032/C-033 and DEC-001-M2; C-031 remains `PARTIALLY_VERIFIED` as a historical observation with no raw body or HTTP-header artifact. This is internal review, not external expertise or a buyer.
- Applied reviewer corrections: refreshed manifest, registered H40 service Unknown `U-005`, made U-001/U-002 decision-blocking with explicit scope, reconciled S-005 HTTP provenance, corrected E-006 literal page-state wording, and marked confirmed claims `VERIFIED`.
- S-005 keeps `http_status: null`: C-010 prose recorded `curl HTTP 200`, but no header/body artifact exists. C-031 says HTTP status was not preserved in that sense.

## Non-claims

H40 is not declared a noise or TCO winner. The 65/70 dB figures are not comparable, consumables/repair/service remain Unknown, and availability is a page snapshot, not a reservation or checkout confirmation.
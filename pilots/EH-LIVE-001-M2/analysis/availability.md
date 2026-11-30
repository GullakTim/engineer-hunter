# Availability observations (M2)

These observations exist to separate **price/identity** from **availability**. They do not authorize a purchase.

## Current saved captures

| ID | URL | Request start (UTC) | Response complete / captured_at (UTC) | HTTP | Raw artifact | SHA-256 |
|---|---|---|---|---|---|---|
| S-006 / E-006 | https://citrus.ua/roboty-uborshhiki/robot-pilosos-roborock-q7-tfplus-white-794399.html | 2026-11-30T10:53:32Z | 2026-11-30T10:53:33Z | 200 | `raw/availability/2026-11-30T105333Z-citrus-q7-white.html` | `5a27f112f1a09a15d81e80f51e292432906666e6544893732269e29e49a11bde` |
| S-007 / E-007 | https://enko.ua/p/robot-pilosos-xiaomi-robot-vacuum-h40 | 2026-11-30T10:53:33Z | 2026-11-30T10:53:33Z | 200 | `raw/availability/2026-11-30T105333Z-enko-h40.html` | `620a0c4e044ebdc4356de46be76dba76ffc3dc28ccf3351ad55a149ee23b98ed` |

Both bodies were saved by the harness `web_fetch`; each was truncated at 100,000 characters. `captured_at` is the response-completion time, not the request start. The bodies are evidence of what those pages returned at that moment; they are not reservations, checkout confirmations or proof of delivery.

Observed values:

- **Citrus Q7 TF+ White 1141767:** `schema.org/OutOfStock`; listed price 8,499 UAH. The truncated body contains the JSON-LD value but not the literal UI strings `OUT_OF_STOCK` / «Немає в наявності».
- **Enko Xiaomi H40:** `schema.org/InStock`; listed price 10,212 UAH; page description says В наявності.

## Historical observation

| ID | Time (UTC) | Result | Evidence |
|---|---|---|---|
| S-005 / E-005 | 2026-11-30T09:26:26Z | Citrus same URL returned `schema.org/OutOfStock` for Q7 TF+ White | `reviews/C-010.json` only; no raw HTML or archived HTTP header/body. C-010 prose records `curl HTTP 200`, but S-005 keeps `http_status=null`. |

The original `C-010` review artifact also records black 1141768 as OutOfStock at 2026-11-30T09:30:40Z. The reviewer did not save a raw body or status, so `C-031` is `PARTIALLY_VERIFIED`; it is not presented as a reproducible capture. Its timestamp and the S-005 artifact SHA are preserved.

## Why the old InStock capture is not current evidence

E-001/S-001 (Citrus, `captured_at=2026-11-30T07:58:34Z`, `captured_at_precision=approximate`) said InStock at 8,499 UAH. That observation is historical and conflicted with later observations. It is retained for provenance and for the price/identity claim C-030, but it is not used as current availability. No old approximate time or old raw-page hash was copied into C-032/E-006.

## Decision use

- O-001 is `price_leader_option_id` because its listed 8,499 UAH is the lowest active buy price.
- O-001 is not purchase-ready because its current saved availability is `out_of_stock`; therefore it cannot be `leading_option_id`, `chosen_option_id`, or the target of a `buy` action.
- O-002 is `purchase_ready=true` because its current saved availability is `in_stock` and the declared specs pass the mandatory brief. That does not prove noise, consumables, repair, checkout or H40-specific Ukrainian warranty/service (U-005).

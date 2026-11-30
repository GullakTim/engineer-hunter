# EH-LIVE-001-M2 — availability-aware migration

This is the **M2 migration** of `EH-LIVE-001`, not a new live run and not a purchase. The original archive, ZIP, `validation-report.json` and review artifacts remain unchanged. M2 records the original ZIP SHA-256 and the historical C-010 status in `MIGRATION.md` and `manifest.json`.

Contract schema **2.1** separates:

- technical suitability (`mandatory_requirements`),
- price leadership (`price_leader_option_id`),
- actual availability (`purchase_readiness.availability` and claim),
- purchase readiness (`purchase_ready`), and
- the preliminary recommendation (`leading_option_id`, action).

Current result: O-001 Q7 TF+ is the price leader at 8,499 UAH but OutOfStock in the 2026-11-30T10:53:33Z saved capture. O-002 Xiaomi H40 is InStock at 10,212 UAH and is the only purchase-ready option, so it is the preliminary leader. It is not an automatic winner: noise, consumables and repair remain Unknown (U-001/U-002), and H40-specific Ukrainian warranty/service is a separate open Unknown (U-005). Status `PRELIMINARY`; owner D2 approval and a fresh checkout/stock check are required. No order, payment or checkout was performed.

Raw current availability captures are in `raw/availability/`; exact metadata is in `sources.jsonl` and `analysis/availability.md`. S-005 is a reviewer artifact only (no raw body). Historical S-001..S-004 timestamps are not rewritten.

A fresh-context internal reviewer confirmed C-030/C-032/C-033 and DEC-001-M2; C-031 remains a historical, partially verified observation. The review artifacts are `reviews/C-030.json`, `reviews/C-031.json`, `reviews/C-032.json`, `reviews/C-033.json`, `reviews/DECISION.json` and `reviews/M2-REVIEW.md`. This is not external expertise and not a buyer.

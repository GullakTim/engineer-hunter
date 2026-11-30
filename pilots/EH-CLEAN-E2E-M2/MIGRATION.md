# Migration record

- Source archive: `EH-CLEAN-E2E` (left untouched)
- Migrated archive: `EH-CLEAN-E2E-M2`
- Source ZIP SHA-256: `ff4555800de61ac389147ac7266327e0a426a926b1780335593186615eed3592`
- Migration version: 2.1.0
- Changed: research_id; preliminary chosen_option_id -> leading_option_id and chosen_option_id=null; outcome=undecided; no_action_reason=preliminary; canonical action option_id/upfront_action_cost; TCO component kind/period labels, tco_completeness, recomputed TCO; every declared unknown materialized as an explicit unpriced component so unknown IDs cannot exist only in the array; do_nothing totals replaced by an explicit unknown; comparison/TCO/report wording for do_nothing.
- Unchanged: raw captures, source/evidence/claim records, prices, product identity, and the substantive recommendation.
- This is a migrated copy, not the original archive. The original remains the historical record.

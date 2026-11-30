# Migration record

- Source archive: `EH-PILOT-001` (left untouched)
- Migrated archive: `EH-PILOT-001-M2`
- Source ZIP SHA-256: `67df35a667db6db1cb0c0885251c3bb82ef3eb90e95802481258e075dba73bb9`
- Migration version: 2.1.0
- Changed: research_id; preliminary chosen_option_id -> leading_option_id and chosen_option_id=null; outcome=undecided; no_action_reason=preliminary; canonical action option_id/upfront_action_cost; TCO component kind/period labels, tco_completeness, recomputed TCO; every declared unknown materialized as an explicit unpriced component so unknown IDs cannot exist only in the array; do_nothing totals replaced by an explicit unknown; comparison/TCO/report wording for do_nothing.
- Unchanged: raw captures, source/evidence/claim records, prices, product identity, and the substantive recommendation.
- This is a migrated copy, not the original archive. The original remains the historical record.

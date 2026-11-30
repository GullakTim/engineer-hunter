# EH-CLEAN-E2E — robot vacuum for a 60 m² flat with a cat

Schema 2.0 P2 pilot archive. Research date: 2026-11-29 (Europe/Kyiv).

## Status

- Research gate: **PARTIAL**.
- Decision: **DEC-001**, status **PRELIMINARY**, action gate **requires_owner_decision**.
- Leading option: **O-001** Roborock Q7 TF+ White at 8,499 UAH (Citrus promo, dated to 2026-11-30).
- No purchase, order, payment or permission is claimed. Purchase remains D2 with the owner.

## What is here

| Path | Purpose |
|---|---|
| `brief.json` | Brief v2, owner input and D1 delegation. |
| `plan.md` | Research question, method, decision rules and stop conditions. |
| `tool-preflight.json` | Verified and unavailable capabilities. |
| `sources.jsonl` | 19 sources with raw paths and SHA-256. |
| `evidence.jsonl` | Extracted offers, specifications and review observations. |
| `claims.jsonl` | Claims, statuses, links and TCO inferences. |
| `unknowns.jsonl` | Open quietness, stock, repair, noise-conflict, pet-hair and price unknowns. |
| `options.json` | O-001 Q7, O-002 H40, O-003 do_nothing with 1y/3y TCO. |
| `decision.json` | PRELIMINARY recommendation, conditions and residual risks. |
| `coverage.json` | Coverage questions; Q-001 PASS, Q-002..Q-005 PARTIAL. |
| `report.md` | Owner-facing Russian report. |
| `raw/inputs/IN-001.txt` | Verbatim owner brief. |
| `raw/sources/S-*.html` | Raw captures (Rozetka truncated at 100,000 characters). |

## Validate

From the repository root:

```powershell
python skills/engineer-hunter/scripts/validate_research.py --refresh-manifest pilots/EH-CLEAN-E2E-M2
```

The validator writes `validation-report.json`. Do not hand-edit hashes, the manifest artifact list or the validation report.

## Known limitations

- All decision-relevant external claims are **PARTIALLY_VERIFIED**; no fresh-context or subagent review was authorized.
- No independently measured quiet-mode dB exists in the archive; Q7's 65 dB is a manufacturer maximum.
- H40 retailer noise figures conflict (50-70 dB); Xiaomi's official page is silent.
- Rozetka captures are truncated; only the retained JSON-LD and price block were used.
- TCO excludes electricity and out-of-warranty repair and is not inflation-adjusted.
- The 8,499 UAH promo and stock are not reserved and may change after 2026-11-30.

## Provenance and limits of this run

This archive was produced by delegated task `3185d2dd-6254-47bf-81d8-e81d02b2ea4f` and independently re-validated by the parent session. It is a protocol-control run, not the canonical `EH-PILOT-001` archive. Its terminal summary is saved in `logs/delegated-run-summary.md`; a separate clean first-turn transcript is in `../EH-PILOT-001/logs/clean-session-entry.md`. No fresh-context review was performed, so no claim is `VERIFIED`.

# EH-LIVE-001 — post-fix live P2 run

| Field | Value |
|---|---|
| Research ID | `EH-LIVE-001` |
| Date | 2026-11-30, Europe/Kyiv (UTC+2) |
| Task | Operator-provided P2 brief: robot vacuum for 48 m², laminate/tile, long hair, budget 12,000 UAH, anti-tangle and mopping |
| Model / provider | `deepseek-v4.1-flash` / DeepAI Code, DeepSeek Harness |
| Environment | Windows 11, Python 3.12.8, PowerShell; harness `web_fetch` only for pages |
| Captured sources | Citrus Q7 TF+ offer; Roborock Q7 TF+ product page; Enko H40 offer; Xiaomi H40 specifications |
| Archive | `pilots/EH-LIVE-001/`; ZIP SHA-256 `a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744` |
| Validation | `PARTIAL`, structural `PASS`, errors `[]`, decision `PRELIMINARY`, gate `requires_owner_decision` |
| Purchase | Not attempted; D2 remains with the owner |
| Independent review | Internal fresh-context review by `deepai/qwen-3.8-flash` (session `01a22bc4-aac5-752b-a94d-579aed37dc09`); six artifacts under `reviews/`. C-011/C-012/C-013/C-020/C-021 confirmed; C-010 rejected as written because Citrus returned OutOfStock. This is not an external expert, buyer or checkout. |

**Correction revision:** `pilots/EH-LIVE-001-M2/` separates Q7 identity/price from availability, keeps Q7 as `price_leader_option_id`, and moves `leading_option_id`/`action` to H40 only as a purchase-ready preliminary leader. The original archive and this analysis remain historical; see `pilots/EH-LIVE-001-M2/MIGRATION.md`.

The brief is an operator-provided live exercise, not a verified real buyer or an authorized purchase. The archive preserves the request, 4 source captures, 4 evidence records, 8 claims, 4 unknowns, 3 options, decision, report, tool preflight, run metadata and six reviewer artifacts. Raw HTML was truncated at 100,000 characters by the harness; this is recorded in the archive. Citrus showed OutOfStock for Q7 TF+ on the same-day re-fetch, so O-001 is a listed-price lead, not a current purchase; H40 at 10,212 UAH is the verified InStock alternative.

```powershell
python skills/engineer-hunter/scripts/validate_research.py pilots/EH-LIVE-001
# exit 1; final_gate=PARTIAL; structural_status=PASS; errors=[]
```

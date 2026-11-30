# EH-LIVE-001 — post-fix live P2 run

| Field | Value |
|---|---|
| Research ID | `EH-LIVE-001` |
| Date | 2026-11-30, Europe/Kyiv (UTC+2) |
| Task | Operator-provided P2 brief: robot vacuum for 48 m², laminate/tile, long hair, budget 12,000 UAH, anti-tangle and mopping |
| Model / provider | `deepseek-v4.1-flash` / DeepAI Code, DeepSeek Harness |
| Environment | Windows 11, Python 3.12.8, PowerShell; harness `web_fetch` only for pages |
| Captured sources | Citrus Q7 TF+ offer; Roborock Q7 TF+ product page; Enko H40 offer; Xiaomi H40 specifications |
| Archive | `pilots/EH-LIVE-001/`; ZIP SHA-256 `4f07b91aef1e3544be7f6d42a6e826db4a7229f3b11da273868dfa7806b9b41c` |
| Validation | `PARTIAL`, structural `PASS`, errors `[]`, decision `PRELIMINARY`, gate `requires_owner_decision` |
| Purchase | Not attempted; D2 remains with the owner |
| Independent review | None; no fresh-context reviewer was available and none was simulated |

The brief is an operator-provided live exercise, not a verified real buyer or an authorized purchase. The archive preserves the request, 4 source captures, 4 evidence records, 8 claims, 4 unknowns, 3 options, decision, report, tool preflight and run metadata. Raw HTML was truncated at 100,000 characters by the harness; this is recorded in the archive.

```powershell
python skills/engineer-hunter/scripts/validate_research.py pilots/EH-LIVE-001
# exit 1; final_gate=PARTIAL; structural_status=PASS; errors=[]
```

# Live run metadata

- Run ID: EH-LIVE-001
- Date: 2026-11-30, Europe/Kyiv (UTC+2); brief receipt time was not preserved and is marked approximate at archive build.
- Model: deepseek-v4.1-flash
- Provider/runtime: DeepAI Code / DeepSeek Harness
- Task: operator-provided P2 consumer selection; no real buyer identity or payment data.
- Tools: web_fetch, file reads/writes, Python 3.12.8, PowerShell.
- Review: one internal fresh-context review by Qwen 3.8 Flash (`reviewer:qwen-3.8-flash:fresh-2026-11-30T09:23:58Z`), separate session, no researcher history copied. Artifacts: `reviews/C-010.json` … `reviews/C-021.json` and `reviews/README.md`.
- Review outcome: C-011/C-012/C-013/C-020/C-021 confirmed; C-010 rejected as written because a same-day live re-fetch of Citrus returned OutOfStock. This is not an external expert review or a buyer order.
- Purchase: not attempted.
- Limits: HTML responses truncated at 100000 characters; no JavaScript-rendered checkout; no home noise measurement; no consumable price capture; reviewer checked six decision claims only, not a full Skill run.

# Provenance and archive checks

## 1. Historical EH-LIVE-001-M2 check (Stage 1)

The limited inconsistency around `reviews/DECISION.json` and `reviews/M2-REVIEW.md` was checked in the repository at commit `34920ed4c989e28a27208981ba11ba77d5097583`. Both files already matched the manifest:

| File | Actual SHA-256 | Manifest SHA-256 | Size |
|---|---|---|---:|
| `pilots/EH-LIVE-001-M2/reviews/DECISION.json` | `902192397ab966bb5ad649f862b3fd781e4b44237d92cafe9c592da61519544a` | same | 11,651 B |
| `pilots/EH-LIVE-001-M2/reviews/M2-REVIEW.md` | `357252ccf628092b87b44e40fc733890a4e5c4557e1fe8cbaea7c475f0606028` | same | 11,056 B |

The archive directory had 40 files; the ZIP had 40 entries; every ZIP-vs-disk hash matched. The existing ZIP SHA-256 was `487c43ec00b88fd94fc0be20f6fddbd1f9cc0863d415a48581da1ce678f316a9`, and its `.sha256` sidecar matched. **No rebuild was needed and no historical file was rewritten.** The original `pilots/EH-LIVE-001/` remains untouched: ZIP `a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744`; `DECISION.json` `888866ccfca5b753de093fe09146e31deaaace7dc64c6163281d8ffc93fc6aac`; C-010 review `8783315095c710e703e961ffa028ff8d9080a6d1c42cd80bf90b0f1b8bea7293`.

This verifies archive integrity, not the engineering conclusions of M2. The M2 semantic result is historical and is not promoted to current evidence here.

## 2. Capture policy for EH-LIVE-002

- Every source has a UTC `captured_at`, original locator, SHA-256, size, access method and coverage in [sources.jsonl](../sources.jsonl).
- Raw artifacts are in `raw/sources/`. HTML is retained as served; README is raw Markdown; two vendor PDFs were **not stored as byte-identical PDFs**. They were captured as text extracted through `r.jina.ai` because direct download was blocked in this environment. That is a documented limitation, not a claim that the PDF bytes were preserved.
- The u-blox and Semtech captures are truncated at 100,000/100,380 bytes. Only text present in the capture was used. Locators point to section headings/tables visible in the extracted text.
- The Tractive help page returned HTTP 403 (Cloudflare challenge) when fetched directly. The stored artifact is a text extraction through `r.jina.ai`; it is a manufacturer page, not an independent test.
- No source is treated as a measurement of a built device. Manufacturer/project statements are labeled in `claims.jsonl` as `reported`, not `measured`.

## 3. Historical vs current

| Item | Status | Use in this archive |
|---|---|---|
| README §9 case (cat, 1–3 km, returns after a day) | Historical project record, not owner-verbatim | Scope/context only; does not prove the cat's behavior |
| EH-LIVE-001 ZIP metrics | Historical | Provenance/limits only; not current evidence |
| 6000 UAH, old models/prices | Historical second-agent material, not owner-verbatim | **Not used** as a current fact or price |
| Updated market pass mentioned in README §9.3 | Reported, updated ZIP not attached | **Not used** for prices/models |
| Datasheets/network docs | Current captured documents, but vendor/regulatory examples | Technical claims with explicit locators |
| Prior portfolio archives | Read-only, hashed | Prior art/context only; no reused conclusion |

## 4. Claim review

Every `VERIFIED` claim has a fresh-context internal review JSON in `reviews/`. The reviewer ID differs from the researcher ID; `execution_mode=fresh_context`. The review checks the source was reopened, the locator matches, the quote/numbers preserve units, scope is limited, and counter-evidence was searched. This is an **internal** review, not an external audit or a physical measurement. The narrative [reviews/ENGINEERING-REVIEW.md](../reviews/ENGINEERING-REVIEW.md) records what the reviewer could and could not verify.

## 5. Known provenance gaps

- No owner-verbatim transcript: the input is a marked agent summary (`brief.owner_inputs.IN-001.verbatim=false`).
- No original PDF bytes for two datasheets.
- No archived updated market pass, no price evidence, no current supplier quote.
- No country-specific regulatory opinion; the EU example is illustrative only.
- No physical device, teardown, photo or measurement.


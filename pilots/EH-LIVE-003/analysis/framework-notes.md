# Framework notes (validator 2.3.1, skill 1.6.1)

## What worked

- Source/evidence/claim separation made every price traceable.
- Item-level procurement plus purchase_readiness prevented a full-build "ready" claim without a case.
- The refresh-manifest command hashes every file, including raw inputs and reviews, so silent edits are caught.
- Arithmetic checks forced the two-speaker correction and kept option totals consistent.
- Unknowns are first-class; PRELIMINARY status is honest.

## Defects / gaps observed

1. **Stage model mismatch.** SKILL.md describes 12 stages, manifest.pipeline has 9, and progress.completed_steps accepts only S0-S6 (STAGES = set(REQUIRED_STEPS)). Archive/report cannot be recorded as completed steps. The archive uses stage=S6, remaining_steps=[] as the least-bad workaround.
2. **Review independence is self-declared.** execution_mode=fresh_context is not verifiable. A same-agent second pass passes the validator. This is a material weakness for E2 decision claims.
3. **Review checks are untyped.** checks only has to be a dict; no mandatory keys or value semantics. numbers_units_rechecked=true can be asserted without a numeric check.
4. **No BOM quantity/dependency lint.** The first pass undercounted speakers (1 instead of 2) and still summed cleanly. No rule enforces stereo pairs, button spares, or one CS per device.
5. **purchase_ready is not build_ready.** O-001 is purchase-ready although the sketch is unavailable and the firmware port is unknown. The name invites over-reading.
6. **Procurement schema is heavy and substitution-blind.** 15 fields per line, no structured substitution object; display compatibility lives in notes/Markdown.
7. **Blocked owner file has no first-class path.** Cloud Mail is recorded as an error source plus U-001; there is no "request the file and pause" workflow.
8. **Timeline rigidity.** Stage times must be inside created/updated, non-overlapping, and source captures inside reconnaissance. Retrospective archive assembly encourages invented precision.
9. **Two-pass manifest friction.** Report changes after refresh require another refresh; easy to forget.
10. **attributes is numeric-only.** Qualitative hardware attributes cannot be represented; options had to drop them.
11. **No claim-evidence arithmetic check.** C-029's total is not automatically compared with the offer evidence. A 279 UAH error can be marked VERIFIED.
12. **Version drift.** Template EH-LIVE-002 uses validator 2.3.0/skill 1.6.0; actual is 2.3.1/1.6.1. No migration warning.
13. **priceValidUntil ignored.** The Prom offer has a validity date, but freshness is a generic 168 h.
14. **Three active options are mandatory.** Artificial for single-path builds; do_nothing is genuine here, but not always.
15. **No mechanical/case helper.** STL, mass, fasteners, thermal and panel cutouts are prose only.

## Recommended changes

- Unify stage IDs; add S7/S8 to progress or separate research from archive.
- Add a review schema with required checks and numeric evidence recheck.
- Add build_ready beside purchase_ready.
- Add BOM quantity/dependency rules and a substitution object.
- Add an owner-file request state.
- Auto-generate timestamps and manifest drafts.
- Add qualitative attributes/compatibility fields.
- Use a genuinely independent reviewer for E2 decision claims.

# Plan — EH-LIVE-002

## Scope

Explain the engineering of a GNSS/LoRa/cellular cat tracker; compare architecture families on technical grounds; preserve provenance; produce a testable prototype plan. Do not rank purchases or authorize action.

## Questions

1. What exactly is imported from the historical case, and what is owner-verbatim?
2. Which architecture families exist beyond the named GPS/LoRa/GSM concept?
3. Which subsystems and interfaces must be designed?
4. What signal, data and energy flows cross those interfaces?
5. What do the captured datasheets and network rules imply for link budget and autonomy?
6. Which technical prior art and commercial devices are relevant, without becoming a market-price comparison?
7. What can be built and measured first, and what would falsify the design?
8. What prior portfolio material exists, and can any of it be reused as current evidence?

## Method

1. Fix scope and the R2/E2 boundary.
2. Capture sources with UTC timestamps, hashes and extraction policy.
3. Normalize Evidence and Claims; mark historical/project/vendor statements as such.
4. Calculate only with explicit inputs; leave missing inputs as Unknowns.
5. Separate technical prior art from commercial devices.
6. Write the architecture, subsystem, BOM, calculation and experiment documents.
7. Run the standard validator, refresh the manifest through the standard mechanism, then run a fresh-context internal review.
8. Record the remaining limits; do not claim a prototype or field result.

## Acceptance

- `validate_research.py` returns PASS or PARTIAL (not BLOCKED) with no structural errors.
- Every manifest artifact hash matches; every source artifact hash matches.
- `decision.mode=analysis` with no chosen/leading option and `action_gate=blocked`.
- Claims, Evidence, Unknowns and coverage links resolve.
- Report states PRELIMINARY/PARTIAL and exactly one next step.


# Independent engineering review — EH-LIVE-002

Reviewer: `reviewer.eh-live-002` (independent role, fresh context).  
Reviewed: 2026-11-30.  
Scope: engineering understanding, architecture coverage, separation of technical analysis from market comparison, and whether missing physical evidence is masked.

## Verdict

**PARTIAL / PRELIMINARY — confirms the analysis as an explanation, not as a validated design or a purchase basis.** The archive correctly refuses to choose an option: it has no measured mass, autonomy, range or current price. The decision's `action_gate=blocked` and empty `options.json` are appropriate, not an evasion.

## What holds up

1. **Architecture breadth.** The analysis distinguishes GNSS+cellular, GNSS+LoRa (raw and LoRaWAN), BLE/UWB/Find My, hybrid, store-and-forward and RF homing. That is materially better than treating “GPS/LoRa/GSM” as one thing.
2. **Flows.** Signal, data and energy are separated. The report explicitly says RF range is not GPS range and TX current is not average current; the SVG encodes the distinction.
3. **Explicit assumptions.** FSPL, EIRP, sensitivity, 13 dB allowance, 1000 mAh, 27 mA/30 s, 120 mA/1 s and 0.05 mA sleep are all stated. The 50 dB margin is labeled free-space, not field range.
4. **Duty cycle.** The analysis correctly treats 1% regulation and TTN's 30 s/day as different constraints, and does not let a private gateway erase regulation.
5. **Provenance.** Historical README claims, project self-reports, vendor datasheets, calculations and hypotheses are separated. The old 6000 UAH material is not attributed to the owner.
6. **No fake market comparison.** `options.json` is empty with a reason; no do_nothing, no invented price, no BOM total. Commercial devices (Tractive, Find My) are context, not a substitute for engineering.

## What is weak or missing

1. **No physical evidence.** There is no bench current trace, no GNSS fix yield, no VSWR, no range/PDR test, no mass, no thermal test, no collar trial. The report says so; this is the main reason the verdict is PARTIAL.
2. **Link budget is optimistic.** −148 dBm is a best-case datasheet sensitivity, 0 dBi antennas and a fixed 13 dB allowance are assumptions. The actual body/enclosure/height loss could invalidate the 3 km expectation. The report says this, but a reader could still anchor on the 50 dB number; the next step must measure it.
3. **No cellular energy.** BG95 is described, but no average TX/attach current or airtime exists. The analysis correctly does not compute cellular autonomy; this remains a gap for family A.
4. **No price/availability.** The BOM is technical only. That is honest, but it means practical value cannot be compared on cost; U-007 is open.
5. **Source quality.** Two datasheets are text extracts, not byte-identical PDFs; S-004 is truncated; S-003/S-011 are truncated HTML. The used passages are present, but revision-level verification is incomplete.
6. **No regulatory determination.** EU868/TTN is an example, not a Ukraine-specific opinion; national band, EIRP, duty cycle, SAR and privacy remain U-008.
7. **No teardown/patent search.** Prior art is limited to two open projects and vendor docs. That is enough for an engineering primer, not for freedom-to-operate or a product claim.
8. **Mass/comfort is a hard gate, not a detail.** The analysis flags U-003 and breakaway, but cannot say whether the device is wearable. The report does not pretend otherwise.

## Missed architectures?

No material omission among the families needed for this case: the review confirms the named GPS/LoRa/GSM idea is decomposed, and the alternatives (store-and-forward, RF homing, BLE/UWB, hybrid, cellular) are present. Two wide-area alternatives were **not assessed**: LoRaWAN TDOA/geolocation and satellite tags. They are noted in the report as out of scope, not as validated options. RFID/acoustic approaches are also not assessed. This is a coverage gap, not a hidden claim.

## Was technical analysis replaced by market comparison?

**No.** There is no price ranking and no chosen product. The commercial material is used only to illustrate battery/usage and network scale; the engineering sections stand on datasheets, network rules and explicit calculations. If anything, the analysis is *less* commercial than the historical case, which is appropriate for `P2_ENGINEERING_ANALYSIS`.

## Is PARTIAL/PRELIMINARY masked?

No. The report, decision and this review all state it. The risk is the reverse: a reader may over-read the neat tables as measured results. The report should keep the “scenario, not measurement” labels next to every numeric table; it currently does.

## Required follow-up before any action

1. E1 bench: measured current profile and GNSS fix yield.
2. E2 RF: conducted power, antenna, body-loss proxy, PDR at 100 m/500 m/1 km/3 km.
3. E3 collar: mass, fit, breakaway, thermal; owner/vet acceptance.
4. Price/availability research only after architecture and mass are frozen.

Until then, `PRELIMINARY` and `action_gate=blocked` are the correct states. The reviewer does **not** confirm a purchase, a build for field use, or a claim of universal engineering-domain support.

## Reviewer limitations

This is an internal fresh-context review, not an external human audit or a measurement. The reviewer reopened the captured artifacts and recomputed the main numbers, but cannot verify the untruncated PDFs, the live web pages at review time, or any physical behavior.

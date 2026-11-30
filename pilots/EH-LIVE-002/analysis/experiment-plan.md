# Experiment and prototype plan

Status: **planned, not executed**. No measurement exists. All pass/fail numbers below are proposed test criteria; the owner/competent reviewer must confirm them before they become requirements.

## E0. Freeze the question and the safety boundary

- Confirm with the owner: live recovery vs record-on-return; acceptable mass/volume; breakaway/comfort requirements; region/band; data/privacy rules.
- Set a hard rule: no unsupervised cat field trial until mass, attachment and breakaway are accepted by the owner and a competent person.
- Freeze a single architecture for the first bench build (recommended first: GNSS + LoRa point-to-point, no cellular, so energy and RF are measurable without a service plan).

**Exit:** written requirement set; U-001/U-003/U-007/U-008 either answered or explicitly accepted as Unknown.

## E1. Bench electrical and GNSS test

Build: GNSS module + MCU + LoRa radio + protected 1S LiPo + instrumentation header. No enclosure first; antennas connected with known cables.

Instruments: adjustable supply or battery simulator, current probe/data logger (µA to A), oscilloscope, USB/UART logger, temperature sensor, RF power meter/attenuator (if available).

Procedure:

1. Measure sleep current for 30 min; record every rail.
2. Measure cold start: 10 trials outdoors with clear sky; record TTFF, fix quality, acquisition charge (mAs), inrush peak.
3. Measure hot start after 30 min off; repeat 10 times.
4. Measure 30 min continuous tracking current; compare with the 25 mW/7.5 mA/27 mA datasheet values.
5. Measure a full fix+TX cycle at 60 s, 300 s and 3600 s intervals; integrate charge per cycle.
6. Brown-out test: simulate battery sag during TX; verify safe reset and no corrupted flash.

**Proposed pass criteria:** no rail collapse during 100 mA GNSS inrush or TX burst; measured cycle charge within ±20% of the model; cold-start yield ≥8/10 outdoors. These are proposed, not owner requirements.

## E2. RF link and body-loss test

Use a legal test mode: EU868 example EIRP ≤ +16 dBm, duty cycle within the applicable rule, or conducted tests with attenuators. Do not radiate continuously.

Procedure:

1. Conducted TX power and harmonic check with attenuator/power meter.
2. Antenna VSWR/resonance check; document mounting in the enclosure.
3. Range points at 100 m, 500 m, 1 km and 3 km (line-of-sight and a cluttered path), gateway antenna at 1.5 m and, if possible, 5 m. Record GPS coordinates, RSSI, SNR, packet delivery ratio (PDR) and retries.
4. Body-loss proxy: place the tracker against a 1–2 L water bag or an appropriate phantom; repeat at 1 m and 100 m. This is a proxy, not a cat measurement.
5. Repeat each point 3 times, 30 packets per repeat; log time, weather, foliage and antenna orientation.

**Proposed pass criteria:** ≥90% PDR at 1 km line-of-sight with the chosen SF/airtime; a documented body-loss delta; no thermal or brown-out fault. These are proposed; a 3 km requirement is not proven by a 1 km test.

## E3. Collar, mass and breakaway

Procedure:

1. Weigh the complete tracker and measure volume; compare with the owner-defined limit (U-003).
2. Fit to a collar; check sharp edges, fur pinching, charging access and antenna orientation.
3. Controlled pull test with a force gauge; document the release/breakaway behavior. Do not use a rigid non-breakaway mount.
4. Supervised wear only; observe gait, scratching, attempts to remove. Stop on any sign of distress.
5. Thermal check at skin-contact surfaces during TX; document; obtain owner/vet acceptance.

**Pass:** owner/vet accepts fit, mass and release behavior; no skin/thermal concern. No numeric comfort threshold is asserted without that acceptance.

## E4. Endurance and environment

- Run 5-min and 1-hour profiles for at least 7 days at room temperature; integrate actual charge; compare with E1.
- Repeat a shorter profile at low/high ambient temperature (within the pack's ratings); document capacity/voltage behavior.
- Water/dust test only after the enclosure is designed for it; do not infer IP rating from a splash test.
- Cycle the pack 20 times; check capacity fade and protection behavior.

**Pass:** measured Wh/day and derating documented; no protection fault; owner accepts maintenance/charging burden.

## E5. Data path and failure injection

- Gateway/receiver logs: duplicate, late, out-of-order and lost packets; map correctness.
- Pull the antenna, disconnect the gateway, fill storage, drain the battery; verify safe state and recovery.
- Cellular variant (if chosen): SIM absent, roaming denied, network attach failure, server timeout; measure attach energy separately.
- Privacy: who can see location, retention, sharing, device revocation.

**Pass:** deterministic failure behavior, no silent data corruption, documented privacy/retention.

## Order and stop rules

1. E0 requirements → 2. E1 bench → 3. E2 RF → 4. E3 collar → 5. E4 endurance → 6. E5 data.

Stop before E3 if mass/breakaway is unresolved. Stop before any unsupervised field use if the owner/vet has not accepted the mount and if RF exposure/duty cycle is not compliant. Do not buy a full batch before E1/E2.


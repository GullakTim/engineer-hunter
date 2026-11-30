# Calculations with explicit inputs

These are **scenario calculations**, not measurements. Every assumed input is marked. A result is only as good as the input; where an input is missing, the result is left unknown.

## 1. Free-space path loss at 868 MHz

Formula:

`FSPL(dB) = 20·log10(d_km) + 20·log10(f_MHz) + 32.44778`

| Distance | FSPL at 868 MHz |
|---:|---:|
| 1 km | 91.22 dB |
| 3 km | 100.76 dB |
| 5 km | 105.20 dB |
| 10 km | 111.22 dB |
| 15 km | 114.74 dB |

This is free-space loss only. It does not include terrain, buildings, vegetation, body absorption, antenna detuning, cable loss or multipath.

## 2. Link budget (EU868 example)

Inputs:

- EIRP = **+16 dBm** (40 mW), the TTN EU868 maximum example [S-008].  
- Receiver sensitivity = **-148 dBm**, SX1276 datasheet best-case LoRa figure [S-004].  
- Combined implementation/fade/body allowance = **13 dB** (assumption: 10 dB fade + 3 dB body/enclosure).  
- Antenna gains = **0 dBi** each (assumption); cable/matching loss included in the 13 dB.  

Maximum allowed path loss:

`16 - (-148) - 13 = 151 dB`

| Distance | FSPL | Margin vs 151 dB |
|---:|---:|---:|
| 1 km | 91.22 dB | 59.78 dB |
| 3 km | 100.76 dB | 50.24 dB |
| 5 km | 105.20 dB | 45.80 dB |
| 10 km | 111.22 dB | 39.78 dB |
| 15 km | 114.74 dB | 36.26 dB |

Interpretation: at the best-case datasheet sensitivity, free-space loss is not the limiting factor at 1–3 km. The real limit is likely body/antenna loss, gateway height, clutter and the duty cycle, not the headline 168 dB. A 50 dB calculated margin must **not** be read as a measured 3 km range.

Important: SX1276's **+20 dBm** is conducted PA output [S-004]. With a 0 dBi antenna that would be +20 dBm EIRP, above the EU +16 dBm example [S-008]. The design must reduce PA power, use a lower-gain setting, or account for actual antenna gain and local rules. It must not simply set +20 dBm and claim compliance.

## 3. Duty cycle and update rate

Inputs: 1 s airtime per packet (assumption, including preamble; actual airtime depends on SF/BW/payload), EU 1% duty cycle [S-006].

| Interval | Airtime fraction | 1% rule | TTN 30 s/day sandbox |
|---:|---:|---|---|
| 60 s | 1.67% | exceeds | 1440 s/day, far exceeds |
| 300 s | 0.33% | below | 288 s/day, exceeds |
| 3600 s | 0.028% | below | 24 s/day, below |

So a 5-minute update is compatible with a 1% regulatory budget only if the actual airtime is short enough, but it is **not** compatible with TTN's 30 s/day sandbox. A private point-to-point link removes the TTN fair-use cap, not the regulatory duty cycle. This is a network/regulatory constraint, not a firmware preference.

## 4. Autonomy scenario

Inputs (all explicit; only the GNSS current is from the datasheet):

- Battery: **1000 mAh** nominal, 3.7 V (scenario only; no pack selected).  
- GNSS acquisition: **27 mA for 30 s** per fix (MAX-M10S 3.0 V acquisition, Table 15 [S-005]).  
- LoRa TX: **120 mA for 1 s** per fix (assumption; not a datasheet value).  
- Sleep: **0.05 mA** (assumption for the whole board; not measured).  
- No regulator loss, aging, self-discharge or low-temperature derating.  

Formula:

`Q_cycle = 27·30 + 120·1 + 0.05·(T - 31)` mAs  
`I_avg = Q_cycle / T` mA  
`days = 1000 / I_avg / 24`  
`Wh/day = I_avg · 3.7 · 24 / 1000`

| Fix interval T | Average current | Nominal days | Wh/day |
|---:|---:|---:|---:|
| 60 s | 15.524 mA | 2.68 d | 1.379 Wh/day |
| 300 s | 3.145 mA | 13.25 d | 0.279 Wh/day |
| 3600 s | 0.308 mA | 135.32 d | 0.027 Wh/day |

At an assumed 85% conversion efficiency, the same nominal energy gives approximately **2.3 / 11.3 / 115 days**. This is a sensitivity check, not a second design.

Interpretation: the fix interval dominates. A 1-minute live-ish rate is a days-scale device; a 5-minute rate is a couple of weeks; an hourly rate is months in this idealized model. Real autonomy will be lower because of cold starts, failed fixes, transmit retries, regulator loss, aging and temperature. Cellular energy is not in this table because no verified average modem current/airtime exists (U-004).

## 5. Why the 25 mW and 27 mA figures are not contradictory

The MAX-M10S brief advertises **25 mW continuous tracking** [S-005]. Table 15 gives **7.5 mA at 3.0 V** for continuous tracking, which is 22.5 mW at VCC, plus 2.1 mA at V_IO (about 6.9 mW at 3.3 V). Different rails, test conditions and rounding explain the gap. The scenario uses the table's **27 mA acquisition** value because a cold/warm fix is an acquisition, not steady tracking. Neither figure is a measurement of the final board.

## 6. What is deliberately not calculated

- **Cellular autonomy:** no verified TX current, attach energy, airtime or network behavior.  
- **Real range:** no terrain/body/gateway-height model or measurement.  
- **TCO:** no verified prices, SIM/service, gateway or server costs.  
- **Mass/volume:** no enclosure or pack selected.  
- **Thermal:** no enclosure or ambient test.  

See [experiment-plan.md](experiment-plan.md) for the measurements that would replace these assumptions.

# Preliminary BOM (technical, no verified prices)

**No current price or availability was verified.** Therefore no price, total, supplier or purchase link is stated. This is deliberate: an unverified price would violate the archive contract and would turn an engineering analysis into a fake market comparison. U-007 records the missing price research.

| # | Function | Candidate/reference | Quantity | Interface/notes | Source | Price/availability |
|---|---|---|---|---|---|---|
| 1 | GNSS receiver | u-blox MAX-M10S (reference) | 1 | 3.0–3.6 V, UART/SPI/I2C, 100 mA inrush; needs antenna/ground plane | S-005 | not assessed (U-007) |
| 2 | LoRa transceiver | Semtech SX1276 (reference) | 1 | SPI; +20 dBm PA; matching/filter/antenna board-specific | S-004 | not assessed (U-007) |
| 3 | MCU/SoC | **TBD** | 1 | low-power timer, SPI/UART, 3.3 V, watchdog; no part selected | — | not assessed |
| 4 | Cellular modem (optional hybrid) | Quectel BG95 (reference) | 1 | LTE Cat M1/NB2/EGPRS + GNSS; SIM/eSIM, LTE antenna, certification | S-009 | not assessed (U-007) |
| 5 | 868 MHz antenna | quarter-wave wire or commercial antenna | 1 | ~8.2 cm vertical wire is a reference; enclosure/body detuning must be tested | S-007 | not assessed |
| 6 | GNSS antenna | **TBD** | 1 | active/passive, ground plane, cable loss; not selected | — | not assessed |
| 7 | LTE antenna (optional) | **TBD** | 1 | band coverage, SAR/coexistence; not selected | — | not assessed |
| 8 | Battery | 1S Li-ion/LiPo, capacity **TBD** | 1 | 1000 mAh is only a calculation scenario, not a BOM decision | — | not assessed |
| 9 | Protection/charger | **TBD** | 1 | overcharge/short protection, 100 mA+ peak, charging method TBD | — | not assessed |
| 10 | Enclosure/mount | **TBD** | 1 | IP rating, antenna window, breakaway, mass/comfort; safety review before field use | — | not assessed |
| 11 | Gateway/receiver (LoRa family) | **TBD** | 1 | home/portable receiver or LoRaWAN gateway; not a tracker component | — | not assessed |
| 12 | Server/app | **TBD** | 1 | map, alerts, retention, provisioning; local vs cloud | — | not assessed |
| 13 | BLE/UWB (optional) | **TBD** | 0–1 | local precise find; FindMyCat is prior art, not a selected part | S-003 | not assessed |

## BOM exclusions

- No purchase component is defined because `options.json` is empty in analysis mode; no do_nothing option is fabricated.
- No TCO is calculated; there is no verified price, subscription, SIM, gateway or server cost.
- No claim that this BOM is complete for a manufacturable product: certification, test fixtures, antennas, connectors, fasteners and assembly labour are not designed.

## Minimum tests before a price is meaningful

1. Freeze the architecture and mass/power budget.
2. Select actual modules/packs with datasheets and supplier availability.
3. Measure peak/average current (including inrush and TX bursts).
4. Only then collect dated, region-specific prices and service costs.


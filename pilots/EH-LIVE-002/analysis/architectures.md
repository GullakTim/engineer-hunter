# Architecture families

The named “GPS/LoRa/GSM tracker” is not one architecture. At least five families are technically distinct; two additional alternatives are worth stating because they change the value proposition.

## A. GNSS + cellular (LTE Cat M1/NB2 or EGPRS)

Tracker: GNSS receiver → MCU → cellular modem → operator network → cloud → owner app. The Quectel BG95 brief shows that a single module can integrate LTE Cat M1/Cat NB2/EGPRS and GNSS in a 23.6 × 19.9 × 2.2 mm package [S-009]. The device needs a SIM/eSIM or service plan, antenna(s), and a server. Coverage is tied to the operator; indoor GPS is weak; the modem's transmit bursts and network attach dominate peak current. The commercial Tractive architecture is of this family; its help page reports model-dependent 2–30 day battery life and higher use in poor cellular/GPS coverage [S-010]. Those are manufacturer estimates, not measurements.

**Best fit:** wide-area recovery where cellular coverage exists and a recurring service is acceptable. **Weakness:** service dependence, power, privacy/server work.

## B. GNSS + LoRa (point-to-point or LoRaWAN)

Tracker: GNSS → MCU → SX1276-class LoRa radio → 868 MHz antenna → home/portable gateway or LoRaWAN gateway → map/server. The open LoRa_cat_tracker project uses a CubeCell GPS-6502 sender, a Raspberry Pi receiver that puts the position on a map, and a portable Heltec receiver as fallback [S-002]. The SX1276 family provides a +20 dBm PA, down to -148 dBm sensitivity and a 168 dB headline link budget [S-004]; the actual link is set by antenna, body loss, terrain and gateway height.

Two sub-families must not be conflated:

- **Raw point-to-point LoRa:** no network join; a private receiver decides the update rate. Regulatory duty cycle still applies.
- **LoRaWAN:** join/roaming, network server, TTN or private network. TTN documents EU 1% duty cycle in the relevant sub-band and a 30 s/day uplink sandbox cap; a private network removes the TTN cap but not the regulatory/LoRaWAN limit [S-006]. This makes “live tracking every few seconds” incompatible with a public LoRaWAN profile.

**Best fit:** local/1–3 km recovery with a receiver the owner controls; no SIM subscription. **Weakness:** gateway/receiver ownership, duty cycle, body/antenna losses, no cellular-wide coverage.

## C. BLE / UWB / network finding (no independent GNSS)

Tag: BLE and/or UWB radio → nearby phone/HomeStation → app; or a Find My-style crowd network. FindMyCat combines nRF9160 GPS/LTE with DWM3001C BLE/UWB and a HomeStation with nRF52833/nRF7002 for a Wi-Fi/BLE “smart tether” [S-003]. Its 10 cm precise-find claim is a project claim, not an independent measurement [S-003]. Apple's Find My network page describes hundreds of millions of Apple devices and MFi-gated technical access, but states no range or latency guarantee [S-011].

**Best fit:** precise local search when the owner is already near the cat, or a home geofence. **Weakness:** not an independent wide-area location system; a crowd relay only works if a compatible device passes nearby; ecosystem and privacy constraints.

## D. Hybrid: GNSS + LoRa + BLE/UWB

Combines wide-area position with a precise local finder and a home tether. It can cover the failure modes of A/B/C, but adds mass, volume, antenna coexistence, power modes and firmware states. FindMyCat is an existence proof of a hybrid architecture, not a validated cat-collar product [S-003].

**Best fit:** high-value recovery where mass/power/cost are secondary. **Weakness:** integration risk and collar burden; the hypothesis is unverified (C-019).

## E. Store-and-forward GNSS logger (no radio)

GNSS → MCU → flash; the owner downloads the track when the cat returns or via a home dock. No live link, no duty cycle, no gateway, lowest RF complexity. It is only adequate if the cat reliably returns and the owner does not need live recovery. The historical case says the cat sometimes returns after a day [S-001]; that makes this family worth testing, but it does not prove adequacy (C-020).

**Best fit:** low-power, low-cost record of where the cat went; **weakness:** no recovery while the cat is away.

## F. RF homing beacon (non-GNSS)

A simple periodic beacon plus a directional/attenuator receiver at the owner. No coordinates, no map, but potentially robust near-field homing and very low data complexity. It is a complementary search tool, not a replacement for GNSS/LoRa/cellular; no specific product or range is asserted here.

## G. GSM-only / SMS tracker (historical alternative)

GNSS + 2G GSM modem + SMS. It avoids a smartphone app and can work on legacy networks, but 2G sunset, roaming, SMS reliability and modem peak current make it a poor default. Treat as a historical option to check, not a recommended architecture; no current network claim is made.

## Comparison (technical, not a purchase ranking)

| Family | Wide-area position | Local precision | Gateway/SIM | Live update | Main limit |
|---|---|---|---|---|---|
| A GNSS+cellular | Yes, where coverage exists | No | SIM/service + server | Yes, subject to service | Coverage, power, recurring service |
| B GNSS+LoRa | Yes, within receiver range | No | Receiver/gateway | Duty-cycle limited | Range/body loss, gateway |
| C BLE/UWB/Find My | No independent GNSS | Yes, near-field | Phone/HomeStation/MFi | Only when a finder is near | Not wide-area by itself |
| D Hybrid | Yes | Yes | Both A/B/C | Mode-dependent | Mass, power, complexity |
| E Store-and-forward | Record only | No | None | No | No live recovery |
| F RF homing | No | Near-field | Receiver | Beacon only | No coordinates |

See [subsystems.md](subsystems.md) for the decomposition and [calculations.md](calculations.md) for the link/energy math.


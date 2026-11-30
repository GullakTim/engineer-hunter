# Subsystem decomposition

This is a functional decomposition, not a schematic. Candidate parts are references for a future prototype; none is selected or purchased.

## 1. Navigation: GNSS receiver and antenna

Function: receive L1 signals from GPS/GLONASS/Galileo/BeiDou, compute position/velocity/time and a quality indicator. MAX-M10S supports four constellations, 1.5 m CEP, 28 s cold / 1 s hot start and 25 mW continuous tracking [S-005]. The receiver needs a clean RF ground plane, an active or passive antenna, and a backup domain if hot start is required. The 100 mA inrush at startup must be supplied by the rail [S-005].

Key design choices: fix rate and timeout; cold vs assisted vs hot start; antenna size/ground plane; whether to log raw or only fixes; indoor fallback (last known fix, BLE/UWB, cellular cell ID).

## 2. Compute and firmware

Function: schedule fixes, validate fix quality (HDOP/accuracy), packetize, drive radios, manage sleep, buffer when the link is down, monitor battery, and expose provisioning/diagnostics. A low-power MCU with SPI/UART and a wake timer is required; **no MCU part is selected** because current, sleep and toolchain requirements are not yet fixed.

Firmware states: `deep_sleep` → `fix_wait` → `encode` → `tx` → `ack_wait` (optional) → `deep_sleep`; fault path to `low_battery`/`storage_full`. A watchdog and brown-out detection are mandatory. OTA/provisioning must not create an always-on radio.

## 3. Radio and antennas

### LoRa

SX1276/77/78/79 provides LoRa PHY, +20 dBm PA, -148 dBm sensitivity, 9.9 mA RX and 200 nA register retention [S-004]. The +20 dBm figure is conducted PA output, not EIRP; with a 0 dBi antenna it exceeds the EU +16 dBm EIRP example, so the design must reduce power or account for antenna gain [S-008]. Matching network, harmonic filter and antenna are board-specific.

### Cellular

BG95 integrates LTE Cat M1/Cat NB2/EGPRS and GNSS in one module [S-009]. It needs SIM/eSIM, LTE antenna, certification and a service plan. Transmit bursts and network attach are the energy risk; the captured brief does not give a usable average current, so cellular autonomy remains an Unknown (U-004).

### BLE/UWB

Near-field/local finding. BLE is for phone/HomeStation proximity; UWB gives precise ranging when both ends are compatible. The FindMyCat project claims 10 cm UWB accuracy and uses a HomeStation for a Wi-Fi/BLE smart tether [S-003]; this is a project claim, not a measurement. Apple Find My is a crowd-relay network, not an independent GNSS system [S-011].

### Antenna notes

At 868 MHz a quarter-wave wire is about 8.2 cm and should be kept vertical [S-007]. A cat's body, fur, collar and orientation detune and absorb RF; the enclosure must not put ground plane or battery in the antenna near field. GNSS and LTE antennas need separation and coexistence testing.

## 4. Power and battery

Function: 1S Li-ion/LiPo → protection → charger → 3.3 V rail(s) → GNSS, MCU, radio, optional modem. Peak loads: GNSS inrush up to 100 mA [S-005], LoRa TX (assumed 120 mA for the scenario), cellular bursts (unknown, potentially much higher). Sleep load must be measured; the SX1276 retention current is not the whole board's sleep current.

Design choices: battery capacity and chemistry; USB/inductive charging; fuel gauge or voltage-only estimate; low-temperature behaviour; protection against short/overcharge; mechanical retention. The 1000 mAh figure in [calculations.md](calculations.md) is a scenario input, not a selected pack.

## 5. Enclosure, mount and mass

Function: protect electronics, keep antennas clear, attach to a collar, allow charging, and break away under load. Mass and volume are not measured. The mount must not rely on a rigid strangulation risk; a breakaway or quick-release design and owner/vet acceptance are required before any field use. This is a safety/comfort boundary, not an R3 legal determination.

## 6. Server, gateway and software

Function: receive packets (LoRa gateway or cellular cloud), deduplicate, map, alert, store history, manage devices and privacy. A LoRa deployment needs a gateway/receiver; a cellular deployment needs a backend and SIM lifecycle. Data retention, sharing and access control are Unknowns (U-009). A local-only map is possible for LoRa; a cellular product needs a service.

## 7. Signal and data flow

```
GNSS RF -> GNSS receiver -> fix (lat, lon, time, quality) -> MCU
MCU -> LoRa packet -> 868 MHz antenna -> gateway/receiver -> server/map -> owner
MCU -> cellular modem -> operator network -> cloud -> owner
MCU <-> BLE/UWB <-> phone/HomeStation (local only)
battery -> protection/charger -> 3.3 V -> all subsystems
```

## 8. Energy flow and failure modes

Energy is dominated by GNSS acquisition, radio transmit bursts and (for cellular) network attach. The MCU and sensors are secondary if sleep is implemented correctly. Failure modes: no GNSS fix indoors; body/antenna loss; duty-cycle rejection; gateway offline; SIM/service lapse; brown-out during TX; battery depletion; water ingress; collar damage. Each needs a detection and safe-state response, not just a happy-path firmware loop.

See [calculations.md](calculations.md) and [experiment-plan.md](experiment-plan.md).

# Interface and bring-up audit

## Pin map from the video

| Function | Pin | Assessment |
|---|---:|---|
| Big TFT MOSI/SCLK/CS/DC/RST/BL | 11/12/10/8/9/7 | 3.3 V logic; verify backlight current |
| Small TFT CS/DC/RST | 47/2/1 | separate CS |
| Small TFT + SD SCK/MOSI/MISO | 40/42/41 | shared bus; CS 47 and 14 |
| SD CS | 14 | 3.3 V module |
| OLED SDA/SCL | 16/17 | I2C 3.3 V |
| I2S BCLK/LRC/DOUT/MCLK | 4/5/6/15 | MCLK optional in library; module may not expose it |
| PLAY/NEXT | 21/13 | INPUT_PULLUP |
| PREV | 38 | conflicts with DevKitC-1 v1.1 RGB LED; move to 18 |
| VOL-/VOL+ | 34/39 | verify 34 on third-party N16R8; fallback 33 |

## Voltage

- ILI9488 module: 2.8–3.3 V; logic 3.3 V.
- ST7789VW module: 3.3–5.5 V; logic 3.3 V.
- SSD1306: 3.3–5 V.
- microSD module: 3.3–5 V, 74LVC125 level shifter.
- ESP32-S3: 3.3 V logic; do not feed 5 V into GPIO.

## SPI

- Big TFT on one SPI instance; small TFT + SD on another.
- If shared, use separate CS and lower clock; long Dupont wires are a risk.
- Do not use the 3.5" module's onboard microSD at the same time without its own CS; the separate module is the known-good path.

## Audio

- PCM5102 output: 2.1 V RMS line level, specified for 1 kohm (2 V RMS into 10 kohm). Not a speaker driver.
- PAM8403: 2.5–5.5 V, 4–8 ohm, 2x3 W rated. Set input pot low at first power-up.
- Two 8 ohm 5 W speakers in stereo.
- MCLK: start with setPinout(4,5,6); the library defaults MCLK to unused. If using the module's MCLK pad, verify the board's strapping.

## Power budget (estimate, not measured)

| Load | Typical/peak |
|---|---:|
| ESP32-S3 + flash/PSRAM | 0.25–0.5 A |
| 3.5" TFT backlight | 0.10–0.20 A |
| 2.0" TFT | 0.03–0.06 A |
| OLED | 0.02 A |
| PCM5102 | <0.01 A |
| PAM8403 at 2x3 W | up to ~1.2 A peak |
| **Total** | **~1.6–2.0 A peak** |

A 5 V 2.1 A supply is plausible at moderate volume but marginal at full output. Measure before closing the case. This is hypothesis C-036, not a verified measurement.

## Bring-up gates

1. Board + PSRAM + I2C scan pass.
2. Each display shows colors/text independently.
3. SD reads a known file; FLAC plays.
4. Audio is clean at low volume; no direct DAC-to-speaker connection.
5. Buttons register with debounce; PREV moved off GPIO38.
6. 1-hour playback stable; then case/mains.

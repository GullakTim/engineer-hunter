TITLE: ESP32-audioI2S README
PUBLISHER: schreibfaul1 (GitHub)
URL: https://raw.githubusercontent.com/schreibfaul1/ESP32-audioI2S/master/README.md
RETRIEVED_UTC: 2026-12-02T06:28:32Z
HTTP: 200
EXACT_EXCERPT:
This library only works on multi-core chips like ESP32-S3, ESP32-S31 or ESP32-P4.
Due to its lack of performance, the ESP32 has limited applicability for audio.
PSRAM is required!
It does not work on the ESP32-S2, ESP32-C3 etc
Supported codecs: wav, mp3, aac, flac, opus, vorbis
Sampling rate: 16–48 kHz
Bits per sample: 8, 16, 24, 32
Container formats: ogg, mp4, m3u8
...
AudioI2S works with UDA1334A (Adafruit I2S Stereo Decoder Breakout Board), PCM5102A and CS4344.

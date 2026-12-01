# Engineering architecture and staged validation

## Radio
RF antenna appropriate to band → SI4732 or TEF6686 RF front-end → DSP/demodulation → audio output/amplifier → speaker/headphones. SI4732 has separate RF input paths; SSB requires RAM patch and its licence/use conditions need review. TEF6686 is fine-pitch HVQFN32 and needs a custom PCB/assembly; not a breadboard-friendly through-hole module.

## Digital player
SD → filesystem → codec → I2S → PCM5102A line DAC → headphone amp or speaker amp → transducer. PCM5102A alone is not a power amplifier. SPI display/SD sharing requires separate CS, serialized transactions and verified MISO tri-state. GPIO34 is unavailable on WROOM-1 N16R8; do not use it for VOL−.

## Build sequence
1. Obtain the exact video/cloud sketch and board photos. 2. Identify module and breakout revisions. 3. Resolve GPIO and RF/analog schematics. 4. Prototype power and audio/RF blocks separately. 5. Test SD/SPI or tuner reception under display load. 6. Measure audio quality, RF sensitivity/selectivity, current and thermal behaviour. 7. Design case from measured modules, then fabricate.

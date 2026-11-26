# firmware/

| Folder | What | Status |
|---|---|---|
| `bench_stage1/` | **Stage 1 bench firmware:** one finger, one N20 drive, the INA226, a fingertip pad and two muscle sensors. Runs tests T2, T3, T5 and T6 from typed commands and prints CSV. **Not the hand's control program.** | **Compiles cleanly** (2026-11-22, again 2026-11-24 with the `guard` command: PlatformIO espressif32 8.0.0 = Arduino-ESP32 core 3.3.12; RAM 7.6 %, flash 10.9 %). **Not yet run on hardware.** The core 2.x branches (`#if` blocks) are not compile-tested. |
| `odin_hand/` | **The real hand control program,** written from Document 3 (`docs/Odin_Pro_V1_Complete_Pseudocode.docx`) with the same names, one small module per concern, every tunable value in `src/config.h`. Its own PlatformIO project (`cd odin_hand`, `pio run`). See `odin_hand/README.md` for the wiring, commands, bring-up order and where it departs from Document 3. | **Compiles cleanly** (2026-11-26, same platform: flash 20.6 %, RAM 21 %, no warnings). **Not yet run on hardware.** |

## Build and flash
- **Arduino IDE:** install the "esp32 by Espressif" boards package (2.x or 3.x), choose **ESP32S3 Dev Module**, set *USB CDC On Boot: Enabled*, open `bench_stage1/bench_stage1.ino`, upload.
- **PlatformIO:** `pio run -e bench_stage1 -t upload`, then `pio device monitor -b 115200` (see `platformio.ini`; the first build downloads about 1.5 GB of toolchain and takes about 10 minutes). The platform is pinned to `espressif32@8.0.0`, the version it was compiled with.
- **Expected compiler warning (harmless):** `ignoring attribute 'section (".iram1.1")' because it conflicts with previous 'section (".iram1.0")'` on `encISR`. The Arduino `.ino` preprocessor copies `IRAM_ATTR` into the prototype it generates, so the attribute appears twice; the function is still placed in IRAM, which is what matters for an interrupt handler.

## Wiring for the Stage 1 rig (bench power supply, current-limited to ≈ 1 A at first)
| Board pin | Goes to |
|---|---|
| GPIO 39 / 40 | DRV8833 **AIN1+BIN1** / **AIN2+BIN2** (join each pair: both bridges in parallel); **AOUT1+BOUT1** and **AOUT2+BOUT2** to the motor |
| GPIO 11 / 12 | Encoder A / B. **Power the encoder board from 3.3 V**, not 5 V: ESP32-S3 pins aren't 5 V tolerant. |
| GPIO 1 / 2 | Muscle sensor 1 (flexors) / 2 (extensors) envelope output. Keep it below ≈ 2.8 V: set the sensor gain, or add a divider. |
| GPIO 6 | Fingertip pad: pad from 3.3 V to GPIO 6, 10 kΩ from GPIO 6 to GND |
| GPIO 8 / 9 | INA226 SDA / SCL. INA226 VIN+/VIN− in series with the DRV8833 motor supply. |
| GPIO 47 | Vibration-motor MOSFET gate (100 kΩ to GND, flyback diode across the motor) |
| BOOT button | Emergency stop: the motor coasts |
| DRV8833 VM | Motor supply (6.0–8.4 V), with a 470 µF capacitor nearby; DRV8833 GND to supply GND and ESP32 GND |

## Test cheat-sheet (type into the Serial Monitor, 115200 baud, "Newline")
| Test | Commands | What to record |
|---|---|---|
| Ratio check (T2) | `z`, turn the spool exactly one turn by hand, `?` | counts per output turn; should be ≈ 4 × 7 × ratio |
| No-load speed and current (T2) | `t2 0.8 2000` | speed_cps and mA_supply ÷ duty |
| Pull vs current (T2) | hang a known weight on the tendon, `t2 0.5 3000` | supply mA when it holds still; repeat with 3 weights |
| Hold without power (T3) | `t3 0.5 1500 60 b`, then `t3 0.5 1500 60 c` | creep_counts after 60 s (braked, then coasting) |
| Homing | `home 8100` for spool B with the ≈ 1:250 motor (25.5 mm ÷ (2π × 3.5 mm) × 7,000 counts per turn); `home 5700` for spool A with ≈ 1:150 (× 4,200). Use your measured counts per turn. | closed and open counts, repeated 20× (Document 2 bring-up) |
| Close time and cycling (T5) | `t5 1000 <open> <closed> 0.8` | close_ms per cycle; any failures |
| Muscle signal (T6) | `emg 20`, then `emg 20 m` (tendon unhooked) | rest vs squeeze mV on both sensors; ratio ≥ 3 |

The stall guard coasts the motor if it is driven but stopped for 0.3 s (gear protection). `cap <V>` changes the motor voltage cap (default 6.0 V). `guard <ms>` lengthens the stall guard to up to 3 s, only to read a held load in T2 (hanging weights) and T5 (fingertip on the kitchen scale). Keep the duty at or below 0.6 (the gears' design load, study 01), type `s` as soon as the reading is taken, and reset the board (or `guard 300`) afterwards.

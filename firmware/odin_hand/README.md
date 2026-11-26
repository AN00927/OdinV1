# odin_hand: the hand control program

> **Status: compiles; not yet run on hardware.**
> It builds cleanly with PlatformIO (espressif32 8.0.0 = Arduino-ESP32 core 3.3.12): 0 compiler warnings with `-Wall -Wextra`, flash 20.6 % (689 kB of 3.3 MB), RAM 21 % (70 kB of 320 kB). Nobody has loaded it on a board. Every number marked *Starting value*, *First guess* or *Measured* in `src/config.h` is a plan, not a result, and several hardware behaviours (the PWM pin swap on reversal, the pulse counters, the Bluetooth link, the soft-power OFF pulse, light sleep) are untested until bring-up B1 to B6.

This is the real control program for the Odin Pro V1 hand. It was written from **Document 3** (`docs/Odin_Pro_V1_Complete_Pseudocode.docx`, generator `docs/build_document3.py`) and uses its names for constants, functions, enums and states, so you can follow one into the other. **Document 2** (`docs/Odin_Pro_V1_Control_Pseudocode_Rationale.docx`) gives the reason for every value. The Stage 1 bench program (`../bench_stage1/`) is a separate test harness; this program is not.

## Safe defaults (what it does when it starts)
1. `pins_safe()` is the first thing `setup()` does: every motor input pin LOW (the DRV8833 coasts), vibration gate LOW, soft-power OFF pin LOW, LED off.
2. The watchdog (`WDT_TIMEOUT_MS` = 100 ms) starts before any motor is configured. The control loop feeds it every pass, and every wait inside start-up and shut-down feeds it. If the program hangs the board resets, and the DRV8833 input pull-downs make every motor coast.
3. The motors stay off until the self-test passes, the muscle calibration is loaded, and homing has finished. A failed self-test leaves the hand in `FAULT` with the motors braked.
4. Safety limits with a ceiling (rows marked with a ceiling or floor in `config.h`) cannot be pushed past it by the `set` command.

## Folder
`firmware/odin_hand/` is its own PlatformIO project (own `platformio.ini`), so `firmware/platformio.ini` still builds the bench firmware unchanged. (A single shared `platformio.ini` with `src_dir = .` and per-environment `build_src_filter` was tried first; PlatformIO reported "Nothing to build" for source folders under the project root, so the two programs are separate projects.)

| File (`src/`) | Document 3 section | What it holds |
|---|---|---|
| `config.h`, `config.cpp` | 4 Constants | **Every tunable value in one table**, each row marked with the test that sets it (`H_ST("T5")` and so on). `get`, `set`, `save`, `defaults` work on this table. |
| `pins.h` | 3 Pin map | Pin numbers and mux channels. |
| `types.h`, `state.h/.cpp` | 2 Names and types | Enums, structs, shared state. |
| `sensors.h/.cpp` | 5.1 Sensing | Sensing task on core 0 (every 5 ms): muscle ADC, mux scan, mode-switch timing. |
| `emg.h/.cpp` | 5.2 Muscle signals | Averaging, calibration, thresholds, command; latency check (B12). |
| `modes.h/.cpp` | 5.3 Modes, 5.8 Thumb | Switch events, General and Fine, patterns, digit roles, Hall reading. |
| `motors.h/.cpp` | 5.4 Motors and encoders | LEDC PWM, brake and coast, PCNT encoders (digits 0 to 3), interrupt encoder (digit 4), speeds, stall rule, INA226. |
| `homing.h/.cpp` | 5.5 Homing | Closed stop, open count, creep record, free-motion current. |
| `contact.h/.cpp` | 5.6 Contact | Pad, current and speed layers; pad calibration table. |
| `force.h/.cpp` | 5.7 Force and holding | `digit_control`: free, grip, hold, pose, release. |
| `haptics.h/.cpp` | 5.9 Haptics and LED | Buzz queue, force pulses, the lid LED. |
| `safety.h/.cpp` | 5.10 Safety | Start-up, self-test, battery, temperature, power-down, faults. |
| `storage.h/.cpp` | `Saved` struct | Creep record, parked flags, calibrations, pad tables and tuned constants in flash (NVS, `Preferences`). |
| `logging.h/.cpp` | 5.11 Logging | Log ring, USB serial, Bluetooth LE (the core's BLE library, which is NimBLE underneath). |
| `commands.h/.cpp` | 5.12 Commands | One parser for serial and Bluetooth. |
| `main.cpp`, `main.h` | 5.13 Main | `setup`, `loop`, `service`, `control_tick`, watchdog, pacing. |

## Build and flash
```
cd firmware/odin_hand
pio run                 # build (pio is at ~/.platformio/penv/Scripts/pio.exe)
pio run -t upload       # flash over the board's USB port
pio device monitor      # serial monitor, 115200 baud, "Newline" line ending
```
The first build downloads about 1.5 GB of toolchain (shared with the bench firmware). `-D ARDUINO_USB_CDC_ON_BOOT=1` makes `Serial` the chip's own USB serial port (GPIO 19 and 20), as in the bench firmware. The log streams as soon as the board starts; type `log off` to quiet it while you type commands.

**Power.** The program needs a 2S battery or a bench supply of at least 6.5 V on the battery input. With USB power only, the battery reads 0 V and the hand stays in `FAULT` (`F_SELFTEST_BATT`) with the motors off; commands still work (see "Departures", item 13). A real low battery (3 V up to 6.5 V) makes it power off, as Document 3 says.

## Wiring (Document 3, section 3: all 36 pins are used)
| Function | GPIO | Wired to |
|---|---|---|
| Muscle site 0 (flexor, closes) / site 1 (extensor, opens) | 1 / 2 | Muscle sensor envelopes. Keep them under 2.8 V. |
| Mux signal | 6 | CD74HC4067 common pin |
| Mux select S0, S1, S2, S3 | 7, 10, 3, 0 | CD74HC4067 (3 and 0 are strapping pins) |
| I2C data / clock | 8 / 9 | INA226 (total motor current, battery voltage), 400 kHz |
| Encoder A / B, thumb | 11 / 12 | N20 Hall encoder, powered from 3.3 V (PCNT unit 0) |
| Encoder A / B, index | 13 / 14 | (PCNT unit 1) |
| Encoder A / B, middle | 15 / 16 | (PCNT unit 2) |
| Encoder A / B, ring | 17 / 18 | (PCNT unit 3) |
| Encoder A / B, little | 21 / 47 | (pin interrupts) |
| Motor IN1 / IN2, thumb | 39 / 40 | DRV8833 AIN1+BIN1 / AIN2+BIN2 |
| Motor IN1 / IN2, index | 41 / 42 | DRV8833 |
| Motor IN1 / IN2, middle | 35 / 36 | DRV8833 |
| Motor IN1 / IN2, ring | 37 / 38 | DRV8833 (38 may carry the board's RGB LED on version 1.1 boards) |
| Motor IN1 / IN2, little | 45 / 46 | DRV8833 (strapping pins) |
| Vibration gate | 43 | Logic-level MOSFET, coin vibration motor on the 5 V rail |
| Mode switch | 44 | Tactile switch to ground, on the bay lid's board |
| Mode LED red / green | 5 / 48 | Bicolour LED, on the lid's board (the lid plug is 4-pin: switch, red, green, ground) |
| Soft-power OFF | 4 | OFF input of the soft-power module, 10 k pull-down |
| USB D- / D+ | 19 / 20 | USB socket |

Mux channels: 0 to 4 fingertip pads (thumb to little); 5, 6 spare (optional thumb muscle channels); 7 to 9 spare (motor current if the DRV8876 upgrade is fitted); 10 battery voltage (100 k / 27 k divider); 11 battery cell NTC; 12 3V3_SENSE monitor (1:2 divider); 13 5 V monitor (1:2 divider); 14 motor-area NTC; 15 Hall switch (A3144, low = opposed stop).

**The bench wiring is different.** The bench firmware used 47 for the vibration gate, 0 for a stop button and 6 for a pad read directly. A board wired for the bench is not wired for the hand.

## Commands (serial and Bluetooth, same parser; every command prints `ok` or `# error ...`)
Bluetooth is a Nordic-UART-style service named `OdinHand` (service `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`; write commands to `...0002...`, log lines arrive as notifications on `...0003...`). Replies go back to the channel that asked. Motor commands work only after `arm` (for `ARM_TIMEOUT_S` = 60 s). While a test runs (`t2`, `t3`, `t5`, `home`, `emg`, `cal`) only `stop` and `coast` are accepted.

| Command | What it does |
|---|---|
| `help`, `?` | the list; one status line with column names |
| `get [name]`, `set <name> <value>`, `save`, `defaults` | read / change / keep in flash / restore starting values. `set` refuses a value past a safety ceiling (or below a floor) and a fixed value. |
| `log <hz\|off>`, `usb on\|off` | fast log rate; USB logging on or off |
| `arm`, `disarm` | allow / forbid the commands below |
| `stop`, `coast` | brake / coast every motor. Always work. **They also pause the control loop** until `resume` or `arm` (so the hand does not start again at once). |
| `resume` | let the hand drive again after `stop` or `coast` |
| `mode g\|f`, `pattern <1-4>` | change mode, pick a Fine pattern (armed) |
| `cal` | run the muscle calibration (armed) |
| `fsrcal <d> <newtons>`, `fsrcal <d> clear` | record one pad calibration point (press with a known force) |
| `home [d\|all]`, `newtendon <d>` | homing; after a tendon was renewed (armed) |
| `d <d> <duty>`, `goto <d> <fraction>` | drive a digit at a duty; move to a fraction of its travel (armed; `d` is subject to the stall rule) |
| `t2 <d> <duty> <ms>` | T2 run, CSV every 5 ms (armed) |
| `t3 <d> <duty> <ms> <s> b\|c` | T3 hold test: pull, then brake or coast, log creep; verdict if `s` >= 60 (armed) |
| `t5 <d> <n> [duty]` | T5 cycling between open and closed (armed) |
| `emg <s> [m]` | stream both muscle envelopes at 200 Hz (`m` = motors running, armed: unhook the tendons) |
| `mux` | print all 16 mux channels in mV |
| `buzz <name> [n]`, `led <name>` | play a buzz (`click`, `ready`, `mode_fine`, `mode_general`, `pending`, `cancelled`, `pattern n`, `thumb_hint`, `slip`, `low_batt`, `fault`, `rejected`, `power_off`, `cal_relax`, `cal_site n`) / show an LED pattern for 10 s (`off`, `red`, `red_slow`, `red_fast`, `green`, `heartbeat`, `amber`, `amber_fast`, `auto`) |
| `digitcal <d> R\|spv\|tpa\|gear\|spool\|travel\|sign <value>`, `digitcal <d> clear` | store measured numbers per digit (see below) |
| `reboot`, `shutdown`, `wdttest` | restart; the normal power-down (parks the digits); freeze the loop on purpose (armed) |

Digits: 0 thumb, 1 index, 2 middle, 3 ring, 4 little. Duty is -1 to +1, positive closes.

**Storing measured numbers.** `digitcal` keeps what T2, K1 and B2 measure, per digit, in flash: `R` winding ohms, `spv` no-load counts/s per volt, `tpa` kg*cm per amp, `gear` ratio, `spool` radius in mm, `travel` counts of a full close (K1), `sign` encoder sign (+1 or -1 so a positive duty gives a rising count, B2). The starting values assume option B (about 1:250 on a 3.5 mm spool); option A is one line in `config.h` (`ODIN_DRIVE_VARIANT`).

**Logging.** The fast line (`F,...`, every 20 ms at 50 Hz) has the fields listed in Document 3 section 5.11; `?` prints the column names. The slow line (`S,...`, every second) has temperatures, rails, longest control pass, overruns, dropped lines, the five creep values and the reset reason, then three extra fields for B3: longest sensing pass (us), mux scan time (us), longest INA226 read (us). Event lines start `# EVENT`, warnings `# WARN`. While electrodes are on a person, log over Bluetooth or from a laptop on battery, never a mains-powered laptop.

## Bring-up order (Document 2 section 19; do not skip ahead)
| Stage | What to do with this program |
|---|---|
| B1 Power and rails | Bench supply at 7.4 V, motors unplugged, about 0.3 A limit. `?`, `mux`, `get`; `shutdown` sends the OFF pulse (`OFF_PULSE_MS`). Check the INA226 and both thermistors read plausibly. |
| B2 Pins, drivers, watchdog | Plug in the motors. Watch for twitches at reset. `arm`, `d <d> 0.2` then `d <d> -0.2` for each motor: direction and encoder sign (fix with `digitcal <d> sign -1` or by swapping the motor leads). Check brake and coast (`stop`, `coast`). Check the LEDC pin swap on reversal (the fallback is MCPWM). `d <d> 0.2` then `wdttest`: the board must reset within 100 ms and the motor must coast. |
| B3 Timing | Read the slow line: longest control pass, overruns, sensing pass and mux scan time, INA226 read time. Bluetooth throughput: stream 50 Hz and look for `dropped_lines`. |
| B4 Muscle sensors (T6) | `emg 20`; `emg 20 m` with the tendons unhooked. |
| B5 Pads, Hall, buzzer, LED | `fsrcal` for each pad on a kitchen scale; move the thumb to each stop and watch `hall` (`mux` channel 15); `buzz` and `led` every pattern. |
| B6 Logging and commands | USB then Bluetooth; stream 10 minutes at 50 Hz; `stop`, `set` past a ceiling. |
| B7 Mode switch (T9) | Press 50, 300, 1000, 2500 and 6000 ms; only 300 changes mode, 2500 changes pattern. |
| B8 Homing | `home all` or power-cycle 20 times; compare the creep reading with the collar's tick scale. |
| B9 Drive hold test (T3) | `t3 <d> 0.5 1500 60 b` then `... c`; set `HOLD_MODE`. Before any grip tuning. |
| B10 Grip control (T2, T5, T7) | `t2` pull against current, then `digitcal <d> tpa/R/spv`; tune `GRIP_I_*`, `FINE_KP/KI`. |
| B11 Safe mode change, thumb | Hold a bottle in General mode and tap the switch. |
| B12 Delay | The program logs `# EVENT ... latency N ms (General mode, target 125 ms) ok` whenever a muscle effort starts a movement. |
| B13 Battery (T10, T12) | Run the battery down; watch `BATT_WARN_V`, `BATT_CUT_V`, collapse. |
| B14 Power loss and release (T13) | Needs the mechanical release design. |
| B15 Heat (T11) | Read the temperatures in the slow line. |
| B16 Real tasks (T8) | Both modes, three trials each. |

## What is undecided (Document 2 section 20; the code has a marked placeholder where a value is needed)
- **The mechanical release** for a hand that loses power while gripping: not designed. The program opens the hand before a low-battery shutdown but cannot for a sudden loss. A safety item for the team.
- `HOLD_MODE` (DUTY or BRAKE): starts as DUTY until T3.
- The optional thumb muscle channels: no pins. The channels are read into the snapshot when `EMG_THUMB_CH_ENABLED` is set but are **not** calibrated or used.
- The Point pattern: `THUMB_TUCK_FRAC` is a **placeholder 0.5**; whether Point is offered in either thumb position (it is, in `pattern_fits`) is a T8 question.
- The closing voltage (`VCAP_FREE_V` 6 V, up to 7.4 V): T5 and Q11.
- Homing order (`HOME_ORDER`, thumb first) and whether to home two digits at once.
- Opening by itself at the end of the 60 s low-battery grace: implemented as the default.
- The DRV8876 upgrade (per-motor current): not implemented; the program models per-motor current.
- The soft-power module's OFF input: `OFF_PULSE_MS` is a guess (B1). Without the module, the program falls back to light sleep until the mode switch is pressed.
- The Hall switch supply and levels (`HALL_ON_MV`, `HALL_OFF_MV`: U21).
- `LED_ACTIVE_LOW`: **placeholder false** until the LED part is bought.
- Pad calibration (`FSR_RAW_CONTACT_MV`: **placeholder 1500 mV**, deliberately high, so an uncalibrated pad needs a firm press; the motor layers cover the rest). The 6-point tables come from `fsrcal`.
- Whether the cheap muscle sensors pass T6.

## Departures from Document 3 (so Document 3 can be corrected)
Where the pseudocode was ambiguous or unsafe in code, the closest safe behaviour was chosen and marked with a comment in the source.
1. **Ceilings for `BATT_CUT_V` and `BATT_COLLAPSE_V` are floors.** Document 3 marks them "ceiling 6.4 / 5.9", but for a low-voltage cut-off the safe direction is higher, so `set` refuses values *below* them.
2. **"Fixed by design" rows are read-only.** Rows with a ceiling can be lowered. `BRAID_STRETCH_MM` and `CREEP_LIMIT_MM` are fixed in the code: edit `config.h` when K1 measures the stretch.
3. **New constants and commands not in Document 3:** `STALL_TORQUE_KGCM` (the listing's stall torque, option B 3.2 kg*cm, used for the default `torque_per_amp`; Document 3 says only "from the listing"), `BENCH_STALL_MS` and `BENCH_DUTY_MAX` (the bench firmware's `guard`: `t2`, `t3`, `t5` allow a 3 s stall at a duty of 0.6 or less, to read a hanging weight; `d` keeps the 0.3 s rule), the commands `resume`, `digitcal`, `wdttest`, and `get` with no name.
4. **`stop` and `coast` pause the control loop** until `resume` or `arm`. Otherwise the next control pass would drive the motors again.
5. **`mode`, `pattern` and `cal` need `arm`** (Document 2 section 18.2 says so for `mode` and `pattern`; Document 3's list does not mark them).
6. **The muscle moving average is taken over the sensing task's 5 ms samples,** so the window is the stated 100 ms or 30 ms. (Averaging one snapshot per 10 ms pass would double it.) The samples are frozen during a buzz plus `VIB_BLANK_EXTRA_MS`.
7. **The 3V3_SENSE rail in the thermistor formula is twice the mux reading** (the monitor is a 1:2 divider); Document 3 writes `rail_3v3_mV` without saying so.
8. **Waits run the inputs too.** Document 3's `service()` lists `wdt_feed`, haptics, LED, log, commands. A homing loop also needs encoder speeds, so `run_pass()` also reads the encoders, speeds, INA226 and runs `safety_update()` (total-current, battery and temperature rules stay on during homing and shut-down). `safety_update()` does nothing while `SHUTTING_DOWN`, to avoid a loop.
9. **Homing:** `motor_apply` is called every pass (Document 3 calls it once; the duty slews up at `DUTY_SLEW_PER_TICK`). The parked flag is cleared and written to flash **before** the digit moves, and the new creep value is written to flash right after it is measured, so a power cut cannot leave a stale record. A digit that did not start parked shows the saved creep value instead of a new one. A homing `stop` aborts without raising a fault (bench `home` only).
10. **`newtendon` does not set the digit to `D_FREE`.** A new tendon changes the open count, so a disabled digit stays disabled until `home d`.
11. **`hand_is_open()` and `hand_is_holding()` skip disabled digits.** A digit disabled by `F_STALL` could otherwise keep the hand "closed" for ever.
12. **"Resting" (for the battery rules)** means no digit has been driven for `REST_S`, where a digit in `D_HOLD` does not count as driven. Otherwise a held object (HOLD_MODE DUTY) would stop the low-battery check.
13. **Self-test and faults:** a battery reading under 3 V (USB power only) raises `F_SELFTEST_BATT` instead of powering off; a real low battery shuts down as in Document 3. (`F_SELFTEST_BATT` is listed in Document 2's fault table but Document 3's `self_test` never raises it.) A hand-level fault clears all bench drives.
14. **Shut-down:** a faulted hand does not drive its motors to park itself (`shutdown(park)` only parks from `RUN`). `emergency_power_off` pulses OFF, then, if the board is still powered one second later (no soft-power module), holds the hand in `FAULT` with the motors coasting. `try_clear_fault` also re-runs the muscle calibration after `F_EMG_WEAK` and recomputes the roles.
15. **INA226 lost mid-run:** logged, battery reading falls back to the mux, the program carries on with the other limits (duty caps, stall rule, fuse). Document 3 does not say.
16. **Grip and hold currents are also capped per digit by the gearbox limit** (`GEAR_TORQUE_LIMIT_KGCM / torque_per_amp`, the Document 3 `check_limits_against_gears` rule), in General and Fine mode. With the listing's torque on option B, `GRIP_I_GENERAL_A` 0.36 A comes out about 0.32 A and a warning is logged at start-up until T2 measures the real figure.
17. **BRAKE hold:** the re-tighten pulse is non-blocking (a timer and a target count) instead of a loop.
18. **Pad calibration:** a pad counts as calibrated with two or more points; (0 mV, 0 N) is an implicit first point; above the last point the line is extended.
19. **Mode and pattern changes and thumb changes are logged as event lines** (Document 2 section 18.1 lists them; Document 3's pseudocode does not).
20. **Latency (B12) is measured by the program** (an event line each time effort starts a movement); Document 3 has only a comment.
21. **Flash writes lengthen the watchdog to 3 s** for the duration of the write (a flash page erase can take longer than 100 ms). Motors keep their last PWM during that time (storage happens at calibration, homing and shut-down).
22. **Names:** buzz names carry a `BZ_` prefix (`BZ_FAULT` and `F_*` fault codes would clash otherwise); `hold_limit` takes the digit.

## Not implemented / not verified
- No hardware run of anything. No unit tests (a host-side test of the pure logic would be a good next step).
- Optional thumb muscle channels: read, not used (see above). Wi-Fi: not used.
- MCPWM fallback for PWM: not written (LEDC pin swap only).
- `DRV8876` per-motor current: not implemented.
- The mechanical release: a design question, not code.
- The `F_SELFTEST_*` behaviours for thermistor ranges use a plausible range of -40 to 120 degrees C; the real parts may need a tighter one (T0).

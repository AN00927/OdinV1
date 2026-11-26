# 06 — Electronics and power

_Phase 1.6. Written 2026-11-21. Status: **recommendation, awaiting Ahaan's checkpoint.** Component data, power tree, pin budget and sources: `research/components/electronics_power.md` (V = verified, E = estimated there)._

## In plain terms
A $7 ESP32-S3 board is the brain. One $1 driver board per finger runs each motor. The program works out each finger's squeezing force from how hard it's driving a stopped motor, and the fingertip pads check it. A better driver board that measures each motor's current directly is the planned upgrade if testing shows we need it. Two rechargeable 18650 cells (the size in many flashlights) power everything through a protection board, a fuse and a push-button power switch the brain can also turn off. A small converter makes 5 V for the electronics, and a separate, extra-clean 3.3 V supply feeds the muscle sensors so motor noise doesn't leak into them. Until the forearm is built, the hand runs from a current-limited bench power supply.

## Terms
- **Microcontroller (MCU):** the small computer that runs the control program.
- **H-bridge / motor driver:** the switch circuit that lets the MCU drive a motor forwards or backwards at any speed.
- **PWM:** switching the motor on and off very fast (20,000 times a second). The fraction of "on" time sets the average voltage.
- **Encoder counter:** hardware that counts the motor's encoder pulses without using processor time.
- **ADC:** analog-to-digital converter: it reads a voltage (a sensor signal) as a number.
- **Mux (multiplexer):** an electronic selector that lets one ADC pin read many slow signals in turn.
- **BMS:** battery management system: a protection board that stops over-charge, over-discharge and short circuits.
- **2S:** two cells in series (7.2 V nominal, 8.4 V full, ≈ 6.0 V empty).

## 1. Microcontroller → **ESP32-S3-DevKitC-1 clone, N8R2 or N8 variant** (+1 spare)
- 4 hardware encoder counters (the 5th encoder by interrupt: ≤ 15,400 edges/s, about 3 % of one core, calc), 10 ADC1 inputs that work with the radio on, 8 PWM channels plus 2 motor-PWM units, native USB, and **Bluetooth LE for wireless logging** (V/E). Arduino IDE support.
- **Buy the N8R2 or N8 variant, not the common N16R8:** octal-PSRAM boards lose GPIO35–37, and the pin plan needs them (V).
- **ADC limit:** usable range ends at ≈ 2.9 V (±50 mV), not 3.3 V (V). Set the MyoWare gain so its envelope stays below ≈ 2.8 V, or add a ×0.82 divider.
- **Safety bonus:** Bluetooth logging means no mains-powered laptop is wired to a person wearing electrodes.
- Fallback: WeAct RP2350B core board ($4 + a $3 Bluetooth module), which runs all 5 encoders in hardware.

## 2. Motor drivers and current sensing → **best: Pololu DRV8876. First order: DRV8833 boards + duty-based force, upgrade if test T5 fails**

**Purchase rule used throughout Phase 1:** buy quality where an upgrade would be slow (AliExpress parts take 2–4 weeks, so order spares). Buy cheap where a fast upgrade exists (US vendors ship in about a week), and let a bench test decide whether to upgrade. The decision matrices pick the *best* part; the budget (≈ $300 base order against a $350 cap, `08-parts-list.md`) decides *when* to buy it.
- **Why sensing matters:** grip force is set by motor current (torque ∝ current), and a current rise also signals contact (`05`, `07`).
- **The cheap DRV8833 boards wire their current-sense pins to ground** (V). Reading current from them needs a shunt resistor, a filter, an op-amp and a mux per motor: about 30 hand-soldered analog parts, sitting next to 20 kHz motor switching, and the reading is still proportional to duty (marginal at 20 % duty).
- The **DRV8876 (Pololu #4036, $8.15, V)** gives a **continuous current signal (2.5 V/A on the Pololu board) during both drive and brake, ±5 % (V)**, plus an **adjustable hardware current limit**, so a firmware hang can't stall a gearbox or over-squeeze. One 15 × 18 mm board per motor, 2 control pins each, 4.5–37 V supply.
- Cost: ≈ $49 for 5 including shipping, against ≈ $10 for the DRV8833 route. Pololu ships from the US in about a week, so this is a fast upgrade.
- **First order: DRV8833 boards** (7: 5 + 2 spares, ≈ $6–10), one per motor with both bridges in parallel, **without per-motor current sensing**. Instead:
  - **Grip force from duty.** When a finger has stopped against an object, the motor's back-voltage is zero, so its current = duty × battery voltage ÷ winding resistance. The battery voltage is measured, and the resistance is measured per motor in T2. Accuracy is about ±20 % as the winding warms, which is enough for a light-duty hand.
  - **Contact** from the encoder (speed drops while drive continues) and from the fingertip pads (`05` §4).
  - **One INA226** on the motor supply reads total motor current and battery voltage over I2C, for a total-current limit and for logging test data.
  - **Fine mode** closes the force loop on the fingertip pads, which is where precise low force matters (keys, buttons).
  - **Hardware safety:** the watchdog resets the MCU within 100 ms if the program hangs, and the DRV8833 inputs then fall low (coast). The DRV8833's own over-current trip (2–3.3 A) is far above N20 stall, so the gearbox protection is firmware's job: duty caps, stall timers and encoder end-stops.
- **Test gate T5:** if fingertip force can't be held within ±25 % of target, or the stall protection proves unreliable, order the DRV8876 upgrade (≈ $49 incl. shipping, kept in the budget reserve). It plugs into the same perfboard positions and adds 5 analog current signals (mux channels).
- **6 V motors on a 2S pack:** firmware caps duty at 6.0 V ÷ V_battery: 71 % at 8.4 V (calc). Use slow-decay (drive/brake) PWM at 20 kHz. Fit a 470 µF bulk capacitor on the motor supply and 100 nF across each motor, and twist the motor leads (EMG noise).

## 3. Analog inputs
- EMG (2, up to 4) goes straight to ADC1 pins. Fingertip pads, battery thermistor and rail monitors share a **CD74HC4067 16-channel mux** on one ADC pin, which leaves room for the 5 current signals if the DRV8876 upgrade happens. Total motor current and battery voltage come from the INA226 over I2C (2 pins). The final pin map (all 36 GPIO pins, 34 usable plus the two USB pins) is in Document 3 §3 (`docs/build_document3.py`) and `firmware/odin_hand/src/pins.h`; the component file §3.2 has the first draft.
- No external ADC is needed (V/E).

## 4. Battery → **2S Li-ion, 2 genuine 18650 cells** (if the school allows Li-ion), bought in Stage 3
- Run on a **current-limited bench supply** for Stages 1–2 (safer, and it shows the real current draw). Buy the battery for Stage 3 (March), so it isn't on the AliExpress critical path.
- **Cells:** Samsung 25R/30Q or Molicel P28A from a US specialist (18650batterystore: $5–8 each, V). Fake "brand" cells on AliExpress are well documented (V). That's a second D-003 exception, on safety grounds. Buy 4 (2 spares) of one model and one batch, with solder tabs if offered; **never solder to bare cells**.
- **Pack:** 2S with a balancing 2S BMS (≈ 4.25 V / 2.9 V per cell, 10 A class), a 7.5 A blade fuse right after it, an XT30 connector labelled "2S ONLY", and an NTC thermistor taped to a cell. 18–22 Wh, about 6 h at a 3 W average (calc).
- **Charging:** an external 2S balance charger (the school may own one; otherwise ≈ $10–20), supervised, on a non-flammable surface or in a LiPo bag.
- **The matrix is a near-tie** with a 2S LiPo pouch (AliExpress-compliant, flat, cheaper but easier to puncture). NiMH (5 × AA) is the fallback if the school bans Li-ion. The deciding facts are school rules and whether the team can make a safe 18650 pack (Q7, new).

## 5. Power switch, regulators
- **Soft power switch:** first order an AliExpress latching push-button module with an MCU OFF input (≈ $1–3, unverified specs: must be rated for ≥ 9 V input (the 2S pack reaches 8.4 V), ≥ 3 A), plus a mini rocker switch as a fallback master switch. If the module disappoints and the Pololu driver order happens, add the Pololu Mini Pushbutton LV #2808 ($4.95, V: 3 A, reverse protection, OFF pin) to that order. With the rocker only, idle-off becomes firmware sleep, and the user turns the master switch off.
- **5 V:** MP1584 buck module (buy 2), set to 5.0 V with a meter before connecting, trimmer glued. Load ≤ 0.6 A (calc).
- **Clean 3.3 V for sensors:** a separate low-noise LDO (AP2112K-3.3 or LP5907 class) fed from 5 V through a ferrite bead. It powers only the EMG sensors, pad dividers and the mux analog side.
- Star ground: motor current returns straight to the pack; the sensor ground joins at one point.

## 6. Wiring and boards
- V1: perfboard with female headers (MCU, drivers and mux plug in and can be swapped). JST-PH leads for motors and sensors, XT30 for power, silicone wire (20 AWG main, 22–24 AWG drivers, 26–28 AWG motors, 28–30 AWG signals).
- V1.1 (optional, after Stage 2 works): a JLCPCB carrier board (≈ $15–40 for the first order, 1–3 weeks to the US), replacing the perfboard tangle.

## 7. Safety rules (carried into Document 1)
1. Genuine cells only; supervised charging; never a 1S (TP4056) charger on a 2S pack; no 3S packs (DRV parts' limits).
2. Protection layers: BMS → fuse → firmware cut-offs → soft switch → hardware current limit on each motor.
3. First power-up of any new board: bench supply limited to ≈ 0.3 A.
4. While electrodes are on a person: log over Bluetooth or from a laptop on battery, never a mains-powered laptop wired in.
5. Keep drivers, the buck and the pack away from each other and from load-bearing PLA (PLA creeps at 40 °C).
6. The power button must be reachable as an emergency stop during demos.

## 8. Decision matrices
Scored with `research/calcs/decision_matrix.py`.

### Microcontroller

| Criterion (weight) | ESP32-S3 DevKitC-1 (N8R2/N8) | WeAct RP2350B | Teensy 4.1 | Classic ESP32 |
|---|---|---|---|---|
| Safety (5) | **5** Bluetooth logging: no mains-powered laptop wired to the wearer | **4** needs an add-on Bluetooth module for untethered logging | **3** USB only: laptop tethered to the wearer unless a module is added | **5** Bluetooth logging |
| Performance (4) | **4** 4 hardware encoder counters + 1 by interrupt; ADC OK after calibration | **4** all 5 encoders in PIO hardware; 8 ADC inputs | **5** fast; 18 analog pins, no mux needed | **3** 8 encoder counters but worse ADC |
| Durability & maintenance (3) | **4** common board; spares $6–9 | **4** cheap spares | **4** well supported | **4** common |
| Size & weight (3) | **3** ≈ 63–70 × 26 mm | **4** 41 × 41 mm | **4** 61 × 18 mm | **3** ≈ 52 × 28 mm |
| Cost (3) | **5** $6–9 | **5** $4 + $3 Bluetooth module | **1** $31.50, not on AliExpress | **5** $3–5 |
| Buildability & schedule risk (4) | **4** Arduino IDE; tight pin budget (2 spare) | **3** Arduino support for this board unconfirmed | **5** plenty of pins; mature libraries | **2** too few pins without an I/O expander |
| **Weighted total** (max 110) | **93** ✔ | **87** | **82** | **81** |

Ranking: ESP32-S3 DevKitC-1 (N8R2/N8) (93) > WeAct RP2350B (87) > Teensy 4.1 (82) > Classic ESP32 (81). Equal weights: winner = ESP32-S3 DevKitC-1 (N8R2/N8). Halving or doubling any single weight never changes the winner.

### Motor drivers and per-motor current sensing

| Criterion (weight) | DRV8833 + shunt/op-amp/mux | Pololu DRV8876 (current out + limit) | DRV8833 + duty/speed estimate |
|---|---|---|---|
| Safety (5) | **3** no hardware current limit; firmware limits only | **5** adjustable hardware current limit even if firmware hangs | **3** firmware limits; one bus current sensor for a total-current check |
| Performance (4) | **4** per-motor current; reading ∝ duty, marginal at 20 % duty | **5** continuous current signal, ±5 %, no ÷duty | **3** stall current = duty × V ÷ R, ±20 % with winding heat; tip pads close the loop |
| Durability & maintenance (3) | **3** ≈ 30 hand-soldered analog parts | **4** plug-in modules | **4** few parts |
| Size & weight (3) | **3** perfboard area | **4** 15 × 18 mm each | **5** smallest |
| Cost (3) | **5** ≈ $12 for 5 + sensing | **2** ≈ $41 + shipping, not AliExpress | **5** ≈ $8–10 |
| Buildability & schedule risk (4) | **2** analog noise next to 20 kHz PWM to debug | **5** simplest wiring and firmware | **4** simple wiring; model tuned on the bench |
| **Weighted total** (max 110) | **72** | **95** ✔ | **85** |

Ranking: Pololu DRV8876 (current out + limit) (95) > DRV8833 + duty/speed estimate (85) > DRV8833 + shunt/op-amp/mux (72). Equal weights: winner = Pololu DRV8876 (current out + limit). Halving or doubling any single weight never changes the winner.

### Battery

| Criterion (weight) | 2S 18650 (genuine) + BMS | 2S LiPo pouch + BMS | 5 × NiMH AA |
|---|---|---|---|
| Safety (5) | **4** steel-cased cells resist puncture; BMS + fuse | **3** pouch can be punctured or swell; needs a charging bag | **5** safest chemistry; no BMS needed |
| Customer needs (5) | **5** light enough for a later strap-on | **5** light | **4** heavier for a strap-on |
| Performance (4) | **5** runs 6 V motors directly; high current | **5** high current | **3** sags at 4–5 A; 5 V rail needs a buck-boost |
| Durability & maintenance (3) | **4** long cell life; standard size | **3** puffs with age or abuse | **4** swap cells |
| Size & weight (3) | **4** ≈ 37 × 19 × 70 mm, ≈ 95 g | **4** flat ≈ 70 × 35 × 15 mm | **2** ≈ 135 g, bulky |
| Cost (3) | **3** ≈ $30–40 with spares and ground shipping | **4** ≈ $15–25 from AliExpress brand stores | **4** ≈ $15–20 (charger likely at school) |
| Buildability & schedule risk (4) | **3** pack must be welded or use tabbed cells; US vendor | **4** ready-made pack with balance lead | **4** holder + charger |
| **Weighted total** (max 135) | **110** ✔ | **109** | **103** |

Ranking: 2S 18650 (genuine) + BMS (110) > 2S LiPo pouch + BMS (109) > 5 × NiMH AA (103). Equal weights: winner = 2S 18650 (genuine) + BMS. Winner changes when: Safety ×0.5 → 2S LiPo pouch + BMS; Durability & maintenance ×0.5 → 2S LiPo pouch + BMS; Cost ×2 → 2S LiPo pouch + BMS; Buildability & schedule risk ×2 → 2S LiPo pouch + BMS.

## 9. Unknowns (details in the component file §5)
- Clone ESP32-S3 variant actually shipped (N8R2 vs N16R8) and its RGB LED pin.
- N20 encoder boards at 3.3 V; the motor's stall current, resistance and inductance (sets current limits).
- ESP32-S3 ADC noise with Bluetooth on and motors running (bench log).
- BMS thresholds vary between listings: test with a variable supply.
- **School rules on Li-ion** (new question Q7).

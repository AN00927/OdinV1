# Electronics and power: microcontroller, motor drivers, current sensing, battery, protection, regulators, wiring

**Project:** Odin Pro V1 (5 powered digits, fixed wrist, AliExpress/Temu parts, budget ≈ $250 total).
**Scope:** the controller board, motor drivers, motor-current sensing, battery and its protection and charging, voltage regulators, power switch, wiring, and a few cheap lab tools.
**Written:** 2026-11-21, research for Phase 1. Not yet a decision: see the open questions at the end.

**Confidence tags used on every number:**
- **V[n]:** verified against source *n* (list in §6). "V-listing" means the number comes from a seller's listing, not from a datasheet.
- **E:** estimated or assumed. This includes typical AliExpress prices (AliExpress blocks automated browsing, so none were checked live), values recalled from datasheets that were not re-opened in this session, and engineering judgement.
- **calc:** worked out here from other numbers, so it is only as good as its inputs.

Inputs taken from the team documents (via `notes/PROJECT_BRIEF.md`): EMG is read in a 2 kHz background task; there is a 100 Hz main loop; grip current is 0.80 A (General) or 0.40 A (Fine); contact is detected from a 0.12 A current jump; the total current cap is 4.5 A; the battery warns at 6.8 V, cuts off at 6.4 V and shuts down if it collapses to 5.9 V for 2 s; the battery temperature limit is 55 °C; the hand turns itself off after 15 min idle. The sensing research (`research/components/sensing_emg_haptics.md`) recommends 2 × MyoWare 2-type EMG sensors on 3.3 V with envelope output, a 1027 coin vibration motor driven through a MOSFET, and a tactile mode button.

---

## 1. Summary and recommended set

**In plain terms:** use a $6–9 ESP32-S3 board as the brain, one $1 motor-driver board per finger, and a 0.1 Ω resistor in each driver's ground wire to measure that motor's current. A 16-way switch chip feeds the slow sensors into one input pin. Power everything from two genuine 18650 cells in series (7.2 V) with a protection board, a fuse and a push-button power switch the controller can also turn off. A small regulator makes 5 V for the electronics. Buy the cells from a US battery specialist, not AliExpress, because fake cells are common there.

### Recommended set

| Job | Choice | Why | Est. cost |
| --- | --- | --- | --- |
| Microcontroller | **ESP32-S3-DevKitC-1 clone, N8R2 or N8 variant** (8 MB flash, quad or no PSRAM) | 240 MHz dual core: one core for 2 kHz EMG sampling, one for control. 4 hardware pulse counters for encoders V[8]. 20 ADC inputs, of which the 10 on ADC1 work even with Wi-Fi on V[8]. Native USB plus Bluetooth LE for wireless tuning, which keeps a mains-powered laptop off the wearer. Arduino IDE support. **N8/N8R2 matters:** boards with octal PSRAM (N16R8, N8R8) lose GPIO35–37 V[10], and this design needs them (§3.2). | $6–9 E |
| Motor drivers | **5 × generic DRV8833 dual H-bridge boards, one motor per board with both channels in parallel** (+1 spare) | DRV8833: 2.7–10.8 V supply V[1], so a 2S pack (6.0–8.4 V) is fine. 1.5 A RMS per bridge, or 3 A with the two bridges in parallel V[1]. 0.36 Ω total switch resistance V[1]. Overcurrent, overheating and undervoltage protection built in V[1]. One motor per board gives each motor its own ground wire, which is what makes the cheap current sensing below possible. | $4–8 E |
| Current sensing | **0.1 Ω, 1 W resistor ("shunt") in each driver board's ground lead → RC filter → ×10 amplifier (MCP6004 quad op-amp) → analog switch** | The cheap boards tie the chip's current-sense pins to ground V[4], so there is no other per-motor access. 0.1 Ω lifts the board's ground by at most 0.15 V at 1.5 A (calc), which is inside the DRV8833's logic margins (input low ≤ 0.7 V, input pin ≥ −0.5 V) V[1]. Resolves the 0.12 A contact jump (§2.3). | $2–4 E |
| Analog inputs | **CD74HC4067 16-channel analog switch ("mux") module** for force sensors, motor currents, battery voltage, temperature and rail monitors. EMG goes straight to ADC1 pins. | Saves 11 pins. Slow signals (100–500 Hz) don't need their own pins. An ADS1115 is not needed: it is too slow for raw EMG (860 samples/s shared by 4 channels) and many modules are fakes V[22]. | $1–2 E |
| Battery | **2S 18650 Li-ion: 2 genuine cells** (Samsung 25R $4.99–7.99, Samsung 30Q $6.99, Molicel P28A $5.99 at 18650batterystore V[15]), nickel-strip pack, cells side by side (≈ 37 × 19 × 70 mm, calc) | Runs the 6 V motors directly (with a firmware duty cap) and has plenty of current. 2 × 2.5 Ah × 3.6 V ≈ 18 Wh (calc), about 6 h at a 3 W average (calc, E load). Fake cells on AliExpress are well documented V[17]. | $25–38 incl. 2 spares + shipping E |
| Protection | **2S BMS with balancing, 10 A class** (e.g. HX-2S-JH20: cuts off above 4.25 V/cell and below 2.9 V/cell, 10 A continuous V-listing[19]) + **7.5 A blade fuse** at the pack + **XT30** pack connector | The BMS (battery management system, a protection board) stops overcharge, overdischarge and short circuits even if the firmware fails. The fuse protects the wiring. The keyed XT30 can't be plugged in backwards and is the storage disconnect. | $4–8 E |
| Charging | **External 2S balance charger** (hobby type, through the balance lead), supervised, on a fire-safe surface. The school may already own one. | Simplest and safest: a known charger with timers and balancing, and no charger circuit inside the arm. A USB-C IP2326 module (2S, 15 W class, built-in balancing per a secondary source V[18]) is a later convenience option. | $0 (school) to $40 E |
| Power switch | **Soft-latching push-button switch with an OFF input** (Pololu Mini Pushbutton LV: 2.2–16 V, 3 A continuous, reverse-voltage protection, MCU can switch it off, $4.95 V[20]; or an AliExpress latching MOSFET module, $1–3 E, unverified) | The control plan needs the controller to cut power (15 min idle, low battery). A plain switch can't do that. Slide switches (≈ 0.5 A) are too small. | $1–5 |
| 5 V rail | **MP1584 buck module** (4.5–28 V in, up to 3 A V[21]), set to 5.0 V and the trimmer glued | Small and cheap. The 5 V load is ≤ 0.6 A (§3.1). Buy two; trimmers on cheap modules drift. | $1–2 E |
| Clean 3.3 V sensor rail | **Separate 3.3 V LDO** (low-dropout regulator) fed from 5 V through a ferrite bead, only for EMG sensors, force-sensor dividers and the mux | Keeps the ESP32's radio and motor noise off the EMG supply. The ADC's ±mV accuracy (§2.1) is wasted on a noisy supply. | $1–3 E |
| Wiring | Perfboard for V1 bring-up; a JLCPCB carrier board later. JST-PH for motors and sensors, JST-XH for the balance lead, XT30 for power, silicone wire. | See §2.6. | $30–50 E |

**Subtotal for this file's scope:** ≈ $75–130 (E), or ≈ $75–90 if the school already has a charger, wire and heat-shrink. That excludes motors, EMG sensors, force sensors and tools.

**Two decisions for Ahaan:**
1. **Buying exceptions to D-003 (AliExpress only).** Recommended for the **cells** (safety). Optional for the Pololu soft switch.
2. **Fallback controller.** If the pin budget grows (more sensors, I2C devices), switch to a **WeAct RP2350B core board**: $4.21 + shipping, 48 GPIO, 41.4 × 41.1 mm V[14]; 3 PIO blocks run all 5 encoders in hardware; 24 PWM channels, 8 ADC inputs V[13]. It has no wireless, so add a $3 Bluetooth serial module (E).

---

## 2. Comparison tables

### 2.1 Microcontroller

Pin needs for this hand: 10 motor-driver inputs + 10 encoder inputs + 2–4 EMG (raw, 2 kHz) + 5 force + 5 current + battery + thermistor + mode button + vibration + LED, i.e. **≈ 24 digital + ≈ 15 analog** before using a mux.

| Board | Price | Size | PWM | 5 quadrature encoders | ADC | Arduino / logging | Fit | Conf. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **ESP32-S3-DevKitC-1 clone (N8R2/N8)** | $6–9 E | ≈ 63–70 × 26 mm E | LEDC (LED PWM controller) 8 ch + 2 MCPWM (motor PWM) units V[8] | 4 hardware counters (PCNT), each unit one counter with 2 channels, enough for one ×4 quadrature encoder V[8][11]. 5th encoder by pin interrupt: ≤ 15 k edges/s (calc, below), < 5 % of one core E. | 2 × 12-bit, 20 ch; ADC2 can't be used while Wi-Fi is on V[8]. DNL ±4, INL ±8 LSB; after calibration total error ±5 mV (0–850 mV range), ±6 mV (0–1.1 V), ±10 mV (0–1.6 V), **±50 mV (0–2.9 V)** V[8], measured with radio off and a 100 nF input cap V[8]. | Arduino-ESP32; native USB serial; BLE 5 + Wi-Fi (E). BLE only: no Bluetooth Classic serial (E). | **Recommended.** 36 GPIO on headers, 34 usable for this design (§3.2) | V/E |
| ESP32-S3-DevKitC-1 clone (N16R8, most common) | $6–9 E | same | same | same | same | same | Loses GPIO35–37 to octal PSRAM V[10]. Fits only if EMG 3–4 go through the mux; 1 spare pin. | V/E |
| ESP32-S3 Super Mini / Waveshare S3-Zero | $3–8 E | ≈ 18–23 mm E | as S3 | as S3 | as S3 | as S3 | Too few pins (≈ 13–24 E) | E |
| Classic ESP32 DevKit (WROOM-32) | $3–5 E | ≈ 52 × 28 mm E | LEDC 16 ch V[9] | **8 PCNT units** V[9]: all 5 in hardware | 18 ch V[9] (ADC1 8 ch; ADC2 blocked by Wi-Fi, E). Worse: DNL ±7, INL ±12 LSB, ±6 % chip-to-chip before calibration, inaccurate above ≈ 2450 mV at max attenuation V[9] | Bluetooth Classic serial + BLE + Wi-Fi; USB through a bridge chip | ≈ 24 usable GPIO, 4 input-only (E): **doesn't fit** without an I/O expander | V/E |
| Arduino Nano ESP32 | ≈ $20 E | 45 × 18 mm E | as S3 | as S3 | 8 analog pins E | Official Arduino | Too few pins, pricier | E |
| RP2040 (Pico, RP2040-Zero) | $2–5 E | 51 × 21 / 23 × 18 mm E | 16 ch E | PIO (programmable I/O) state machines: 8, so 5 in hardware E | **3–4 ch** (Pico: 3 on pins), ENOB ≈ 8.7, known DNL errata E | arduino-pico; USB only (Pico W adds wireless) | Too few pins and ADC inputs | E |
| RP2350A (Pico 2) | ≈ $5 E | 51 × 21 mm E | 24 ch V[13] | 12 PIO state machines V[13] | 4 ch on QFN-60 V[13] (3 on Pico 2 pins, E) | arduino-pico; Pico 2 W wireless | Too few pins (26 on headers, E) | V/E |
| **WeAct RP2350B core** | **$4.21** + ship V[14] | **41.4 × 41.1 mm** V[14] | 24 ch V[13] | 12 PIO state machines V[13]: all 5 in hardware | **8 ch** V[13], 12-bit 500 ksps; ENOB claimed ≥ 9, disputed (≈ 7.5) V-forum[13] | arduino-pico support for this board not confirmed; USB only | **Fallback.** 48 GPIO V[14]: ≈ 11 spare after a mux | V/E |
| STM32F411 "Black Pill" (WeAct) | $3–6 E | 53 × 21 mm E | many E | Timer encoder mode on TIM1–5 (E), but that leaves only ≈ 4 PWM channels (E) | ≈ 10 pins, good 12-bit ADC E | STM32duino; timer setup not beginner-friendly | Timer conflict, harder to program | E |
| Teensy 4.1 | **$31.50** (SparkFun) V[12] | ≈ 61 × 18 mm E | 35 PWM pins V[12] | 4 hardware quadrature decoders V[12] + interrupt Encoder library | 18 analog inputs; "about 10 bits" usable because of noise V[12] | Teensyduino; 480 Mbit USB V[12]; no wireless; pins not 5 V tolerant V[12] | Fits without a mux, but not on AliExpress and 4× the price (previous plan, dropped by D-002) | V |
| Teensy 4.0 | ≈ $24–33 E | 36 × 18 mm E | 31 V[12] | 4 hardware V[12] | 14 V[12] | as 4.1 | Too few pins | V/E |

**Encoder edge-rate check (calc, from assumed motor speeds):** N20 motor shafts turn ≈ 15,000–33,000 rpm free-running (E) = 250–550 rev/s. At 7 pulses per rev per channel that is 1,750–3,850 pulses/s per channel, or **7,000–15,400 edges/s per motor** at ×4 decoding. In hardware counters that is trivial. For the one interrupt-driven encoder it is ≤ 15,400 interrupts/s × ≈ 2 µs ≈ 3 % of one 240 MHz core (E). Set the PCNT glitch filter to ≈ 1 µs (E) to reject PWM noise picked up on the encoder wires.

**Do we need an external ADC?** No, for the recommended design. ADC1 handles EMG at 2 kHz, and the CD74HC4067 mux on one ADC1 pin handles the slow channels. An **ADS1115** (16-bit, 4 channels, ≤ 860 samples/s total, I2C, $1.5–3 E) only helps if fingertip-force resolution turns out to be the limit. Some ADS1115 modules are really 12-bit parts: readings step in multiples of 16, and chip markings are "BOGI" vs "BRPI" V[22]. Test on arrival.

**ADC practicalities for the ESP32-S3:**
- At the highest attenuation the usable range ends at **2.9 V, not 3.3 V** V[8]. A MyoWare ENV output that swings to its 3.3 V supply will clip. Set its gain so ENV stays below ≈ 2.8 V, or add a divider (≈ ×0.82) with a 100 nF cap at the pin (E).
- Use the 0–1.6 V range (±10 mV V[8]) for the amplified current signals.
- The ADC uses an internal reference, so force-sensor readings are not ratiometric. Measure the 3.3 V sensor rail on a mux channel and correct in software (E).
- Datasheet accuracy is measured with the radio off V[8]. Expect more noise with BLE on and motors switching, and average 4–16 samples (E).

### 2.2 Motor drivers

All candidates take 3.3 V logic unless noted. "Drop at 1 A" is the voltage lost across the driver's switches.

| Driver | Motor supply | Current per motor | Drop at 1 A | PWM limit | Current limit / sense | Pins per motor | Size | Price | Verdict | Conf. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **DRV8833, generic purple/blue board** | 2.7–10.8 V (abs max 11.8 V) V[1] | 1.5 A RMS per bridge (HTSSOP/WQFN), 2 A peak; **3 A RMS with bridges in parallel** V[1]. **The TSSOP version without a thermal pad is only 0.5 A RMS** V[1]: check the chip. Boards are usually rated 1.2 A continuous per channel V[4]. | 0.36 V typ (HS + LS 360 mΩ at 25 °C); ≈ 0.6 V hot (85 °C max values) V[1] | No input limit stated. Delay 1.1 µs, dead time 450 ns V[1], so 20 kHz is fine (calc). | **ISEN pins tied to ground on the common board: no current limit, no sense access** V[4]. Overcurrent trip 2–3.3 A, thermal shutdown, UVLO, nFAULT V[1]. | 2 PWM-capable (IN1, IN2) | ≈ 18 × 16 mm E | $0.6–1.5 E | **Recommended** (one board per motor, bridges in parallel) | V/E |
| DRV8833, Adafruit #3297 | same | 1.2 A/channel; **0.2 Ω sense resistors fitted → 1 A limit per motor**; limit = 0.2 V ÷ R V[3] | same | same | Hardware current limit built in; ASEN/BSEN pads reachable (header access not confirmed) V[3] | 2 | 26 × 18 mm V[3] | $5.95 V[3] | Good if non-AliExpress is allowed: 3 boards = $18 | V |
| DRV8833, Pololu #2130 | 2.7–10.8 V V[2] | 1.2 A cont., 2 A peak V[2] | same | – | Sense pins grounded by default; cut traces and add 1206 resistors V[2]. Reverse-battery FET V[2]. | 2 | ≈ 15 × 20 mm E | $10.95 V[2] | Too expensive | V |
| TB6612FNG (Pololu #713 / clones) | 4.5–13.5 V V[5] | 1 A cont., 3 A peak V[5] | ≈ 0.5 V E | 100 kHz V[5] | Thermal shutdown only V[5]; no current sense (E) | **3** (PWM, IN1, IN2) + shared STBY V[5] | ≈ 20 × 20 mm E | $4.95 Pololu V[5]; $1–2 clones E | OK, but 5 extra pins and no sensing | V/E |
| MX1508 | ≈ 2–10 V E | ≈ 1.5 A cont. E | not documented E | not documented E | None E | 2 | ≈ 24 × 21 mm E | $0.3–0.7 E | Poor documentation; 8.4 V is near its limit | E |
| L9110S | ≈ 2.5–12 V E | ≈ 0.8 A E | ≈ 1–2 V (bipolar outputs) E | – | None E | 2 | ≈ 29 × 23 mm E | $0.3–0.6 E | Too weak and lossy | E |
| DRV8871 (Adafruit) | 6.5–45 V E | 3.6 A peak E | ≈ 0.57 V E | – | Current limit by ILIM resistor; no sense output E | 2 | ≈ 25 × 20 mm E | ≈ $7.50 E | **Minimum supply 6.5 V: drops out on a nearly empty 2S pack** (E) | E |
| **DRV8876, Pololu #4036** | 4.5–37 V V[6] | 1.3 A cont., ≈ 2 A default limit V[6] | 0.7 V typ (350 + 350 mΩ) V[7] | 100 kHz V[7] | **Current output 1000 µA/A V[7] → 2.5 V/A on the Pololu board V[6]. Valid during drive and brake (low-side slow decay), so the reading is continuous** V[7]. Error ±5 % for 0.15–0.5 A V[7]. Adjustable current limit V[6]. | 2 (PH/EN or IN/IN) V[6] | 15 × 18 mm V[6] | **$8.15** V[6] | Best technical option; 5 × $8.15 ≈ $41 and not AliExpress | V |
| DRV8874, Pololu | 4.5–37 V E | ≈ 2.1 A cont. E | ≈ 0.2 V E | – | Current output, 450 µA/A E | 2 | 15 × 18 mm E | ≈ $10 E | As DRV8876, more current than needed | E |
| A4950 | ≈ 8–40 V E | – | – | – | – | 2 | – | $2–4 E | **Excluded:** minimum supply above the 2S pack's 7.2 V nominal (E) | E |

**Running 2S Li-ion (up to 8.4 V) and 6 V N20 motors:**
- DRV8833 recommended max 10.8 V, absolute 11.8 V V[1]: 8.4 V leaves 2.4 V margin. **Never fit a 3S pack (12.6 V)**: label the connector.
- Add a 220–470 µF low-ESR electrolytic on the motor supply near the drivers, as well as each board's 10 µF ceramic, which the datasheet requires V[1] (bulk value E).
- **Cap the duty cycle in firmware** at D_max = 6.0 V ÷ V_batt (measured): 71 % at 8.4 V, 83 % at 7.2 V, 94 % at 6.4 V (calc). Stall current then equals the rated 6 V stall current (I ≈ D·V/R at stall, calc). The control documents already cap at 4.5 V (General) and 6.0 V (Fine).
- **Use slow-decay (drive/brake) PWM.** Hold one input high and PWM the other; the motor is driven when the PWM input is low, so the drive fraction is 1 − PWM duty V[1]. Speed is more linear, the motor brakes when idle, and the current signal is clean (§2.3).
- **ESP32-S3 has only 8 LEDC channels** V[8], but only one input per motor carries PWM at a time. Use 5 LEDC channels and move each one to the other pin when the motor reverses (Arduino-ESP32 3.x `ledcAttach`/`ledcDetach`, E). Or use the 2 MCPWM units, which are designed for H-bridges (ESP-IDF brushed-DC example, E).
- PWM frequency: 20 kHz (inaudible). LEDC resolution at 20 kHz = log2(80 MHz ÷ 20 kHz) ≈ 11 bits (calc).
- Put 100 nF across each motor's terminals and twist the motor leads (E), to keep brush noise out of the EMG.

### 2.3 Motor current sensing (per motor)

The firmware needs about 0–1 A with ≈ 0.05 A resolution, because contact is a 0.12 A jump and grip is 0.4–0.8 A.

**Key physics:** in slow-decay PWM, the recirculating current flows only through the two low-side switches V[1]. A resistor in the board's ground lead (or on the ISEN pins) therefore sees the motor current only during the drive part of each cycle. After an RC filter the reading is **V = I_motor × R × D** (calc). The firmware divides by the known drive fraction D, or uses V directly as "current × duty" at a fixed duty.

| Method | Signal | Resolution / accuracy | Extra parts and pins | Cost | Pros | Cons | Conf. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A. 0.1 Ω shunt in each generic DRV8833 board's ground lead + RC + ×10 op-amp → mux** (recommended) | 0–1.5 V for 0–1.5 A × D (calc) | On the ESP32-S3 0–1.6 V range (±10 mV V[8]): a 0.12 A jump at D = 0.5 is 60 mV, so detectable (calc). At D = 0.2 it is 24 mV, marginal (calc). | 5 shunts, 2 quad op-amps (MCP6004 class, rail-to-rail, E), 5 mux channels, 0 extra pins | ≈ $2–4 E | Cheapest; AliExpress parts; no SMD rework | Board ground lifts ≤ 0.15 V (OK per V[1] logic limits, bench-test); no hardware current limit (overcurrent trip only, 2–3.3 A V[1]); needs ÷D | V/calc/E |
| B. DRV8833 ISEN resistor (0.2 Ω) on a custom PCB or Adafruit board | Pulsed 0–0.2 V, same ×D behaviour | As A with the same op-amp | Custom PCB, or $18 of Adafruit boards | ≈ $3 parts + PCB | **Hardware chopping limit I = 0.2 V ÷ R → 1.0 A (0.8–1.2 A, from the 160–240 mV trip)** V[1]: caps grip force and protects the motors even if the firmware hangs | Needs a PCB (V1.1) or non-AliExpress boards | V |
| C. INA219 module per board (high-side, I2C) | Digital, 0.1 mA steps with 0.1 Ω (E) | Excellent | 5 modules, only 4 addresses per bus (E), so 2 I2C buses = 4 pins | $1–2 each E | No op-amps, reads battery voltage too | **Doesn't fit the ESP32-S3 pin budget**; ×D still applies; PWM aliasing untested (E) | E |
| D. DRV8876 current output (Pololu) | 2.5 V/A, continuous in drive and brake V[6][7] | ±5 % (0.15–0.5 A) V[7] | 5 ADC/mux channels | $41 for 5 V[6] | No ÷D, adjustable hardware limit, simplest firmware | Cost, not AliExpress | V |
| E. ACS712 Hall module | 185 mV/A, 5 V supply E | ≈ 0.1 A noise E | 5 modules + dividers | $1–2 each E | Isolated | Too noisy for 0.12 A jumps, bulky | E |
| F. No sensor: estimate from duty and encoder speed | I = (D·V − k·ω)/R (calc) | ±20 % from winding heating (copper +0.39 %/°C, E) | 0 | $0 | Free backup; stall = speed 0 at high duty | Not a safety measurement | E |

**Starting values for method A (E, bench-tune):** shunt 0.1 Ω, 1 W (dissipation ≤ 0.23 W at 1.5 A, calc). Then 1 kΩ + 1 µF before the op-amp (≈ 160 Hz, which cuts 20 kHz ripple by ≈ 40 dB, calc), gain ×10 (91 kΩ/10 kΩ), and 100 nF at the mux input. Keep each shunt's ground return short and join all shunt grounds at one point.

### 2.4 Battery

| Option | Voltage | Energy | Mass | Size | Pros | Cons | Verdict | Conf. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **2S 18650 Li-ion** (2 × 25R/30Q/P28A) | 6.0–8.4 V, 7.2 V nominal | 18–22 Wh (calc) | ≈ 95 g cells (E) + BMS/wires | ≈ 37 × 19 × 70 mm side by side (calc). End to end it is ≈ 130 mm, too long for the 120 mm forearm (calc). | Drives the motors directly; high current (25R: 20 A rated, P28A: 35 A V[15]); standard size (D-003) | Needs a BMS, a balance charger and genuine cells; fire risk if abused | **Recommended** | V/calc/E |
| 2S RC LiPo pouch (1000–2200 mAh) | 6.0–8.4 V | 7–16 Wh (calc) | 60–120 g E | ≈ 70 × 35 × 15 mm (1500 mAh, E) | Ready-made with balance lead; brand stores on AliExpress (Ovonic, CNHL, Gens Ace, E) fit D-003; $10–20 E | No BMS inside; puncture and swelling risk; needs a LiPo charging bag | **AliExpress-compliant alternative** (add a 2S BMS or rely on firmware cutoff + fuse) | E |
| 1S 18650 + boost converter | 3.0–4.2 V → 5–6 V | 9–11 Wh (calc) | ≈ 50 g E | small | Simple USB charging (TP4056 class) | 5 motors need ≈ 4.5 A at 6 V ≈ 27 W, which is ≈ 9 A from one cell through a boost converter (calc). Cheap boosters can't do it, so brownouts. | **Rejected** | calc/E |
| 5 × NiMH AA (e.g. Eneloop) | 5.0–7.0 V, 6.0 V nominal | ≈ 12 Wh (calc) | ≈ 135 g E | 5 cells, ≈ 73 × 51 × 15 mm flat E | Safest chemistry; simple AA charger; no BMS | Heavy and bulky; sags at 4–5 A; at 5.0–5.5 V the 5 V buck drops out (needs a buck-boost) | **Fallback if the school bans Li-ion** | E |

**Genuine cells:**
- **Fakes are common on AliExpress.** A long BudgetLightForum thread documents fraud in the Liitokala AliExpress stores: cells sold as Samsung 30Q turned out to be rewrapped cheaper LG cells with lower capacity V[17]. A retailer guide flags any "18650" claiming 5000–9900 mAh as fake and notes Molicel's public counterfeit warning V[16].
- **Recommended US vendors:** 18650batterystore.com (prices V[15]: Samsung 25R $4.99 sale / $7.99 regular; 30Q $6.99; Molicel P28A $5.99), Liion Wholesale, IMR Batteries. The last two were named in the brief; their prices were not checked (E). Beware lookalike scam sites: the vendor itself warns about copies of its site V[15].
- LG HG2 and Molicel P26A prices were not found. Higher-capacity, lower-current cells (Samsung 35E, LG MJ1, ≈ 3.5 Ah, ≈ 8–10 A, E) would also be enough for our ≤ 5 A peak.
- Buy 4 cells (2 spares) of one model and one batch. Li-ion ships by ground only (E).

**Pack construction:**
- **Never solder directly to cells** (heat damages the seal and separator, E).
- Best: a spot-welded nickel-strip pack, with insulator rings ("fish paper") on the positive ends, pack heat-shrink and the BMS stuck to the pack (E). If no spot welder is available, buy cells with factory-welded solder tabs if a vendor offers them (not confirmed, E).
- Cheap spring holders are acceptable **on the bench only**: thin springs heat up at multi-amp currents and cells can shift on impact (E).
- A ready-made 2S 18650 pack from AliExpress is not recommended: the cells' origin is unknown.

### 2.5 Protection, charging, regulators, switching

| Part | Key specs | Size | Price | Notes | Conf. |
| --- | --- | --- | --- | --- | --- |
| **2S BMS with balancing (HX-2S-JH20 type)** | Cuts off above 4.25 ± 0.05 V/cell and below 2.9 ± 0.05 V/cell; 10 A continuous, 20 A peak V-listing[19]. Other listings: below 2.5–2.6 V/cell; some "2S" boards have **no balancing** V-listing[19]. | ≈ 45 × 15 mm E | $1–2 E | Firmware cuts off first (6.4 V = 3.2 V/cell); the BMS is the backstop. Its 5.8 V pack cutoff matches the firmware's 5.9 V "collapse" rule (calc). **Bench-check the thresholds with a variable supply before use** (E). | V-listing/E |
| IP2326 USB-C "5 V → 8.4 V boost charger" module | 2S/3S boost charger, 15 W class; 8 V/1.5 A at ≈ 92 % efficiency; built-in 2S balancing ≈ 20–40 mA V[18] (secondary sources; one design quotes 12 W for 2S) | ≈ 25 × 20 mm E | $1–3 E | Convenient for the later wearable. Charge only while supervised. The module's charge current is set by a resistor; check it. | V-secondary/E |
| External 2S balance charger | Charges and balances via the JST-XH balance lead; timers and cutoffs (E) | – | $10–40 E | **Recommended for V1.** Charge on a non-flammable surface in a LiPo bag, never unattended (E). | E |
| TP4056 module | **1S only** (E) | – | – | **Never use on a 2S pack.** | E |
| **Blade fuse (ATM mini) 7.5 A in an inline holder** | Placed right after the BMS P+ | ≈ 11 × 16 mm fuse E | $2–4 E | Covers the 4.5 A firmware cap + 0.5 A logic (calc); use 5 A if measured peaks allow. A PTC polyfuse (≈ 1 A hold, E) on the 5 V rail is an optional second layer. Polyfuses alone trip too slowly for the main line (E). | E |
| **MP1584 buck module** | 4.5–28 V in, 0.8–20 V out, up to 3 A V[21] | ≈ 22 × 17 mm E | $0.5–1 E | Set 5.0 V **before** connecting the board; glue the trimmer. Needs ≈ 5.5–6 V in for 5 V out (E): fine down to the 6.4 V cutoff. The chip is marked "not recommended for new designs" V[21], but modules are everywhere. | V/E |
| Mini-360 (MP2307-type) buck | 4.75–23 V in, 1.8 A V[21] | ≈ 17 × 11 mm E | $0.3–0.8 E | Smaller backup; reports of overheating near max load (E) | V/E |
| LM2596 buck module | 3 A E | ≈ 43 × 21 mm E | $1 E | Too big | E |
| Low-noise 3.3 V LDO for sensors | AMS1117-3.3 module (1 A, 1.1 V dropout, E) is cheapest. Better: AP2112K-3.3 (600 mA, E) or LP5907 (250 mA, ≈ 6.5 µV RMS noise, recalled, E) | 10–20 mm modules E | $0.3–2 E | Feed from 5 V through a ferrite bead + 10 µF + 100 nF (E). Powers EMG sensors (MyoWare 2 runs at 3.3 V per the sensing research), force dividers and the mux only. | E |
| **Soft power switch: Pololu Mini Pushbutton LV #2808** | 2.2–16 V (20 V max), 3 A continuous, reverse-voltage protection, ≈ 0.01 µA when off, **OFF pin for the MCU** V[20] | 15 × 18 mm V[20] | $4.95 V[20] | Gives the required "idle 15 min → off" and "low battery → let go → off" | V |
| AliExpress latching MOSFET switch module | Specs vary; check ≥ 9 V, ≥ 3 A, has an OFF/control input (E) | ≈ 20–30 mm E | $1–3 E | AliExpress-compliant; unverified | E |
| Mini rocker (KCD1) / toggle (MTS-102) | Rated 6 A at 125–250 V AC (E); fine for 8 V DC at ≤ 5 A (E) | ≈ 21 × 15 mm E | $0.1–0.5 E | Use as a hard master switch only if there is no soft switch; the MCU can't turn it off. **SS12D00 slide switches (≈ 0.5 A, E) are too small.** | E |
| Reverse-polarity protection | Keyed XT30 + JST-XH; the Pololu switch is reverse-protected V[20]. Otherwise a P-MOSFET in the + line (e.g. AO4407-class, −30 V, ≈ 12 A, E). Not a Schottky diode: ≈ 0.5 V × 5 A = 2.5 W lost (calc). | – | $0.3 E | | V/E |

### 2.6 Wiring and assembly

| Item | Specs | Price | Notes | Conf. |
| --- | --- | --- | --- | --- |
| Perfboard (double-sided, 5 × 7 cm) + female headers | 2.54 mm pitch | $3–6 E | V1 bring-up: plug the DevKitC, mux and op-amps into headers so they can be swapped | E |
| Custom PCB (JLCPCB, 2-layer, ≤ 100 × 100 mm, 5 pcs) | 1–3 weeks to the US; one 2025 user got Global Standard Direct in 17 days V-forum[23] | Boards ≈ $2–5 E; shipping ≈ $8–30 E; **US orders ship duties-paid with a tariff surcharge that changed several times in 2025–26** V[23] | Budget ≈ $15–40 for a first order (E). Worth it for V1.1: DRV8833 chips with sense resistors (hardware current limit), op-amps, mux, buck and connectors on one board. The chip is a thermal-pad package, so use JLC assembly (E). | V/E |
| JST-PH 2.0 mm | ≈ 2 A per pin E | $5–10 for pre-crimped leads E | Motors (N20 encoder motors often come with a 6-pin PH2.0 or ZH1.5 lead; measure on arrival), sensors | E |
| JST-XH 2.54 mm | ≈ 3 A E | $3 E | Balance lead (3-pin for 2S) | E |
| JST-SH 1.0 mm (Qwiic) | ≈ 1 A E | – | Only if an I2C sensor is added | E |
| Dupont 2.54 mm | – | $2 E | Bench only: works loose with vibration | E |
| XT30 | ≈ 15 A continuous E | $3–5 for 5 pairs E | Battery and main power | E |
| Silicone wire | 20 AWG battery → fuse → switch → distribution (≈ 10 A, E); 22–24 AWG to each driver; 26–28 AWG motor leads; 28–30 AWG signals | $8–15 for 3–4 colours E | Twisted pairs for motor leads; shielded or twisted cable for EMG | E |
| Heat-shrink kit, Kapton tape, fish-paper rings, zip ties | – | $8–12 E | | E |
| JST crimper (SN-28B / SN-2549) | – | $15–25 E | Optional if pre-crimped leads are bought | E |

**Wiring consumables total: ≈ $30–50 (E)**, less if the school stocks wire and heat-shrink.

### 2.7 Lab tools (only if the school lacks them)

| Tool | Price | Notes | Conf. |
| --- | --- | --- | --- |
| Pinecil V2 soldering iron | $25.99 "community price" at the Pine64 store V-secondary[24] | Pine64 warns of US import charges on store orders and has an Amazon US store; **no authorised AliExpress resellers, so fakes exist** V[24] | V-secondary |
| TS101 / other USB-C irons | $40–60 E | | E |
| Heat-set insert tips (M2–M5) | $8–15 E | Get the set that fits the chosen iron | E |
| Multimeter (auto-ranging) | $15–30 E | Needed to set the buck to 5.0 V and check BMS thresholds | E |
| Digital calipers | $10–25 E | D-003 says measure every part on arrival | E |
| Bench power supply, 30 V 5 A, adjustable current limit | $40–60 E | **Strongly recommended for the first power-up of every board** (set ≈ 0.3 A limit), and to test BMS cutoffs | E |
| LiPo-safe charging bag | $8–15 E | | E |

---

## 3. Power tree and pin budget

### 3.1 Power tree

```
2S Li-ion pack (2 × 18650, 6.0–8.4 V, 7.2 V nominal) + NTC thermistor taped to a cell
 ├─ JST-XH 3-pin balance lead ─────────────► external balance charger (charging only)
 └─ 2S BMS (balance; ≈4.25 V / 2.9 V per cell; 10 A) ─► P+ / P−
     └─ XT30 (keyed; unplug for storage and transport)
         └─ 7.5 A blade fuse
             └─ soft-latch push-button switch (MCU can turn it OFF)
                 └─ V_BATT rail, 6.0–8.4 V: 470 µF bulk + 100 nF
                     ├─ 5 × DRV8833 board VM (10 µF each) ─ each board's GND via 0.1 Ω shunt ─► star ground
                     │      └─ N20 motor 1–5 (PWM 20 kHz, slow decay, duty ≤ 6.0 V / V_BATT)
                     ├─ divider 100 k / 27 k → mux CH10 (8.4 V → 1.79 V, calc)
                     └─ MP1584 buck → 5.0 V (≤ 0.6 A load, calc)
                         ├─ Schottky diode → DevKitC-1 "5V" pin → on-board 3.3 V LDO
                         │      └─ 3V3_MCU: ESP32-S3, encoder boards (powered at 3.3 V!), mux logic, op-amps
                         ├─ 1027 coin vibration motor via logic-level N-MOSFET + flyback diode
                         └─ ferrite bead → low-noise 3.3 V LDO → 3V3_SENSE: EMG sensors, FSR dividers, mux analog side
                                 └─ divider 1:2 → mux CH12 (measure the sensor rail for ratiometric correction)
```

**Load budget:**

| Load | Rail | Typical | Peak | Conf. |
| --- | --- | --- | --- | --- |
| 5 × N20 motors | V_BATT | 0.1–0.3 A each moving (E) | Firmware total cap 4.5 A (team docs); grip 0.8 A each | E / docs |
| ESP32-S3 board | 3.3 V from 5 V | 40–120 mA (E) | 340 mA (Wi-Fi TX at 21 dBm) V[8]; less with BLE (E) | V/E |
| 2 × EMG sensors | 3V3_SENSE | 2–10 mA each E | – | E |
| 5 × encoders | 3V3_MCU | 3–10 mA each E | – | E |
| Vibration motor | 5 V | 60 mA at 3 V (from the sensing research) | ≈ 100 mA E | V/E |
| Mux, op-amps, LEDs, dividers | 3.3 V | < 25 mA E | – | E |
| **5 V rail total** | | ≈ 0.2–0.3 A (E) | **≈ 0.6 A** (calc): 1.6 A of margin on MP1584 | calc |
| **Battery total** | | ≈ 0.3–1 A | ≈ 4.5 A motors + ≈ 0.5 A logic ≈ **5 A** (calc) → 7.5 A fuse | calc |

**Notes on the tree:**
- **Back-feed:** clones may lack a diode between USB VBUS and the 5V pin (E, check yours). The Schottky stops the USB port and the buck feeding each other.
- **Encoder voltage:** N20 Hall encoder boards are often run at 5 V. Power them at **3.3 V**, because ESP32-S3 pins are not 5 V tolerant (E). Check that the Hall sensors work at 3.3 V.
- **Ground:** motor and shunt currents return straight to the pack's negative terminal. The sensor and ADC ground joins at one point (star ground). Never route motor current through the EMG ground (E).

### 3.2 Pin and peripheral budget: ESP32-S3-DevKitC-1, N8R2/N8

The header exposes 36 GPIO: 0–21 and 35–48 V[8][10]. GPIO19/20 are native USB V[10]; GPIO43/44 are the UART0 TX/RX labels V[10]. On octal-PSRAM boards GPIO35–37 are unavailable V[10]. On 3.3 V modules GPIO47/48 run at 3.3 V; on 1.8 V "V" modules they would not (E).

| Function | Pins | GPIO (proposal) | Peripheral | Notes |
| --- | --- | --- | --- | --- |
| EMG 1–4 (raw or envelope) | 4 | 1, 2, 4, 5 | ADC1 CH0, 1, 3, 4 V[8] | Works with Wi-Fi on. Continuous (DMA) mode at 2 kHz each is ≈ 8 k samples/s, light on the CPU (E). With 2 EMG sensors, 2 pins become spare. |
| Mux signal | 1 | 6 | ADC1 CH5 V[8] | If ADC1 can't run continuous and one-shot reads at once (open question), use GPIO11 (ADC2), which is fine with BLE/USB logging but not Wi-Fi V[8] |
| Mux select S0–S3 | 4 | 7, 8, 9, 10 | GPIO out | |
| Encoders, fingers 1–4 | 8 | 11/12, 13/14, 15/16, 17/18 | PCNT units 0–3 V[8] | Any pin works via the GPIO matrix (E) |
| Encoder, finger 5 | 2 | 21, 47 | GPIO interrupt | ≤ 15.4 k edges/s (calc) |
| Motor driver inputs (IN1/IN2 × 5) | 10 | 35, 36, 37, 39, 40, 41, 42, 45, 46, and 48 or 38 | LEDC (5 ch, pin swap) or MCPWM V[8] | 45/46 are strapping pins that must be low at boot (E). The DRV8833's 150 kΩ input pull-downs V[1] help keep them low and the motors off during reset (E: confirm on the bench). |
| Status LED | 1 | 38 (v1.1) or 48 (v1.0) V[10] | RMT (WS2812 RGB LED) | Use whichever pin your board's RGB LED is on; the other goes to the motors. Add an external LED or light pipe if the on-board LED is hidden. |
| Mode button | 1 | 44 (U0RXD) | GPIO in, pull-up | Free when programming over native USB (E) |
| Vibration MOSFET | 1 | 43 (U0TXD) | LEDC | Boot messages on TX cause a harmless twitch at reset (E) |
| USB | 2 | 19, 20 | USB serial/JTAG V[10] | Programming and logging |
| **Spare** | **2** | 0 (BOOT button), 3 (strapping) | | e.g. I2C for a future sensor |
| **Total** | **34 used + 2 spare = 36** | | | |

**Mux channels (16):**

| Channels | Use |
| --- | --- |
| 0–4 | Fingertip force 1–5 |
| 5–9 | Motor current 1–5 |
| 10 | Battery voltage |
| 11 | Battery NTC thermistor (55 °C limit) |
| 12 | 3V3_SENSE monitor |
| 13 | 5 V monitor |
| 14–15 | Spare (or EMG 3–4 on an N16R8 board) |

The mux scan budget is light (E): 12 channels × ≈ 30 µs ≈ 0.4 ms every 2–5 ms.

**Peripheral check:**
- PCNT: 4 of 4 used.
- LEDC: 6 of 8 used (5 motors + vibration) V[8].
- MCPWM: 2 units free as an alternative for the motors.
- RMT: 1 of 8 channels used V[8].
- ADC1: 5 of 10 used. ADC2 unused, so Wi-Fi logging stays possible.
- CPU: core 0 runs sampling (EMG 2 kHz, mux, 5th encoder); core 1 runs the 100 Hz control loop and BLE.

**With an N16R8 board** (the most common clone): GPIO35–37 are lost. Move EMG 3–4 to mux CH14–15 and use GPIO3, 4, 5 for motor inputs. That leaves **0 spare pins except GPIO0**, which is why N8R2/N8 is recommended. Check the listing's variant name before buying.

**RP2350B fallback check:** 10 motor + 10 encoder (PIO) + 4 EMG + 1 mux signal + 4 select + LED + button + vibration + 2 for a Bluetooth module = 34 of 48 GPIO, ≈ 14 spare (calc). Its 8 ADC inputs cover EMG, the mux and 3 spare.

---

## 4. Safety notes

1. **Cells:** genuine cells only, from specialist vendors, all the same model and batch. Store at ≈ 3.6–3.8 V/cell (E). Retire any cell that is dented, has a torn wrapper, gets hot or loses capacity (E).
2. **Charging:** supervised, on a non-flammable surface or in a LiPo bag, at 1 A or less (≤ 0.5C, E). Use a balance charger or a BMS with balancing. Never use a 1S (TP4056) charger on the pack. Never charge below 0 °C or above 45 °C (E).
3. **Protection layers, from the pack outwards:** BMS (overcharge, overdischarge, short circuit) → fuse right after the BMS → firmware cutoffs (6.8 V warn, 6.4 V cut, 5.9 V for 2 s collapse, 55 °C) → soft switch the MCU can turn off.
4. **Packaging inside the forearm:** the pack in its own printed bay, padded, away from screw tips and moving parts. No metal edges near the cells. Strain relief on all battery wires. Insulate every exposed joint with heat-shrink. PLA softens at ≈ 55–60 °C (D-004), so keep the drivers and buck away from the pack and give them airflow.
5. **No 3S packs.** The DRV8833's absolute maximum is 11.8 V V[1]; 3S is 12.6 V when full (calc). Label the connector "2S only".
6. **Grip force and pinch safety:** the duty cap plus firmware current limits set the maximum force. A hardware current limit (DRV8833 sense resistor, method B) is the stronger guarantee and is worth adding on the V1.1 PCB. The power button must be reachable during demos as an emergency stop.
7. **Electrical isolation of the wearer:** while EMG electrodes are on a person, log over BLE or from a laptop running **on battery**, not plugged into the wall (E). Never connect the bench supply's earth to the wearer's circuit.
8. **First power-up of any new board:** use a current-limited bench supply (≈ 0.3 A), not the battery. Set the buck to 5.0 V with a meter before connecting the DevKitC.
9. **Boot behaviour:** check on the bench that no motor twitches during reset or programming. If one does, move that input off the strapping/UART pins (§3.2).
10. **School rules:** ask the teacher whether Li-ion cells may be built into, charged and stored in student projects (E). NiMH is the fallback.

---

## 5. Uncertainties and how to resolve them

| # | Uncertainty | How to find out |
| --- | --- | --- |
| 1 | Whether the DRV8833 boards actually bought have ISEN grounded (assumed, per V[4]), and whether the chip is the 1.5 A HTSSOP or the 0.5 A TSSOP version V[1] | Look at the chip marking and package on arrival |
| 2 | The ESP32-S3 clone variant actually shipped (N8R2 vs N16R8), its RGB LED pin, and its USB/5V back-feed protection | Read the module can label; run the chip-info sketch; check the schematic or meter it |
| 3 | N20 encoder supply range at 3.3 V, and whether outputs are open-collector or push-pull | Bench test with a scope or a logic analyser |
| 4 | N20 stall current, winding resistance and inductance, which set the shunt, current limits and PWM ripple | Measure resistance with a meter; stall test on the bench supply |
| 5 | ESP32-S3 ADC noise with BLE on and motors switching (datasheet figures are radio-off V[8]); mux settling; whether ADC1 continuous + one-shot reads can coexist in the chosen core version | Bench test: log readings with motors running |
| 6 | Whether the ≤ 0.15 V ground lift from the shunt upsets DRV8833 logic or nFAULT at stall | Bench test at stall with a scope |
| 7 | IP2326 module charge current and balancing (secondary sources only V[18]) | Get the datasheet from LCSC; measure |
| 8 | BMS thresholds and balancing differ between listings V[19] | Test with a variable supply |
| 9 | AliExpress soft-latch module specs (Pololu #2808 is verified V[20]) | Read the listing; bench test |
| 10 | Cell prices change with sales; HG2, P26A, Liion Wholesale, IMR Batteries and shipping costs not checked | Check live before ordering |
| 11 | JLCPCB US shipping and tariff charges change often (2025–26) V[23] | Get a live quote at checkout |
| 12 | RP2350 ADC ENOB and errata on the WeAct board's chip revision; arduino-pico support for that board | Only matters if the fallback is used |
| 13 | All AliExpress prices and most module sizes are estimates (E) | Ahaan confirms listings; caliper on arrival (D-003) |
| 14 | DRV8833 board heating at > 1 A without heatsinking (boards rated 1.2 A per channel V[4]; parallel bridges help) | Thermal check at sustained grip current |
| 15 | Whether the drive ends up non-backdrivable (worm or lead screw) | If so, encoders could run single-channel (5 pins saved). Decide after the actuator study. |

---

## 6. Sources

1. TI, *DRV8833 Dual H-Bridge Motor Driver*, SLVSAR1E (2015). https://www.ti.com/lit/ds/symlink/drv8833.pdf
2. Pololu, DRV8833 Dual Motor Driver Carrier #2130. https://www.pololu.com/product/2130
3. Adafruit, DRV8833 breakout #3297 (product page and Learn guide "Pinouts"). https://www.adafruit.com/product/3297 ; https://learn.adafruit.com/adafruit-drv8833-dc-stepper-motor-driver-breakout-board/pinouts
4. Last Minute Engineers, generic DRV8833 board tutorial (AISEN/BISEN tied to ground; EEP/ULT pins). https://lastminuteengineers.com/drv8833-arduino-tutorial/
5. Pololu, TB6612FNG Dual Motor Driver Carrier #713. https://www.pololu.com/product/713
6. Pololu, DRV8876 Single Brushed DC Motor Driver Carrier #4036. https://www.pololu.com/product/4036
7. TI, *DRV887x* datasheet, SLVSDS7B (current sensing §7.3.3.1, electrical characteristics). https://www.ti.com/lit/ds/symlink/drv8876.pdf
8. Espressif, *ESP32-S3 Series Datasheet* v2.2 (peripherals §4.2, ADC §5.5, current consumption §5.6). https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf
9. Espressif, *ESP32 Series Datasheet* v5.3 (PCNT, LEDC, ADC Table 4-3). https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf
10. Espressif, ESP32-S3-DevKitC-1 v1.1 user guide. https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html
11. Espressif, ESP-IDF PCNT driver (ESP32-S3). https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/pcnt.html
12. PJRC, Teensy 4.1 page, https://www.pjrc.com/store/teensy41.html ; SparkFun Teensy 4.1 price, https://www.sparkfun.com/teensy-4-1.html
13. Raspberry Pi, RP2350 product page and brief, https://www.raspberrypi.com/products/rp2350 , https://datasheets.raspberrypi.com/rp2350/rp2350-product-brief.pdf ; ENOB discussion, https://github.com/earlephilhower/arduino-pico/discussions/2763
14. CNX Software, "Tiny WeAct RP2350B Core Board exposes all 48 I/Os" (Feb 2025). https://www.cnx-software.com/2025/02/03/tiny-weact-rp2350b-core-board-exposes-all-48-i-os-from-the-raspberry-pi-rp2350b-microcontroller/
15. 18650 Battery Store: Samsung 25R https://www.18650batterystore.com/products/samsung-25r-18650 , Molicel P28A https://www.18650batterystore.com/products/molicel-p28a , 18650 collection https://www.18650batterystore.com/collections/18650-batteries , home page lookalike-site warning https://www.18650batterystore.com/
16. 18650 Battery Store, "How to spot fake 18650 batteries". https://www.18650batterystore.com/pages/how-to-spot-fake-18650-batteries
17. BudgetLightForum, "Massive fraud on 18650s in the Liitokala AliExpress stores". https://budgetlightforum.com/t/massive-fraud-on-18650s-in-the-littokala-aliexpress-stores/51322
18. IP2326: LCSC listing https://www.lcsc.com/product-detail/C2832094.html ; done.land IP2326 notes https://done.land/components/power/powersupplies/battery/chargers/charge/powermanagementics/ip2326/
19. 2S BMS listings: https://robu.in/?p=44082 ; https://www.phippselectronics.com/support/2s-18650-lithium-battery-protection-bms-board-7-4v-10a/ ; https://docs.cirkitdesigner.com/component/f512b302-a481-45ad-bc8b-067c52fe65bd/2s-18650-li-ion-bms
20. Pololu, Mini Pushbutton Power Switch with Reverse Voltage Protection, LV #2808. https://www.pololu.com/product/2808
21. MP1584 module, https://docs.cirkitdesigner.com/component/83cbd723-fa04-48df-a77e-6a1b1abd1260/mp1584 ; MP1584EN datasheet copy (NRND note), https://static6.arrow.com/aropdfconversion/fcc83b3ea533382cd0c690fc81d08009fd0e6d12/mp1584en-lf-z.pdf ; Mini-360, https://components101.com/modules/mini360-dc-dc-buck-converter-module
22. Fake ADS1115: https://alantechreview.blogspot.com/2023/06/fake-ti-ads1115-adc-sold-as-ads1015.html ; https://forum.arduino.cc/t/ads1115-problems-or-fake/658746
23. JLCPCB US tariff FAQ, https://jlcpcb.com/help/article/us-tariff-policy-faq ; JLCPCB logistics updates, https://jlcpcb.com/blog/logistics-policy-updates-due-to-the-us-tariff-on-china ; PedalPCB forum thread (user shipping times and costs), https://forum.pedalpcb.com/threads/jlcpcb-and-tariffs.25071/
24. Pine64, Pinecil "Where to buy", https://pine64.org/documentation/Pinecil/Purchase/Where_to_buy/ ; Slickdeals price post, https://slickdeals.net/f/18334978-pinecil-smart-mini-portable-soldering-iron-version-2-25-99
25. Team inputs as condensed in `notes/PROJECT_BRIEF.md` (Documents 1–3 control settings) and `research/components/sensing_emg_haptics.md` (EMG supply, ERM, mode button).

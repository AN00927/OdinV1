# Sensing, EMG, electrodes, contact/current sensing, haptics and the mode switch: component research

**Project:** Odin Pro V1 (dual-mode myoelectric hand, 5 powered digits, fixed wrist, 3.3 V microcontroller)
**Written:** 2026-11-21 by a research sub-agent. **Status:** research input for the electronics, control and budget decisions. Nothing here has been ordered or bench-tested yet.
**Scope:** muscle (EMG) sensors, electrodes and cuff, how many EMG channels, fingertip force/contact sensing, motor-current sensing, vibration (haptic) feedback, the mode switch and the indicator LED.

**Confidence tags used on every number:**

- **V**: verified from a source checked in this session (source number in brackets, e.g. V[1]). "V-snippet" means it was read in a search-engine extract of that page, not on the full page.
- **E**: estimate. This covers typical AliExpress price ranges, which could not be checked live because AliExpress blocks automated browsing, and engineering estimates.
- **A**: assumed, from general datasheet knowledge that was not re-checked this session. Check these before relying on them.

All prices are in USD unless stated, single units, before shipping and tax. **AliExpress prices for US buyers may now include import duties**, since the US ended the low-value ("de minimis") import exemption in 2025 (A). Compare the final checkout price, not the list price.

---

## 1. Summary and recommendation

### Short glossary

- **EMG (electromyography):** the tiny electrical signal (microvolts to a few millivolts) that muscles make when they contract. Surface EMG picks it up through electrodes stuck to the skin.
- **Raw EMG:** the amplified signal itself, a fast, noisy wave centred on a mid-supply voltage. Its useful content is about 20–500 Hz.
- **Envelope (ENV):** a smoothed "how hard is the muscle working" voltage, made by rectifying (flipping negative parts positive) and low-pass filtering. It moves slowly, so the microcontroller can sample it slowly.
- **RMS (root mean square):** a firmware way to turn raw EMG into an envelope: average the squared samples over a 100–200 ms window, then take the square root.
- **Ag/AgCl electrode:** a disposable sticky pad with silver/silver-chloride contact and conductive gel, with a metal snap stud on the back.
- **FSR (force-sensing resistor):** a thin film whose resistance drops when it is pressed.
- **Shunt resistor:** a small resistor in a motor's current path. The voltage across it is proportional to the current.
- **ERM / LRA:** two kinds of vibration motor. ERM (eccentric rotating mass) is a tiny motor that spins an off-centre weight. LRA (linear resonant actuator) is a mass on a spring driven at its resonant frequency.
- **I2C:** a two-wire bus that lets many small chips share the same two microcontroller pins, each chip with its own address.

### Key findings

1. **The genuine MyoWare is about $43 each.** The MyoWare 2.0 (SparkFun DEV-21265) is retired. Its replacement, the "MyoWare 2" (DEV-27924), costs $42.95 at SparkFun V[1] and $43.50 at DigiKey V-snippet[2], with the same published specs V[1][3]. Four sensors cost about $172, which is roughly 70% of a $250 total budget; two cost about $86.
2. **The MyoWare 2 is the best fit electrically.** It has an on-board envelope output (ENV) plus raw (RAW) and rectified (RECT) outputs. It runs from 2.27–5.47 V, so it works at 3.3 V, and its ENV output swings 0 V to the supply voltage V[1][4]. Gain is adjustable by a small screwdriver potentiometer (trimmer). Electrodes snap straight onto the board, so there are no high-impedance electrode leads to pick up mains hum.
3. **Cheaper sensors with real documentation exist.** Upside Down Labs makes the Muscle BioAmp Patchy ($29.49, snaps onto the electrodes like a MyoWare, but out of stock when checked) V[8] and the Muscle BioAmp Candy (price not found) V[7]. Both have a fixed gain of 2420, a 72–720 Hz band-pass filter and work at 3.3 V. They output **raw EMG only**, so the firmware must make the envelope (sample at 0.5–1 kHz, then filter and rectify or take the RMS). That is easy on an ESP32, RP2040 or STM32.
4. **AliExpress "muscle sensor" modules (about $6–15 E; eBay $12–14 V-snippet[16]) are mostly clones of two older designs.** One is the MyoWare v1: single supply, envelope output. The other is the Advancer Muscle Sensor v3, which **needs a dual ± supply** (typically ±5 V, ±3.7 V has worked) and outputs 0 to +Vs V[15]. The dual-supply type is awkward in a battery hand: it needs a negative supply rail, and its output must be clamped to 3.3 V. Quality varies from batch to batch, so buy a spare and test each one on arrival.
5. **AD8232 "heart monitor" modules are ECG (heart) boards, not EMG boards.** Their stock filters cut off around 40 Hz and remove most EMG content V-snippet[18]. They can be converted by swapping tiny surface-mount (SMD) capacitors V-snippet[18][19], but this is not recommended.
6. **Electrodes are cheap but single-use.** Name-brand snap electrodes cost about $0.42–1.00 each (V[1][20][21]); AliExpress 50–100 packs are about $0.05–0.15 each (E). Makers say to use each electrode once V[8][20]. Plan on 3 electrodes per sensor per session.
7. **For fingertip force, the 7.6 mm round thin-film sensor (RP-C7.6-ST) fits a fingertip best.** It is 0.3 mm thick and covers 30 g–1.5 kg (about 0.3–15 N) V[32], and costs €3.30 from DFRobot via RobotShop V[33] (clones on AliExpress about $1.5–4 E). Like all FSRs it has about 10% hysteresis (it reads differently going up than coming down) and drifts under constant load V[31][32]. It is good for "touching / light / firm", not for calibrated newtons.
8. **Contact can also be detected for $0 from the motor itself:** motor current rises and encoder speed drops when a finger meets an object. Both are used in published prosthetic-hand work V[42][43][44][45]. This also protects the N20 gearboxes from stalling, so it is worth having even with FSRs.
9. **Current-sensor modules: INA219 boards offer only 4 I2C addresses (0x40/0x41/0x44/0x45)**, although the chip supports 16 V[36][37]. Five will not share one bus without a bodge, a second I2C bus, or a multiplexer. INA226 boards (about $2 E; AUD 3.30 V-snippet[39]) expose both address pins, so up to 16 can share a bus (chip V[38], module E). **The ACS712 is confirmed unsuitable:** noise limits it to about 0.11 A resolution V-snippet[41], it needs a 5 V supply (A), and the board is too big for five.
10. **Haptics: a $2 coin ERM is good enough for a demo.** A 1027 coin motor (10 × 2.7 mm, 60 mA at 3 V) V[46] driven by one small MOSFET can give "pulse on contact, pulse rate ∝ grip force". Vibrotactile grip-force feedback improves force control in several studies V[50][51][52], but the benefit depends on the task and on training V[53][54]. A DRV2605L driver board ($7.95 Adafruit V[47], about $2–4 E as a clone) is an optional upgrade, and is needed if an LRA is used.
11. **Mode switch: a momentary 6 × 6 mm tactile switch under the TPU membrane, plus a bi-colour LED or two small SMD LEDs**, costs under $1 E. A self-locking (latching) switch is not recommended under a membrane.

### Recommendation

**EMG channels: build for 2, leave room for 4.**

- Use **2 EMG channels**: one sensor on the forearm flexors, one on the extensors. They give proportional open/close (how fast or hard to close follows how hard the muscle is squeezed). The **mode switch on the hand** selects General or Fine. Optionally, **co-contraction** (both muscles at once) can cycle grip patterns inside Fine mode.
- **Reasons:**
  - This is the clinical standard. Commercial myoelectric hands "are usually controlled with two bipolar electrodes located on the flexor and extensor muscles" V[22].
  - A published 6-DOF hand ran 4 grips and 4 gestures from only 2 EMG sensors plus thumb position V[29].
  - The hand already has a physical mode switch, and EMG-based grip switching is known to be hard to learn V[23][24][25]. The second pair's job (the wrist) is gone.
  - Two sensors halve the cost, electrodes and set-up time.
- **Why not 4 now:**
  - The extra pair only pays off for independent thumb control or pattern recognition. Thumb and finger flexors sit close together and partly deep in the forearm, so two cheap surface sensors are unlikely to give a thumb signal that is cleanly separate from the fingers (A, engineering judgement; test it, see below).
  - Pattern recognition needs more channels: the clinical Coapt system uses 8 V[27]. It also needs per-session calibration and more firmware.
- **Keep the option:** reserve 2 extra analog inputs and connector positions. During the first EMG bench session, move a third sensor around the forearm while a teammate flexes only the thumb. If it gives a clean, repeatable thumb-only signal, add channels 3–4 in a later revision.

**EMG sensor choice, in order of preference:**

| Plan | Parts | Cost for 2 channels | Why |
| --- | --- | --- | --- |
| **A (recommended, lowest risk)** | 2 × MyoWare 2 (SparkFun DEV-27924) | ≈ $86 + shipping, V[1] | Envelope made in hardware, adjustable gain, snaps onto electrodes, works at 3.3 V, well documented. The earlier plan already used MyoWare, so the documents stay consistent. |
| **B (cheaper, still documented)** | 2 × Upside Down Labs Muscle BioAmp Patchy (or Candy + BioAmp cable) | ≈ $59, V[8] (Candy price not found) | Same idea at lower cost, but raw output only, so the envelope is made in firmware. Check stock (Patchy was out of stock) and shipping from India. |
| **C (cheapest, highest risk)** | 3 × AliExpress single-supply MyoWare-v1-style clones (one is a spare) | ≈ $25–45, E | Fine for learning and firmware development. Test each one on arrival. Fall back to A if noise or saturation is bad. |

**Electrodes:** 100–200 generic Ag/AgCl foam snap electrodes, 24–30 mm, from AliExpress (≈ $8–20, E). Add one name-brand pack (SparkFun $9.95/10, V[1], or Covidien H124SG $5.95/6, V[20]) as a known-good comparison for the first tests. Use an elastic hook-and-loop strap over the sensors.

**Fingertip contact and force, in layers:**

1. **Motor current plus encoder speed for contact detection on all 5 digits.** This is almost free and protects the motors. Exactly how depends on the motor-driver choice; see section 3.4.
2. **Thin-film FSRs (RP-C7.6-ST class) on the fingertips**, at least thumb, index and middle (the Fine-mode fingers), and all 5 if analog inputs allow. Cost ≈ $8–20 E for 5. They detect light touches that motor current cannot see through friction, and they drive the haptic feedback.

**Haptics:** 1 × 1027 coin ERM in the forearm strap, placed away from the electrodes, driven by a logic-level N-MOSFET with a flyback diode. Buy a 10-pack (≈ $2–5 E) for spares. Use a short pulse on contact, then a pulse rate that rises with fingertip force. A DRV2605L is optional.

**Mode switch and indicator:** a momentary 6 × 6 mm tactile switch, IP67 sealed if available, under a 1 mm TPU membrane with a printed actuator nub. Firmware toggles the mode, with a long-press for calibration. Show the mode with a 3 mm bi-colour LED or two 0603/0805 SMD LEDs shining through thin TPU.

**Indicative cost of this section's parts:**

- Plan A: ≈ $86 (EMG) + $10–20 (electrodes) + $8–20 (FSRs) + $0–12 (current sensing) + $3–6 (haptics) + $1–3 (switch/LEDs) + $3–5 (strap) ≈ **$110–150**.
- Plan C: ≈ **$55–110**.

All E except the EMG line in Plan A.

**In plain terms:** use two muscle sensors, one on each side of the forearm, as real prosthetic hands do. The genuine MyoWare is the safest choice at about $43 each. Cheaper boards exist but need more testing or more code. Put small pressure pads on the fingertips and also watch the motor current to tell when a finger touches something. Use a $1 phone-style vibration motor to buzz the wearer's arm when the hand grips. Use one push button for the mode and one LED to show it.

---

## 2. Comparison tables

### 2.1 EMG sensor modules

| Part | Output | Supply (3.3 V OK?) | Gain / filters | Electrode connection | Size | Price | Proportional control fit | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **MyoWare 2** (SparkFun DEV-27924; replaces retired MyoWare 2.0 DEV-21265) | RAW, RECT and **ENV** (envelope), each on its own pin. ENV swings 0–Vin. | 2.27–5.47 V, typ. 3.3–5 V. **Yes**: power it from 3.3 V so ENV cannot exceed the ADC range. | RAW/RECT G = 200 fixed; ENV G = 200 × R/1 kΩ (trimmer). High-pass 20.8 Hz, low-pass 498.4 Hz, envelope low-pass 3.6 Hz (first-order). CMRR 140 dB. | 3 female snaps on the board (electrodes snap on); reference via on-board snap or a cable/jumper | 37.57 × 35.90 mm | **$42.95** SparkFun; $43.50 DigiKey; $40.80 for 10+ | **Excellent.** ENV can be sampled at 100–200 Hz. The 3.6 Hz envelope adds ≈ 44 ms time constant, ≈ 0.1 s 10–90% rise (calculated). | V[1][2][3][4] |
| MyoWare 2.0 / MyoWare 2 clones | Probably the same as genuine | Probably the same | Unknown | Same form factor | Same | Unknown; ≈ $15–30 if found | Unknown | E. SparkFun deliberately withholds design files to deter counterfeits V-snippet[5], so true 2.0 clones may be rare. |
| **MyoWare v1 (AT-04-001, discontinued) and its clones** ("MyoWare Muscle Sensor" on AliExpress) | ENV (0–Vs) and RAW (centred at Vs/2) | Single supply 2.9–5.7 V, typ. 3.3 or 5 V. Yes. | Gain set by on-board trimmer (typ. 50 kΩ, max 100 kΩ) | 2 snaps on board + reference electrode on a ≈ 100 mm snap lead | 52.9 × 20.7 mm (2.1" × 0.8") | Original retired; clones ≈ $8–15 (E) | Good if built like the original | V-snippet[6] (original specs); E for clones; clone quality unknown |
| **Advancer Muscle Sensor v3** and generic "Muscle signal sensor EMG Sensor for Arduino" clones | Rectified and smoothed envelope, 0 to +Vs | **Dual ±supply**: ±5 V typical, max ±18 V, Pololu advises ≤ ±9 V; ±3.7 V was enough in their experience. Needs a negative rail and clamping to 3.3 V. | Gain trimmer | 3.5 mm jack plus 61 cm cable ending in 3 snaps | 25 × 25 mm (29 mm incl. jack) | Original discontinued. Clones: eBay $12–14 + ≈ $4–5 shipping (V-snippet[16]); AliExpress ≈ $6–15 (E); Fruugo $24–28 (V-snippet[17]) | Signal OK; power supply is a hassle | V[15] (original); E for clones |
| **Upside Down Labs Muscle BioAmp Patchy** | Raw (band-passed) | ≥ 3.3 V. Yes. | G = 2420 fixed; band-pass 72–720 Hz | Snaps directly onto electrodes, plus a reference lead; 100 cm jumper; 6 gel electrodes included | 47 × 14 mm | **$29.49** Tindie (out of stock when checked) | Good. Firmware envelope needed. | V[8] |
| **Upside Down Labs Muscle BioAmp Candy** | Raw (single OUT pin); envelope made in firmware with their example sketch | Connect VCC to 3.3 V or 5 V ("minimum input voltage 3.3–30 V" as listed, unclear). Yes. | G = 2420; band-pass 72–720 Hz | "BioAmp cable" with JST PH plug and snap leads; kit includes gel electrodes and a band | 35 × 15 mm | Not found (≈ $15–25 E) | Good. Firmware envelope needed. | V[7] specs; E price |
| **Upside Down Labs BioAmp EXG Pill** | Raw. One board does ECG, EMG, EOG or EEG; solder-bridge pads set it to EMG/ECG. | Operating 3.3 V / 5 V. "By default compatible with 5 V", and the docs mention a divider for 3.3 V. Check the output range at 3.3 V. | Gain changed with resistors R6/R12/C5 | JST PH BioAmp cable; 2 or 3 electrodes | 25.4 × 10.0 mm | ≈ $35 (Hackster), $38.75 (DigiKey) | Good, but needs configuration and firmware | V[9][10] (prices V-snippet) |
| **DFRobot Gravity Analog EMG (SEN0240, by OYMotion)** | Analog 0–3.0 V around a 1.5 V reference (filtered raw EMG, A) | 3.3–5.5 V. Yes. | Input ±1.5 mV; ≈ ×1000 and 20–500 Hz (retailer data) | **Dry** metal electrode board, 50 cm lead, PJ-342 jack | 22 × 35 mm | **$49.50** DFRobot; $69.98 RobotShop (incl. tariffs) | Good (no gel), but expensive; DFRobot forum has "unreliable, erratic readings" threads | V[12]; V-snippet[13] |
| **Seeed Grove EMG Detector** | Processed: sits at 1.5 V at rest, rises to at most 3.3 V with activity | 3.3–5 V. Yes. | Not published on pages checked | 3.5 mm jack; 1 m leads; 6 disposable electrodes included | Not confirmed | £21.84–25.85; ≈ US$30–41 | OK; sparse documentation | V-snippet[14] |
| **AD8232 ECG modules** ("heart rate monitor" kit) | Raw ECG-band signal at mid-supply | AD8232 runs at 2.0–3.5 V (A). Yes. | **Stock filters are for ECG** (low-pass around 40 Hz), which removes most EMG. Fixable by swapping SMD filter capacitors. | 3.5 mm jack + 3-lead snap cable, often included | ≈ 36 × 28 mm (E) | ≈ $3–8 including cable and electrodes (E) | **Poor without rework.** A $10 EMG clone is a better use of money. | V-snippet[18][19] (filter issue); E (price) |
| OpenBCI Ganglion (4 ch) / Cyton (8 ch) | Digitised raw EMG/EEG over radio | Battery | Research-grade 24-bit ADC (A) | Snap/touch-proof leads | n/a | Hundreds of dollars (E) | **Reference only.** Over budget. | E |

**Notes on output type and sampling.**

- **Envelope output** (MyoWare ENV, Advancer v3, probably Grove): sample each channel at **100–200 Hz**, apply a 50–100 ms moving average, then normalise per user. The ADC load is trivial and the timing is not critical.
- **Raw output** (MyoWare RAW, BioAmp boards, DFRobot, AD8232): sample at **≈ 1 kHz per channel** with a hardware timer. Then:
  1. Remove the DC offset.
  2. Band-pass about 20–450 Hz, or use the maker's IIR filter.
  3. Rectify and low-pass at 3–6 Hz, or take the RMS over a 100–200 ms window.

  Upside Down Labs' example code uses a 74.5–149.5 Hz software band-pass for EMG V[11]. That band is consistent with 500 Hz sampling (inference, A). Two raw channels at 1 kHz is easy for an ESP32, RP2040 or STM32.
- **Control delay.** Smoothing adds delay: about 0.1 s for MyoWare's 3.6 Hz envelope (calculated above), or about half the window length for an RMS window. In a 20-subject study the best overall controller delay was about 100 ms for fast hands and 125 ms for slower ones, and performance fell steadily as delay grew V[58]. Keep envelope plus firmware delay at or below about 100 ms.
- **Arm-to-hand cable.** In the stand demo the sensors are on the forearm and the controller is in or near the hand, about 0.5–1 m away. Send the *processed* sensor output down that cable, never bare electrode leads, which pick up mains hum. Use one twisted or shielded 3-wire cable (signal, supply, ground) per sensor (E, engineering judgement).

### 2.2 Electrodes, cables and cuff

| Item | Spec | Price | Pros / cons | Confidence |
| --- | --- | --- | --- | --- |
| SparkFun disposable sEMG/ECG electrodes, 24 mm | Ag/AgCl, snap | $9.95 / 10 (≈ $1.00 each) | Known good, but pricey per piece | V[1] |
| Covidien/Kendall H124SG (Adafruit) | 23.9 mm, Ag/AgCl, solid gel, snap | $5.95 / 6 (≈ $0.99 each) | Medical brand; Adafruit says dispose after every session | V[20] |
| 3M Red Dot foam snap electrodes | Ag/AgCl foam snap | $21.15 / 50 (≈ $0.42 each) at Zoro | Good mid-price brand option | V-snippet[21] |
| AD Instruments MLA1010 | Disposable ECG snap | $45 / 100 | Lab supplier | V-snippet[21] |
| **Generic AliExpress ECG electrodes, foam, snap, 24–50 mm** | Usually Ag/AgCl with hydrogel ("conductive adhesive gel") | ≈ $4–12 per 50–100 (≈ $0.05–0.15 each) | Cheapest. Gel quality and adhesion vary, and expiry dates are often missing. | E |
| "Tab" (resting ECG) electrodes, e.g. Kendall 5400 | Flat tab, no snap | $13.99 / 100 (Walmart) | **Wrong type**: needs alligator clips. Don't buy. | V-snippet[21] |
| 3-lead snap cable to 3.5 mm plug (ECG cable) | 3 snaps, ≈ 0.5–1 m | ≈ $2–5 (E) | Needed for Advancer v3 clones, AD8232 and Grove. Not needed for MyoWare 2 or Patchy (snaps on board). | E |
| Reusable dry electrodes (stainless or silver-plated snap studs, dry electrode bands) | No gel | ≈ $5–15 per set (E) | No consumables, but higher skin contact resistance, more motion noise, need firm strap pressure and slightly moist skin. MyoWare and Patchy are designed for gel pads. | E/A |
| Elastic hook-and-loop strap, 40–50 mm wide (or a phone/sports armband) | Holds sensors and cables, limits cable tug | ≈ $2–5 (E) | Reduces motion artefacts. Do not press the sensor board into the skin unevenly. | E |
| Alcohol prep pads | Skin prep | ≈ $2–4 / 100 (E) | Clean the skin, let it dry, trim hair at the sites | E |

**How often to replace electrodes:** manufacturers say single use V[8][20]. In practice, hobby users often reuse a pad 2–3 times if the liner is kept and the gel has not dried, but contact resistance and noise rise each time (A, anecdotal). Plan for ≈ 6 electrodes per session with 2 sensors (3 each). Forty test sessions plus demos is about 240 electrodes, roughly $12–25 from AliExpress (E).

**Placement** (MyoWare Advanced Guide V[5], general guidance):

- Put the two sensing electrodes **along the muscle fibre direction over the thickest part of the muscle (the "belly")**, away from the tendon end.
- Put the **reference electrode on a bony or electrically quiet spot**, for example the elbow, or on a muscle that is not involved.
- Flexor sensor: front (palm side) of the forearm, about one-third of the way down from the elbow.
- Extensor sensor: back of the forearm, at the same distance.
- Mark the sites with a skin pen so they are repeatable between sessions.

**Safety.**

- While electrodes are on a person, the electronics should be **battery-powered and not connected to anything plugged into mains**. Upside Down Labs says to unplug the laptop charger and keep at least 5 m from AC appliances V[9].
- For debugging over USB, run the laptop on battery, use a USB isolator, or send data wirelessly (ESP32 Bluetooth or Wi-Fi).
- Never place electrodes across the chest (A, standard practice for biopotential amplifiers).
- None of these boards is a medical device V-snippet[14].

### 2.3 Number of EMG channels

| Option | How it works | What commercial or research hands do | Pros for this team | Cons for this team |
| --- | --- | --- | --- | --- |
| **2 channels, direct control** (flexor + extensor), proportional | Flexor envelope closes the hand, extensor envelope opens it; speed or force ∝ signal above a threshold. One function at a time. | Clinical standard for myoelectric hands V[22]. i-Limb and similar hands use 2 sites plus "triggers" to change grip: co-contraction, hold-open, double or triple impulse V[23]. | Cheapest; quickest to put on; 2 gains to tune; easiest to explain and defend; enough for General mode. | Only one degree of freedom at a time; grip choice needs the switch or a trigger. |
| 2 channels + **co-contraction** trigger | Both channels above threshold within ≈ 100–200 ms means "switch" | Used clinically, but described as "slow, cumbersome, nonintuitive, and difficult to learn" V[23]. In one study first-attempt success for triggers ranged from 30% to 100% V[23]. | No extra hardware; a good *optional* extra (for example, cycle Fine-mode grips) | Unreliable for some people; learning it takes many sessions (7 × 45 min were not enough for reliable switching in limb-different users V[25]). Can fire by accident during strong grips V[28]. |
| 2 channels + **physical mode switch** (Odin plan) + thumb position | Switch picks General or Fine; EMG drives open/close | A 6-DOF research hand ran 4 grips and 4 gestures from 2 EMG sensors using thumb position/state plus co-contraction V[29] | Most reliable for a demo; keeps EMG simple | The wearer's other hand (or a teammate) presses the switch. That is fine for this project. |
| **4 channels, direct control** (second pair for the thumb or a finger group) | Second pair controls a second function at the same time | Not standard clinically for surface EMG (A) | Two functions at once, e.g. thumb independent of fingers | Thumb and finger muscles overlap in the forearm, so crosstalk is likely with cheap bipolar sensors (A, needs testing). Costs +$40–90, needs 6 more electrodes per session, 2 more ADC pins and more tuning. |
| **4–8 channels, pattern recognition** (classifier picks a grip from the "shape" of all channels) | Machine-learning classifier trained per session | Coapt clinical system: **8 EMG channels** (16 contacts + ground) V[27]. Home trials: broader grip use than direct control; 81.5% offline accuracy across 3–5 grips V[26]. Regression control of 2 DoF worked the same with 6 or 12 electrodes V[28]. | Impressive if it works | Needs ≥ 4–8 channels, calibration each session, and robustness work (arm position, electrode shift). A large firmware project for a Capstone timeline. |

**Verdict:** start with 2, and plan connectors and ADC inputs for 4. Decide on channels 3–4 only after the third-sensor thumb test in section 1.

### 2.4 Fingertip force and contact sensing

| Part | Size | Force range | Accuracy notes | Read-out | Price | Pros / cons | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **RP-C7.6-ST** (DFRobot SEN0297; -LT = SEN0298; Taidacent and generic clones) | **7.6 mm round, 0.3 mm thick** | 30 g–1.5 kg (≈ 0.3–15 N); triggers at 30 g (below 200 kΩ) | Unloaded > 10 MΩ; hysteresis ≈ 10% at 1 kg; drift < 5% over 24 h at 1 kg; response < 10 ms; > 1 million presses | Voltage divider into an ADC pin | €3.30 (RobotShop EU); AliExpress ≈ $1.5–4 (E) | **Best fingertip size.** Range suits a light hand. Tail must not flex at a joint. | V[32][33][35] (price E for clones) |
| Interlink **FSR 402** (genuine) | 13 mm circle (≈ 12.7 mm active), 56 mm tail; "402 Short" has a 25 mm tail | ≈ 0.2–20 N | Repeatability ±2% (one part), ±6% part-to-part (one batch); hysteresis +10%; drift < 5% per log10(time) at 1 kg | Divider; datasheet curves for R_M = 3k–100k | ≈ $6–10 (E) | Well characterised, but too wide for small fingertips; fine for the thumb pad or palm | V[31] (price E) |
| Interlink **FSR 400 / 400 Short** | 5 mm circle, 38 / 20 mm tail | ≈ 0.2–20 N | As FSR 402 | Divider | ≈ $5–8 (E) | Small, but the tiny active area needs a force-concentrating nub | V[31] (price E) |
| **FSR 402 clones** (AliExpress, "FSR402 thin film pressure sensor") | Look like FSR 402 | Claimed 0.2–20 N (seller data) | Unknown; test each one | Divider | ≈ $1–3 (E) | Cheap; part-to-part spread unknown | E |
| **RP-S5-ST** and other "RP-S" squares | ≈ 5 mm square (unconfirmed) | Not found | Not found | Divider | Not found | Not verified this session; DFRobot's RP line lists RP-S40-ST (40 mm) but no RP-S5 V-snippet[35] | Unknown |
| "Thin-film pressure sensor **conversion module**" (resistance-to-voltage board, e.g. MD0852) | ≈ 30 × 15 mm board (E) | n/a | Adjustable gain; some have a digital threshold output (DO) as well as the analog output (AO) | Gives an analog voltage, sometimes a digital output | ≈ $1–3 (E) | Not needed: one resistor and capacitor per sensor does the same job in less space | V-snippet[34] (exists); E (details) |
| **Motor-current rise** (contact or stall) | No part, or one shunt resistor | Detects a firm contact; poor at feather-light touches because gear friction and the finger spring hide them (A) | Needs a threshold that depends on PWM duty and speed; current-slope methods worked > 90% in one study V[44] | See 2.5 | $0–1 per motor | **Free and protects the motors.** Recommended on all digits. | V[42][44][45] |
| **Encoder speed drop / stall** | No part if the N20s have encoders | Contact means the speed falls toward zero while the drive is on | Used for per-finger stop on contact with no force sensors V[43] | Encoder pins into counter hardware (ESP32 PCNT, RP2040 PIO) | $0 | Robust and simple; needs encoder motors | V[43] |

**Reading an FSR.**

- Wire the FSR from 3.3 V to the ADC pin, with a measuring resistor R_M from the ADC pin to ground, and add 0.1 µF from the ADC pin to ground. V_out = 3.3 × R_M / (R_M + R_FSR) V[31].
- The Interlink curves (at 5 V) show R_M ≈ 10–30 kΩ spreads 0–1 kg well V[31]. For fingertip forces up to ≈ 10 N at 3.3 V, start with **R_M = 10 kΩ** and adjust (E).
- Sample at 50–100 Hz.
- Treat the output as **contact plus 3–4 force levels**. Calibrate each sensor with coins or a kitchen scale; hysteresis and drift of about 10% are typical V[31][32][34].

**Mounting.**

- FSRs need a flat, rigid backing and the load concentrated on the active area: add a small printed or silicone "puck" under the fingertip pad.
- Avoid bending the active area and avoid sideways (shear) loads (A, standard FSR integration guidance).
- Do not solder the tails directly, because the plastic film melts. Use crimp or clincher connectors or the factory pins (Interlink sells solder-tab and female-contact versions V[31]).
- Route the tail along the distal phalanx only, and change to fine flexible wire before any joint, so the silver traces don't crack from repeated flexing (A).

### 2.5 Motor-current sensing parts

| Part | What it measures | Interface / addresses | Size | Price | Pros / cons | Confidence |
| --- | --- | --- | --- | --- | --- | --- |
| **INA219 module** (GY-219 / CJMCU-219) with 0.1 Ω (R100) shunt | Voltage across the shunt (±320 mV → ±3.2 A with 0.1 Ω; A) and the supply voltage (0–26 V, A); 12-bit | I2C. **Typical modules give 4 addresses (0x40, 0x41, 0x44, 0x45)** via 2 solder jumpers. The chip supports 16 by tying A0/A1 to SDA/SCL, which modules don't expose. | ≈ 25 × 22 mm (E) | ≈ $1–3 (E) | Cheap, easy library. **Five on one bus is not possible without** a second I2C bus (ESP32 and RP2040 have two), an I2C multiplexer, or re-wiring an address pin. | V[36][37] (addresses); A/E (rest) |
| **INA226 module** (CJMCU-226) | 16-bit shunt (±81.92 mV full scale, A) and bus voltage (up to 36 V) | I2C. Both address pins A0/A1 on header or pads, **up to 16 addresses** (chip: each pin to GND, VS, SDA or SCL) | ≈ 20 × 15 mm (E) | AUD 3.30 (Little Bird); AliExpress ≈ $1.5–3 (E) | **Best I2C choice for 5 motors**: one bus, 5 addresses, no extra ADC pins. With 0.1 Ω, full scale ≈ 0.82 A (calculated); check it is above N20 stall current. | V[38]; V-snippet[39]; E |
| **INA3221 module** (3 channels per chip) | 3 high-side shunts | I2C, 4 addresses (A). Two boards give 6 channels. | ≈ 30 × 20 mm (E) | ≈ $2–4 (E) | Fewer boards. But **cheap boards tie the channels to a common return or ground**, so they only suit high-side sensing of loads on one shared supply. Board versions differ; check traces with a meter. | V-snippet[40]; A/E |
| **Shunt resistor + RC filter + MCU ADC** (optional op-amp) | Voltage across a 0.1–0.5 Ω low-side resistor | One ADC pin per motor | Tiny (1206 resistor) | $0.01–0.05 per resistor; MCP6002-class op-amp ≈ $0.2–0.5 (E) | Cheapest and smallest. The ESP32 ADC is poor below ≈ 0.1 V (A), so add ×5–10 op-amp gain or use a larger shunt. Uses ADC pins, which are scarce (see below). | E/A |
| **Driver chip's own sense pin** (e.g. DRV8833 AISEN/BISEN; DRV8874/DRV8876 "IPROPI" current-mirror output) | Per-bridge current | ADC pin | On the driver | $0 extra | Ideal if the chosen driver board exposes it. **Many cheap DRV8833 boards tie the sense pins straight to ground**: check the listing photos and schematic. | A (coordinate with the motor-driver study) |
| **ACS712-05B module** (Hall-effect) | 185 mV/A; noise 21 mV peak-to-peak → ≈ 0.11 A resolution | Analog; needs a 4.5–5.5 V supply (A); output centred at 2.5 V and rises toward 3.4 V, above a 3.3 V ADC range | ≈ 31 × 13 mm (E) | ≈ $1–2 (E) | **Confirmed unsuitable**: too coarse for N20 currents of tens to hundreds of mA, needs 5 V, and is too big for five. | V-snippet[41]; A/E |
| TCA9548A I2C multiplexer | Splits one I2C bus into 8 | Address 0x70–0x77 (A) | ≈ 20 × 30 mm (E) | ≈ $1–2 (E) | Lets 5 × INA219 (or several DRV2605L) share pins | A/E |

**PWM caveat** (engineering reasoning, A):

- With 20 kHz PWM and a low-side shunt in "slow decay" (brake-style recirculation), the shunt only sees current while the drive is on. The filtered voltage is therefore about duty × motor current.
- An INA on the driver's supply side also reads about duty × motor current.
- So divide the reading by duty, or use duty-dependent thresholds. An RC filter of 1 kΩ / 1 µF (corner ≈ 160 Hz) removes the PWM ripple and still responds within a few milliseconds. The INA chips average internally.

**Topology matters.** High-side sensing (INA219/226 in the supply line) separates motors only if **each motor has its own driver supply feed**. With dual-motor driver boards, one INA sees both motors on that board, so use the driver's per-bridge sense pins or low-side shunts instead.

**Analog-input budget check** (needed for the MCU decision; MCU figures are A):

| Need | Inputs |
| --- | --- |
| 2 EMG channels (4 later) | 2 (4) |
| 5 FSRs | 5 |
| 5 analog current signals, if shunts are used | 5 |
| **Total** | **12, or 14 with 4 EMG** |

- **RP2040:** 4 ADC inputs, only 3 free on a Pico.
- **ESP32 (original):** ADC1 has 8 channels usable with Wi-Fi on; ADC2 cannot be used while Wi-Fi is running.
- **ESP32-S3:** 10 ADC1 channels.
- **STM32F4 "BlackPill":** ≈ 10 inputs.

Ways around the limit: I2C current sensors (INA226) instead of analog shunts; an **ADS1115** 4-channel 16-bit I2C ADC for the FSRs (max 860 samples/s total, ≈ $2–4, A/E); or a CD74HC4067 16-channel analog multiplexer (≈ $1, E). Keep the EMG channels on native ADC pins, especially if raw output is used.

### 2.6 Haptic feedback

| Part | Size | Electrical | Price | Pros / cons | Confidence |
| --- | --- | --- | --- | --- | --- |
| **1027 coin ERM** (Adafruit 1201 or generic) | 10 mm dia × 2.7 mm | 2–5 V (rated 2.5–3.8 V). 40 mA @ 2 V, 60 mA @ 3 V, 80 mA @ 4 V, 100 mA @ 5 V. 11,000 rpm @ 5 V. | **$1.95** Adafruit; AliExpress ≈ $2–5 per 10 (E) | Cheap, peel-and-stick, easy to drive. Vibration strength and frequency change together, so encode force as **pulse rate** rather than strength. Spin-up ≈ tens of ms (A). | V[46]; E |
| 0834 / 1030 coin ERMs | 8 × 3.4 mm / 10 × 3.0 mm | ≈ 3 V, 60–90 mA (E) | ≈ $0.2–0.5 each (E) | Same idea, different size | E |
| **Simple driver**: logic-level N-MOSFET (e.g. AO3400A, SOT-23) or NPN (S8050/PN2222 + 1 kΩ base resistor) + flyback diode (1N4148/SS14) + 100 nF across the motor | Tiny | Gate or base from a PWM pin; motor supply 3–3.7 V | < $0.20 (E); ready-made "vibration motor modules" ≈ $0.5–1.5 (E) | Minimal parts. Adafruit suggests a PN2222 for full power, or a 100–1000 Ω series resistor for direct-pin weak drive V[46]. | V[46]; E |
| **DRV2605L haptic driver breakout** | Adafruit board 25.8 × 17.8 × 4.6 mm | 3–5 V logic. Drives ERM and LRA. Built-in effect library (≈ 123 effects, A), real-time playback (RTP) mode for direct strength control over I2C, automatic switch to open-loop for LRAs. **Fixed I2C address 0x5A**, so only one per bus (more need a multiplexer or a second bus). | **$7.95** Adafruit; AliExpress clones ≈ $2–4 (E) | Crisp "click" and "ramp" effects, braking and overdrive (faster start and stop), needed for an LRA. Adds an I2C device and more code. | V[47][48]; A for library count |
| **Coin LRA** (0832: 8 × 3.2 mm ≈ 235 Hz; 1040: 10 × 4 mm ≈ 170 Hz) | 8–10 mm coin | AC drive at resonance; **needs a DRV2605L-type driver** (A) | Precision Microdrives C08-005 8 mm coin LRA $5.15; DigiKey $4.6–30 (inconsistent); AliExpress ≈ $1–3 (E) | Fast, crisp, efficient, but narrow-band and needs the driver | V-snippet[49]; E |

**Is a simple ERM good enough?** Yes, for this project's demo.

What the studies show:

- Vibrotactile grip-force feedback raised the share of correct force levels for 10 people with limb loss, using coin motors V[50].
- Combined EMG and force vibration feedback gave 79.6% task success, against 53% with no feedback, in non-disabled subjects V[51].
- An array of 5 coin tactors beat a single actuator for graded force control V[52].
- A single burst-rate-modulated actuator was perceived as well as the array when the user was not also controlling the hand V[52].
- Pulsed vibrotactile force feedback helped experienced EMG users but not naive ones V[56].
- In other work the benefit appeared only in complex tasks, or disappeared after training V[53], and simple outcome feedback was as good as force feedback for routine grasping V[54].
- Vibrotactile feedback shortened task time when the user's attention was split V[55].

The practical design follows from this:

- one ERM;
- an 80–100 ms pulse at first contact;
- a pulse rate rising from about 2 to 10 Hz with the largest fingertip force;
- a continuous buzz at the force limit.

These values are design suggestions (E), to be tuned with the user.

**Placement warning** (A, engineering): mount the ERM on foam **away from the EMG electrodes**, for example on the upper-arm strap or the wrist, because vibration can create motion artefacts in the EMG. Power it from the battery side through its own transistor, so its 60–100 mA current pulses don't disturb the sensor supply.

### 2.7 Mode switch and indicator

| Part | Spec | Price | Pros / cons | Confidence |
| --- | --- | --- | --- | --- |
| **6 × 6 mm momentary tactile switch** (through-hole or SMD, height 4.3–5 mm, ≈ 160–260 gf actuation force) | Short travel (≈ 0.25 mm), clear click | ≈ $0.01–0.05 each in 100-packs (E) | **Recommended.** Use a low-force (≈ 160 gf) version under the membrane. Firmware handles toggle, debounce and long-press. | E/A |
| 6 × 6 mm **IP67 sealed tactile switch** | Sealed against sweat and dust | ≈ $0.1–0.4 each (E) | Better under a soft membrane. Check the actuation force (often higher). | E |
| 3 × 4 × 2 mm / 3 × 6 mm SMD micro tactile (top- or side-push) | Very small | ≈ $0.02–0.05 (E) | Fits a thin wall; needs a PCB or careful wiring | E |
| Self-locking (latching) push switch, 5.8 / 7 / 8.5 mm square | Push-on/push-off, ≈ 2–3 mm travel (A) | ≈ $0.05–0.2 (E) | Mode is held mechanically, even when off. Long travel is hard under a membrane, and the switch state and firmware state can disagree. **Not recommended.** | E/A |
| **3 mm bi-colour LED** (red/green, 2- or 3-lead) or 2 × 0603/0805 SMD LEDs | ≈ 2 V forward voltage, 2–5 mA through a 220–470 Ω resistor at 3.3 V (E) | ≈ $0.03–0.1 (E) | Simplest; shows clearly through 0.6–1 mm natural or white TPU | E |
| **WS2812B-2020** addressable RGB LED | 2.0 × 2.0 mm (some listings say 2.2 × 2.0 mm); data at 800 kHz | ≈ $0.05–0.15 each (E) | Any colour on one data pin. But most Worldsemi datasheet copies rate the supply at 3.7–5.3 V (the V6 revision lists 3.3–5.3 V absolute maximum), so 3.3 V operation is marginal or out of spec. Needs a tiny PCB; hard to hand-solder. Consider a plain LED instead. | V-snippet[30]; E (price) |

**Membrane design note** (E): a TPU 95A skin about 1 mm thick over a tactile switch needs a printed nub on the inside (≈ 2–3 mm diameter, ≈ 0.2–0.5 mm clearance above the switch). The force through the membrane will be higher than the switch rating. Prototype the stack and measure it with a kitchen scale.

---

## 3. Details and what to check

### 3.1 EMG modules

**On the listing:**

- **Supply:** single (VCC and GND, e.g. "3.3–5 V") or dual ("±", "+Vs/−Vs", "GND", "two 9 V batteries" in the photos). Avoid dual-supply boards unless you accept building a negative supply rail.
- **Output pins:**
  - "ENV" or "SIG", described as "envelope", "rectified" or "integrated": slow sampling is fine.
  - "RAW" only: firmware RMS is needed.
- **Gain trimmer present?** A small blue screwdriver potentiometer. Without one, saturation or weak signals can't be fixed.
- **What is included:** snap cable, electrodes, reference lead.
- **Photos:** clear enough to read the labels? Do they match the genuine layout (MyoWare v1 or Advancer v3)? Generic listings often reuse SparkFun photos while shipping a different board.
- **Seller:** rating and number of orders.

**On arrival** (battery power only, no mains-connected laptop):

1. Power at 3.3 V (single-supply boards) and measure the resting output: ENV should be near 0 V, RAW near the middle of the supply.
2. Fit fresh electrodes and do a strong flex: ENV should rise smoothly and fall back within ≈ 0.2 s.
3. Turn the gain until a maximum contraction reaches about 70–80% of 3.3 V, never pinned at the top.
4. Check the resting noise on a serial plotter: it should be a small fraction of the flex signal. A steady 50/60 Hz-like ripple means a poor reference electrode or a mains connection.
5. Test each unit; record serial number or batch and gain setting.
6. Compare one clone against one known-good sensor if possible.

### 3.2 Electrodes

**On the listing:**

- **Snap** type, not tab.
- Ag/AgCl contact.
- Diameter 24–30 mm (larger pads fit poorly on a forearm and both sensors must fit).
- Foam or cloth backing.
- Hydrogel type ("solid gel" travels better than "wet gel").
- Sealed pouches of about 25–50.
- An expiry date.

**On arrival:**

- Gel should be moist and tacky.
- Pads should stick for a full session.
- Reseal opened pouches; dried gel causes noise.

### 3.3 Fingertip FSRs

**On the listing:**

- Model and diameter (7.6 mm for RP-C7.6).
- **Force range in grams.**
- Tail length (ST short / LT long; naming inferred, A).
- Connector type (bare pins or female header).
- Thickness.
- Quantity discount for 5–10 pieces.

**On arrival:**

1. Measure each sensor unloaded with a multimeter: it should read above ≈ 10 MΩ V[32].
2. Press lightly: the reading should drop below ≈ 200 kΩ near 30 g V[32].
3. Load each sensor with 3 known weights (coins, a kitchen scale) through a small puck. Log the voltage on the actual divider, load and unload, to see hysteresis and part-to-part spread.
4. Reject outliers; buy 1–2 spares.

### 3.4 Current sensing

**On the listing:**

- Shunt value printed on the board ("R100" = 0.1 Ω, "R010" = 0.01 Ω).
- Address pins or pads (A0/A1) visible.
- 3.3 V operation.
- INA3221: which pins connect to ground (see V-snippet[40]).
- Motor driver boards: are the sense pins (xISEN) brought out, or tied to ground?

**On arrival:**

1. Run an I2C scan to confirm the address changes when the jumpers are set.
2. Measure one N20 motor at free running and at a deliberate brief stall to set the full-scale range. Keep stalls short, since N20 gearboxes and windings can be damaged by long stalls (A).
3. Repeat at 2–3 PWM duty levels to build the duty-correction table.

### 3.5 Haptics

**On the listing:**

- Rated voltage (3 V class).
- Current at the rated voltage.
- Lead length and adhesive backing.
- Diameter and thickness.
- For a DRV2605L: is it the "**L**" version? (Some boards say "DRV2605", the non-L part.)

**On arrival:**

1. Run each ERM at 3.3 V from the MOSFET stage and check it starts reliably at the lowest PWM duty you plan to use. ERMs stall below a minimum voltage.
2. For a DRV2605L: run an I2C scan for 0x5A V[48] and run the library's effect demo.

### 3.6 Switch and LEDs

**On the listing:**

- Actuation force in gf, travel, height, through-hole vs SMD, sealed or IP rating.
- Bi-colour LEDs: common-anode or common-cathode, and lead count.
- WS2812B-2020: supply range.

**On arrival:** press the switch through a printed TPU test coupon of the real thickness. Check the LED is visible through the TPU in room light.

---

## 4. Sources

Prices and specs were read on 2026-11-21. "Snippet" means the figure came from a search-engine extract of that page; the full page was not fetched.

1. SparkFun, MyoWare 2 Muscle Sensor DEV-27924 (price $42.95, supply, outputs, size, snaps; 24 mm electrode 10-pack $9.95). https://www.sparkfun.com/myoware-2-muscle-sensor.html
2. DigiKey, SparkFun DEV-27924 ($43.50, snippet). https://www.digikey.com/en/products/detail/sparkfun-electronics/DEV-27924/26769978 (regional mirror seen: digikey.co.uk)
3. SparkFun, MyoWare 2.0 Muscle Sensor DEV-21265, retired ($43.50, supply 2.27–5.47 V, size 37.57 × 35.90 mm, 3 female + 3 male snaps). https://www.sparkfun.com/myoware-2-0-muscle-sensor.html
4. SparkFun tutorial "Getting Started with the MyoWare 2.0 Muscle Sensor Ecosystem" (gain equations, ENV 0–Vin, filters, CMRR, bias current; snippet, page returns 403 to automated fetch). https://learn.sparkfun.com/tutorials/getting-started-with-the-myoware-20-muscle-sensor-ecosystem/myoware-20-muscle-sensor and https://www.sparkfun.com/myoware
5. MyoWare 2.0 Advanced Guide (PDF; electrode placement, reference electrode, specs table; read as an image) https://cdn.sparkfun.com/assets/learn_tutorials/1/9/5/6/MyoWare_v2_AdvancedGuide-Updated.pdf ; and SparkFun's MyoWare 2.0 ecosystem pages (design files withheld to deter counterfeits; snippet) https://www.sparkfun.com/myoware
6. MyoWare (v1) Muscle Sensor AT-04-001 specs: Pololu #2732 product and specs pages (2.9–5.7 V; 2.1" × 0.8"; discontinued), Core Electronics (52.9 × 20.7 mm; ≈ 100 mm snap lead), and the AT-04-001 datasheet (RAW centred at +Vs/2; gain trimmer typ. 50 kΩ, max 100 kΩ); snippets. https://www.pololu.com/product/2732/specs ; https://core-electronics.com.au/myoware-muscle-sensor.html ; https://cdn.sparkfun.com/assets/a/3/a/f/a/AT-04-001.pdf
7. Upside Down Labs docs, Muscle BioAmp Candy (gain 2420, 72–720 Hz, 3.5 × 1.5 cm, 3.3 V or 5 V, JST PH cable). https://docs.upsidedownlabs.tech/hardware/bioamp/muscle-bioamp-candy/index.html
8. Tindie, Muscle BioAmp Patchy ($29.49, gain 2420, 72–720 Hz, 47 × 14 mm, contents, out of stock; gel electrodes single-use). https://www.tindie.com/products/upsidedownlabs/muscle-bioamp-patchy-wearable-muscle-sensor/
9. Upside Down Labs docs, BioAmp EXG Pill (3.3/5 V, 25.4 × 10 mm, EMG solder-bridge, safety: unplug the laptop charger, 5 m from AC appliances). https://docs.upsidedownlabs.tech/hardware/bioamp/bioamp-exg-pill/index.html
10. BioAmp EXG Pill prices: Hackster buy page (≈ $35) and DigiKey part 0047 ($38.75), snippets. https://hackster.io/products/buy/108394 ; https://www.digikey.com/en/products/detail/upside-down-labs/0047/19525716
11. Upside Down Labs GitHub, BioAmp-EXG-Pill (software EMG band-pass 74.5–149.5 Hz in examples). https://github.com/upsidedownlabs/BioAmp-EXG-Pill
12. DFRobot wiki, Gravity Analog EMG Sensor by OYMotion SEN0240 (3.3–5.5 V, 0–3.0 V output around 1.5 V, ±1.5 mV input, dry electrodes, 22 × 35 mm). https://wiki.dfrobot.com/Analog_EMG_Sensor_by_OYMotion_SKU_SEN0240
13. SEN0240 prices and retailer specs (DFRobot $49.50; RobotShop $69.98; gain ≈ 1000, 20–500 Hz), snippets; DFRobot forum thread "Gravity EMG – unreliable, erratic readings". https://www.dfrobot.com/product-1661.html ; https://robotshop.com/products/gravity-analog-emg-sensor ; https://www.dfrobot.com/forum/topic/16860
14. Seeed wiki, Grove EMG Detector (3.3–5 V; 1.5 V rest, up to 3.3 V; 3.5 mm jack; not for medical use) and retailer prices (snippets). https://wiki.seeedstudio.com/Grove-EMG_Detector/ ; https://www.robotshop.com/products/seeedstudio-grove-emg-detector
15. Pololu, Advancer Technologies Muscle Sensor v3 #2726 (discontinued; ±5 V typ, max ±18 V, ≤ ±9 V advised, ±3.7 V worked; 0 to +Vs output; 1" × 1"; 3.5 mm jack + 24" snap cable). https://www.pololu.com/product/2726
16. eBay.de listings "Muscle signal sensor EMG Sensor for Arduino", Shenzhen sellers, ≈ US$12–14 + ≈ $4–5 shipping (snippets; pages return 403). https://www.ebay.de/itm/405924451897 ; https://www.ebay.de/itm/154922474095
17. Fruugo, "Muscle Electrical Sensor Module EMG Signal Collection" ($23.95–27.95, snippet). https://www.fruugo.co.nz/muscle-electrical-sensor-module-emg-signal-collection-compatible-arduino-electronic-development-kit/p-365015526
18. Theremino, "AD8232 for EMG" (stock module filters set for ECG; capacitor changes for EMG), snippet. https://www.theremino.com/wp-content/uploads/files/AD8232_for_EMG_ENG.pdf
19. element14 Community, "Calf muscle activity – circuit and output" (AD8232 board re-filtered for EMG, ≈ 7.2 Hz to ≈ 2.28 kHz), snippet. https://community.element14.com/challenges-projects/design-challenges/sudden-impact/b/blog/posts/part2-2---calf-muscle-activity---ckt-and-output
20. Adafruit, Muscle Sensor Surface EMG Electrodes, Covidien H124SG, pack of 6 ($5.95, 23.9 mm, dispose after each session). https://www.adafruit.com/products/2773
21. Electrode prices (snippets): Zoro 3M Red Dot snap foam 50-pack $21.15; AD Instruments disposable ECG electrodes 100-pack $45; Walmart Kendall tab electrodes 100-pack $13.99. https://www.zoro.com/3m-ecg-snap-electrode-reddot-monitoring-foam-adult-50bg-pk50-2560/i/G407662778 ; https://www.adinstruments.com/products/disposable-ecg-electrodes ; https://www.walmart.com/c/kp/kendall-electrodes
22. Hahne J. M. et al. (2018), "Simultaneous control of multiple functions of bionic hand prostheses: Performance and robustness in end users", *Science Robotics*. https://consensus.app/papers/details/w:0a1f54c8-9d5a-46d9-b175-e540420c66b7/?utm_source=claude_desktop
23. Vilarino M. et al. (2015), "Outcomes and Perception of a Conventional and Alternative Myoelectric Control Strategy: A Study of Experienced and New Multiarticulating Hand Users", *J. Prosthetics & Orthotics* 27(2):53–62 (i-Limb triggers; co-contraction "slow, cumbersome, nonintuitive"; first-attempt success figures; n = 3). https://pmc.ncbi.nlm.nih.gov/articles/PMC10947723/
24. Heerschop A. et al. (2019), "Looking beyond proportional control: The relevance of mode switching in learning to operate multi-articulating myoelectric upper-limb prostheses", *Biomed. Signal Process. Control*. https://consensus.app/papers/details/w:cdcd0a84-4738-49c2-81f2-f25a3befa162/?utm_source=claude_desktop
25. Heerschop A. et al. (2022), "Training prosthesis users to switch between modes of a multi-articulating prosthetic hand", *Disability and Rehabilitation*. https://consensus.app/papers/details/w:d6c6cc10-3208-4c09-8fa1-b23e2268ccd8/?utm_source=claude_desktop
26. Simon A. M. et al. (2022), "User Performance With a Transradial Multi-Articulating Hand Prosthesis During Pattern Recognition and Direct Control Home Use", *IEEE TNSRE*. https://consensus.app/papers/details/w:c2b35a65-17f7-4cdd-a291-3297a9c2b965/?utm_source=claude_desktop
27. Coapt Gen2 Handbook v4.0 (8 EMG channels, 16 dome contacts + ground; snippet via ManualsLib). https://www.manualslib.com/manual/1928622/Coapt-Gen2.html
28. Zhu Z. et al. (2022), "Myoelectric Control Performance of Two Degree of Freedom Hand-Wrist Prosthesis by Able-Bodied and Limb-Absent Subjects", *IEEE TNSRE* (6 vs 12 electrodes no difference; co-contraction switching can be triggered by accident). https://consensus.app/papers/details/w:6d0fd677-a9b8-4721-a9a1-93782ec5696e/?utm_source=claude_desktop
29. Jung S.-Y. et al. (2021), "Development of Multifunctional Myoelectric Hand Prosthesis System with Easy and Effective Mode Change Control Method Based on the Thumb Position and State", *Applied Sciences* (2 EMG sensors → 4 grips + 4 gestures). https://consensus.app/papers/details/w:5ca8464d-29aa-400c-965f-375534053722/?utm_source=claude_desktop
30. Worldsemi WS2812B-2020 datasheets: V6 v1.2 (TME mirror, 3.3–5.3 V absolute maximum) and other copies (3.7–5.3 V), snippets. https://www.tme.com/Document/f57342b0dc3e7d573aa1f8b6b5942fcf/WS2812B-2020-V6_V1.2_EN.pdf ; https://static.chipdip.ru/lib/471/DOC047471401.pdf
31. Interlink Electronics, FSR 400 Series Data Sheet PDS-10004-C (sizes, 0.2–20 N, repeatability, hysteresis, drift, divider equation and R_M curves, connector options). https://www.teachengineering.org/content/uconn_/activities/uconn-2662-contractions-calculations-force-resistance-activity/uconn-2662-contractions-calculations-FSR400series-datasheet.pdf
32. DFRobot wiki, Thin Film Pressure Sensor SEN0293–SEN0299 (SEN0297/0298: 0.3 mm, 30 g–1.5 kg; > 10 MΩ unloaded; ≈ 10% hysteresis; < 5% drift; < 10 ms; > 1 M cycles; trigger < 200 kΩ). https://wiki.dfrobot.com/Thin_Film_Pressure_Sensor_SKU_SEN0293_SEN0294_SEN0295_SEN0296_SEN0297_SEN0298_SEN0299
33. RobotShop EU, RP-C7.6-ST Thin Film Pressure Sensor (€3.30; 7.6 mm; 30 g–1.5 kg). https://eu.robotshop.com/products/rp-c76-st-thin-film-pressure-sensor
34. Silicon Chip, "Modules: Thin-Film Pressure Sensor", Aug 2025 (hysteresis; errors ≈ 10% or more typical), snippet; Tronic.lk, voltage conversion module MD0852 (exists; adjustable gain), snippet. https://www.siliconchip.com.au/Issue/SC/2025/August/Modules%3A+Thin-Film+Pressure+Sensor ; https://tronic.lk/product/voltage-conversion-module-for-thin-film-pressure-sensor
35. Little Bird Electronics, RP-C7.6-ST (unloaded > 10 MΩ; trigger 30 g, < 200 kΩ), snippet; Mouser DFRobot RP series overview (RP-S40-ST etc.), snippet. https://littlebirdelectronics.com.au/products/rp-c7-6-st-thin-film-pressure-sensor ; https://www.mouser.tw/new/dfrobot/dfrobot-rp-thin-film-sensors/
36. Adafruit, INA219 Current Sensor Breakout guide (addresses 0x40/0x41/0x44/0x45; up to 4 boards), snippet. https://learn.adafruit.com/adafruit-ina219-current-sensor-breakout/wiring?view=all
37. Texas Instruments, INA219 datasheet (A0/A1 to GND, VS, SDA or SCL → 16 addresses 0x40–0x4F), snippet. https://ti.com/document-viewer/INA219/datasheet
38. Texas Instruments, INA226 datasheet (address pins GND/SCL/SDA/VS, 16 addresses), snippet. https://www.ti.com/document-viewer/INA226/datasheet/GUID-CB8755D8-ECE5-4F68-8926-11F9F3E1D0EA
39. Little Bird Electronics, CJMCU-226 INA226 module (price 3.30, currency presumed AUD; 36 V bidirectional I2C), snippet. https://littlebirdelectronics.com.au/products/cjmcu-226-ina226-voltage-current-power-monitor-alarm-module-36v-bi-directional-i2c
40. Arduino Forum, INA3221 breakout threads (shared returns or ground on cheap boards; board variants; trace-cut fix), snippets. https://forum.arduino.cc/t/ina3221-breakout-board/482236 ; https://forum.arduino.cc/t/ina3221-new-variant/695293 ; https://forum.arduino.cc/t/fixing-the-ina3221-breakout-board/526947
41. ACS712 figures (185 mV/A typ; 21 mV p-p noise; VCC/2 zero; ≈ 0.11 A resolution), snippets from the Allegro datasheet mirror and Best-Microcontroller-Projects. https://www.best-microcontroller-projects.com/acs712.html ; https://www.makerguides.com/wp-content/uploads/2024/02/ACS712-Datasheet.pdf
42. Deng H. et al. (2020), "Current-Sensor-Based Contact Stiffness Detection for Prosthetic Hands", *IEEE Access*. https://consensus.app/papers/details/w:e756a266-22eb-41a4-8a1b-304ccf819907/?utm_source=claude_desktop
43. Zhao S. et al. (2026), "A Lightweight and Versatile Prosthetic Hand for Daily Grasping", *Biomimetics* (encoder speed-decay contact or near-stall detection per finger, no force sensors; 6 miniature motors, 176.6 g, ≈ 2.8 N per finger). https://consensus.app/papers/details/w:8297e3f9-870e-4139-b602-91762df259c9/?utm_source=claude_desktop
44. Marion G. et al. (2026), "A Biomimetic Myoelectric Tentacle Prosthesis with Sensorless Object Detection and Vibrotactile Feedback", arXiv (slope-based motor-current contact detection, > 90% success; threshold EMG; vibrotactile feedback). https://consensus.app/papers/details/w:e9bc8895-f58b-47a3-a2fa-c2d74dc58900/?utm_source=claude_desktop
45. Mohammadi V. et al. (2024), "Development of a Two-Finger Haptic Robotic Hand with Novel Stiffness Detection and Impedance Control", *Sensors* (FSR for first contact plus servo current for force). https://consensus.app/papers/details/w:24d982f2-71b8-4002-97f8-f39320a2a0e0/?utm_source=claude_desktop
46. Adafruit, Vibrating Mini Motor Disc #1201 (10 × 2.7 mm; 2–5 V; 40/60/80/100 mA at 2/3/4/5 V; 11,000 rpm; $1.95; PN2222 suggestion). https://www.adafruit.com/product/1201
47. Adafruit, DRV2605L Haptic Motor Controller #2305 ($7.95; 3–5 V; ERM and LRA; 25.8 × 17.8 × 4.6 mm). https://www.adafruit.com/product/2305
48. Texas Instruments, DRV2605L datasheet (ERM/LRA, real-time playback, automatic open-loop fallback for LRA), DRV2605 Device Setup Guide (7-bit address 0x5A; EN pin high first), and TI E2E threads (address fixed, cannot be changed; one unexplained 0x5B report); snippets. https://ti.com/lit/gpn/drv2605l ; https://e2e.ti.com/support/motor-drivers-group/motor-drivers/f/motor-drivers-forum/828588/drv2605l-how-to-change-address-0x5a-slave-drv2605l ; https://e2e.ti.com/support/motor-drivers-group/motor-drivers/f/motor-drivers-forum/1431846/drv2605l-wrong-i2c-address-0x5b-instead-of-0x5a
49. Precision Microdrives, C08-005 8 mm coin LRA (US$5.15 for 1–9) and DigiKey LRA listings, snippets. https://www.precisionmicrodrives.com/?p=12426 ; https://www.digikey.com.au/en/product-highlight/v/vybronics/rectangular-lra-vibration-motor
50. Witteveen H. J. B. et al. (2014), "Vibrotactile grasping force and hand aperture feedback for myoelectric forearm prosthesis users", *Prosthetics and Orthotics International*. https://consensus.app/papers/details/w:c53b62e7-a07a-4226-9b94-eb0f4056e795/?utm_source=claude_desktop
51. Gašparić F. et al. (2023), "A Novel Sensory Feedback Approach to Facilitate Both Predictive and Corrective Control of Grasping Force in Myoelectric Prostheses", *IEEE TNSRE*. https://consensus.app/papers/details/w:3a303650-8fab-4b0c-bfd6-b88973319adb/?utm_source=claude_desktop
52. Pena A. E. et al. (2019), "Effects of vibrotactile feedback and grasp interface compliance on perception and control of a sensorized myoelectric hand", *PLoS ONE*. https://consensus.app/papers/details/w:8d754639-dbf6-4015-9f17-bda48c2d063d/?utm_source=claude_desktop
53. Marković M. et al. (2018), "The clinical relevance of advanced artificial feedback in the control of a multi-functional myoelectric prosthesis", *J. NeuroEngineering and Rehabilitation*. https://consensus.app/papers/details/w:aca7b3c0-27f7-44a6-b006-b04d73789240/?utm_source=claude_desktop
54. Wilke M. A. et al. (2019), "The Interaction Between Feedback Type and Learning in Routine Grasping With Myoelectric Prostheses", *IEEE Trans. Haptics*. https://consensus.app/papers/details/w:33e8df8e-a8a1-4c6f-b33b-8ce8440dc9d0/?utm_source=claude_desktop
55. Portnoy S. et al. (2018), "Evaluation of the effects of adding vibrotactile feedback to myoelectric prosthesis users on performance and visual attention in a dual-task paradigm", *Annals of Physical and Rehabilitation Medicine*. https://consensus.app/papers/details/w:cfe6310b-cd56-4cc5-828d-b97e65b93764/?utm_source=claude_desktop
56. Chatterjee A. et al. (2008), "Quantifying Prosthesis Control Improvements Using a Vibrotactile Representation of Grip Force", IEEE TENCON. https://consensus.app/papers/details/w:37442c46-d987-460f-a8b2-9dc81faac543/?utm_source=claude_desktop
57. Thomas N. et al. (2019), "Comparison of vibrotactile and joint-torque feedback in a myoelectric upper-limb prosthesis", *J. NeuroEngineering and Rehabilitation* (vibrotactile improved stiffness discrimination, as good as joint-torque feedback). https://consensus.app/papers/details/w:bbeec52b-0415-45f4-bba4-0cbed8377d6d/?utm_source=claude_desktop
58. Farrell T. R. and Weir R. F. (2007), "The Optimal Controller Delay for Myoelectric Prostheses", *IEEE TNSRE* (20 able-bodied subjects, Box and Block Test; optimal delay ≈ 100 ms for fast and ≈ 125 ms for slower hands; performance degrades linearly with delay). https://consensus.app/papers/details/w:c550f65a-6ee1-4b9b-a69f-190a47ad4847/?utm_source=claude_desktop

---

## 5. Uncertainties and how to resolve them

| # | Uncertainty | Why it matters | How to find out |
| --- | --- | --- | --- |
| U-S1 | **AliExpress prices and clone quality are unverified.** All AliExpress numbers are E; AliExpress could not be browsed automatically. | Budget and EMG plan C | A team member checks 3–5 live listings per part (incl. shipping and import duty) and records them in the budget sheet. Buy one EMG clone early and run the 3.1 arrival test. |
| U-S2 | What changed between MyoWare 2.0 (DEV-21265) and "MyoWare 2" (DEV-27924): SparkFun shows the same specs and size, but does not say. | Wiring and docs | Read the DEV-27924 hookup guide or ask SparkFun support; check the board photo on arrival. |
| U-S3 | Muscle BioAmp Candy price and availability; Patchy out of stock. | Plan B cost | Check store.upsidedownlabs.tech, Tindie and Crowd Supply directly; include shipping from India. |
| U-S4 | Whether a cheap surface sensor can pick up a **thumb-only** signal on the forearm, separate from the fingers. | The 2 vs 4 channel decision | Bench test with a third sensor (section 1). Record the envelope for thumb-only, fingers-only and whole-hand flexion on 2–3 teammates. |
| U-S5 | N20 motor free-running and stall currents and the current change at contact: these depend on the chosen motor, gear ratio and finger mechanism. | Current-sensor range, shunt value, thresholds | Measure on the real motor and finger (section 3.4). Coordinate with the motor study. |
| U-S6 | Whether the chosen motor-driver board exposes per-bridge sense pins. | Picks between low-side shunts and INA226 | Check driver board schematic and photos (motor-driver research). |
| U-S7 | Analog-input count of the chosen MCU (RP2040: 3–4; ESP32: 8 on ADC1; ESP32-S3: 10; STM32F4: ≈ 10; all A). | May force an ADS1115 or a multiplexer | Confirm when the MCU is chosen; use the 2.5 budget table. |
| U-S8 | DRV2605L effect count (≈ 123) and 2.0–5.2 V supply are from memory (A). The fixed address 0x5A is confirmed V[48], though one forum report saw 0x5B. Clone boards may carry the non-L DRV2605. | Only matters if the DRV2605L is used | Check the TI datasheet (source 48) and run an I2C scan on arrival. |
| U-S9 | Whether ERM vibration on the arm disturbs the EMG envelope. | Haptic placement | Bench test: buzz the ERM at several distances from the electrodes with the muscle relaxed, and watch the envelope. |
| U-S10 | Fingertip FSR behaviour under a curved silicone or TPU pad (force spreading, preload from the skin). | Force thresholds and calibration | Print a test fingertip; calibrate with weights through the real pad. |
| U-S11 | Switch force through the TPU membrane and LED visibility through TPU. | Mode switch usability | Print test coupons (0.8 / 1.0 / 1.2 mm) and test them. |
| U-S12 | Electrode reuse: how many sessions a pad lasts before noise rises. | Consumables budget | Log the resting noise level for each reuse on the same pad. |
| U-S13 | Noise pickup on the 0.5–1 m cable from the forearm sensors to the controller on the stand, and whether the sensor outputs need buffering at the controller end. | EMG signal quality in the demo set-up | Bench test with the real cable length, motors running at 20 kHz PWM; compare resting noise with and without motors. |

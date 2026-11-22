# 05 — Muscle sensors, touch sensing, haptic feedback, mode switch

_Phase 1.5. Written 2026-11-21. Status: **recommendation, awaiting Ahaan's checkpoint.** Component data and sources: `research/components/sensing_emg_haptics.md` (V = verified, E = estimated there)._

## In plain terms
Two muscle sensors, one on the inside and one on the outside of the forearm, control the hand. Squeezing the inside muscles closes it; lifting the back of the hand open opens it; squeezing harder makes it move faster. This is how most real myoelectric hands work. A push button on the forearm switches between the two modes. The hand feels what it touches in two ways: it watches its own motor current, which rises when a finger meets something, and it has small pressure pads in the fingertips. A small phone-style buzzer tells the wearer how hard the hand is gripping.

## Terms
- **EMG (electromyography):** the tiny electrical signal a muscle makes when it tightens, picked up through sticky electrodes on the skin.
- **Channel / site:** one sensor and its electrode spot. A **pair** is two opposing muscles (flexors close the hand, extensors open it).
- **Envelope:** a smoothed "how hard is the muscle working" signal made from raw EMG. Some boards make it in hardware; otherwise the code makes it.
- **Co-contraction:** tightening both opposing muscles at once. It can be used as an extra "button".
- **FSR (force-sensing resistor):** a thin pad whose resistance drops when pressed.
- **ERM:** a coin-shaped vibration motor (as in phones).

## 1. How many muscle channels? → **2 (flexor + extensor), with room for 4**
- Commercial myoelectric hands are usually run from two electrodes, on the flexors and extensors (V). The second pair in the earlier plan existed for the wrist, which is gone (D-001).
- In Fine mode the second pair would have driven the thumb on its own. But thumb and finger flexors sit close together and partly deep in the forearm, so two cheap surface sensors are unlikely to give a clean thumb-only signal (judgement, to test). Pattern recognition, the other way to use more channels, needs about 8 channels in clinical systems (V).
- **Plan:** firmware and wiring support 4 channels, and the first build uses 2. In the first EMG bench session, a third sensor is moved around while a teammate flexes only the thumb. If it gives a clean, repeatable signal (contraction ÷ rest ≥ 3 : 1 *and* < 30 % crosstalk from finger flexing), channels 3–4 are added later.

## 2. Which sensor board? → **best: MyoWare 2. First order: 3 budget single-supply modules, upgrade if test T6 fails**

**Purchase rule used throughout Phase 1:** buy quality where an upgrade would be slow (AliExpress parts take 2–4 weeks, so order spares). Buy cheap where a fast upgrade exists (US vendors ship in about a week), and let a bench test decide whether to upgrade. The decision matrices pick the *best* part; the budget (≈ $300 base order against a $350 cap, `08-parts-list.md`) decides *when* to buy it.
- Genuine MyoWare 2 (SparkFun DEV-27924, which replaces the retired 2.0): **$42.95 each** (V). It runs at 3.3 V, has a hardware envelope output (sample at 100–200 Hz) plus raw, adjustable gain, and electrodes snap straight on (V).
- Upside Down Labs Muscle BioAmp: ≈ $29 (V), raw output only, so the envelope is made in firmware; stock was patchy.
- AliExpress clones: ≈ $8–15 (E), quality varies by batch. **Avoid the dual-supply (±V) "Muscle Sensor v3" type** and AD8232 heart (ECG) boards, whose filters remove most EMG (V).
- **Why the matrix prefers genuine:** the EMG signal is the part everything else depends on. A noisy sensor makes the whole demo look broken and costs weeks of debugging.
- **Why we still buy budget modules first:** the parts list can't carry the $94 genuine pair alongside everything else (`08`). Genuine MyoWare 2s ship from SparkFun in the US in about a week, so the upgrade is fast. Plan:
  1. First order: **3 single-supply MyoWare-v1-style modules** (one spare), ≈ $25–45. Check the listing says single supply with an envelope output, not "±" or AD8232.
  2. In the first week of Stage 1, run **T6** on each: contraction ÷ rest ≥ 3 : 1 on both sites, also with the motors running.
  3. If they fail, order **2 × MyoWare 2** at once (≈ $94 incl. shipping, kept in the budget reserve). Firmware is the same either way, since both have an envelope output.

## 3. Electrodes and cuff (stand demo)
- **Electrodes:** 100–200 generic Ag/AgCl foam snap electrodes, 24–30 mm, from AliExpress (≈ $8–20, E). Add one name-brand pack (≈ $6–10, V) as a known-good comparison. They're single-use: plan 3 per sensor per session.
- **Cuff:** an elastic hook-and-loop strap over the sensors on the tester's forearm. Clean the skin with an alcohol wipe first.
- **Cable to the hand:** send the processed envelope (signal, 3.3 V, GND) over a twisted 3-wire cable, never bare electrode leads (they pick up mains hum).

## 4. Touch and grip-force sensing → **motor current on every finger + fingertip pads on all five**
- **Motor current (free):** current rises and encoder speed drops when a finger meets an object. Published hands use both (V). It also protects the N20 gearboxes from stalling. How it's measured depends on the motor driver (see `06-electronics-power.md`).
- **Fingertip pads:** RP-C7.6-ST-class thin-film FSR, 7.6 mm round, 0.3 mm thick, ≈ 0.3–15 N (V), ≈ €3.30 (V) or ≈ $1.5–4 as a clone (E). About 10 % hysteresis and drift (V), so they report "touching / light / firm", not calibrated newtons. Put them on all five digits if analog inputs allow, and at least on thumb, index and middle.
- **Wiring through the finger:** wires that pass close to a joint's pivot barely stretch when it bends. Phase 2 idea: use a **hollow pin** (3 mm brass or steel tube) at the PIP and MCP and run the 2 pad wires through it.

## 5. Haptic feedback → **1 coin vibration motor (ERM) + MOSFET**
- A 1027 coin ERM (10 × 2.7 mm, ≈ 60 mA at 3 V, V) driven by a small logic-level MOSFET with a flyback diode. Buy a 10-pack (≈ $2–5, E).
- Pattern: one short pulse on contact, then a pulse rate that rises with fingertip force. Studies find vibrotactile grip feedback improves force control, but the benefit depends on the task and on training (V). This matches the team's top user complaint (no sense of grip force).
- Mount it in the forearm cuff, ≥ 30 mm from any electrode. Firmware ignores EMG during a buzz plus 30 ms, because the vibration shakes the sensors. A DRV2605L driver + LRA is an optional later upgrade.

## 6. Mode switch and indicator → **dorsal forearm, just above the wrist** (answers Q5, team to confirm)
- **Part:** momentary 6 × 6 mm tactile switch (IP67-sealed if available), under a ≈ 1 mm TPU membrane with a printed nub and a raised guard ring. A latching switch is not recommended under a membrane (V/E). **LED:** a 3 mm bi-colour LED or two small LEDs shining through thin TPU beside the button.
- **Location options:** Vivek's sketch puts it on the palm base; the poster render puts it on the forearm just below the wrist. **Recommendation: the forearm side of the wrist, on the back (dorsal) face.**
  - It keeps every switch and LED wire on the forearm side, where the electronics are, so the hand stays a removable module with fewer wires through the wrist.
  - The back of the wrist doesn't touch the desk when typing or the table when resting, which matches the team's own "below the palm, avoids accidental presses" reasoning (Improvement Factors).
  - The sound hand reaches it like a watch face.
- Test T9 (false triggers) checks it.

## 7. Decision matrices
Scored with `research/calcs/decision_matrix.py` (weights from the team's ranked criteria).

### Muscle sensors: how many channels

| Criterion (weight) | 2 channels (flexor + extensor) | 4 channels (two pairs) |
|---|---|---|
| Customer needs (5) | **4** proportional open/close + grip patterns: the clinical standard | **4** independent thumb only if a clean thumb site exists (unproven) |
| Performance (4) | **4** two strong, well-separated sites | **3** crosstalk risk between close-together forearm muscles |
| Durability & maintenance (3) | **4** fewer leads and electrodes | **3** twice the leads |
| Cost (3) | **5** half the sensors and electrodes | **2** double the sensor cost |
| Buildability & schedule risk (4) | **5** simplest calibration and firmware | **2** 4-site calibration, crosstalk tuning |
| Ergonomics (2) | **4** 6 electrodes to place | **2** 12 electrodes; longer set-up |
| **Weighted total** (max 105) | **91** ✔ | **59** |

Ranking: 2 channels (flexor + extensor) (91) > 4 channels (two pairs) (59). Equal weights: winner = 2 channels (flexor + extensor). Halving or doubling any single weight never changes the winner.

### Muscle sensors: which board

| Criterion (weight) | A: MyoWare 2 (genuine) | B: Muscle BioAmp | C: AliExpress clones |
|---|---|---|---|
| Safety (5) | **5** single 3.3 V supply, documented | **5** 3.3 V, documented | **4** unknown build quality; avoid the ± supply type |
| Customer needs (5) | **5** reliable control is the whole point of the hand | **4** good, needs firmware envelope | **3** may be noisy |
| Performance (4) | **5** hardware envelope, adjustable gain, CMRR 140 dB | **4** raw only; fixed gain 2420 | **3** varies by batch |
| Durability & maintenance (3) | **4** known part, re-orderable | **4** documented | **3** inconsistent replacements |
| Size & weight (3) | **3** 37.6 × 35.9 mm | **4** 47 × 14 mm | **3** similar |
| Cost (3) | **2** ≈ $43 each | **3** ≈ $29 each | **5** ≈ $8–15 each |
| Buildability & schedule risk (4) | **5** electrodes snap on; many examples | **3** stock + shipping uncertain; more firmware | **3** test each one; may need replacing |
| **Weighted total** (max 135) | **117** ✔ | **106** | **92** |

Ranking: A: MyoWare 2 (genuine) (117) > B: Muscle BioAmp (106) > C: AliExpress clones (92). Equal weights: winner = A: MyoWare 2 (genuine). Halving or doubling any single weight never changes the winner.

### Touch and grip-force sensing

| Criterion (weight) | Motor current + fingertip pads | Motor current only | Fingertip pads only |
|---|---|---|---|
| Safety (5) | **5** current limits stop crushing and stalls; pads catch light touch | **4** stall and crush protection | **3** no stall protection |
| Customer needs (5) | **5** buzz feedback scales with fingertip force | **3** coarse feedback only | **4** good tip feedback |
| Performance (4) | **5** contact anywhere on the finger + tip force levels | **3** tendon friction hides light touches | **3** misses palm and side contacts in a power grasp |
| Durability & maintenance (3) | **3** pad tails can break at the tip | **5** nothing in the fingers | **3** pad tails |
| Cost (3) | **3** ≈ $10–20 of pads | **5** needed anyway | **4** pads only |
| Buildability & schedule risk (4) | **3** pad pocket + wiring in each finger | **4** firmware only | **4** simple dividers |
| **Weighted total** (max 120) | **100** ✔ | **93** | **84** |

Ranking: Motor current + fingertip pads (100) > Motor current only (93) > Fingertip pads only (84). Equal weights: winner = Motor current + fingertip pads. Halving or doubling any single weight never changes the winner.

## 8. Parts from this study (feeds the parts list, `08-parts-list.md`)
| Item | Qty | Est. cost | Confidence |
|---|---|---|---|
| Single-supply MyoWare-v1-style EMG module (first order) | 3 (1 spare) | $25–45 | E |
| MyoWare 2 (SparkFun DEV-27924): **upgrade only if T6 fails** | 2 | $86 + shipping | V |
| Ag/AgCl snap electrodes, 24–30 mm, 100–200 pack + one name-brand pack | 1 + 1 | $15–30 | E |
| Thin-film FSR, 7.6 mm round (RP-C7.6-ST class) | 6 (1 spare) | $10–20 | E |
| 1027 coin ERM motor, 10-pack | 1 | $2–5 | E |
| Logic-level N-MOSFET (e.g. AO3400 / 2N7000-class) + diode | 2 | $1 | E |
| 6 × 6 mm tactile switch (sealed), assortment | 1 | $2 | E |
| 3 mm bi-colour LED (red/green), pack | 1 | $1–2 | E |
| Elastic hook-and-loop strap | 1 | $3–5 | E |
| Shielded or twisted 3-core cable, 1–2 m | 1 | $3 | E |

## 9. Unknowns
- U5: signal quality on the actual test subject (T6, ≥ 3 : 1).
- Whether a clean thumb-only EMG site exists (decides channels 3–4 later).
- FSR clone consistency; the pad pocket and its wiring in a Ø15 mm fingertip (Phase 2).
- **Import duties:** AliExpress prices for US buyers may now include duties, since the low-value exemption ended in 2025 (A). Always compare the final checkout price.

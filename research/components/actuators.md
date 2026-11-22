# Finger actuators: purchasable options, numbers and precedent

**Project:** Odin Pro V1. 5 powered digits (4 fingers + thumb flexion), tendon drive, fixed wrist, 2S Li-ion pack (6.0–8.4 V), budget ≈ $250 total, so ≲ $40–60 for all five actuators.
**Written:** 2026-11-21 by a research agent, as input to `trade-studies/01-actuator.md`. This is raw research, not a decision.

**How to read the tags**

| Tag | Meaning | How much to trust it |
|---|---|---|
| **[V n]** | Verified on a manufacturer or distributor page, a datasheet or a paper (source n, §8) | Good. Stall figures are still extrapolations. |
| **[L n]** | A seller listing, or a search-engine summary of a page I could not open | Treat as optimistic, about ±30 %. |
| **[C]** | Calculated here from cited numbers. The method is stated. | As good as its inputs. |
| **[E]** | My estimate: scaled from similar parts, or remembered from typical listings | Not checked. Check before ordering. |

**Limits of this research.** AliExpress blocks automated browsing, so every AliExpress price is an estimate [E]. The web-search quota ran out partway through. After that I could only open known pages directly, so some items rest on search-engine summaries [L].

**In plain terms**
- The cheap, standard answer still works: a small **N20 gearmotor** (a 12 mm motor with a metal gearbox) with a built-in **encoder** (a rotation counter), winding the tendon onto a small **spool** (a reel). It costs about $4–8 each.
- The motor's **power**, not its gear ratio, decides whether a finger can be both strong and fast. A cheap N20 only just has enough. It needs the full battery voltage while closing, and the spool radius has to be about 3–3.5 mm.
- A **smart bus servo** (a servo that reports its own position and load over one shared 3-wire cable) is a serious alternative. The system costs about the same, wiring is much simpler, and it gives a little less control.
- Drives that hold a grip with the power off (worm gears, lead screws) are 2–3× slower for the same motor. The off-the-shelf version (Actuonix PQ12) is $64–150 each.

**Glossary:** *Stall torque:* the twisting force when the motor is held still at full voltage. It's the most a motor can give, and it gets hot fast. *Gear ratio N:1:* the output turns N times slower and up to N times stronger. *Back-driving:* pulling on the output turns the motor backwards. *Self-locking:* it can't be back-driven. *PPR:* pulses per revolution from one encoder channel. *Quadrature (4×):* counting all edges of both encoder channels gives 4 × PPR counts. *Spool radius r:* tendon pull = torque ÷ r. *kg·cm:* 1 kg·cm = 0.0981 N·m.

---

## 1. Summary and ranking

**N20 gearmotors.** The cheapest way to meet the grip targets is the one most low-cost hands use: a small spur gearmotor winding a tendon on a spool (X-Limb and Dextra used N20-size Pololu motors; Tact used a 16 mm motor). For Odin that means a **generic 6 V N20 spur gearmotor with a Hall encoder** on a 3–3.5 mm spool. The deciding number is **peak output power**. Pulling 40 N of tendon and closing 25 mm in 0.8 s, with the grip at 60 % of stall, needs ≈ 0.5 W. Changing the ratio or the spool only trades force for speed. A generic 6 V N20 gives ≈ 0.4–0.5 W at 6 V [V5][L10→C] and ≈ 0.7 W at 7.4 V [C]. A Pololu HP/HPCB gives ≈ 1.0–1.2 W [V1]. So with generic motors there are two good choices (§4.1):
- ≈ 1:150 ("6 V 100 rpm") on a **3.0 mm** spool: 25 mm in ≈ 0.7 s.
- ≈ 1:250 ("6 V 60 rpm") on a **3.5 mm** spool: stronger and holds better, 25 mm in ≈ 0.9 s.

Both close at up to the 7.4 V pack voltage, with current limited so the gearbox never sees more than ≈ 1.5 kg·cm. No generic seller publishes a gear-strength limit. Pololu rates the same-size gearbox at **2.0 kg·cm peak, 2.5 kg·cm for 380:1 and 1000:1** [V1], and generic listings quote ≈ 1.5 kg·cm "rated" [L10]. Spur N20s are **not self-locking**, but high ratios resist back-driving. X-Limb held a ≈ 10 kg hook load in brake mode with 1000:1 Pololu motors [V33], while Tact (64:1) had to keep drawing power to hold [V31].

**Bus servos and the rest.** The strongest alternative is a **Feetech micro serial-bus servo**: the SC09/SCS0009 at $8.99 [V25], or the SCS2332, which has twice the torque [V28]. It replaces motor + encoder + H-bridge (motor driver) + current sensor with one part on a 3-wire daisy-chained bus, for a similar system cost (§4.3). Against it:
- The SC09 is marginal at 40 N: ≈ 47 N stall on the 4.8 mm pulley its 300° range allows, and only 0.7 kg·cm rated continuous [V25][C].
- It holds actively (≈ 0.4–0.85 A).
- Its "load" reading is an uncalibrated effort estimate.
- Adopting it would rewrite the electronics and control documents.

Self-locking drives (N20 worm, N20 lead screw, Actuonix PQ12) hold for free, but at N20 size they are 2–3× slower for the same force. A self-locking drive must waste more than half of its power in friction [C]. Analog micro servos (SG90/MG90S) can't reach 35–40 N over a 25 mm stroke. An MG996R can, but weighs 55 g.

**Ranking (my judgement):**
1. **Generic 6 V N20 + Hall encoder.** Bench-test ≈ 1:150 and ≈ 1:250. Cheapest, smallest, matches the current electronics plan, and has the most precedent.
2. **Feetech micro bus servo (SCS2332, or SC09 if cost matters).** Buy one or two for the same one-finger test. If it measures well, it simplifies the electronics a lot.
3. **Pololu 6 V HP/HPCB 250:1–298:1.** Known-good fallback, but ≈ 4–5× the price.
4. **MG996R-class servos in the forearm.** Strong and cheap, but heavy (5 × 55 g) with no feedback.
5. **N20 lead screw.** Only if a 1.5–2 s close is acceptable. It needs a guide rail and fits only in the forearm.
6. **MG90S-class micro servos.** Too weak for fingers. Usable for a light thumb-rotation job.
7. **N20 worm.** Too weak or too slow at N20 size. The JGY370 is strong but ≈ 160 g each.
8. **Actuonix PQ12/L12.** Over budget, slow, and the PQ12's stroke is only 20 mm.
9. **Coreless planetary micro gearmotors.** Expensive, fragile and low torque per dollar. Not for V1.

---

## 2. What a finger needs: the numbers everything is judged against

Inputs, all from the brief: tendon pull **35–40 N peak**; tendon travel **20–25 mm**; close in **≈ 0.7–1 s**; battery **2S Li-ion**, 7.4 V nominal, 8.4 V full, 6.4 V cut-off.

**Spool torque.** Torque = pull × r [C]:

| Pull | r = 3.0 mm | r = 3.5 mm | r = 4.0 mm | r = 4.8 mm | r = 6.0 mm |
|---|---|---|---|---|---|
| 35 N | 0.105 N·m = 1.07 kg·cm | 0.123 = 1.25 | 0.140 = 1.43 | 0.168 = 1.71 | 0.210 = 2.14 |
| 40 N | 0.120 N·m = 1.22 kg·cm | 0.140 = 1.43 | 0.160 = 1.63 | 0.192 = 1.96 | 0.240 = 2.45 |

**Travel → rotation.** 25 mm is 1.33 turns at r = 3.0 mm, 1.14 turns at 3.5 mm, 0.99 turns at 4.0 mm, and 239° at 6.0 mm [C]. A 180° servo needs r ≈ 8.0 mm, and a 300° servo r ≈ 4.8 mm [C].

**Motor power sets the limit [C].** For a DC motor, peak output power is P = T_stall × ω_no-load ÷ 4. To hold the grip pull F at no more than 60 % of stall, and to close a travel x in time t, you need T_stall × ω_0 ≥ F × x ÷ (0.6 t). The spool radius cancels out.
- 40 N, 25 mm, 0.8 s → P ≥ 0.52 W.
- 40 N, 25 mm, 0.7 s → P ≥ 0.60 W.
- 35 N, 20 mm, 1.0 s → P ≥ 0.29 W.

What motors offer:
- Generic 6 V N20: ≈ 0.42 W (from [L10]), "0.5 W max" [V5]. At 7.4 V ≈ 0.65 W, since power scales with voltage squared [C].
- Pololu 6 V HP/HPCB, 150:1–380:1: 1.0–1.2 W ("max power" column) [V1].
- 12 V N20 run from 7.4 V: ≈ 0.23 W (Waveshare 1:150) [V7→C]. **Don't buy 12 V windings for a 2S pack.**

**Gearbox strength sets the spool radius.** The largest spool for a given pull is r ≤ gearbox torque limit ÷ pull. At 40 N: 3.7 mm for a generic N20 with an assumed 1.5 kg·cm limit, 4.9 mm for Pololu's 2.0 kg·cm (with no margin) [C].

**Shaft side load.** Pololu gives the practical radial-load limit of these gearmotors as **0.25–0.5 kgf (2.5–5 N)** [V2]. A 40 N tendon is ≈ 10× that, so the spool must turn on its own bearing(s) and take only torque from the D-shaft. The same applies to servo pulleys [E].

**Holding a 0.5 kg bottle [E].** Weight 4.9 N. With pad friction μ ≈ 0.5 and a 2× margin, ≈ 20 N of total squeeze is needed, ≈ 5 N per finger. That contact sits ≈ 30 mm from the knuckle (MCP), and the tendon's moment arm there is 7 mm (from the brief). So the tendon needs ≈ **15–25 N per finger, held for as long as the bottle is held**. That is ½ to ⅔ of the peak, so it matters for heat and holding.

**Thermal limit.** Pololu recommends continuous loads of **≤ 25 % of stall** [V2]. For a generic 1:250 N20 (≈ 2.6 kg·cm stall at 6 V [E]), that is ≈ 0.65 kg·cm, or ≈ 18 N at r = 3.5 mm [C]. That is close to the bottle-hold need, so holding must rely partly on gearbox friction (§4.1). The 1.2–1.6 kg·cm grip torque is a **short peak**, not a continuous load, for any N20.

---

## 3. Comparison tables

"Fits?" means: can it give 40 N of tendon pull and close 25 mm in ≤ 1 s on a 2S pack, with margin? (Yes / Marginal / No.) Close times assume ≈ 8 N of spring and friction load while closing [E].

### 3a. DC gearmotors and linear actuators

| Candidate | Typical listing name | Size (mm) | Mass (g) | Volts | Speed | Torque or force | Current | Feedback | Self-locking? | Price each (USD) | Fits? | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Generic N20 spur + Hall encoder** | "N20 / GA12-N20 gear motor with encoder 6V 60RPM / 100RPM" | 12×10 body; gearbox 9 + motor 15 (+ encoder ≈ 6–8) + 10 shaft [V5][E]; encoder board is wider (Adafruit: 30.5×18.5 excl. shaft [V8]) | 10 bare [V5]; 15 with encoder [V6] | 6 (3/12 also sold) | 1:298 ≈ 55 rpm [L10]; 1:250 ≈ 66, 1:150 ≈ 110 [E] | 1:298: rated 1.5 kg·cm (0.15 N·m), stall 3.0 kg·cm (0.29 N·m) [L10]. 1:150: stall ≈ 1.6 kg·cm (0.16 N·m) [E]. Gear limit not published. | stall ≈ 0.67 A [V5]; no-load 0.04–0.1 A [V5][E] | Hall A/B, 7 PPR at the motor → 7 × ratio per channel [V6][V7] | No (resists; §4.1) | AliExpress ≈ 4–8 with encoder, 2–4 bare [E]. RobotShop (ASLONG) 8.85 [V45]. Adafruit 12.50 [V8]. | **Yes:** ≈1:150, r 3.0 mm, closing at 7.4 V; or ≈1:250, r 3.5 mm [C] | Medium |
| Pololu 6 V HP / HPCB micro metal gearmotor, 298:1 | #994 / #3069 | 10×12 section [V1]; ≈ 24–26 long + 9 shaft [E] | 9.5 [V33] | 6 | 100 / 110 rpm [V1] | stall 4.0 / 3.4 kg·cm (0.39 / 0.33 N·m), extrapolated; **gearbox ≤ 2.0 kg·cm (0.20 N·m) peak** [V1] | 1.6 / 1.5 A stall [V1] | optional 12 CPR (counts per motor turn) magnetic encoder [V3][L4] | No | Not AliExpress. ≈ 20–25 bare [E]; 43.95 for 1000:1 HPCB + encoder [L4] | **Yes:** r 3.5–4 mm, 0.5–0.7 s [C] | High |
| 12 V N20 with encoder (Waveshare DCGM-N20, ServoCity Premium) | "N20 12V 200RPM encoder" | as above | 12 [V9] | 12 | 200 rpm at 1:150 [V7]; 110 rpm at 253:1 [V9] | ≥ 1.2 kg·cm (0.12 N·m) [V7]; 4.32 kg·cm (0.42 N·m) [V9] | ≤ 1.1 A [V7]; 1.6 A [V9] | 7 PPR [V7]; 12 counts per motor turn [V9] | No | 19.99 ServoCity [V9]; ≈ 10–14 [E] | **No on 2S:** 12 V windings run at ≈ 62 % speed and torque [C] | High |
| Small N20 worm gearmotor | "N20 worm gear motor self-locking", 1220WG-N20VA, CHF-GW12T-N20VA | ≈ 33.5 long, gearbox 8.5×18, motor Ø12 [L15] | ≈ 10–15 [E] | 6 / 12 | 26–190 rpm by ratio [L12] | 6 V 1:302: rated 0.16, stall 0.53 kg·cm (0.052 N·m). 12 V 1:603: rated 0.58, stall 1.93 kg·cm (0.19 N·m), 27 rpm [L12]. | ≈ 0.03 A no-load (12 V 1:603) [L12] | rarely offered [E] | Yes, claimed [L12][L15] | ≈ 3–8 [E]; RobotShop 9.30–18.99 [V13][V14] | **No** (too weak or too slow) [C] | Low |
| JGY370 worm gearmotor | "JGY370 worm gear motor 12V xx rpm" | body ≈ 77×32×25 [L17] | 153–165 [L17] | 6 / 12 / 24 | 6–160 rpm | 1:37.3: rated 0.55 / stall 2.2 kg·cm (0.054 / 0.22 N·m), 160 rpm [L16]. 1:1000: rated 26.5 / stall 45 kg·cm, 6 rpm [L17]. | ≈ 1 A stall (160 rpm version) [L16] | some sold with encoder [E] | Yes [L16] | ≈ 8–15 [E] | Force yes; **mass No** (5 × ≈ 160 g) | Medium |
| N20 + lead screw (homemade sliding carriage) | "N20 lead screw motor M3 / M4 × 50 mm with slider" | ≈ 12×12 × 70–80 long (motor + stroke + nut) [E] | ≈ 12–20 [E] | 6 | rpm × lead: 330 rpm × 0.7 mm = 3.9 mm/s [V11→C]; ≈ 19 mm/s with ≈1:10 + M4 [C/E] | thrust not published; ≈ 28 N (1:10, M4) to ≈ 80 N (1:30, M4) at stall [C] | as generic N20 | add an encoder version | **Yes:** lead angle ≈ 3.5° < friction angle ≈ 7–16° [C] | ≈ 3–6 [E]; RobotShop 11.15 [V11] | **No** with generic motors (≈ 2–4 s); Marginal with Pololu HP 10:1 (≈ 0.8 s, ≈ 51 N) [C] | Medium (calc) |
| AliExpress "micro linear actuator" (N20 + screw in a housing) | "micro linear actuator 6V stroke 20mm/30mm" | varies | varies | 5–12 | varies | seller claims vary; not verified | – | some have a potentiometer | Yes (lead screw) | ≈ 8–20 [E] | Unknown: buy one to test | Low |
| Actuonix PQ12, 63:1 / 100:1 | PQ12-63-6-P, PQ12-100-6-P | 20 mm stroke [V18] | 15 [V18] | 6 / 12 | 15 / 10 mm/s no-load [V18] | max 45 / 50 N; peak-power point 30 N at 8 mm/s / 40 N at 6 mm/s [V18] | 550 mA stall at 6 V [V18] | potentiometer (-P) or limit switches (-S) [V18] | Partly: holds until 25 / 35 N back-drive force [V18] | 63.50 (£, DigiKey UK) [L20] to 149.95 (SparkFun) [V19] | **No:** 20 mm stroke, 1.3–2 s, cost | High |
| Actuonix L12-30-210 | L12-30-210-12-P | 30 mm stroke | 34 [L21] | 6 / 12 | 5 mm/s [L21] | 45 N at the peak-power point (2.5 mm/s) [L21] | – | potentiometer / limit switches | Yes, up to 80 N back-drive [L21] | 173.52 [L21] | **No** | Medium |
| Coreless planetary micro gearmotor | "6 mm / 8 mm / 10 mm planetary gear motor 3–6 V" | Ø6–10 × 20–35 [E] | 2–10 [E] | 3–6 | – | ≈ 0.1–1 kg·cm [E] | – | rarely | No | ≈ 6–20 [E] | Unlikely within budget | Low (not verified) |

### 3b. Servos

Tendon pull at stall uses the smallest pulley radius that still gives 25 mm of travel within the servo's rotation range [C].

| Candidate | Typical listing name | Size (mm) | Mass (g) | Volts | Speed, range | Torque (stall unless noted) → pull for 25 mm | Current | Feedback | Self-locking? | Price each (USD) | Fits? | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SG90 | "SG90 9g micro servo" | 23×12.2×29 [V22] | 9 [V22] | 4.8–6 | 0.10 s/60° at 4.8 V [V22]; 180° | 1.8 kg·cm (0.18 N·m) [V22] → 22 N at r 8 mm [C] | ≈ 0.6–0.8 A stall [E] | none | No (holds actively) | ≈ 1–2 [E] | **No** | High (genuine); clones weaker |
| MG90S | "MG90S metal gear servo" | 22.8×12.2×28.5 [V23] | 13.4 [V23] | 4.8–6.6 | 0.10 / 0.08 s/60° [V23]; 180° | 1.8 / 2.2 kg·cm (0.18 / 0.22 N·m) [V23] → 27 N at r 8 mm [C] | ≈ 0.7 A stall [E] | none | No | ≈ 2–4 [E] | **No** | High (genuine) |
| MG92B / EMAX ES08MA II | "MG92B", "ES08MA II 12g" | ≈ 23×12×27 [E] | 12–14 [E] | 4.8–6 | ≈ 0.08–0.13 s/60° [E] | MG92B ≈ 3.1–3.5 kg·cm (→ 43 N); ES08MA II ≈ 1.6–2.0 kg·cm [E] | – | none | No | ≈ 5–8 [E] | Marginal (MG92B) / No | Low |
| **Feetech SC09 / SCS0009 bus servo** | "Feetech SCS0009", "Waveshare SC09 serial bus servo" | 23.2×12.0×25.5 [V25] | 21 [V25] | 4–6 | 0.10 s/60° at 6 V; **300°** [V25] | stall 2.3 kg·cm (0.23 N·m), **rated 0.7 kg·cm** [V25] → 47 N at r 4.8 mm [C] | 0.15 A no-load, 1.0 A stall [V25] | position (1024 steps), load, speed, voltage [V25] | No (holds actively) | **8.99 Waveshare** [V25]; ≈ 6–9 AliExpress [E] | **Marginal:** 40 N = 85 % of stall | High |
| **Feetech SCS2332** (SC-2332-C001) | "Feetech SCS2332 4.5kg serial bus servo" | 32×12×27.5 [V28] | 20 [V28] | 6 | 0.09 s/60°; 300° [V28] | 4.5 kg·cm (0.44 N·m) [V28] → 92 N at r 4.8 mm [C] | ≈ 1–1.5 A stall [E] | as SC09 [E] | No | ≈ 12–20 [E] | **Yes** | Medium (price unverified) |
| Feetech SC-2304 (coreless, aluminium case, steel gears) | "Feetech 3kg coreless serial servo" | **23.5×8×23.4** [V28] | 17 [V28] | 6 | 0.078 s/60°; 270° [V28] | 3.2 kg·cm (0.31 N·m) [V28] → 59 N at r 5.3 mm [C] | – | as SC09 [E] | No | ≈ 20–35 [E] | Yes (40 N = 68 %) | Medium |
| Feetech STS3045M (micro STS) | "STS3045M" | 36×15×29.2 [V29] | 34.8 [V29] | 6 | 0.133 s/60°; 360°, 12-bit (4096-step) magnetic [V29] | 6 kg·cm (0.59 N·m) [V29] → 98 N at r 6 mm [C] | – | position, load, current, speed, voltage, temperature [E] | No | ≈ 15–25 [E] | Yes | Medium |
| Feetech STS3215 / Waveshare ST3215 (reference) | "STS3215 7.4V 19kg" | 45.2×35×24.7 [V26] | ≈ 55–60 [E] | 4–7.4 (or 6–12.6) | 0.192 s/60° at 7.4 V [V25]; 360°, 12-bit magnetic [V26] | 19.5 kg·cm at 7.4 V; 30 kg·cm at 12 V (1.9 / 2.9 N·m) [V25][V26] | 2.5 / 2.7 A stall [V26] | position, load, current, speed, voltage [V26] | No | **13.89** (SO-101 parts list) [V30]; 16.99–21.99 Waveshare [V26] | Force yes; too big for the palm | High |
| MG996R | "MG996R 55g metal gear servo" | 40.7×19.7×42.9 [V24] | 55 [V24] | 4.8–6.6 | 0.19 / 0.15 s/60° [V24]; 180° | 9.4 / 11 kg·cm (0.92 / 1.08 N·m) [V24] → 136 N at r 8 mm [C] | 0.17 A no-load, 1.4 A stall [V24] | none | No | ≈ 3–5 [E] | Yes (forearm only; heavy) | High (genuine); clones vary |
| DS3218 | "DS3218 20kg digital servo 180/270" | ≈ 40×20×40.5 [E] | ≈ 60 [E] | 5–6.8 | ≈ 0.14–0.16 s/60° [E]; 180° or 270° | ≈ 19–21.5 kg·cm [E] | ≈ 2+ A stall [E] | none | No | ≈ 9–13 [E] | Yes (forearm; heavy) | Low |

---

## 4. Per-candidate details

### 4.1 Generic N20 spur gearmotor with Hall encoder (rank 1)

**What it is.** A brushed DC motor in a 12 × 10 mm flat-sided can, with a brass-plate spur gearbox on the front and a 3 mm D-shaft. Encoder versions add a magnet disc on the rear shaft, two Hall sensors on a small board, and a 6-wire cable: M+, M−, 3.3–5 V, GND, A, B [V6][V7].

**Verified facts**
- **Dimensions:** gearbox 9 mm long on a 12 × 10 mm section; motor 15 mm; shaft Ø3 × 10 mm D-cut; two M1.6 holes in the gearbox face; 34 mm overall with shaft, no encoder; 10 g [V5]. High ratios can have a longer gearbox (Pololu's 1000:1 is 3.5 mm longer [V1]). The encoder adds length and a wider board; caliper before CAD.
- **Power class:** "0.5 W max", rated current 0.04 A, stall current 0.67 A; "Stalling this gear motor could cause gear damage!" [V5].
- **Data points:**
  - 6 V 1:298: 55 rpm, rated 1.5 kg·cm, stall 3.0 kg·cm [L10].
  - 12 V 1:30: 1000 rpm, rated 0.16 kg·cm at 681 rpm and 0.3 A, stall 0.43 kg·cm at 0.7 A; 15 g with encoder [V6].
  - 12 V 1:150: 200 rpm, ≥ 1.2 kg·cm and ≤ 1.1 A at stall [V7].
  - Listings vary a lot between sellers. Treat any one listing as ±30 %.
- **Encoder:** 7 pulses per motor turn per channel [V6][V7][L44], so 7 × ratio pulses per output turn per channel. Waveshare's 1:150 gives 1050 [V7]; with 4× decoding that is 4200 counts per turn [C].
  - Nominal ratios are rounded: Pololu's "1000:1" is 986.41:1 [L4], and ServoCity's "250:1" is 253.4:1 [V9]. Measure counts per output turn.
  - At 1:250, r = 3.5 mm: 7000 counts per turn → 0.003 mm of tendon per count. At full speed that is ≈ 9–10 k counts/s per motor (4×), ≈ 47 k/s for five [C]. Use hardware counters, or 1×/2× decoding if counting in software.

**Gearbox strength limit.** No generic maker publishes a gear-strength limit that I could find. The best published reference for this exact gearbox size is Pololu's: **≤ 2.0 kg·cm (0.20 N·m) instantaneous for ratios up to 298:1, ≤ 2.5 kg·cm (0.25 N·m) for 380:1 and 1000:1, and "keep applied loads well under this limit"** [V1]. Pololu also warns that high-ratio gearmotors can strip their gears instantly at stall [V2]. Generic listings quote a "rated torque" of ≈ 1.5 kg·cm (0.15 N·m) at 1:298 [L10].
- **Design rule:** use 1.5 kg·cm as the generic peak ceiling and 2.0 kg·cm as never-exceed.
- The planned 1.2–1.6 kg·cm (35–40 N at r = 3–4 mm) is fine as a **short peak** up to ≈ 1.4–1.5 kg·cm. 1.6 kg·cm (40 N at 4 mm) is above the generic rating, so **keep r ≤ 3.5 mm**. None of these values is a continuous load (thermal limit, §2).
- **Price:** generic metal-gearbox N20 ≈ US$2–4 bare, ≈ $4–8 with encoder on AliExpress [E]; RobotShop ASLONG with encoder $8.85 [V45]; Pololu ≈ $20–25 [E].

**Choosing the ratio [C].** Linear motor model, 8 N closing load [E]. Generic values are scaled from the 1:298 listing [L10] (±30 %). 7.4 V values scale speed and torque by 1.23.

| Motor and supply | Spool r | Stall pull | 40 N as % of stall | Gear torque at 40 N | 20 mm close | 25 mm close |
|---|---|---|---|---|---|---|
| Generic 6 V ≈1:150 ("100 rpm") at 6 V [E] | 3.0 mm | 52 N | 76 % | 1.22 kg·cm | 0.68 s | 0.85 s |
| Generic 6 V ≈1:150 at 7.4 V [E] | 3.0 mm | 65 N | 61 % | 1.22 | 0.53 | **0.67** |
| Generic 6 V ≈1:150 at 7.4 V [E] | 3.5 mm | 56 N | 71 % | 1.43 | 0.47 | 0.59 |
| Generic 6 V ≈1:210 at 7.4 V [E] | 3.5 mm | 76 N | 53 % | 1.43 | 0.64 | 0.79 |
| Generic 6 V ≈1:250 ("60 rpm") at 6 V [E] | 3.5 mm | 73 N | 55 % | 1.43 | 0.93 | 1.16 |
| Generic 6 V ≈1:250 at 7.4 V [E] | 3.5 mm | 90 N | 45 % | 1.43 | 0.74 | **0.92** |
| Generic 6 V ≈1:298 ("50–55 rpm") at 6 V [L10] | 3.5 mm | 84 N | 48 % | 1.43 | 1.10 | 1.37 |
| Pololu HPCB 298:1 at 6 V [V1] | 3.5 mm | 95 N (gearbox caps 56 N) | 42 % | 1.43 | 0.54 | 0.68 |
| Pololu HPCB 298:1 at 6 V [V1] | 4.0 mm | 83 N (cap 49 N) | 48 % | 1.63 | 0.48 | 0.60 |
| Pololu HP 250:1 at 6 V [V1] | 3.5 mm | 95 N (cap 56 N) | 42 % | 1.43 | 0.50 | 0.62 |
| Pololu HP 1000:1 at 6 V [V1] | 4.0 mm | 294 N (cap 61 N) | 14 % | 1.63 | 1.58 | 1.98 |
| Waveshare 12 V 1:150 on 7.4 V [V7→E] | 3.0 mm | 24 N | 165 % | – | 0.77 | 0.97 |

**Recommended variants**
- **Buy for the one-finger bench test** (≈ $25–45 incl. spares [E]): 2 × "6 V ≈100 rpm" (≈1:150) and 2 × "6 V ≈60 rpm" (≈1:250), all with Hall encoders, all-metal gears and a ≥ 10 mm D-shaft, plus 2 spares for a strip-to-failure test. Choose from measurements:
  - **Option A (speed):** ≈1:150 at r = 3.0 mm. Closing at up to 7.4 V gives ≈ 0.7 s for 25 mm. 40 N ≈ 60 % of stall. 1.22 kg·cm on the gears.
  - **Option B (force margin, better unpowered hold):** ≈1:250 at r = 3.5 mm. ≈ 0.9 s at 7.4 V (≈ 1.2 s at 6 V). 40 N ≈ 45–55 % of stall. 1.43 kg·cm on the gears.
  - The thumb (opposes four fingers in a power grasp) may deserve Option B even if the fingers use A.
- **6 V windings only.** 12 V windings lose ≈ 60 % of their power on 2S [C].
- **Skip 1000:1.** To be fast it needs a 9–12.5 mm spool, and then the gearbox caps the pull at ≈ 20–27 N. That is X-Limb's situation: 21.5 N power grip [V33].

**Holding and back-driving**
- **Brake mode** (the driver shorts the motor leads) gives **no torque at standstill**. It only resists motion in proportion to speed, so a loaded finger creeps instead of springing open. Static holding comes from gear and brush friction and magnet cogging, multiplied by the ratio.
- **Evidence:** X-Limb, 1000:1 Pololu, brake mode, held a ≈ 10 kg hook load per hand [V33]. Tact (64:1 Escap) had to "draw power continuously" to hold [V31]. Pololu's FAQ doesn't address back-driving [V2].
- **Rough estimate [E/C].** Back-driving starts at about: motor friction torque (no-load current 0.04–0.1 A × torque constant ≈ 3 mN·m/A) × ratio ÷ reverse efficiency (0.3–0.5). Results:

  | Ratio | Back-drive starts at | Tendon pull at r = 3.5 mm |
  |---|---|---|
  | 1:150 | ≈ 0.4–1.5 kg·cm | ≈ 10–43 N |
  | 1:250–298 | ≈ 0.7–3 kg·cm | ≈ 20–85 N |
  | 1:1000 | ≥ 2.5 kg·cm | – |

  The range is wide, so **measure it**. It decides whether the bottle (≈ 15–25 N per finger, §2) stays up on low or zero current.
- **Control strategy:** grip at the higher current for ≤ 2–3 s, then step down to a hold current ≤ 25 % of stall (≈ 0.17 A for a 0.67 A-stall motor [V5][V2]). Test whether brake mode plus friction holds the rest.

**Risks**
- Seller-to-seller variation in motor strength, ratio and gearbox quality.
- Gears strip at stall. Protect with encoder end-stops, a current limit and stall detection.
- Side load on the shaft: support the spool on a bearing (§2).
- Heat during long holds.
- Fragile 1.0–1.5 mm pitch encoder connectors.
- Faster brush wear when run above 6 V.
- Not self-locking.

**Check on the listing:** winding voltage; no-load rpm at that voltage and the gear ratio (ask the seller); stall torque and current; "rated torque"; all-metal gears; encoder type, PPR, and whether it runs at 3.3 V; connector type and whether a cable is included; shaft length and D-flat; motor-can length (some "N20s" with encoders are longer); buyer photos. Buy all units from one listing and batch.

**Measure on arrival:**
1. Caliper every dimension.
2. No-load rpm and current at 6.0 V and 7.4 V. Count encoder pulses per output turn to get the true ratio.
3. Stall current (≤ 1 s).
4. Pull against current at three current levels, using the spool and a luggage scale or load cell.
5. Back-drive threshold unpowered and in brake mode: hang weights from the spool and record any creep.
6. Temperature after 60 s at the hold current.
7. Repeat on every unit and record the spread.

### 4.2 Pololu micro metal gearmotor (reference and fallback)

- **Verified data** [V1]:
  - 6 V HP 298:1: 100 rpm, 4.0 kg·cm (0.39 N·m) stall, 1.6 A.
  - 6 V HPCB 298:1: 110 rpm, 3.4 kg·cm (0.33 N·m), 1.5 A.
  - HP 250:1: 120 rpm, 3.4 kg·cm. HP 380:1: 84 rpm, 5.5 kg·cm.
  - Gearbox limit 2.0 kg·cm (2.5 for 380:1 and 1000:1).
  - "HPCB" means carbon brushes, which last longer under high current.
- **Fit:** 250:1–298:1 on a 3.5–4 mm spool gives 25 mm in 0.55–0.7 s with 40 N at 42–48 % of stall [C]. This was the previous plan (298:1 HPCB, r ≈ 4.3 mm). It works, but Pololu's gearbox limit caps the pull at ≈ 46 N at that radius [C].
- **Cost:** ≈ $20–25 bare [E] (the 1000:1 HPCB with encoder is $43.95 [L4]). Five come to ≈ $110–220, which is over the actuator budget.
- **Use:** only if the generic motors fail the bench test, and perhaps only for the thumb and index finger.

### 4.3 Smart serial-bus servos (rank 2)

**What they are.** A servo with its own controller and position sensor. All servos share one 3-wire, daisy-chained, half-duplex serial bus (TTL level, 38.4 kbps–1 Mbps, up to 253 IDs [V25]). You command a position, a speed and a torque limit, and read back position, load, speed and voltage; STS models also report current.
- **SCS models** use a potentiometer: 1024 steps over 300° [V25].
- **STS models** use a 12-bit magnetic encoder: 4096 steps over 360° [V26][V29].

**Data**

| Model | Torque (stall) | Speed | Range | Size (mm), mass | Gears | Current | Price |
|---|---|---|---|---|---|---|---|
| SC09 / SCS0009 | 2.3 kg·cm (0.23 N·m) at 6 V; rated 0.7 kg·cm [V25] | 0.10 s/60° (100 rpm) [V25] | 300° [V25] | 23.2×12.0×25.5, 21 g [V25] | "copper and steel" [V25] | 0.15 A no-load, 1.0 A stall [V25] | $8.99 Waveshare [V25] |
| SCS2332 | 4.5 kg·cm (0.44 N·m) at 6 V [V28] | 0.09 s/60° [V28] | 300° [V28] | 32×12×27.5, 20 g [V28] | not stated | – | ≈ $12–20 [E] |
| SC-2304 | 3.2 kg·cm (0.31 N·m) at 6 V [V28] | 0.078 s/60° [V28] | 270° [V28] | **23.5×8×23.4**, 17 g [V28] | steel, coreless motor [V28] | – | ≈ $20–35 [E] |
| STS3045M | 6 kg·cm (0.59 N·m) at 6 V [V29] | 0.133 s/60° [V29] | 360°, magnetic [V29] | 36×15×29.2, 34.8 g [V29] | metal [V29] | – | ≈ $15–25 [E] |
| STS3032 | not verified (not in the first page of Feetech's list) | – | – | – | – | – | – |
| STS3215 / ST3215 (reference) | 19.5 kg·cm at 7.4 V, 30 kg·cm at 12 V [V25][V26] | 0.192 / 0.222 s/60° [V25][V26] | 360°, magnetic [V26] | 45.2×35×24.7 [V26] | copper and steel [V26] | 2.5 / 2.7 A stall [V26] | $13.89 [V30]; $16.99–21.99 [V26] |

**Rotation range and pulley size [C]**
- 25 mm of travel on a 6 mm pulley needs 239°. Every model above has enough range.
- Smaller pulleys give more pull, so use the smallest radius the range allows: 4.8 mm for 300°, 5.3 mm for 270°, 4.0 mm for 360°.
- **SC09** stall pull: 37.6 N at r 6 mm, 47 N at r 4.8 mm. Its **rated** 0.7 kg·cm allows only 11–14 N continuous. That is below the ≈ 15–25 N bottle hold, so the SC09 is **marginal for fingers**.
- **SCS2332:** 74 N at r 6 mm, 92 N at r 4.8 mm, so comfortable.
- **SC-2304:** 52–59 N, and at only **8 mm thick** it is the easiest to fit in the palm.
- No-load close times: SC09 0.5 s (300°), SCS2332 0.45 s, SC-2304 0.35 s (270°), STS3045M 0.53 s (240°).

**Is "load" usable for grip-force control? [E]**
- On SCS models, "load" is the controller's drive effort (essentially PWM duty), not measured current. From Feetech register maps as I remember them; verify. It rises with grip force but also with friction and speed, and it is uncalibrated.
- STS models also report current (Waveshare's ST3215 example code reads it [V26]). That is a better force estimate.
- Both have a torque-limit setting that caps output force.
- **Good enough for:** "contact detected → stop squeezing" and coarse force levels.
- **Not good enough for:** an accurate newton target without calibrating against a load cell. Note the polling rate as well: 5 servos at 1 Mbps allows a few hundred reads per second each [E].

**What drives the bus**
- **Ready-made board:** a bus-servo driver board, $10.6 in the SO-101 parts list [V30]. Waveshare's "Bus Servo Adapter (A)" connects RX-RX and TX-TX to an MCU UART (jumper A) or to USB (jumper B). Its wiki gives a 9–12.6 V input matched to the servo voltage [V27], so confirm 6 V operation for SCS servos.
- **Feetech "TTL Linker":** used with an Arduino by the AmazingHand [V38].
- **Simplest:** a tri-state buffer (74HC126 / 74LVC1G125, ≈ $0.5) or a resistor-and-diode one-wire hookup on any UART [E].

**Power.** The servos need a **6 V rail rated for ≥ 5 A peak** (5 × 1 A stall) [C], e.g. an XL4015-class buck module, ≈ $2–5 [E]. The planned MP1584 5 V buck (3 A) is not enough [E].

**Holding current [C/E].** A servo holds actively, with current proportional to load:
- SC09 at r 4.8 mm: ≈ 0.4 A at 20 N, ≈ 0.85 A at 40 N, i.e. ≈ 1–4.5 W of heat per servo.
- A generic N20 holding 20 N at 1:250 and r 3.5 mm draws ≈ 0.18 A, unless gear friction helps.
- Servos are worse for long holds.

**Precedent.** The AmazingHand uses 8 × SCS0009, two per finger, with linkages and all actuators inside a 400 g hand costing under €200 [V38]. The SO-100/101 arm uses STS3215 [V30].

**System cost for 5 digits [E unless tagged]**

| Route | Actuators | Drive and interface | Sensing | Power | Wires across the wrist if motors are in the palm | Total |
|---|---|---|---|---|---|---|
| Generic N20 + Hall | 5 × $4–8 = $20–40 | 5 × DRV8833 boards $4–8 (see `electronics_power.md`) | encoders included; shunts + op-amp $2–4 | straight from 2S | 6 per motor = 30; uses ≈ 20 GPIO (2 PWM + 2 encoder each) | **≈ $26–52** |
| SC09 bus servo | 5 × $8.99 = $45 [V25] | buffer $0.5, or board ≈ $4–11 [V30] | built in | 6 V ≥ 5 A buck $2–5 | **3**; uses 1–2 GPIO | **≈ $48–61** |
| SCS2332 bus servo | 5 × $12–20 = $60–100 | same | built in | same | 3 | ≈ $63–116 |
| MG90S analog servo | 5 × $2–4 = $10–20 | 5 PWM pins (or a PCA9685 board, $2–3) | none (potentiometer hack); shared current shunt | 6 V ≥ 4 A buck | power pair + 5 signals = 7 | ≈ $15–30 (but too weak) |
| Pololu HPCB + encoder (previous plan) | 5 × ≈ $30–40 | 5 × DRV8876 $41 (from `electronics_power.md`) | built into the driver | 2S | 30 | ≈ $190–240 |

**Verdict.** A bus servo is a credible alternative. It frees ≈ 18 GPIO and all current-sense channels, gives absolute position (no homing), protects itself from overload, and is a plug-in part for a student team. The SC09 is marginal for force and long holds; the SCS2332 or SC-2304 fixes the force at a higher (unverified) price. Choosing it would change Documents 1–3:
- no H-bridges, encoders or shunts;
- a 6 V high-current rail;
- force control through the torque limit and load or current readings, instead of a motor current loop.

Buy one SC09 and one SCS2332 (≈ $25) for the same one-finger test as the N20s.

### 4.4 Analog micro and standard servos

**Fit [C].** A 180° servo needs an r ≈ 8 mm horn or pulley for 25 mm of travel, so:
- SG90 → 22 N, MG90S → 27 N, MG92B → ≈ 43 N [E]. Even at 20 mm of travel (r ≈ 6.4 mm): 28 / 34 / 54 N.
- Only MG92B-class parts approach 40 N, and only at 90 %+ of stall.
- MG996R (11 kg·cm at 6 V [V24]) → 136 N, with 180° in 0.45 s, but it is 55 g and 40.7 × 19.7 × 42.9 mm [V24]. Five of them (≈ 275 g) fit only in the forearm. This is the InMoov arrangement: forearm servos with braided-line tendons [L37].

**No position output.** Options are an "analog feedback" servo with a 4th wire [E], or soldering a wire to the internal potentiometer's wiper [E].

**Holding.** Active: current flows, and cheap servos often buzz or hunt under load. Clone torque is often well below spec [E].

**Use.** Thumb rotation if that is ever motorised, or a strong forearm fallback (MG996R). Not finger flexion.

**Precedent.** HACKberry used 2 × EMAX ES08MD + 1 × Power HD 3001HB [V36].

### 4.5 N20 worm gearmotors (rank 7)

**Why self-locking costs speed [C].** A single-start worm self-locks only when its forward efficiency is below ≈ 50 %. So for the same motor it gives at most half the force × speed of a spur gearbox.

**Small N20 worm units** [L12]:
- 6 V 1:302: 26 rpm, 0.53 kg·cm stall, i.e. 15 N at r 3.5 mm.
- 12 V 1:603: 27 rpm, 1.93 kg·cm stall. At 2S voltage, ≈ 17 rpm, so 25 mm takes ≈ 4 s.
- The "micro worm 6 V 94 rpm" ($9.30) has no published torque [V13]. A search summary claimed 0.6 / 2.4 kg·cm for a 6 V 1/238 version; unconfirmed [L].
- CHF-GW12T-N20VA: ≈ 1.5 kgf·cm stall at most at 6 V [L15].

**Right-angle output** is convenient (spool axis across the palm), but performance is weak and specs are inconsistent between sellers.

**JGY370** (1:37.3, 12 V, 160 rpm, 2.2 kg·cm stall, self-locking [L16]) is strong but weighs **153–165 g** [L17]. Five would use most of the 1 kg mass budget. **Not recommended.**

### 4.6 Lead screws and micro linear actuators (rank 5; PQ12/L12 rank 8)

**Self-locking is certain.** For M3 × 0.5 and M4 × 0.7 screws the lead angle is 3.4–3.6°, while the friction angle for steel on brass or plastic (μ 0.10–0.25, 60° thread) is 6.6–16°. Efficiency is only **0.17–0.35 (≈ 0.25 typical)** [C]. The tendon fixes straight to the nut: no spool, and stroke equals tendon travel.

**Performance [C]** (8 N closing load; generic values [E]):

| Motor + screw | No-load speed | Stall thrust | 25 mm close |
|---|---|---|---|
| Generic 6 V N20 ≈1:10 + M4 × 0.7 | 19 mm/s | 28 N | 1.8 s |
| Generic ≈1:15 + M4 | 13 mm/s | 42 N | 2.4 s |
| Generic ≈1:15 + M3 × 0.5 | 9 mm/s | 56 N | 3.2 s |
| Generic ≈1:30 + M4 | 6.4 mm/s | 81 N | 4.3 s |
| Pololu HP 6 V 10:1 + M4 | 36 mm/s | 51 N | 0.8 s |
| Pololu HP 6 V 15:1 + M4 | 23 mm/s | 70 N | 1.2 s |
| Actuonix PQ12 63:1 (datasheet [V18]) | 15 mm/s | 45 N max | 1.3 s for its 20 mm stroke |

A listed kit: N20 6 V 330 rpm with a 55 mm M4 × 0.7 screw, flange nut and bracket, $11.15 → 3.9 mm/s [V11][C]. Far too slow; it would need a 1:10–1:15 motor.

**Packaging [E].** Motor + gearbox ≈ 24 mm, bearing ≈ 6, stroke 25, nut 8, end support 4 ≈ **70–75 mm** in a straight line, so forearm only.
- The nut needs a guide (printed rail or 2 mm rod). Screws tolerate little side load: the finished PQ12 allows only 5–10 N [V18].
- The cheap kit nuts (brass or plastic) wear. Grease them.

**Actuonix PQ12** [V18]: 20 mm stroke; 15 g; 6 or 12 V; stall 550 mA at 6 V; 20 % maximum duty cycle; ±0.1 mm repeatability; 0.25 mm backlash; potentiometer, limit-switch or RC-servo versions.

| Gearing | No-load speed | Max force | Back-drive force | Peak-power point |
|---|---|---|---|---|
| 30:1 | 28 mm/s | 18 N | 9 N | 15 N at 15 mm/s |
| 63:1 | 15 mm/s | 45 N | 25 N | 30 N at 8 mm/s |
| 100:1 | 10 mm/s | 50 N | 35 N | 40 N at 6 mm/s |

It "will hold its position unless the applied load exceeds the back drive force" [V18]. Price $149.95 (SparkFun, 100:1) [V19], £63.50 (DigiKey UK, 63:1) [L20]. Too short a stroke, too slow and too expensive for five.

**Actuonix L12-30-210** [L21]: 5 mm/s, 45 N at the peak-power point, 80 N back-drive, 34 g, $173.52. No.

**AliExpress micro linear actuators** (N20 + screw in a plastic or aluminium housing, 10–30 mm stroke): $8–20 [E]. Speeds and forces are not trustworthy. The power limit above applies to them too.

**Verdict.** The best option for holding without power, but at N20 size it closes 2–3× slower for the same force. Worth reconsidering if the team accepts a ≈ 1.5–2 s close, or for a "Fine" mode thumb.

### 4.7 Coreless and planetary micro gearmotors (rank 9) [mostly E]

The concept poster's "tendon-driven coreless DC motors" matches commercial practice. The i-LIMB uses a Maxon RE10 (coreless) + 64:1 gearhead + 25:1 worm, at **$208.88 per motor** [V31]. Cheap Chinese 6–10 mm coreless motors with planetary heads (1:26 to 1:700) cost ≈ $6–20 [E]. They are slim (Ø6–10 mm, fits a palm), but their output torque is ≈ 0.1–1 kg·cm [E], planets are often plastic or powder metal, they wear fast at stall, and encoders are rare.

A packaged way to get coreless + metal gears + sensor is a coreless bus servo: Feetech SC-2304 and STS3045M ("hollow cup" = coreless) [V28][V29]. Not for V1 as a bare motor.

---

## 5. Precedent: what open-source and low-cost hands used

| Hand | Actuators | Transmission | Reported performance | Source |
|---|---|---|---|---|
| **Tact** (UIUC, 2015) | 6 × Escap 16G 214E MR19, 64:1, 12 V. 16 mm × 52 mm, 38 g, 0.143 N·m stall, 0.3 A, $13.95 each. One per finger + thumb rotation. | ABS spool winding braided steel cable; four-bar finger linkage; elastic band | Fingertip **4.21 N**; **249.8°/s**; 350 g; 27 mm thick; **$250**. "Power must be drawn continuously for the fingers to hold" | [V31] |
| **Dextrus** (Open Hand Project, 2013) | DC motors with spools (same motor row as Tact in the Tact paper). The designer's post says "four DC motors geared 62:1" [L43]. | Tendons over free-spinning pulleys; free fingertip joint (DIP) | Fingertip **1.71 N**; 175.4°/s; 428 g | [V31][L43] |
| **Dextra** (Villoslada) | Pololu **1000:1 HP 6 V** micro metal gearmotor per finger + magnetic encoders; RC servo for thumb rotation; DRV8838 drivers; Teensy 3.1 | Fishing line on a spool | No figures | [V32] |
| **X-Limb** (Mohammadi et al. 2020) | 5 × **Pololu 6 V HPCB** micro metal gearmotor: 1000:1 for thumb, index, middle, ring; 298:1 for little finger. Position sensing on each motor shaft (potentiometer, as reported). MC33926 drivers. All in the palm. | Spools Ø18–25 mm; finger flexure joints spring it open | Power grip **21.5 N**; pinch **10.2 N**; close **1.3 s**. With 298:1: 0.9 s, 4.5 N pinch, 11 N power. **≈ 10 kg hook load in brake mode**; 253 g; **$200** parts | [V33] |
| **Grasp** (hackaday 163935) | 5 × **Actuonix PQ12-R 63:1** + MG90S for thumb opposition | Linear actuator → finger linkage | Fingertip 6.82 N (finger), 14.5 N (thumb); 72°/s; 335 g; €477 | [V34] |
| **Ada** (Open Bionics) | 5 × Firgelli/Actuonix **PQ12-30-12-P** (30:1, 12 V, potentiometer) + Almond board | Linear actuator pulls the tendon | Per the PQ12 datasheet: ≤ 18 N actuator force, 9 N back-drive [V18]. A user called the grip "not strong enough" (anecdotal) [L] | [V35][V18] |
| **HACKberry** (exiii) | 2 × EMAX **ES08MD** micro servo + 1 × Power HD **3001HB** standard servo | Linkages; 3 actuators for 5 fingers | Not found | [V36] |
| **InMoov** (robot hand) | 5 × standard servos (HK15298 or MG996R) in the forearm | ≈ 200 lb braided fishing line; spring tensioners; line wears guide holes | No force spec | [L37] |
| **AmazingHand** (Pollen Robotics, 2025) | 8 × **Feetech SCS0009**, 2 per finger | Parallel linkage, all actuators in the hand | < €200, 400 g; no force figures | [V38] |
| **Yale OpenHand** T42 / Model O | Dynamixel RX-28/MX-28 or Power HD servo; Model O: XM430/MX-28 | Underactuated tendon fingers | Holding force 10 N (T42), 11–13 N (O) | [V39] |
| **Federica** (Esposito 2021) | 1 × Hitec HSR-5990TG servo | Tendon differential, no springs | ≈ 9 N grip; ≈ 0.5 s; ≈ 200 g; < $100 | [V40] |
| Ariyanto 2016; Jaber 2020 | DC micro metal gearmotors (Jaber: Pololu 6 V 50:1) | Tendon + spring | Abstracts only, no force data | [L41][L42] |
| Commercial (in the Tact paper) | **i-LIMB:** Maxon RE10 + 64:1 + 25:1 worm (non-back-drivable). **Bebionic:** DC motor + lead screw. **Vincent:** DC motor + worm. | – | Fingertip 3.1–7.7 N, 60–95°/s (i-LIMB); 12.3–16.1 N, 38–96°/s (Bebionic); 3.0–4.8 N, 88–103°/s (Vincent) | [V31] |

**Takeaways**

1. A small spur gearmotor + spool + tendon is the standard low-cost design. The best-documented N20 hand (X-Limb) reached 21.5 N power grip (below Odin's ≥ 25 N target) and 10.2 N pinch (above the ≥ 3 N target). Its large spools and 1000:1 motors favoured speed and holding over force.
2. All the commercial hands compared in the Tact paper make the drive non-back-drivable (worm or lead screw) so they can hold without power [V31]. Open-source spool hands generally don't.
3. Odin's pinch target (≥ 3 N) sits within the commercial fingertip range (3–16 N) [V31].
4. Users want speed: most pick-and-place needs 172–200°/s finger speed, and many myoelectric users call their hands too slow [V31]. That supports the 0.5–1 s close target.
5. Linear-actuator hands (Ada, Grasp) pay ≈ $300–750 for actuators.
6. Bus servos are now used in hands (AmazingHand).

---

## 6. Notes for integration (if adopted, these change other documents)

- **Current settings.** The previous plan's grip and hold currents (0.80 / 0.45 A) were tuned to the Pololu HPCB (1.5 A stall) [V1]. A generic 6 V N20 stalls at ≈ 0.67 A [V5], so scale by ≈ 0.45 and then re-measure. Continuous hold should be ≤ 25 % of stall [V2].
- **Voltage cap.** The previous plan capped motor voltage at 4.5 / 6.0 V. With generic motors, a ≤ 1 s close at 40 N needs up to ≈ 7.4 V while closing (§4.1). This is a team decision: brush life against speed.
- **Spool.** r ≈ 3.0–3.5 mm measured at the tendon centreline (previously ≈ 4.3 mm), single layer, with its own bearing. The gearbox shaft only drives it.
- **Motor voltage.** 6 V windings only, because the pack is 2S.
- **If bus servos are chosen:** remove the H-bridges, encoder inputs and shunt amplifiers; add a 6 V rail with ≥ 5 A peak and a half-duplex buffer; replace current-loop force control with torque limit + load/current readback; drop the homing routine (absolute position).

---

## 7. Uncertainties and how to resolve them

| # | Unknown | Why it matters | How to find out |
|---|---|---|---|
| A1 | Real stall torque, speed and current of generic 6 V N20s per ratio, at 6 and 7.4 V | Sets ratio and spool radius (§4.1); values here are ±30 % | One-finger rig: spool + load cell or luggage scale, encoder for speed |
| A2 | Generic gearbox strength | The 1.5 kg·cm ceiling is assumed | Step-load 2 spare motors to failure on the rig |
| A3 | Back-drive threshold, unpowered and in brake mode, at 150–298:1 | Decides whether a bottle hold needs current | Hang weights from the spool; record creep over 60 s |
| A4 | Motor temperature at hold currents | Long holds may cook N20 windings | Thermocouple or IR thermometer, 60 s and 5 min |
| A5 | True ratio and encoder PPR | Position scaling in firmware | Count pulses per output turn |
| A6 | Closing load (spring + tendon friction), assumed 8 N | Changes close times | Measure on the rig (same test as open question U4) |
| A7 | Bottle-hold tendon tension, estimated 15–25 N | Sets hold current and the thermal margin | Phase 2 grip calculation, then test |
| A8 | Bus-servo "load" vs real tendon force; SCS2332 / SC-2304 / STS3045M prices; STS3032 specs; whether the bus adapter works at 6 V | Decides whether rank 2 can replace rank 1 | Buy one SC09 + one SCS2332; calibrate against a load cell |
| A9 | Specs from memory or listings only: MG92B, ES08MA II, DS3218, coreless planetary, AliExpress linear actuators, JGY370 | Listed for completeness | Check listings before relying on them |
| A10 | All AliExpress prices | Budget | Check live listings; prices change |
| A11 | Lead-screw friction (μ 0.10–0.25 → efficiency 0.17–0.35) | Lead-screw speed and force | Only if that route is revived |
| A12 | Pololu body length and single-unit prices | Fallback costing | Pololu product pages |

---

## 8. Sources

1. Pololu, Micro Metal Gearmotors (spec tables, gearbox torque limits, 10 × 12 mm section). https://www.pololu.com/category/60/micro-metal-gearmotors
2. Pololu, 298:1 Micro Metal Gearmotor HP 6V, FAQ (25 % rule, stall damage, 0.25–0.5 kgf radial load). https://www.pololu.com/product/994/faqs
3. Pololu, 298:1 HPCB 6V specs (#3069). https://www.pololu.com/product/3069/specs
4. Pololu, 1000:1 HPCB 6V with 12 CPR encoder (#5202), US$43.95, 986.41:1 (search summary). https://www.pololu.com/product/5202/specs
5. Handsontec GA12-N20 datasheet via HEStore (0.5 W max, 0.67 A stall, dimensions, 10 g). https://www.hestore.hu/prod_getfile.php?id=20713
6. BJ-N20-12-1000 encoder motor specification (SparkFun #28633): 7 PPR, 15 g, 1:30 data. https://cdn.sparkfun.com/assets/a/3/9/9/9/28633_datasheet_N20_Motor_With_Encoder_and_Cable_pair.pdf
7. Waveshare DCGM-N20-12V-EN-200RPM wiki. https://www.waveshare.com/wiki/DCGM-N20-12V-EN-200RPM
8. Adafruit N20 DC motor with magnetic encoder, 6 V 1:50 (#4638). https://www.adafruit.com/product/4638
9. ServoCity Premium N20 gear motor 250:1 with encoder. https://servocity.com/110-rpm-micro-gear-motor-w-encoder
10. RobotShop / E-S Motor N20 with M3 screw shaft, 6 V 55 rpm (12SG-N20VA, 1/298: rated 1.5, stall 3 kg·cm) (search summary). https://robotshop.com/products/e-s-motor-n20-micro-metal-gearmotor-w-20mm-length-m3-screw-shaft-6v-55rpm
11. RobotShop / E-S Motor N20 with 55 mm M4 × 0.7 screw, nut and bracket, 6 V 330 rpm, US$11.15. https://www.robotshop.com/products/e-s-motor-n20-micro-metal-gearmotor-w-55mm-length-m4-screw-shaft-flange-nut-mounting-bracket-kits-6v-330rpm
12. RobotShop / E-S Motor tiny worm gear motors, 1220WG-N20VA series (search summaries). https://www.robotshop.com/products/e-s-motor-6v-tiny-dc-worm-gear-motor-w-dual-shaft-26rpm and https://www.robotshop.com/products/e-s-motor-12v-tiny-dc-worm-gear-motor-w-dual-shaft-27rpm
13. RobotShop / E-S Motor 6 V micro DC worm gear motor 94 rpm, US$9.30. https://www.robotshop.com/products/e-s-motor-6v-micro-dc-worm-gear-motor-160-94rpm
14. RobotShop / E-S Motor self-locking micro flat worm gear motor 12 V 50 rpm, US$18.99. https://www.robotshop.com/products/e-s-motor-self-locking-micro-flat-worm-gear-motor-12v-50rpm
15. CHIHAI CHF-GW12T-N20VA worm gear motor listing (search summary; the page refused direct fetch). https://rcdrone.top/products/chf-gw12t-n20va-worm-gear-motor
16. DFRobot FIT0489-C worm gear motor datasheet (search summary). https://media.digikey.com/pdf/Data%20Sheets/DFRobot%20PDFs/FIT0489-C_Web.pdf
17. JGY370 / JGY-370B listings (search summaries). https://ozrobotics.com/shop/370-miniature-worm-gear-motor-jgy-370b-24mm-electric-dc-gear-motor-12v-10rpm-1576-ratio/ and https://www.robotshop.com/products/jgy370-12v-6rpm-high-torque-worm-gear-motor
18. Actuonix PQ12 datasheet, Rev D (2019). https://cdn.robotshop.com/media/f/fir/rb-fir-42/pdf/actuonix-pq12-datasheet.pdf
19. SparkFun, Actuonix PQ12-100-6-R, US$149.95. https://www.sparkfun.com/actuonix-pq12-100-6-r-micro-actuator.html
20. DigiKey UK, Actuonix PQ12-63-6-S, £63.50 (search summary). https://www.digikey.co.uk/en/products/detail/actuonix-motion-devices-inc/PQ12-63-6-S/12317306
21. Firgelli L12 datasheet (2015) and RobotShop L12-30-210-12 listing, US$173.52 (search summary). https://cdn.robotshop.com/media/f/fir/rb-fir-25/pdf/l12_datasheet.pdf and https://robotshop.com/products/actuonix-l12-actuator-30mm-2101-12v-plc-rc-control
22. Tower Pro SG90. https://towerpro.com.tw/product/sg90-7/
23. Tower Pro MG90S. http://www.towerpro.com.tw/product/mg90s-3/
24. Tower Pro MG996R. https://towerpro.com.tw/product/mg996r/
25. Waveshare SC09 servo: wiki https://www.waveshare.com/wiki/SC09_Servo and product page (US$8.99; related-servo table) https://www.waveshare.com/sc09-servo.htm
26. Waveshare ST3215 servo: wiki https://www.waveshare.com/wiki/ST3215_Servo and product page https://www.waveshare.com/st3215-servo.htm
27. Waveshare Bus Servo Adapter (A) wiki. https://www.waveshare.com/wiki/Bus_Servo_Adapter_(A)
28. Feetech SCS (TTL) serial bus servo list (SC-2332, SC-2304, SC-0017/0018). https://www.feetechrc.com/en/scs_ttl_Servo
29. Feetech STS (TTL) serial bus servo list (STS3045M and others). https://www.feetechrc.com/en/sts_ttl_series%20servo
30. TheRobotStudio SO-ARM100 / SO-101 repository (STS3215 at US$13.89, driver board US$10.6). https://github.com/TheRobotStudio/SO-ARM100
31. Slade, Akhtar, Nguyen, Bretl, "Tact: Design and performance of an open-source, affordable, myoelectric prosthetic hand", 2015 (PDF; Tables I–IV). https://www.aadeelakhtar.com/s/Slade2015-EMBC-TactHand.pdf
32. Pololu blog, open-source myoelectric hand prosthesis (Dextra). https://pololu.com/blog/699/open-source-myoelectric-hand-prosthesis
33. Mohammadi et al., "A practical 3D-printed soft robotic prosthetic hand with multi-articulating capabilities" (X-Limb), PLoS ONE 2020. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0232766
34. "Grasp: Design and Preliminary Testing of an Open-Source, 3D Printable Bionic Hand" (PDF; project hackaday.io/project/163935). https://cdn.hackaday.io/files/1649897058889376/Grasp%20Design%20and%20Preliminary%20Testing%20of%20an%20Open-Source,%203D%20Printable%20Bionic%20Hand%20.pdf
35. Open Bionics Ada hand, parts list on YouMagine. https://youmagine.com/designs/ada-robotic-hand
36. HACKberry repository and parts list (HACKberry_BOM_v2.xlsx). https://github.com/mission-arm/HACKberry
37. InMoov hand and forearm; finger starter kit (search summaries). https://inmoov.fr/build-yours/hand-and-forarm and https://inmoov.fr/product/finger-starter-kit/
38. Pollen Robotics AmazingHand. https://github.com/pollen-robotics/AmazingHand
39. Yale OpenHand Model T42 (Model O via search summary). https://www.eng.yale.edu/grablab/openhand/model_t42.html and https://www.eng.yale.edu/grablab/openhand/model_o.html
40. Esposito et al., "The 'Federica' Hand", Bioengineering 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC8493631
41. Ariyanto et al. 2016, low-cost anthropomorphic prosthetic hand using a DC micro metal gear motor (abstract). https://consensus.app/papers/details/w:abf74d63-1a4f-4c18-84f5-5a7b2449fb5f/?utm_source=claude_desktop
42. Jaber et al. 2020, low-cost prosthesis for transradial amputations, Pololu 50:1 (abstract). https://consensus.app/papers/details/w:498c03b7-1ee1-4bea-98b5-7e501283928f/?utm_source=claude_desktop
43. Dextrus motors: designer's post on the RobotShop community (search summary; the page refused direct fetch). https://community.robotshop.com/forum/t/cost-effective-prosthetic-hand-robotshop-community/118906
44. Olimex MG-12V-DE datasheet, 7 PPR encoder (search summary). https://www.olimex.com/Products/Robot-CNC-Parts/GearMotors/MG-12V-1-100-DE/resources/Olimex_MG-12V-DE_Datasheet.pdf
45. RobotShop ASLONG 6 V N20 with encoder, US$8.85, 7 PPR. https://www.robotshop.com/products/aslong-motor-dc-6v-50rpm-3mm-shaft-mini-metal-gearwheel-gear-motor-n20-w-encoder-cable
46. Andrés et al. 2018, tendon vs linkage transmissions in low-cost hands (abstract; background only). https://consensus.app/papers/details/w:212ca29b-841e-4736-a29b-3334b716323d/?utm_source=claude_desktop

**Calculation method.** Close times and pulls use a linear DC-motor model (torque falls linearly from stall at zero speed to zero at no-load speed), an 8 N closing load, and supply scaling of ×1.23 for 7.4 V vs 6 V. Lead-screw efficiency is tan λ ÷ tan(λ + φ′), with φ′ = atan(μ ÷ cos 30°). Back-drive threshold ≈ I₀ × Kt × N ÷ η_reverse. The scripts were scratch work; re-create them in `research/calcs/` if these numbers feed the parameter file.

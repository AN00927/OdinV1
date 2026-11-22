# 01 — Finger actuator

_Phase 1.1. Written 2026-11-21. Status: **recommendation, awaiting Ahaan's checkpoint.** Component data, ratio tables, precedent and sources: `research/components/actuators.md` (V = verified, L = listing, E = estimate, C = calculated there). Requirement numbers: `03-finger-mechanism.md` §5._

## In plain terms
Each finger gets its own small, cheap gear motor (an "N20", about the size of a sugar cube plus a little) that winds the finger's cord onto a tiny reel. A sensor on the back of each motor counts its turns, so the program always knows how far each finger has closed. These motors cost about $5 each, so we buy spares and two different gearings, then pick the better one after measuring them on the first finger. They're not as strong or fast as the $25 brand-name version, but they're strong enough for our targets if the reel is small and the motor gets a little extra voltage while closing.

## Terms
- **Gearmotor:** a small electric motor with a gearbox that trades speed for force (torque).
- **Gear ratio (e.g. 1:250):** the motor spins 250 times for one turn of the output shaft.
- **Stall:** the motor pushing but not turning. Current and heat are highest there, and small gearboxes can strip.
- **Spool:** the small reel on the output shaft that winds the tendon. Its radius r sets the trade: pull = torque ÷ r, and travel per turn = 2πr.
- **Hall encoder:** a magnet on the motor shaft and two sensors that send pulses as it turns (7 per motor turn per channel, so 7 × ratio per output turn).
- **Back-driving:** the load turning the motor backwards. **Self-locking** drives (worm gears, lead screws) can't be back-driven.

## What a finger drive must do (from `03`)
| Need | Value |
|---|---|
| Tendon pull, peak (short, ≤ 2–3 s) | **35–40 N** at the actuator (≈ 30 N reaches the finger after friction) |
| Tendon pull, holding a 0.5 kg bottle | ≈ 15–25 N per finger, for as long as it's held |
| Tendon travel | **20–25 mm** (+ ≈ 3 mm take-up) |
| Close time | **≈ 0.7–1.0 s** (0.8 s is "sufficient" in the literature; users find most hands too slow) |
| Position feedback | yes (homing, grip patterns, Fine-mode positioning) |
| Supply | 2S Li-ion, 6.0–8.4 V |

**The deciding number is power** (C): to pull 40 N while staying at ≤ 60 % of stall, and close 25 mm in 0.8 s, a motor needs ≈ 0.5 W of peak output power, whatever the spool size or gear ratio. A generic 6 V N20 gives ≈ 0.42 W at 6 V and ≈ 0.65 W at 7.4 V. A Pololu HPCB gives 1.0–1.2 W (V). Gearing and spool size only trade force against speed.

## Options considered
Full data table: component file §3. In short:
- **Generic 6 V N20 spur gearmotor + Hall encoder + spool:** $4–8, 15 g, used by X-Limb (21.5 N power, 10.2 N pinch, $200 parts) and Dextra (V).
- **Pololu 6 V HPCB N20 + encoder:** the same size, about 2.5× the power, $20–45 each (V).
- **Feetech micro serial-bus servo (SCS2332; SC09):** motor, gearbox, position sensor and driver in one; daisy-chained on one serial bus. The SC09 is marginal at 40 N, and the SCS2332's price is unverified. Holds actively (0.4–0.85 A).
- **MG996R standard servo:** strong and cheap but 55 g each, with no position or force feedback.
- **N20 lead screw:** self-locking and pulls straight, but ≈ 2–4 s to close with generic motors.
- **N20 worm:** self-locking but too weak or too slow at this size.
- **Actuonix PQ12/L12 linear actuators:** $64–174 each, 20–30 mm stroke, 1.3–2 s. Over budget.

Self-locking drives hold for free, but at N20 size they waste more than half their power in friction, so they're 2–3× slower for the same force (C). All commercial hands use a non-back-drivable drive and pay for it with bigger motors. Open-source spool hands generally don't.

## Decision matrix
Scored with `research/calcs/decision_matrix.py` (weights from the team's ranked criteria).

### Finger actuator

| Criterion (weight) | Generic N20 + encoder + spool | Pololu HPCB N20 + encoder | Feetech bus servo (SCS2332) | MG996R servo | N20 lead screw | N20 worm |
|---|---|---|---|---|---|---|
| Safety (5) | **4** low voltage; not self-locking, so an unpowered hand can be opened | **4** as generic | **4** torque limit set inside the servo | **3** no feedback, so force can't be limited well; 1.4 A stall | **3** self-locking: the hand stays shut if power dies (needs a release) | **3** self-locking (same release issue) |
| Performance (4) | **3** ≈ 0.42 W at 6 V: ≈ 0.9–1.2 s close, or ≈ 0.7 s closing at 7.4 V; ±30 % between sellers | **5** 1.0–1.2 W: 0.5–0.7 s at 40 N; consistent unit to unit | **4** 4.5 kg·cm, fast; holds actively (0.4–0.85 A); 'load' is uncalibrated | **3** strong but no position or force feedback | **2** ≈ 2–4 s close with generic motors | **1** too weak or too slow at N20 size |
| Product life (3) | **3** brass gears strip at stall (needs limits); brushes wear faster above 6 V | **4** long-life carbon brushes; published gearbox limit | **3** heat while holding; gear material unverified | **3** clone quality varies | **3** nut wear; side-load sensitive | **3** worm wear |
| Durability & maintenance (3) | **5** $5 spares from many sellers, standard size | **4** US vendor, consistent | **4** one part per finger | **4** cheap spares | **3** guide rail parts | **4** cheap |
| Size & weight (3) | **5** 12 × 10 × ≈ 40 mm, 15 g | **5** same size | **4** 32 × 12 × 27.5 mm, 20 g | **1** 55 g each, 41 × 20 × 43 mm | **3** 70–80 mm long each | **4** small |
| Cost (3) | **5** ≈ $4–8 with encoder | **1** ≈ $20–45 each | **3** ≈ $12–20 + adapter + 6 V 5 A rail (prices unverified) | **5** ≈ $3–5 | **4** ≈ $3–6 + rail | **4** ≈ $3–8 |
| Buildability & schedule risk (4) | **4** same path as X-Limb and Dextra; encoder + driver per motor | **4** documented | **4** no encoders or drivers, but a new bus and rewritten docs | **4** simple PWM | **2** carriage and guide rail to design | **3** right-angle output helps packaging |
| **Weighted total** (max 125) | **102** ✔ | **98** | **94** | **82** | **70** | **76** |

Ranking: Generic N20 + encoder + spool (102) > Pololu HPCB N20 + encoder (98) > Feetech bus servo (SCS2332) (94) > MG996R servo (82) > N20 worm (76) > N20 lead screw (70). Equal weights: winner = Generic N20 + encoder + spool. Winner changes when: Performance ×2 → Pololu HPCB N20 + encoder; Cost ×0.5 → Pololu HPCB N20 + encoder.

**Reading it:** the generic N20 wins on cost, size and availability. The Pololu wins on performance and would win if performance counted double or cost counted half. That matches the budget situation: generic N20s are the base, and **the Pololu is the targeted upgrade** for any one digit that falls short in testing. For example, the thumb or index alone would cost ≈ $50 rather than $125.

## Recommendation
1. **Motor:** generic **6 V** N20 metal-gear motor with a Hall encoder (6-wire: M+, M−, VCC, GND, A, B). **Never 12 V windings:** on a 2S pack they lose ≈ 60 % of their power (C).
2. **Buy both gearings, 5 of each, from one listing each** (≈ $45–80):
   - **Option A, speed:** ≈ 1:150 ("6 V 100 rpm") on a **3.0 mm** spool. ≈ 0.67 s for 25 mm when closing at 7.4 V; 40 N ≈ 61 % of stall; 1.22 kg·cm on the gears.
   - **Option B, force margin:** ≈ 1:250 ("6 V 60 rpm") on a **3.5 mm** spool. ≈ 0.92 s at 7.4 V (≈ 1.16 s at 6 V); 40 N ≈ 45 % of stall; 1.43 kg·cm on the gears; resists back-driving better.
   - Stage 1 picks the winner from measurements (T2, T3, T5). The thumb may use B even if the fingers use A. The losing set becomes spares and strip-to-failure test units.
   - Why so many: AliExpress re-orders take 2–4 weeks, longer around Chinese New Year (6 Feb 2027). Spares cost $5; a late re-order costs a month.
3. **Spool:** radius **3.0–3.5 mm** at the tendon centreline, single-layer winding, **carried on its own bearing(s)**. The N20 shaft is rated for only 0.25–0.5 kgf of side load (V), about a tenth of the tendon pull, so it should deliver torque only. Keep r ≤ 3.5 mm so 40 N stays ≤ 1.43 kg·cm, under the assumed 1.5 kg·cm generic gear limit (Pololu's never-exceed is 2.0 kg·cm, V).
4. **Voltage:** let firmware drive up to ≈ 7.4 V average **while closing** (speed), and limit current near stall (force and gear protection). This is a team decision: more speed against faster brush wear. The default is 6 V, raised only if T5 shows the close is too slow.
5. **Holding:** spur N20s are **not self-locking**, but high ratios resist: X-Limb held ≈ 10 kg in brake mode with 1000:1 motors, while Tact at 64:1 had to keep drawing power (V). The estimated back-drive threshold at 1:250 and r = 3.5 mm is 20–85 N of tendon pull, a range too wide to rely on. **Measure it (T3).** Control plan: grip at the higher current for ≤ 2–3 s, then step down to a hold current ≤ 25 % of stall, and let brake mode plus gear friction do the rest if T3 allows.
6. **Safety side-effect:** because the drive is *not* self-locking, an unpowered hand can be opened by hand (with some force). That's a plus for the top-ranked criterion.
7. **Optional hedge (not in the budget totals):** one Feetech SCS2332 (≈ $12–20) tested on the same finger rig. If its force and holding heat are good, it's the obvious route for a later palm-mounted V2.

## Gear and motor protection rules (into firmware and Document 1)
- Gear torque ≤ 1.5 kg·cm peak (≈ 43 N at r = 3.5 mm; ≈ 49 N at r = 3.0 mm). Never stall for more than ≈ 0.3 s at high duty. Encoder end-stops at the open and closed positions.
- Continuous load ≤ 25 % of stall (thermal). For a ≈ 0.67 A-stall motor that's ≈ 0.17 A hold, re-measured per unit (T2).
- The earlier Pololu-based current settings (0.80 / 0.45 A) scale by ≈ 0.45 for generic motors, then get re-measured.
- Encoder counts per output turn = 7 × 4 × true ratio (measure it; nominal ratios are rounded). At 1:250 and r = 3.5 mm that's ≈ 0.003 mm of tendon per count.

## Unknowns → tests
| # | Unknown | Test |
|---|---|---|
| A1 | Real stall torque, speed and current per ratio at 6 V and 7.4 V (listings ±30 %) | T2 on the one-finger rig |
| A2 | Generic gearbox strength (1.5 kg·cm assumed) | Step-load two spare motors to failure |
| A3 / U3 | Back-drive threshold, unpowered and braked | T3 |
| A4 | Motor temperature at hold current | T11 |
| A5 | True ratio, encoder PPR, encoder works at 3.3 V | T0/T2 |

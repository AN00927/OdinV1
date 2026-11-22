# 04a — Thumb kinematics: where the swivel goes and where it clicks

_Provisional, before the Phase 1 checkpoint._ Written 2026-11-22. Calculation: `research/calcs/thumb_kinematics.py` (run `python -I research/calcs/thumb_kinematics.py`, about 30 s; add `--search` to redo the global searches, about 30 min). Figures: `research/figures/thumb_*.png`. Builds on `04-thumb.md` (concept, method) and `03-finger-mechanism.md`. Coordinates are in the hand frame of D-024 (+X toward the little finger, +Y toward the fingertips, +Z toward the back of the hand), so **the thumb side is −X**. The recommended values are in `params/odin_params.py` (thumb section), tagged PROVISIONAL.

## In plain terms
We built a stick-figure model of the hand from the sizes in `params/`: the palm is a box, each finger is two hinged pieces, and the thumb sits on a swivel with two click-stops. The computer tried tens of thousands of swivel positions and angles. For each one it checked whether the thumb pad can meet the index fingertip (pinch), both index and middle fingertips (tripod) and the side of the curled index (key grip), and whether the open thumb stays out of the way.
1. **The simplest thumb does not work.** If the thumb's knuckle sits right on the swivel at the palm edge, the thumb can't reach the fingertips with its pad facing them, whatever the angles. A longer thumb or a swivel further up the palm doesn't fix it.
2. **A short bent "carrier" between the swivel and the knuckle fixes the reach**, like the bone at the base of a real thumb.
3. **The fit is very tight.** Our fingers have one cord pulling two joints, so each finger always curls along the same path. With that included, a design that passes everything exists, but only within about ±1 mm and ±1° on several dimensions. **So the first thumb must be built adjustable** (click-stop angle and carrier swappable or tunable), and the numbers below are a starting point, not final values.

## Terms
- **Swivel / pivot (P0):** the point the thumb turns about when the user moves it between click-stops. **Swing axis (u):** the line it turns about.
- **Click-stop (detent):** the **lateral** stop (thumb beside the palm, key grip) and the **opposed** stop (thumb facing the fingertips).
- **Carrier:** the short rigid arm from the swivel to the thumb knuckle (like the human thumb's metacarpal). **β (bend):** angle between the carrier and the swing axis. **Fork angle c0:** angle the knuckle fork is mounted at on the carrier. **ψ (twist):** which way the thumb's bending plane faces.
- **MCP/IP (thumb), MCP/PIP (finger):** knuckle and middle joints. **Pad:** the fingertip surface that touches; its **facing direction** points straight out of it.
- **Closing path:** the joint angles a one-cord digit passes through as it closes. Shape **θ**: the second joint moves tan θ times as fast as the knuckle until one joint stops; θ ≈ 0 means "knuckle closes first".
- **Margin score:** the smallest spare amount over all checks, scaled so 1 = comfortable, 0 = just passing, below 0 = fails.
- **Capsule:** a cylinder with rounded ends, standing in for each segment in collision checks.

## Answer in one table
| Question | Answer |
|---|---|
| Does the brief's simple thumb (knuckle on the pivot, thumb along the axis) pass? | **No.** Best margin −0.38 even with only the brief's four checks: pads ≥ 3.6 mm apart, pad angle ≤ 126° (need 140°), small collisions. Its open thumb is in the same place at both stops (it only rolls about its own length). |
| Do longer thumb links (±20 %) or a pivot further out (y ≤ 80 mm) save it? | No: −1.03 and −0.13 (−0.81 with all checks). |
| What passes? | Pivot inside the palm + a short bent carrier + knuckle fork angle, with each digit closing along ONE path: **margin +0.03 to +0.12 per grip (overall +0.03)**. Found by 2 of 4 search seeds (the others: −0.21, +0.05). |
| Is it robust? | **No, by the brief's standard.** Most values pass only within ±0.5–1.5 mm / ±0.5–1.5°. One-at-a-time ±1 mm / ±2° errors give −0.27. The closing-path shapes are forgiving (index θ 1.5–11.5°, thumb θ 0–39°). |
| Are the finger poses realistic? | Yes for this finger: the index closes **MCP-first** (θ ≈ 5°), as one tendon plus a back cord with r_MCP 7.5 > r_PIP 5.5 naturally does. |

## Method
**Inputs** (all from `params/odin_params.py`): finger 25.4/21.6/21.6 mm, fixed DIP 20°, pin offsets 2.1/0.7 mm, pitch 19.5 mm, knuckle arc offsets, MCP_Y 91.8; palm box ±42.25 × 0–91.8 × ±13 mm; thumb 30/28 mm (searched ±20 %), MCP 0–60°, IP 0–80°, thumb section = finger section.

**Model.** Fingers: planar chains bending toward −Z about axes parallel to X; the index sits at x = −29.25 (thumb side), the little finger at +29.25. The straight finger's centreline is on the palm mid-plane (z = 0), so the MCP pin is at z = +2.1. Pad: palm-side surface 6 mm from the tip; facing direction square to the tip segment. Thumb: pivot P0, axis u (splay α from +Y toward the thumb side, tilt ε toward the palm). The angles (α, ε, β, ψ, c0, φ) are defined by the anatomy, so they would keep their values for a mirrored left hand; positions and vectors are in the hand frame. Carrier length L0 at bend β; knuckle fork angle c0; plane twist ψ; swing angle φ with two stops; MCP and IP on the finger knuckle design. The brief's model is the special case L0 = β = c0 = 0.

**Simplifications** (each could move results by roughly 1–2 mm, which is the same size as the margins found):
1. The palm is a box. The first 10 mm of thumb past the knuckle is treated as housed in the thenar shell and not collision-checked.
2. Links are capsules; pads are points; no pad squash, tendon stretch or joint play.
3. Joint angles are on 2.5° grids (free model) or 1° steps along paths, refined to 0.5°/0.25° for reported numbers.
4. Resting "curled" fingers sit at the end of their closing path (fingertip touching the palm: index 90°/86°).
5. Contact must happen ≥ 5° before the end of travel.
6. Each digit's closing path is "both joints at a fixed ratio until one stops, then the other". That's a first model of what spring tuning gives (path model only).

**Pass criteria** (brief, plus additions marked *added*):
| Check | Pass if |
|---|---|
| Pinch (opposed stop; middle/ring/pinky curled) | thumb pad ≤ 3 mm from index pad; facing directions ≥ 140° apart |
| Tripod (opposed; ring/pinky curled) | thumb pad ≤ 4 mm from the midpoint of index + middle pads; *added:* ≥ 140° vs their mean, the two pads level within 6 mm and within 30° of each other |
| Lateral / key (lateral stop; all fingers curled) | thumb pad ≤ 3 mm from the usable radial side face of the index middle segment, index MCP and PIP 60–90°; *added:* pad faces the side within 40° |
| Open thumb | at both stops ≥ 10 mm from the open index and outside the palm |
| All grips, *added* | no thumb part inside the palm or a non-contacting finger |
| F1 flat, *added* | open thumb in the lateral stop ≤ 10 mm below the palm face (study 04's "flat-hand pushing") |
| F2 exposed, *added* | pinch/tripod contact ≥ 3 mm below the lowest curled finger, so the pads reach a small object on a table first |

**Score and search.** Each margin is normalised: distance (limit − d)/limit; angle (θ − 140)/40; clearances /3 mm, capped at 1. The score is the minimum. For each scenario: differential evolution (≈ 77 000 designs), then a Nelder–Mead polish, seeded with the best earlier design. The key scenarios were run with several random seeds. Robust choice: each value moved to the middle of its own pass range, cycled until stable ("centring").

## Results
### 1. What we tried (`thumb_simple_vs_carrier.png`)
| Scenario | Joints | Best margin |
|---|---|---|
| A: brief's model, brief's 4 checks | free | **−0.38** |
| A80: A with the pivot up to y = 80 | free | −0.13 |
| A+: brief's model, all checks | free | −1.01 |
| A+L: A+ with lengths ±20 % | free | −1.03 |
| A+80: A+ with y ≤ 80 | free | −0.81 |
| B: bent base, knuckle still on the pivot | free | −1.0 |
| C: + carrier length | free | +0.07 |
| D: + fork angle c0 | free | +0.14 |
| E: + lengths ±20 % | free | +0.19, but its grip zones can't be joined by one closing path |
| P: E with one closing path per digit | path | −0.40 |
| P90: P, thumb MCP to 90° | path | −0.06 |
| **PF: P, index MCP-first (θ_i 0–15°)** | path | **+0.07** (2 of 4 seeds) → centred = recommended |
| PF90 / PF70: PF + MCP 90° / pivot y ≤ 70 | path | −0.30 / −0.04 (search did not re-find PF) |
| PnoF1: P without F1 | path | +0.06 (same design as PF, so F1 is not what limits it) |
| R: path, MCP 90°, y ≤ 70, c0 −90..60 | path | +0.10 (best of 3 seeds; +0.07 at y = 67 for another seed) |

The free-joint result (E) is misleading on its own. Its index needed MCP 60–78° with the PIP nearly straight for pinch, but MCP 60–68° with the PIP 60–90° for the key grip, and a one-cord finger can't visit both.

### 2. Recommended design (PF, centred) — `thumb_pinch.png`, `thumb_tripod.png`, `thumb_lateral.png`
| Item | Value |
|---|---|
| Pivot P0 | (−41.7, 52.9, −9.1) mm: at the thumb-side palm edge, 4 mm inside the palm face |
| Swing axis u | (−0.342, 0.837, −0.427): splay 22.2° toward the thumb side, tilt 25.3° toward the palm |
| Carrier | L0 5.9 mm, bend β 16.4°, fork angle c0 −57.9°, twist ψ −200.2° |
| Click-stops | φ_lat 160.4°, φ_opp 31.9° → **swing 128.5°, which must go the 128° way** (the 232° way hits the palm) |
| Thumb links | MCP→IP 24.6 mm (−18 % vs params 30), IP→tip 30.1 mm (+7 % vs 28) |
| Closing paths | index θ_i 5.5° (MCP first, PIP at 0.10× rate); thumb θ_t 20° (IP at 0.36× rate) |
| Knuckle (MCP) | lateral (−45.2, 56.9, −11.8), opposed (−42.4, 57.6, −12.6); ≤ 3 mm outside the palm box |
| Tendon | 21° bend entering the pivot from the wrist, 16° into the carrier (on the turning part, so the length is unchanged by the swing); pivot back end 4.6 mm inside the palm |

| Grip | Margin | Pad gap | Pad angle | Index a/b | Thumb c/d | Contact (mm) |
|---|---|---|---|---|---|---|
| Pinch | +0.03 | 2.9 mm | 141° | 84/9° | 8/3° | (−28, 77, −56) |
| Tripod | +0.12 | 3.5 mm | 147° | 90/12° (middle same) | 0/0° | (−21, 70, −55) |
| Lateral | +0.05 | 2.8 mm | 142° | 90/60° | 60/71° | (−37, 87, −31) |
| Open, lateral stop | — | 22 mm to the index | 7.5 mm below the palm face (F1 limit 10) | | | |
| Open, opposed stop | — | 21 mm to the index | 48 mm below the palm face | | | |

Shape in words: the opposed stop hangs the thumb down and forward from the palm's radial edge, and the index pinches "hook-style" (MCP about 85°, PIP almost straight), 56 mm below the palm mid-plane. In the lateral stop the open thumb sticks out sideways near the palm plane. For the key grip it closes fully at the MCP (60°) and about 71° at the IP onto the index, which is curled MCP-first.

### 3. Joint angles needed along the paths (`thumb_joint_regions.png`)
| Grip | Index along its path | Index tendon travel | Thumb along its path | Thumb tendon travel* |
|---|---|---|---|---|
| Pinch | (83, 9)–(86, 9)° | 11.6–12.1 mm | (8, 3)–(9, 3)° | 1.2–1.6 mm |
| Tripod | (87, 9)–(90, 17)° | 12.2–13.5 mm | (0, 0)–(1, 1)° | 0–0.2 mm |
| Key | (90, 60)–(90, 71)° | 17.6–18.6 mm | (60, 71)–(60, 73)° | 14.7–14.9 mm |
*Thumb moment arms assumed equal to the finger's (7.5/5.5 mm), unverified.

The windows are narrow, but the firmware already closes by position and contact, so this matters less than it looks: a tripod with the thumb barely flexed means the fingers do the closing onto a nearly open thumb.

### 4. Sensitivity (one value at a time; `thumb_feasibility_map.png`)
| Value | Chosen | Passes from–to |
|---|---|---|
| Pivot x / y / z | −41.7 / 52.9 / −9.1 mm | −42.3 to −41.3 / 51.4–54.5 / −10.0 to −8.6 |
| Splay α / tilt ε | 22.2 / 25.3° | 21.5–23.1 / 24.3–26.6 |
| β / ψ / c0 | 16.4 / −200.2 / −57.9° | 15.3–18.0 / −200.9 to −199.5 / −61.5 to −55.9 |
| L0 / L1 / L2 | 5.9 / 24.6 / 30.1 mm | 5.2–6.8 / 23.5–25.5 / 29.1–31.3 |
| φ_lat / **φ_opp** | 160.4 / 31.9° | 155.4–165.2 / **31.4–32.5** |
| θ_i / θ_t | 5.5 / 20.1° | 1.5–11.5 / 0.1–39.2 |

The pivot sits against the palm edge, and the pass region in the pivot-position map is very small (it rounds to 0 % of the plotted area). Moving the pivot outward is not allowed by the brief's limits.

**What-ifs** (thumb design kept): every change tried breaks it. DIP 10° → −0.22; DIP 30° → −0.13; fingers ±10 % → −1.2 / −1.7; MCP_Y ±5 → −0.38 / −0.35; palm ±4 mm → −0.18 / −0.37. **The thumb must be re-solved whenever finger or palm sizes change.**

## Values in params
The recommended design is in `params/odin_params.py` (thumb section), tagged **PROVISIONAL** with each value's pass range: `THUMB_PIVOT`, `THUMB_SPLAY`, `THUMB_TILT`, `THUMB_CARRIER_L`, `THUMB_CARRIER_BEND`, `THUMB_PLANE_TWIST`, `THUMB_FORK_ANGLE`, `THUMB_PHI_LATERAL`, `THUMB_PHI_OPPOSED`, `THUMB_L_PROX` (24.6), `THUMB_L_DIST` (30.1), `INDEX_CLOSE_PATH_THETA`, `THUMB_CLOSE_PATH_THETA`. `params.thumb_frame(stop)` turns them into the pivot, axis, carrier direction, MCP pin centre and pin axis at either click-stop; this script checks that it agrees with the study's model (difference 0.0000). The script itself keeps the brief's 30/28 mm thumb lengths as its starting point, so its scenarios stay repeatable.

## What Phase 2 must check in CAD
- **Adjustability first:** opposed click-stop angle tunable (±5°, e.g. detent ring with teeth or a set screw); carrier printed as 2–3 swappable variants (β ±2°, c0 ±4°, L0 ±1 mm); pivot boss with ±1 mm slots.
- Thenar volume: hollow pivot (12 mm long, back end inside the palm), detent, Hall sensor, and the knuckle at the palm edge.
- The swing must go the 128° way and clear the palm (1.6 mm min gap in the model), so put a hard stop against the other direction.
- Real palm shape (rounded, thenar bump) vs the box; curled-finger tip positions; pad shapes and TPU squash.
- Tendon path: 16° bend into the carrier on a PTFE-lined curve; check the thumb moment arms.
- Springs/cord that give an MCP-first index path (θ ≈ 5°) and a thumb path θ ≈ 20°.
- Re-run this script after any finger, palm or thumb size change. Then do a Fusion motion study at both stops.

## Risks and uncertainties
- **Margins (0.03–0.12) are smaller than the model error** (capsules, box palm, point pads: roughly ±1–2 mm). The real hand may pass or fail; only a printed test will tell. Fallback in study 04 still stands: the fixed opposed thumb (pinch + tripod), with the key grip dropped.
- The search is stochastic and the pass region is thin. Seeds disagreed (PF: −0.21, +0.05, +0.07, +0.07), so better designs may exist, and the relaxed R (+0.10) was not centred or studied further.
- **Re-run after the frame fix (2026-11-22, `--search`, seed 7, 38 min):** PF reached only −0.44 (the recommended design was not re-found; the stored one still evaluates at +0.03). The free-joint scenarios B–E found a different family at +0.02: knuckle on the pivot (L0 = 0), base bent ≈ 76°, pivot at (−42.2, 55.0, −12.8). So B's −1.0 in the table above was a missed optimum, not a hard limit. But that family **fails with one closing path per digit (−1.6)**. PF searches started from it found two more passing designs, again with a bent carrier: +0.037 (L0 9.5 mm, β 22.9°, c0 −45.2°, pivot z −5.6) and +0.049 (L0 12.5 mm, β 38.6°, c0 −28.0°, pivot (−40.9, 53.4, −4.0)). Neither is centred or robustness-checked. Conclusion unchanged: the thumb needs a bent carrier, and several thin passing designs exist. When 04a is re-run with the real finger geometry (design rule 25), start searches from all three.
- Pinch is "hook-style" with the index PIP nearly straight, and happens far below the palm. That's functional on paper but not human-looking. Check it with a cardboard/print mock-up.
- The thumb proximal link becomes 24.6 mm (shorter than the brief's 30 mm). The thumb moment arms, F1 = 10 mm and F2 = 3 mm are my judgements.

## Coordinate frame
The study was first run in the original params frame (+X toward the thumb), which turned out to be left-handed: in a right-handed CAD program it builds a left hand. D-024 changed the frame to +X toward the little finger. The script now writes every thumb-side position with `params.RADIAL` (= −1), and the stored designs had their pivot x negated. Re-running it gives exactly the same margins, distances and angles for every scenario, with only the x values (and the x parts of vectors) changing sign. The figures look the same as before; their x axes now read negative on the thumb side.

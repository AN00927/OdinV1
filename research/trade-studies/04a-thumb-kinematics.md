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
| What passes? | Pivot inside the palm + a short bent carrier + knuckle fork angle, with each digit closing along ONE path: **margin +0.03 to +0.12 per grip** with point pads. **Once the real fingertip shapes count (tip-shape check), nothing passes:** the best design misses by 0.01 because the thumb's tip end touches the index pad while the pads are still 3 mm apart. Rounder fingertip ends (R4.5 instead of R3) or pad-gap limits of 3.5 / 4.5 mm make it pass narrowly (+0.01 to +0.03). Team decision needed. |
| Is it robust? | **No, by the brief's standard.** Most values pass only within ±0.5–1.5 mm / ±0.5–1.5°; the opposed click-stop within about 1° (37.5–38.5° for the rounder-tip design). One-at-a-time ±1 mm / ±2° errors give about −0.3. The index closing path must sit within about ±1° (6.5–8.5° for the rounder-tip design). |
| Are the finger poses realistic? | Yes for this finger: the index closes **MCP-first** (θ ≈ 3–8°), as one tendon plus a back cord with r_MCP 7.5 > r_PIP 5.5 naturally does. With real fingertips the grips start at the tip corners, not pad on pad. |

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
_First (stick) model. With the real finger links this design fails pinch narrowly (−0.02); the re-run section below gives the design that replaces it, and the figures now show that one._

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

## Re-run with the real finger geometry (finger_v1)
_Added 2026-11-22 (design rule 25). Run `python -I research/calcs/thumb_kinematics.py` (now the default model); `--stick-model` gives the first model's numbers above, `--check` prints only the CAD check, `--pf-multistart` redoes the search below._

### In plain terms
1. **The stick model was slightly off; now it matches the CAD.** It drew the finger's middle joint 0.6 mm and the fingertip pad 0.65 mm lower than the printed parts have them. The script now copies the real link shapes and reproduces the thumb rig's CAD measurements to within 0.04 mm.
2. **With the real links, the old recommended thumb just fails.** In pinch the pads get no closer than 3.0–3.1 mm while facing 139° apart (limits: 3 mm and 140°). Margin −0.02 instead of +0.03. Tripod and key grip still pass.
3. **A new search found passing designs again, in all nine runs.** The best is the same kind of thumb (a short bent carrier at the palm's thumb-side edge). The main changes: the opposed click-stop sits about 5° further round (36.7° instead of 31.9°), the swing axis tilts 5° less toward the palm, the carrier is 1 mm longer and the thumb's tip link is 2 mm longer. Its margins are the same as before: +0.03 pinch, +0.12 tripod, +0.05 key.
4. **It is still not robust.** The opposed click-stop works over only 0.9° (36.3–37.2°), and most other values over ±0.5–1.5 mm or degrees. Building the thumb adjustable is still the plan.

### Terms
- **Mid-depth line:** the line running along the middle of a link, halfway between its palm face and its back.
- **Backs flush:** two parts whose back (dorsal) faces line up in one plane when the finger is straight.
- **Sensor pocket:** the 8.2 mm round recess for the touch sensor, 8 mm from the fingertip end. The pad point used by every check above is 6 mm from the end.
- **Stick model / CAD model:** the first version of this study drew each link as a line with a round "capsule" around it. The CAD model here puts the lines and capsules where the real printed parts are.

### What changed in the model
The thumb rig CAD (`cad/thumb_rig_v0`) showed the pads 0.7–1.4 mm further apart than the study said, with the same facing angles. The cause was the shape of the links, not the thumb. The script now builds each digit exactly as `cad/finger_v1` does (finger_v0 has the same pins and pads):

| Item | First (stick) model | Now (as the CAD) |
|---|---|---|
| Middle-joint (PIP) pin | 1.4 mm palm-ward of the knuckle pin (both links on one centre line) | **0.8 mm** palm-ward: the two links are 15.2 and 14 mm deep with their **backs flush**, so the pin sits 0.6 mm higher |
| Fingertip | 12.7 mm tip centred on the middle section's mid-depth line: pad 6.35 mm below it | tip back flush with the middle section's back, so its palm face (and the pad) is **5.7 mm** below the line, 0.65 mm higher |
| Capsules (collision check) | radii 7.3 / 6.7 / 6.35 mm (averaged sections), on one centre line | **7.6 / 7.0 / 6.35 mm**, each on its own section's mid-depth line (the sections are square, so this matches the palm, back and side faces) |
| Thumb tip link | one 6.35 mm capsule | the rig's link: a 16 mm middle section (r 7.0) plus the tip (r 6.35); pad 5.7 mm off the line |
| Key-grip face | 6.94 mm from the index centre line (tapered width) | 7.0 mm (the 14 mm middle section) |

Everything else (palm box, joint grids, closing paths, pass criteria, scoring) is unchanged. Re-running with `--stick-model` gives exactly the first model's margins.

### Check against the CAD
The script now prints this check first. Same thumb (params values), same joint angles as the rig:

| Pose (thumb c/d, index a/b) | What | Model now | CAD (rig) | First model |
|---|---|---|---|---|
| Pinch (8/3, 84.3/8.9) | pad points apart | **4.34 mm** | 4.3 | 2.84 |
| | sensor pockets apart | **4.80 mm** | 4.8 | 2.70 |
| | pads' facing directions apart | 141.1° | 141° | 141.1° |
| Tripod (0/0, 90/11.5 both) | thumb pad to index/middle midpoint | **4.21 mm** | 4.2 | 3.53 |
| | pockets | **5.72 mm** | 5.7 | 4.77 |
| | facing | 146.6° | 147° | 146.6° |
| Key (60/71.1, 90/60.2) | thumb pad to the index's thumb-side face | **1.87 mm** | 1.9 | 0.92 |
| | pocket | **3.10 mm** | 3.1 | 2.15 |

The largest difference from the CAD is 0.04 mm (the CAD numbers are rounded to 0.1). So the model now matches the printed parts' geometry.

One thing the capsules still miss: at the key pose the CAD shows the thumb tip just touching the index's first link (0.2 mm³), while the capsules are 3.4 mm apart there. A capsule is round, but the links are square with slightly rounded edges, so the corners stick out up to about 3 mm beyond the capsule. Contacts made by corners are not caught. The rig will show whether that matters.

### The stored design with the real links
The design in `params/` (§2 above), judged with the corrected model:

| Grip | First model | Real links | What limits it now |
|---|---|---|---|
| Pinch | +0.03 | **−0.02** | pads 3.0–3.1 mm apart (limit 3) at 139° (limit 140) |
| Tripod | +0.12 | +0.09 | pads 3.6 mm, 144° |
| Key | +0.05 | +0.03–0.04 | pad 2.9 mm from the side face |
| Open thumb | +0.25 / +0.53 | +0.25 / +0.53 | (unchanged) |

Can one value fix it? Changing any single value, the best reached is −0.005 (pivot x or carrier length), except the thumb's closing path: θ_t = 0° (knuckle closes fully before the tip joint moves) gives +0.008. The thumb rig's spare carriers don't fix it either: −2° makes pinch worse (−0.25), and +2° fixes pinch (+0.02) but breaks tripod (−0.30). So the design needs several values moved together, which is what the search does.

### The new search
Scenario PF, unchanged (same values free, same limits, same checks). It started from the three designs known to pass with the first model (see Risks): **a** the stored design; **b** L0 9.5 mm, β 22.9°, c0 −45.2°, pivot z −5.6 mm; **c** L0 12.5 mm, β 38.6°, c0 −28.0°, pivot (−40.9, 53.4, −4.0). For b and c only those values were recorded. Each start ran with three random seeds. The differential evolution (a search that breeds a population of designs, 77 000 per run) kept each recorded value within a small box round its start (±1–3 mm, ±6–8°); unrecorded values could take any value in the PF range. A final polish could leave the box. Total 13 minutes. Every result was then centred (each value moved to the middle of its own pass range, 10 rounds), and the best centred one kept.

| Start, seed | Margin found | After centring | Worst case (one value off by ±1 mm / ±2°) | Opposed stop φ_opp | Carrier L0 / β / c0 |
|---|---|---|---|---|---|
| a1 | +0.070 | +0.015 | −0.31 | 34.7° | 8.0 mm / 16.6° / −57.8° |
| a2 | +0.066 | +0.011 | −0.29 | 39.7° | 7.0 / 16.1 / −57.5 |
| **a3** | +0.066 | **+0.025** | **−0.30** | **36.7°** | **6.9 / 17.4 / −56.9** |
| b1 | +0.062 | +0.021 | −0.33 | 42.7° | 10.8 / 25.6 / −47.2 |
| b2 | +0.043 | +0.023 | −0.30 | 51.5° | 9.6 / 25.0 / −45.5 |
| b3 | +0.061 | +0.016 | −0.34 | 46.3° | 8.2 / 24.9 / −48.2 |
| c1 | +0.046 | +0.020 | −0.36 | 49.5° | 12.6 / 37.8 / −28.1 |
| c2 | +0.055 | +0.014 | −0.34 | 46.0° | 13.3 / 32.9 / −35.2 |
| c3 | +0.047 | +0.010 | −0.33 | 51.3° | 12.1 / 34.3 / −30.8 |

What this shows:
- **All three families still pass** with the real links, by about the same small margins as before. (These runs started next to known designs, so "9 of 9" is not comparable with the first study's 2 of 4 global searches.)
- **Centring costs margin** (+0.07 → +0.01 to +0.025): moving each value to the middle of its own range pulls the design off its single best point. The centred design is still preferred because it gives each value the most room on its own.
- The opposed stop angle varies a lot between designs (35–52°) because other values trade against it, but **each design's own window is only 0.75–0.94° wide.**
- Several raw results sit at L1 = 24.0 mm, the shortest thumb first link the search allows (the brief's 30 mm −20 %). A shorter one might do better; not explored.

### Recommended design (re-run): a3, centred
Figures: `thumb_pinch.png`, `thumb_tripod.png`, `thumb_lateral.png`, `thumb_feasibility_map.png`, `thumb_joint_regions.png` (regenerated with this design and the real links).

| Item | Value |
|---|---|
| Pivot P0 | (−41.6, 52.5, −9.2) mm: at the thumb-side palm edge, 3.8 mm inside the palm face |
| Swing axis u | (−0.346, 0.873, −0.345): splay 21.6° toward the thumb side, tilt 20.2° toward the palm |
| Carrier | L0 6.85 mm, bend β 17.4°, fork angle c0 −56.9°, twist ψ −197.7° |
| Click-stops | φ_lat 164.6°, φ_opp 36.7° → swing 127.9°, the short way (the other way hits the palm) |
| Thumb links | MCP→IP 24.7 mm, IP→tip 32.1 mm (16 mm middle section + 16.1 mm tip) |
| Closing paths | index θ_i 3.3° (MCP first, PIP at 0.06× rate); thumb θ_t 11° (IP at 0.20× rate) |
| Knuckle (MCP) | lateral (−45.7, 57.4, −11.7), opposed (−42.3, 58.3, −12.8) |
| Tendon | 16° bend entering the pivot, 17° into the carrier; pivot back end 4.8 mm inside the palm |

| Grip | Margin | Pad gap | Pad angle | Index a/b | Thumb c/d | Contact (mm) |
|---|---|---|---|---|---|---|
| Pinch | +0.03 | 2.9 mm | 141° | 84/4° | 9/2° | (−28, 81, −57) |
| Tripod | +0.12 | 3.5 mm | 146° | 90/8° (middle same) | 0/0° | (−21, 73, −57) |
| Key | +0.05 | 2.8 mm | 142° | 90/60° | 60/72° | (−38, 91, −29) |
| Open, lateral stop | +0.28 | 22 mm to the index | 7.2 mm below the palm face (F1 limit 10) | | | |
| Open, opposed stop | +0.58 | 20 mm to the index | 50 mm below the palm face | | | |

Worst case if any one value is off by its tolerance: −0.30 (first model's design: −0.27). The params-rounded version (L1 24.7, L2 32.1, θ_i 3.3, θ_t 11.0) scores +0.027, and `params.thumb_frame()` with these values agrees with the model exactly.

Joint angles along the paths: pinch with the index at (82–86°, 4–5°), tendon travel 11.2–11.7 mm; tripod (87–90°, 5–14°), 11.9–13.1 mm; key (90°, 60–77°), 17.6–19.2 mm. Thumb: pinch (9–11°, 2°), tripod (0–2°, 0°), key (60°, 72–74°).

**Pass ranges (one value at a time, others held):**

| Value | Chosen | Passes from–to |
|---|---|---|
| Pivot x / y / z | −41.6 / 52.5 / −9.2 mm | −42.2 to −41.1 / 51.1–53.7 / −9.9 to −8.7 |
| Splay α / tilt ε | 21.6 / 20.2° | 21.0–22.5 / 19.5–21.2 |
| β / ψ / c0 | 17.4 / −197.7 / −56.9° | 16.2–18.7 / −198.3 to −197.0 / −59.6 to −54.4 |
| L0 / L1 / L2 | 6.85 / 24.7 / 32.1 mm | 6.3–7.8 / 23.9–25.7 / 31.3–33.6 |
| φ_lat / **φ_opp** | 164.6 / 36.7° | 157.7–170.0 / **36.3–37.2** |
| θ_i / θ_t | 3.3 / 11.1° | 0–6.5 / 0–21.7 |

What-ifs with this thumb kept (DIP ±10°, fingers ±10 %, knuckle line ±5 mm, palm ±4 mm): all fail again (−0.11 to −1.7). The other scenarios in the table of §1 were not re-searched; re-evaluated with the real links they move by −0.07 to −0.2 (e.g. A −0.44, C −0.01, D +0.07, R +0.05), so the conclusions there (the simple thumb fails; a bent carrier is needed) still hold.

### What this changes
- **params:** the THUMB_* values now hold the design above (2026-11-22, after review).
- **Thumb rig:** its palm socket, carriers and thumb links all come from params; `cad/thumb_rig_v0` has been re-run with the new values. Any carriers printed from the old values test a design the model now says fails pinch by a hair.
- **Closing paths:** the index should close even more knuckle-first (θ ≈ 3°, range 0–6.5°), the thumb's tip joint more slowly (θ ≈ 11°, range 0–22°).
- Everything in "What Phase 2 must check" still applies, with the new numbers.

## Tip-shape check
_Added 2026-11-23. `python -I research/calcs/thumb_kinematics.py --check` prints the check against the CAD. `--no-tip-check` leaves the check out, and `--tip-end-r 4.5` tries a rounder fingertip corner._

### In plain terms
1. **The model now checks the two touching fingertips against each other, using their real shapes.** Before, each pad was a single point, and the two fingertips that press together were left out of the collision check. The thumb rig CAD showed why that matters: the pads meet in a slight V, and the thumb's tip *end* reaches the index pad before the pads get close.
2. **The check matches the CAD:** it finds first contact at the same finger angle, with pad gaps within 0.03 mm.
3. **With real fingertips, no thumb design passes, but the best one misses by very little:** margin −0.01. Its pads are 3.0 mm apart in pinch (limit 3) and 4.0 mm in tripod (limit 4), and its key-grip pad angle is 139.7° (limit 140°).
4. **Two small changes make it pass, narrowly:** rounder fingertip ends (a 4.5 mm round where the pad meets the end, instead of 3 mm), or slightly looser pad-gap limits (3.5 / 4.5 mm). The team has to choose (see "Decisions needed" below).

### Terms
- **Touching pair:** the fingertips that press on each other in a grip: thumb and index in pinch; thumb, index and middle in tripod; thumb and the side of the index in key grip.
- **Palm-end corner:** the rounded edge where a fingertip's pad face meets its end face (radius 3 mm in `cad/finger_v1`).
- **First contact:** the first pose, closing from open, at which two parts touch.
- **Signed distance:** the distance from a point to a shape's surface, counted negative inside the shape.

### How the check works
Each touching fingertip unit is modelled as `cad/finger_v1` builds it:
- a 14 × 14 mm middle section;
- a 12.7 × 12.7 mm tip, back flush with the middle section, curled 20° on the fingers and straight on the thumb;
- the palm-end corner rounded 3 mm and the long edges 2 mm. The back edges have a 1 mm chamfer in CAD; the model rounds them 2 mm instead, which cuts about as deep.

The thumb's shape is sampled at about 1,700 points (every 0.5 mm along edges, every 1 mm on faces), and each point's signed distance to the finger's exact shape is measured. The smallest value is the gap; its error is under about 0.1 mm.

A grip pose now also needs gap ≥ 0 for its touching pair (no overlap). An overlap scores like the other collision gaps (overlap ÷ 3 mm). The pad-gap and angle limits are unchanged.

### Check against the CAD
The second recommended thumb, which `params/` holds, at the rig's poses:

| | Model | CAD (thumb rig) |
|---|---|---|
| Pinch at the study's pose (index 83.9° / 4.4°) | tips overlap 1.1 mm deep | overlap 13.2 mm³ |
| Where they meet | thumb end corner (y 30.3, z −6.1), index pad face near its side (x 5.1, y 35.6, z −11.7) | thumb y 30.1, z −5.7; index x 4.4, y 36.1, z −11.4 |
| Pinch, index walked back 0.5° at a time: first pose with no overlap | 82.4° / 4.3°; pads 3.81 mm apart, sensor pockets 4.31 | 82.4° / 4.3°; 3.8 and 4.3 |
| Tripod at the study's pose (90° / 8.2°) | overlaps 0.5 mm (index) and 1.0 mm (middle) | 1.1 + 4.3 mm³ |
| Tripod, first pose with no overlap | 88.5° / 8.1°; pads 4.07, pockets 5.50 | 88.5° / 8.1°; 4.1 and 5.5 |

The exact first contacts lie between those steps: pinch at 82.8° (pads 3.5 mm apart), tripod at 88.9° (3.9 mm). With real tips, this design scores −0.12 (pinch −0.12, tripod −0.08, key +0.03).

### The search with real fingertips
Scenario PF ran again with the tip check, from 12 starts: the params design, the other eight finger_v1 results, and the three original starts. Each start got one seed and a search box around it; the whole search took 33 minutes. **None passes.** The best reached −0.010 (start a2). The others reached −0.03 to −0.12.

The best design (stored in the script as `PF_TIPS_FOUND["a2/1"]`):
- pivot (−42.2, 54.6, −7.3), right at the palm edge;
- splay 20.7°, tilt 26.7°;
- carrier L0 7.1 mm, β 17.1°, ψ −194.9°, c0 −56.2°;
- click-stops φ_lat 163.9°, φ_opp 38.2°;
- thumb links L1 24.7, L2 30.8 mm;
- closing paths θ_i 7.6°, θ_t 3.0°.

All three grips sit at the limit:

| Grip | Margin | Pads | Angle | Tips |
|---|---|---|---|---|
| Pinch | −0.008 | 3.02 mm | 141.9° | touching (−0.03 mm) |
| Tripod | −0.008 | 4.03 mm | 147.5° | touching (+0.01) |
| Key | −0.010 | 3.03 mm | 139.7° | 3.4 mm apart |

**Why it can't do better.** The pads face each other about 142° apart: a V about 38° open, with the thumb's tip end on the closed side. So the thumb's end corner touches the index pad face about 4.9 mm from both pad points while the pad points are still about 3 mm apart. To bring the pads closer they would have to face each other more squarely, and the thumb's pose then costs pad angle in the key grip.

The thumb's first link no longer sits at its 24 mm lower limit (24.1–26.0 mm in the results), so a 22 mm limit was not needed.

### What would make it pass
These are quick checks, each a short local polish (about 500 steps) from the best design, not full searches:

| Change | Margin |
|---|---|
| Nothing (as built) | −0.010 |
| Thumb tip curled 10° / 20° (like the finger's fixed DIP) | −0.14 / −0.29 (worse: the pad tilts away) |
| **Rounder palm-end corner on every fingertip: 4.0 / 4.5 mm** | **+0.026 / +0.033** |
| Corner 6 mm | not possible (the tip is too thin) |
| Pivot allowed up to 6 mm past the palm edge | −0.007 (the polish doesn't use the extra room) |
| Pad-gap limits 3.5 / 4.5 mm (instead of 3 / 4) | +0.034 |

### Design for rounder fingertips (palm-end corner R4.5), centred
| Item | Value | Passes from–to |
|---|---|---|
| Pivot x / y / z | −41.9 / 54.5 / −7.5 mm | −42.4 to −41.6 / 54.1–55.5 / −8.1 to −7.1 |
| Splay α / tilt ε | 21.5 / 26.3° | 21.1–21.9 / 26.1–26.8 |
| β / ψ / c0 | 17.8 / −194.7 / −57.0° | 16.6–19.0 / −195.3 to −194.0 / −59.4 to −54.8 |
| L0 / L1 / L2 | 6.3 / 24.7 / 31.2 mm | 6.0–6.7 / 24.1–25.4 / 30.3–32.1 |
| φ_lat / **φ_opp** | 163.3 / 38.1° (swing 125.3°) | 158.0–167.4 / **37.5–38.5** |
| θ_i / θ_t | 7.5 / 3.8° | 6.5–8.5 / 0–5.7 |

Grips:
- pinch +0.01 (pads 2.9 mm, 141°);
- tripod +0.09 (3.7 mm, 147°);
- key +0.03 (2.8 mm, 141°);
- open thumb +0.32 / +0.22.

Worst case with one value off by its tolerance: −0.31. The params-rounded version scores +0.010.

Joint angles at each grip:
- index: pinch 80–81° / 11°, tripod 89–90° / 12–16°, key 90° / 60–74°;
- thumb: pinch 13–14° / 1°, tripod 0–3° / 0°, key 60° / 71–73°.

Where the tips touch first:
- **Pinch:** still the thumb's end corner on the index pad face near its side, but by then the pad points are already 2.7 mm apart, inside the limit.
- **Tripod:** the middle finger's end corner touches the side of the thumb tip when the pads are 3.6 mm apart.

So with real shapes, contact starts at the corners in every design found, not pad-on-pad. Pads that touch squarely would need to face each other almost exactly, which this thumb can't do while also meeting the key grip.

**Note the new narrow window:** the index closing path must sit between 6.5° and 8.5° (it was 0–6.5° before), so the springs need tuning to within about ±1°.

### Decisions needed
1. **How should the thumb pass with real fingertips?**
   - (a) Rounder fingertip ends: R4.5 palm-end corner in `cad/finger_v1` (TIP_END_R 3 → 4.5) and the design above. **Recommended:** a small CAD change that keeps the brief's limits. The sensor pocket's front edge (3.9 mm from the tip end) would then sit 0.6 mm onto the start of the curve, only 0.04 mm low. R4.0 avoids even that but passes by less (+0.026, not centred).
   - (b) Relax the pad-gap limits to 3.5 / 4.5 mm. No CAD change, but it changes the brief's requirement; justify it only if the rig shows the pads still grip at that gap.
   - (c) The fixed opposed thumb from study 04: pinch and tripod only, no key grip.

   Not worth doing: a curled thumb tip (worse); moving the pivot past the palm edge (no gain in the quick check).
2. **What goes into params now?** Either the R4.5 design together with the finger_v1 change (recommended, then rebuild and print the thumb rig), or keep a3 until the rig is printed and tested.
3. **Margins stay inside the model error** (±0.01–0.03 against roughly ±1 mm). Recommended: build the thumb adjustable and let the printed rig decide, rather than spend more search time.

## Values in params
The recommended design is in `params/odin_params.py` (thumb section), tagged **PROVISIONAL** with each value's pass range: `THUMB_PIVOT`, `THUMB_SPLAY`, `THUMB_TILT`, `THUMB_CARRIER_L`, `THUMB_CARRIER_BEND`, `THUMB_PLANE_TWIST`, `THUMB_FORK_ANGLE`, `THUMB_PHI_LATERAL`, `THUMB_PHI_OPPOSED`, `THUMB_L_PROX` (24.7), `THUMB_L_DIST` (32.1), `INDEX_CLOSE_PATH_THETA`, `THUMB_CLOSE_PATH_THETA`. `params.thumb_frame(stop)` turns them into the pivot, axis, carrier direction, MCP pin centre and pin axis at either click-stop; this script checks that it agrees with the study's model (difference 0.0000). Since 2026-11-22 params holds the re-run's design (finger_v1 links, a3 centred); §2's first design is kept in this file for the record. The script's CAD check always uses the design the rig was first measured with (`CAD_CHECK_DESIGN`), so it stays a fixed test of the model. The script itself keeps the brief's 30/28 mm thumb lengths as its starting point, so its scenarios stay repeatable.

## What Phase 2 must check in CAD
- **Adjustability first:** opposed click-stop angle tunable (±5°, e.g. detent ring with teeth or a set screw); carrier printed as 2–3 swappable variants (β ±2°, c0 ±4°, L0 ±1 mm); pivot boss with ±1 mm slots.
- Thenar volume: hollow pivot (12 mm long, back end inside the palm), detent, Hall sensor, and the knuckle at the palm edge.
- The swing must go the 128° way and clear the palm (1.6 mm min gap in the model), so put a hard stop against the other direction.
- Real palm shape (rounded, thenar bump) vs the box; curled-finger tip positions; pad shapes and TPU squash.
- Tendon path: 16° bend into the carrier on a PTFE-lined curve; check the thumb moment arms.
- Springs/cord that give an MCP-first index path (θ ≈ 5°) and a thumb path θ ≈ 20°.
- Re-run this script after any finger, palm or thumb size change. Then do a Fusion motion study at both stops.

## Risks and uncertainties
- **Tip ends, not just pads (found in CAD after the re-run, 2026-11-22):** the model checks the touching pair only at pad points 6 mm back from each tip. With the pads facing ≈ 141°, the thumb's tip end reaches the index pad first. At the re-run's pinch pose the CAD tips overlap 13 mm³. Walking the fingers back along their path, first contact comes 1.5° earlier, with the pads 3.8 mm apart in pinch (limit 3.0) and 4.1 mm in tripod (limit 4.0). So the re-run's design is a near-miss once real tip shapes count, though it's closer than the first design. Next iteration: check the touching tips' real shapes (rounded boxes) and re-search (design rule 26). The rig will show whether tip-to-pad contact is good enough in practice.
- **Margins (0.03–0.12) are smaller than the model error** (capsules, box palm, point pads: roughly ±1–2 mm). The real hand may pass or fail; only a printed test will tell. Fallback in study 04 still stands: the fixed opposed thumb (pinch + tripod), with the key grip dropped.
- The search is stochastic and the pass region is thin. Seeds disagreed (PF: −0.21, +0.05, +0.07, +0.07), so better designs may exist, and the relaxed R (+0.10) was not centred or studied further.
- **Re-run after the frame fix (2026-11-22, `--search`, seed 7, 38 min):** PF reached only −0.44 (the recommended design was not re-found; the stored one still evaluates at +0.03). The free-joint scenarios B–E found a different family at +0.02: knuckle on the pivot (L0 = 0), base bent ≈ 76°, pivot at (−42.2, 55.0, −12.8). So B's −1.0 in the table above was a missed optimum, not a hard limit. But that family **fails with one closing path per digit (−1.6)**. PF searches started from it found two more passing designs, again with a bent carrier: +0.037 (L0 9.5 mm, β 22.9°, c0 −45.2°, pivot z −5.6) and +0.049 (L0 12.5 mm, β 38.6°, c0 −28.0°, pivot (−40.9, 53.4, −4.0)). Neither is centred or robustness-checked. Conclusion unchanged: the thumb needs a bent carrier, and several thin passing designs exist. When 04a is re-run with the real finger geometry (design rule 25), start searches from all three. (Done: see the re-run section; all three families still pass.)
- **The capsules miss corner contacts.** The links are square with lightly rounded edges; the round capsules leave their corners out (up to about 3 mm). At the key pose the CAD shows the thumb tip touching the index's first link while the capsules are 3.4 mm apart. The touching fingertips themselves are now checked with their real shapes (tip-shape check). The other link pairs still use capsules.
- **With real fingertips no design passes as built** (best −0.01; tip-shape check). The fixes found (rounder fingertip ends, or looser pad limits) were found with short local polishes, not full searches, and pass by only +0.01 to +0.03. That is far inside the model error, so the printed rig has the final say.
- Pinch is "hook-style" with the index PIP nearly straight, and happens far below the palm. That's functional on paper but not human-looking. Check it with a cardboard/print mock-up.
- The thumb proximal link becomes 24.6 mm (shorter than the brief's 30 mm). The thumb moment arms, F1 = 10 mm and F2 = 3 mm are my judgements.

## Coordinate frame
The study was first run in the original params frame (+X toward the thumb), which turned out to be left-handed: in a right-handed CAD program it builds a left hand. D-024 changed the frame to +X toward the little finger. The script now writes every thumb-side position with `params.RADIAL` (= −1), and the stored designs had their pivot x negated. Re-running it gives exactly the same margins, distances and angles for every scenario, with only the x values (and the x parts of vectors) changing sign. The figures look the same as before; their x axes now read negative on the thumb side.

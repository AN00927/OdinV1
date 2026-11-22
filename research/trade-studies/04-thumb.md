# 04 — Thumb: rotation, flexion, tendon path, kinematic check

_Phase 1.4. Written 2026-11-21. Status: **recommendation, awaiting Ahaan's checkpoint.** The kinematic check itself is a Phase 2 task (it needs dimensions); this file fixes the concept and the method._

## In plain terms
The thumb swings between two click-in positions, set by the user's other hand: **beside the index finger** for holding a key or card, or **facing the fingers** for pinching small things. A motor bends the thumb, like the other fingers. The thumb's tendon runs straight through the middle of the swing pivot, so swinging the thumb doesn't tighten or loosen it.

## Terms
- **Opposition:** the thumb turned to face the fingertips (pinch, tripod).
- **Lateral / key grip:** the thumb pad pressing on the side of the curled index finger (holding a key, a card, a game-controller edge).
- **Tripod:** thumb against index + middle fingertips together.
- **Detent:** a click-stop that holds a position until pushed past it.
- **CMC joint:** the joint at the base of the thumb, inside the palm, that lets a human thumb swing across the palm.

## Requirements
| Need | Why | Target (Phase 2 confirms) |
|---|---|---|
| Opposed pinch: thumb pad meets index pad | Small objects, Lego, buttons | Pads meet within ±3 mm, pad faces within ~30° of facing each other |
| Tripod: thumb meets index + middle | Pens, bottle caps, the ≥ 8 N tripod target | Thumb tip lands between the two finger pads |
| Lateral (key) grip | Keys, cards, controller edges | Thumb pad lands on the radial side of the curled index middle segment |
| Out of the way | Typing, flat-hand pushing, power grasp around large objects | Fully open thumb clears the index by ≥ 10 mm |
| Holds against the fingers | Pinch reaction ≈ the finger force (3–5 N), tripod ≈ 8 N | Same tendon pull as a finger (≈ 30–40 N) |

## Options for the thumb's swing (rotation)
| Option | How | Pros | Cons | Verdict |
|---|---|---|---|---|
| **A. Passive rotation, 2 detent positions (lateral ↔ opposed)** | User flicks the thumb with the sound hand; a spring-loaded ball or printed spring-tongue detent holds it | No motor, no wiring through the pivot, ≈ $0.50 of parts; commercial hands do this (bebionic's manual thumb positions; to confirm others in the literature file) | User must reposition by hand; firmware must be told which position the thumb is in | **Recommended** |
| A+. As A, plus a magnet + Hall switch so firmware knows the position | Same, with a ≈ $0.50 sensor | Firmware can block grip patterns that don't match the thumb position (e.g. tripod with a lateral thumb) | One more sensor and 3 wires | **Recommended add-on** (cheap, prevents a wrong grip) |
| B. Powered rotation (6th motor) | Small gearmotor or servo turns the thumb | Automatic grip switching | +$5–10, +space, +wires through a rotating joint, +firmware; this is the hardest packaging problem in the thenar | Not in V1 |
| C. Fixed opposed thumb, flexion only | No rotation at all | Simplest | Loses key grip and flat-hand use | Fallback if A doesn't fit |

**Position count:** start with 2 detents (lateral ≈ 0°, opposed ≈ 60–90°; the angle comes out of the Phase 2 kinematic check, not a guess). A third "flat" position for typing is worth adding only if the detent design makes it free.

## Decision matrix

### Thumb: how it swings into position

| Criterion (weight) | Passive, 2 detents + sensor | Powered rotation | Fixed opposed |
|---|---|---|---|
| Safety (5) | **4** no extra motor | **3** extra moving part near the palm | **4** simple |
| Customer needs (5) | **4** pinch, tripod and key grip | **5** automatic grip changes | **2** no key/lateral grip |
| Performance (4) | **4** firmware knows the position (Hall sensor) | **4** same grips, faster switching | **3** pinch and tripod only |
| Durability & maintenance (3) | **4** detent may wear; reprintable | **2** motor + wiring in the thenar | **5** nothing to wear |
| Size & weight (3) | **4** pivot + detent only in the thenar | **2** 6th drive | **5** smallest |
| Cost (3) | **5** ≈ $1 | **2** +$5–10 plus a driver channel | **5** free |
| Buildability & schedule risk (4) | **4** hollow pivot + detent to design | **1** hardest packaging problem in the hand | **5** simplest |
| Ergonomics (2) | **3** user moves it with the sound hand | **5** no manual step | **4** nothing to set |
| **Weighted total** (max 145) | **117** ✔ | **88** | **115** |

Ranking: Passive, 2 detents + sensor (117) > Fixed opposed (115) > Powered rotation (88). Equal weights: winner = Fixed opposed. Winner changes when: Customer needs ×0.5 → Fixed opposed; Durability & maintenance ×2 → Fixed opposed; Size & weight ×2 → Fixed opposed; Buildability & schedule risk ×2 → Fixed opposed.

**Reading it:** passive rotation wins, but only just (117 vs 115), and it flips to the fixed opposed thumb if build effort, size or maintenance count for more, or key grip for less. That is a real signal, not noise. So the plan is staged:
1. **Design** the thenar for passive rotation (hollow pivot + detent + position sensor), because it is the only option that gives key grip.
2. **Build first** with the thumb **locked in the opposed position** by a pin through the detent (a fixed opposed thumb), which is all Stage 2 needs for pinch and tripod tests.
3. **Unlock** it (fit the detent spring) once the hand works. If time runs out, the fixed opposed thumb is a valid V1 and the panel story is honest: we chose the simple version on purpose and showed the upgrade path.

## Thumb flexion
- Same mechanism as the fingers (`03-finger-mechanism.md`): **two pin joints (MCP and IP), one flexor tendon, elastic return cord**. Two free joints with one tip contact is statically determinate, the same argument as for the fingers.
- The human thumb's own CMC flexion is replaced by the fixed rotation axis plus its angle in the palm. Phase 2 sets the axis tilt so that flexing in either detent position sweeps the thumb tip through the right target.

## The tendon through the pivot (key design move)
- The rotation pivot is **hollow** (for example a Ø4 mm brass or steel tube as the axle, ≈ 3 mm bore, or a printed hollow boss with a PTFE liner). The thumb tendon runs **along the rotation axis** through the bore, then turns into the thumb's MCP guide.
- Rotating the thumb about its own tendon axis only twists the tendon about itself, so **tendon length and tension don't change with thumb position.** Tendon twist over 90° is harmless for a braided line.
- The alternative, a tendon that passes beside the pivot, changes length by ≈ (offset × angle). For example, 5 mm offset × 90° ≈ 7.9 mm, a third of the whole flexion travel. The thumb would partly flex or go slack every time it's swung. Reject.

## Where the thumb's actuator goes
This follows the drive-placement decision (`02-actuator-placement.md`). If the drives are in the forearm, the thumb tendon runs through the wrist in its own sheath, across the palm base to the thenar pivot. The thenar then holds only the pivot, the detent and the tendon guide, which fixes the main packaging doubt in the handoff. If the drives are in the palm, the thumb motor sits along the thenar, axis parallel to the pivot.

## Kinematic check (method for Phase 2)
1. Model the index and middle fingers as planar 2-joint chains (MCP, PIP, fixed DIP) on their knuckle positions. Model the thumb as a 2-joint chain on a revolute base with a chosen axis direction and position.
2. Sweep each finger's flexion path, coupled by tendon travel (moment arms, joint springs). Sweep the thumb's path at each detent angle.
3. Find the closest approach between the thumb pad and the index pad (pinch), the index/middle midpoint (tripod), and the index middle-segment side (lateral). Record the miss distance and the pad-to-pad angle.
4. Iterate the axis tilt, the base position and the detent angles until all three pass. Then check it in Fusion with joints, as a motion study.
5. Output: thumb base pose and detent angles into `params/`, plus a plot in `research/` for the documents.

## Open points
- Detent type: steel ball + spring (needs a tiny compression spring) vs a printed PLA spring tongue (no extra parts; fatigue?) vs magnets (smooth click, no wear). Pick in Phase 2; it may be worth a test print.
- The thumb gets its own fingertip sensor (same as the fingers).
- Does the thumb need the same tendon force as a finger? In pinch it reacts the finger force at a shorter lever, so probably a little less. Phase 2 checks it.

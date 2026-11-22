# Test finger v0 (hand-pull test piece)

**Provisional test piece, made before the Phase 1 checkpoint. Not the final finger.** It follows the proposed finger design (D-014: two joints on Ø3 mm steel pins, the tip fixed at a 20° curl, one tendon on the palm side, an elastic cord on the back). It's built so the team can test the idea **in December, before any motor arrives**, by pulling the tendon by hand.

| Straight | Half closed | Fully closed |
|---|---|---|
| ![0°](renders/finger_0deg_iso.png) | ![45°](renders/finger_45deg_side.png) | ![90°](renders/finger_90deg_side.png) |

## What it answers
- **U6:** how much tendon force is lost to friction in the joints, with and without PTFE liner stubs.
- **U7:** does the 2-joint finger curl the same way every time?
- How the steel pins fit in our printer's holes, how tight the return cord must be, and whether the joint stops work.
- How much tendon travel a full close really takes (CAD predicts **25.5 mm**; see below).

## Files
| File | What |
|---|---|
| `finger_v0.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/finger_v0/finger_v0.py`. It reads every shared size from `params/odin_params.py`. |
| `export/*_print.stl` | Print files, already in print orientation: `base_block`, `proximal`, `distal`. |
| `export/*.step` | The same parts in the finger frame, plus `assembly_0/45/90deg.step` for Fusion. |
| `renders/` | Pictures above. |

## Printing (PLA)
| Part | Orientation (as in the STL) | Notes |
|---|---|---|
| `proximal` | On its back | Almost support-free; the knuckle tongue sits 0.9 mm above the bed (tiny overhang). |
| `distal` | On its side | Needs supports under the tongue and the curled tip. |
| `base_block` | On its foot | Needs supports under the cut-back area beneath the knuckle. |

Use **tree supports touching the build plate only**, 0.2 mm layers, 4 walls, 30 % infill. Afterwards, **drill the pin holes to size**: a 3.0 mm bit where the pin must be held (base lugs, proximal PIP lugs) and 3.2 mm where the joint turns (both tongues). Do it by hand or at slow speed. Print the clearance coupon first: if it shows our printer's holes need different sizes, change `CLEAR_PIN_*` in `params/` and re-run the script.

## Parts to assemble it
- 2 × Ø3 mm steel dowel pins, 16 mm long (a 3 mm drill-bit shank or a cut 3 mm rod works for a first try).
- ≈ 60 cm of braided PE fishing line (0.4–0.5 mm), the tendon.
- ≈ 25 cm of 1 mm round elastic cord, the return cord.
- Optional, for the friction comparison: 4 short (3 mm) pieces of 1 × 2 mm PTFE tube pressed into the channel ends, and 30 mm of 2 × 4 mm PTFE tube in the base's rear socket.
- 1 × M3 × 10 screw (cord anchor, threads straight into the 2.5 mm hole), 2 × M3 screws or a C-clamp to hold the base.

**Assembly:** push the distal tongue into the proximal fork and press in the PIP pin; then the proximal tongue into the base fork and press in the MCP pin. Thread the tendon from the base's rear socket forward through the base, proximal and distal channels, up through the anchor hole near the tip joint; tie a figure-8 knot in the pocket and add a drop of glue. For the elastic cord, push one end down the small hole beside the groove on the back of the distal unit, and tie a knot that sits in the counterbore on its palm face. Then lay the cord back along the grooves over both knuckles and wrap it round the M3 anchor screw. Tighten the screw until the finger rests straight against its stops. The cord hole is offset 3.6 mm to the side, so the knot never touches the tendon.

**Clamp the base at a table edge**, so the finger can curl down past the table top. At a full fist the fingertip touches the underside of the base, which is expected.

## Tests (record results in `research/print-tolerances.md` and a new `research/bench/finger_v0_results.md`)
1. **Free close force:** pull the tendon with a luggage scale until the finger is fully closed. Record the force. This is the force the motor needs just to overcome the return cord and friction.
2. **Travel:** mark the tendon at the base with a pen, close the finger fully, and measure how far the mark moved. CAD predicts ≈ 25.5 mm (table below).
3. **Friction (U6):** hang a known weight (for example a 200 g bottle) from the fingertip with the finger straight and horizontal. Find the tendon pull that just lifts it, then the pull at which it just starts to sink. The gap between the two is friction. Compare with and without the PTFE stubs.
4. **Repeatability (U7):** close and open slowly 20 times, holding the tendon at the same mark. Measure where the fingertip ends up each time (ruler against a fixed card). A spread above ±2 mm means the linked one-motion finger (D-014 fallback) may be needed.
5. **Stops and pins:** the finger should stop straight (no bending backwards), close to about 90° at each joint, and turn smoothly with no wobble.

## Checks done in CAD (2026-11-22)
- All three parts are single valid solids. Volumes: base 14.3 cm³, proximal 4.4 cm³, distal 6.6 cm³ (≈ 32 g of PLA solid; less with infill).
- **Joint range:** zero overlap between parts from 0° to 90° at both joints. The back stops engage just past straight (0.9 mm³ of contact at −3°). The joints run into each other at ≈ 95°, which acts as a natural flexion limit. At a full fist (both 90°) the fingertip touches the base.
- **Finding for the real palm (Phase 2 rule):** when a finger bends 90°, its palm side swings to about 10 mm *behind* the knuckle pin. So the palm must be cut back under each knuckle, and each finger link under the next joint, or the joint jams at ≈ 50°. The first CAD version jammed exactly like this; the cut-backs here fix it.
- **Tendon geometry:** the tendon crosses each joint as a free span, so its moment arm changes as the joint bends:

  | Both joints at | 0° | 15° | 30° | 45° | 60° | 75° | 90° |
  |---|---|---|---|---|---|---|---|
  | MCP arm (mm) | 7.5 | 8.5 | 9.4 | 10.0 | 10.3 | 9.7 | 5.7 |
  | PIP arm (mm) | 5.5 | 6.3 | 7.0 | 7.5 | 7.8 | 7.5 | 5.5 |
  | Tendon travel so far (mm) | 0 | 3.7 | 7.7 | 12.2 | 16.9 | 21.5 | 25.5 |

  So a full close needs ≈ 25.5 mm of travel rather than 20.4 mm, and more grip torque is available mid-way. Phase 2 decides whether to add curved guides at each joint so the arms stay at 7.5 / 5.5 mm. Test 2 checks the travel number.

## Changes since the first version
- 2026-11-22: `make_proximal`, `make_distal` and `pose` take optional lengths (defaults unchanged), so `cad/thumb_rig_v0` builds the thumb links from the same design. Output checked identical.
- 2026-11-22: the relief under the base's knuckle starts 0.1 mm higher (`RELIEF_Z_MCP`), and the tendon-liner counterbore starts at the relief wall. This removes a 0.025 mm sliver; the base gets 0.01 cm³ lighter. Re-export done.

## Known limits (fixed in the real finger, Phase 3)
- Needs supports. The final parts should print support-free (stop faces redesigned, the tip curl shaped on the palm side, sloped ceilings, teardrop pin holes).
- No fingertip-sensor wire route yet (only the 8.2 mm pad pocket).
- Constant section per link (no taper) and no styling.
- Pins aren't retained except by press fit.

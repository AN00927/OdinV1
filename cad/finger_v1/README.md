# Test finger v1 (prints with no supports)

**Provisional (Phase 2). This is the finger design for the real hand, and also the hand-pull test piece.** It works exactly like `cad/finger_v0`: same joint pins, same tendon path and lever arms, same fingertip pad position. The difference is that every part prints **lying on its back with no supports**. So **print v1 instead of v0**; v0's test plan applies unchanged.

| Straight | Half closed | Fully closed | On the print bed |
|---|---|---|---|
| ![0°](renders/finger_0deg_iso.png) | ![45°](renders/finger_45deg_side.png) | ![90°](renders/finger_90deg_side.png) | ![bed](renders/print_layout_iso.png) |

## In plain terms
A 3D printer builds a part in layers from the bed up, so any surface that faces down needs something underneath to print on. Surfaces steeper than 45° build up fine. Flat ceilings need either a short bridge (the printer stretches plastic across a gap of a few mm) or throw-away support material. Supports are slow, leave rough surfaces, and are hard to pick out of small joints. This finger is shaped so that, lying on its back, it has no downward surface that needs support:
- The **stop** that keeps the finger from bending backwards is now a small **heel** on each joint's tongue. It sits behind the pin and presses against the back wall of the fork slot.
- The **pin holes are teardrop-shaped**: the top of each hole is a 45° roof, so it prints cleanly, and you drill it round afterwards.
- The **fingertip's back is flat** with a 45° "nail" bevel at the end. The pad side keeps the same 20° curl and rounded end, so the pad is where it was.

## Terms
- **Overhang:** a surface facing down while printing. Up to 45° from vertical prints fine.
- **Bridge:** a short flat ceiling printed straight across a gap, held at both ends. Under ≈ 5 mm prints fine on any printer.
- **Tongue / fork:** the two halves of a hinge. The tongue (on the moving link) sits between the two lugs of the fork (on the link behind it), and the steel pin goes through all three.
- **Heel:** the part of the tongue behind the pin, on the back side. It's the hyperextension stop (stops bending backwards).
- **Teardrop hole:** a round hole with a 45° roof, cut flat just above the circle. Prints without support.
- **MCP / PIP:** the knuckle and the middle joint. The fingertip joint (DIP) is fixed at 20°.

## Files
| File | What |
|---|---|
| `finger_v1.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/finger_v1/finger_v1.py` (≈ 20 s; add `--no-check` to skip the joint-range check). It reads every shared size from `params/odin_params.py`. Its builders take lengths, so the thumb uses the same design; they refuse lengths too short to fit the tendon knot pocket and cord hole with ≥ 0.8 mm walls. |
| `export/*_print.stl` | Print files, already lying on their backs: `base_block`, `proximal`, `distal`. |
| `export/*.step` | The same parts in the finger frame, plus `assembly_0/45/90deg.step` for Fusion. |
| `renders/` | Pictures above. |

## Printing (PETG on the Bambu X1E)
**All three parts print on their backs, exactly as in the STL files. Supports off.**
- **Printer and material:** Bambu X1E, **PETG** (D-025, study 11). PETG is about twice as tough as PLA and creeps much less under a held grip, so the hand-pull and friction tests measure the real material. PLA is fine for a quick look at the shape, but not for the tests.
- **Settings:** 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40 % gyroid infill (the pin lugs come out nearly solid). Bambu Studio's PETG profile, door closed. Glue stick on the smooth PEI plate as a release layer. A brim is optional, but helps the small proximal link stay stuck down. Dry the filament first (65 °C, 8 h) if the spool has been open.
- **Same plate:** the test base prints with the links, in PETG.

Afterwards, **drill the pin holes round**, by hand or at slow speed:
- **3.0 mm** where the pin is held: the base's knuckle lugs and the proximal link's middle-joint lugs.
- **3.2 mm** where the joint turns: both tongues.

The drill takes off the teardrop roof. PETG is gummy: drill slowly with a sharp bit and back it out to clear the chips, or the plastic melts onto the bit. Print the clearance coupon (X1E + PETG) first: if its holes need other sizes, change `CLEAR_PIN_*` in `params/` and re-run the script.

## Parts to assemble it
Same as finger_v0:
- 2 × Ø3 × 16 mm steel pins;
- ≈ 60 cm of PE braid (0.4–0.5 mm) for the tendon;
- ≈ 25 cm of 1 mm elastic cord for the return cord;
- optional 1 × 2 mm PTFE liner stubs and 30 mm of 2 × 4 mm PTFE tube;
- M3 screws.

Here that's 1 × M3 × 10 for the cord anchor, which goes into the base's rear face, and 2 × M3 through the base's wings, or a C-clamp.

## Assembly
1. **Joints:** distal tongue into the proximal fork, then press in the middle-joint pin. Proximal tongue into the base fork, then press in the knuckle pin.
2. **Tendon:** thread it from the 4 mm socket in the base's rear face, forward through the base, the proximal and the distal. It comes up through the hole near the fingertip joint. Tie a figure-8 knot, which sits in the cone-shaped pocket on the back, and add a drop of glue.
3. **Return cord:**
   - Push one end down the small hole beside the groove on the back of the distal, and knot it in the counterbore on the palm side.
   - Lay the cord back along the grooves over both joints. It rides over the heels.
   - Bring it out of the base's rear face and wrap it round the M3 screw in that face.
   - Tighten until the finger rests straight against its stops.
4. **Mount the base palm-UP:** wings flat on the table and the finger sticking out past the edge, so it curls upwards. Clamp the wings or screw them down. This way the friction test (hang a weight from the fingertip, pull the tendon until it lifts) works directly.

## Tests
Same five tests as `cad/finger_v0/README.md` (free close force, travel, friction with/without liners, repeatability, stops and pins). Record them in `research/bench/finger_v1_results.md`. The tendon path is identical, so the predicted full-close travel is still **≈ 25.5 mm**.

Two extra things to note:
- Does each joint stop firmly at straight? The heel should touch the slot wall about 2–2.5° past straight.
- Do the heels' bumps (they rise ≈ 1 mm above the back when the finger bends) catch the return cord?

## Checks done in CAD (2026-11-22)
- All three parts are single valid solids:

  | Part | Volume | Bounding box (mm) |
  |---|---|---|
  | Base | 17.1 cm³ | 44 × 46.5 × 18.2 |
  | Proximal | 4.4 cm³ | 15.2 × 36.8 × 15.2 |
  | Distal | 7.0 cm³ | 14.0 × 48.3 × 18.5 |

  That's ≈ 35 g of PLA solid, less with infill.
- **Joint range:**
  - Zero overlap anywhere from 0° to 90° at both joints (10° grid, every part pair).
  - The joints run into each other at ≈ 95°, which acts as the natural bending limit.
  - At a full fist (both 90°) the fingertip just clears the base's wings, which stand in for the palm; a few degrees further it rests on them.
- **Stops:** hyperextension contact begins 2.5° past straight at the knuckle and 2.0° at the middle joint. In both cases it's the heel pressing on the slot wall, 3–4 mm above the pin.
- **Printability check** (augura, each part lying on its back, 45° rule):
  - **No surface needs support.** What's left is bridges of 0.4–1.4 mm: the teardrop roofs and the return-cord grooves, which are 3.8 mm where the distal's groove turns sideways.
  - Two sub-layer lips (0.025 mm on the distal, 0.075 mm on the base) sit where a PTFE-liner bore meets a neighbouring face. finger_v0 has the same two. They're thinner than one layer, so the slicer drops them.
  - A ≈ 0.2 mm rim on the distal, where the return-cord knot counterbore comes within 0.15 mm of the rounded palm edge. It's on the top surface when printing and carries no load (the knot bears on the counterbore floor, 2 mm down). Removing it would mean moving the cord hole closer than 2 mm to the tendon channel (design rule 10).
- **Pad:** centre 32.4 mm along and 10.7 mm below the middle-joint pin, facing 20° back from straight down. That matches finger_v0, so study 04a can use either.

## How it differs from finger_v0 (why both exist)
v0 is the first test piece; v1 replaces it for printing.
- **Stop:** v0's stop was a 0.7 mm bar across the fork slot. It forced the tongue to hang below the bed, needed supports and would have been the weakest part of the joint. v1's heel presses on the solid slot wall instead.
- **Tongues** are flush with the back of the link.
- **Lug ends** have a 45° chamfer on the back side.
- **Holes** are teardrops.
- **Fingertip back** is flat with a nail bevel.
- **Edges:** the back edges are chamfered rather than rounded, and the palm-side rounding is 2.0 mm instead of 2.5 mm so the sensor pocket stays flat. The fingertip's pad-to-end corner is rounded 4.5 mm (v0: 3 mm; `FINGERTIP_END_R` in params). With 3 mm the thumb's tip corner hit the index pad before the pads met; 4.5 mm lets the thumb design pass with the real tip shapes (study 04a, "Tip-shape check"). The sensor pocket's front edge reaches 0.6 mm into that rounding, so it is 0.36 mm deep there instead of 0.4; the sensor is flexible and this doesn't matter.
- **Tendon liners:** in the proximal, the PTFE liner bores now lie on the tendon channel's line, so the tendon runs dead straight through the link. The mouths and lever arms are unchanged.
- **Test base:** clamp wings at the back, mounted palm-up.

## Known limits
- **No fingertip-sensor wiring yet.** The plan (research: route the sensor's tail along the fingertip link only, then fine flexible wire) is to cross each joint on the outside of the fork lug, right at the pin axis, where the wire length doesn't change as the joint bends. It waits for the real sensor, because the tail length and width vary between sellers.
- Constant cross-section per link (no taper), no cosmetic shaping.
- Pins held by press fit only.
- The heels add ≈ 1 mm to the return cord's lever arm when the finger is bent, so the cord needs slightly more stretch. Set its tension on the bench.

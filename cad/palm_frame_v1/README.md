# Palm frame v1: the real palm frame

**Provisional (Phase 3).** First version: the layout frame of `cad/palm_layout_v0` with the real thenar module's seat and its mount. Job B adds the wires, the remaining printability fixes, the index block variant and the full checks; job C writes this README in full and makes the renders.

## Progress log (for resuming)
- 2026-11-25 (job A, done): mount chosen and built (below). Params block "palm frame, Phase 3" added. thumb_v1's module got the ears, their screw holes, join screw 0 moved to t −15.0, the Hall wire groove's cut kept inside R 12.5. `palm_frame_v1.py` builds the frame (layout frame via PL, real seat, ear pockets, insert pad, inserts) and runs the mount checks; all pass (`export/frame_report.txt`). thumb_v1 re-run: its own checks pass, mass 17.3 g.
- **Next (job B):** see the brief §2c–§2e and §4. Open items found in job A: (1) the thumb's hub clearance (and clearance cut) takes 1.58 mm³ out of the index tunnel's 1.6 mm wall zone near the module face at ≈ (−32.4, 53.4, −5.2); the layout's check hid it by subtracting the index keep-out; (2) the free tendon's frame hole has a sharp mouth at the seat: the tendon bends ≈ 65° over it when the module is out for service (no load then); a 0.5 × 45° countersink there would be kinder; (3) the frame's remaining printability leftovers are the layout's (thumb stop face 42°, gallery joints, notch slivers, a "0.00 mm wall" that the layout frame has too).

## The mount (job A)
The module sits in a cradle in the frame that wraps its little-finger side, and it comes out sideways toward the thumb (`THENAR_REMOVAL_PSI` 102°). Each module half has one **ear** beside its boss; an **M3 × 10 socket-head screw with an M3 washer** goes through the ear (head outside) into an **M3 × 5 heat-set insert** in the frame and pulls the module into the cradle (`THENAR_MOUNT_PSI` 115°: along psi −65°, the middle of the cradle).
- **Ear a** (half A): palm side, behind the module's rear face, on the frame's tapered thumb face near the wrist. Its insert sits in a small pad that stands ≈ 2.5 mm proud of that face (underside swept 45° into the frame so it prints).
- **Ear b** (half B): back-of-hand side, near the module's face. It stands ≈ 4 mm above the back of the hand.
- The two screws sit diagonally (36 mm apart), so with the cradle they hold the module against rocking in every direction.
- Screw axis is 51° from each half's print-up direction, so the ears print support-free on the halves' split faces (augura: no new overhangs on either half).
- The inserts' holes lie horizontal in the standing print: flat-capped teardrops pointing +Y (rule 18a). **Unverified:** that a heat-set insert grips well in a teardrop hole (it melts into the round part; the cap is a 1 mm bridge).
- The seat has **no 45° roof** over the boss (the layout had one): the swing axis is 33.5° from the print's vertical, so the cylinder's steepest overhang is 56.5°. The roof's empty space was exactly where ear b's insert must go. The seat's front end still has a 0.9 mm² remnant at 33.5° (the layout had 15 mm² there).
- The seat also contains the boss (+0.2) swept 30 mm along the removal direction, and each ear's pocket (+0.2) swept along the removal direction and 12 mm up (+Y), so no pocket wall faces down.

**Service (hand assembled):** unpin the thumb tendon's coupler in the forearm bay (slack), undo the two M3 screws (2.5 mm hex key from the thumb side), lift the module out sideways on its tether (tendon + A3144 wires). Full separation means re-crimping the tendon (D-032). The opposed stop's set screw (1.5 mm key) and lock nut (5.5 mm driver) and the lock pin stay reachable with the module in place.

## Checks (job A, `export/frame_report.txt`)
| Check | Result |
|---|---|
| Frame | one valid solid, 77.7 × 77.0 × 43.3, fits the X1E standing |
| Seat fit | module halves vs frame 0 mm³ |
| Removal path | module + carrier + thumb (open, opposed) 25 mm along psi 102°, 0.5 mm steps, vs frame + index/middle blocks: 0 mm³ |
| Tool lines | both mount screw heads and 2.5 keys (Ø4 × 30), stop screw key (Ø2 × 25), stop nut driver (Ø9 × 25), lock pin (Ø3 × 20): clear of frame, blocks, module and the thumb at both stops (MCP 0 and 60°) |
| Insert walls | a: outside 2.10, tunnels 4.13, seat 2.09, free tendon 6.21; b: outside 2.26, tunnels 8.11, gallery 3.12, thumb cuts 3.00, seat 1.80 (all ≥ 1.6) |
| Rule 30 near the seat | every tunnel and gallery branch + 1.6 vs seat, ear pockets, inserts: 0 mm³ (index vs thumb cuts 1.58 mm³: pre-existing, job B) |
| Module walls (thumb_v1) | mount holes ≥ 3.13 mm to every module cavity; ear lug wall 1.80; join screw driver lines clear of the ears |
| Printability | module halves: same leftovers as before the ears; frame: the layout's leftovers + the two insert teardrop caps (9.1°, 4.7–4.8 mm², 1 mm bridges) and their screw-tail caps (1.3 mm²) |
| Loads (E) | knock 20 N at the tip: ≤ 106 N per screw (rocking about the cradle's rear edge, ear b alone); insert pull-out 400–1000 N (E) → margin ≥ 3.8; ear bending ≤ 22 MPa short peak; head + washer sustained ≤ 5 MPa up to ~147 N preload (snug, not tight); rear wall 0.18 MPa at 40 N |
| Thumb | vs this frame and the index block at both stops, MCP 0–60, IP 0–80: 0 mm³; grip poses: no new contacts (key: the known 0.2 mm³ tip-on-index contact) |
| 04a | `thumb_kinematics.py --check` +0.010 PASS |

## Files
| File | What |
|---|---|
| `palm_frame_v1.py` | The script. `uv run --no-project --python 3.12 --with build123d python cad/palm_frame_v1/palm_frame_v1.py [--quick]` (≈ 2 min; `--quick` uses 1 mm removal steps and skips the thumb checks). Importing it builds nothing. |
| `export/frame.step`, `frame_print.stl` | The frame in the hand frame / standing on its wrist face. |
| `export/assembly_module_seat.step` | Frame, module, thumb (open, opposed), blocks: for looking at the mount (job A only; job B replaces it with the brief's assemblies). |
| `export/frame_report.txt` | Every check. |
| `renders/module_in_seat_thumb_side.png`, `module_15mm_out.png` | Quick job-A views (job C makes the real renders). |

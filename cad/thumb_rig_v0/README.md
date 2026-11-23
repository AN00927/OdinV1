# Thumb test rig v0

**Provisional test piece (Phase 2). Not the final palm or thumb.** It answers one question before we design the real palm: **does the thumb geometry from study 04a really give pinch, tripod and key grip with printed parts?** (Unknown U13.) Study 04a found a thumb that passes all three grips, but only by margins smaller than the model's own error, so a quick physical check is worth more than more maths.

| Pinch (opposed carrier) | Tripod (opposed carrier) | Key grip (lateral carrier) |
|---|---|---|
| ![pinch](renders/pinch_iso.png) | ![tripod](renders/tripod_iso.png) | ![key](renders/key_iso.png) |

## In plain terms
The rig is the thumb-side half of a palm with a real index and middle finger hung on it, and a socket where the thumb plugs in. The thumb sits on a small **carrier**: a part with a keyed peg that fits the socket only one way round. Each carrier holds the thumb at one fixed angle. To try another angle, you swap carriers. The fingers close by pulling their tendons by hand, as with the test finger. The thumb has no tendon yet: you pose it by hand, and its joints are drilled tight so it stays where you put it.

## Terms
- **Carrier:** the part between the palm and the thumb's knuckle. In the real hand it turns between two click-stops; here each carrier is fixed at one stop.
- **Lateral stop:** thumb beside the palm (key grip). **Opposed stop:** thumb facing the fingertips (pinch, tripod).
- **Swing angle (φ):** how far the carrier is turned about the thumb's swing axis. 04a's opposed value is 31.9°; the model only passes from 31.4° to 32.5°.
- **Spigot / socket:** the D-shaped peg on the carrier and the matching hole in the palm. The flat on the D sets the angle.
- **Pad:** the fingertip contact surface; the 8.2 mm pocket for the touch sensor sits in its middle.

Run the script: `uv run --no-project --python 3.12 --with build123d python cad/thumb_rig_v0/thumb_rig_v0.py` (about 20 s). It reads every size from `params/` and `cad/finger_v1/` (the support-free finger), prints the CAD checks below, and writes `export/`.

## Parts
| File (`export/`) | What | Print |
|---|---|---|
| `palm_block_print.stl` | Palm block: index + middle knuckles, tendon channels, cord anchors, thumb socket, clamp tab | Back (flat side with the tab) down. **Tree supports from the build plate** for the knuckle forks and the cut-outs under them (the only part here that needs supports; the real palm will be designed support-free). ≈ 35–40 g. |
| `carrier_opp_print.stl` | Thumb carrier, opposed stop at the 04a angle (31.9°) | Peg down, **brim on, no supports**. |
| `carrier_opp_m2_print.stl`, `carrier_opp_p2_print.stl` | Opposed stop 2° either side (29.9°, 33.9°). The model says both fail; the rig shows whether reality is more forgiving. | Same. |
| `carrier_lat_print.stl` | Lateral stop at the 04a angle (160.4°) | Same. |
| `thumb_proximal_print.stl` | Thumb first link, knuckle to middle joint 24.6 mm (finger_v1 design) | On its back, no supports. |
| `thumb_distal_print.stl` | Thumb tip link, straight, 30.1 mm to the tip | On its back, no supports. |
| `../finger_v1/export/proximal_print.stl`, `distal_print.stl` | **Print 2 of each:** index and middle | On their backs, no supports (`cad/finger_v1/README.md`). |

`*.step` files are the same parts in the hand frame, plus `assembly_pinch/tripod/key.step` for Fusion. Settings: PLA, 0.2 mm layers, 4 walls, 30 % infill. Print the clearance coupon first if you haven't.

**Bought parts:** 4 × Ø3 × 16 mm steel pins (finger middle joints ×2, thumb knuckle, thumb middle joint); 2 × Ø3 × 20 mm pins (index and middle knuckles in the palm); 3 × M3 × 8–10 screws (two cord anchors, one carrier set screw); ≈ 2 × 60 cm PE braid; ≈ 2 × 25 cm of 1 mm elastic cord; optional 2 × 30 mm of 2 × 4 mm PTFE tube for the sheath sockets; a C-clamp.

## Assembly
1. **Drill the pin holes.** 3.0 mm where a pin is held (palm knuckle holes, carrier knuckle, link forks). Turning joints: **3.2 mm in the index and middle tongues** (free), but **3.0 mm in both thumb tongues** (snug, so the thumb holds its pose). If the thumb is too stiff to move by hand, open its tongues to 3.1 mm.
2. **Fingers:** build two finger_v1 fingers (proximal + distal + Ø3 × 16 pin each). Push each proximal tongue into its palm fork and press the Ø3 × 20 pin in all the way: the index pin from the thumb-side face (it ends about 2 mm below the face), the middle pin from the little-finger face (flush). Both holes are blind, so these two pins stay in; that's fine for a test rig.
3. **Tendons and cords:** as `cad/finger_v1/README.md`, but the tendons leave through the sockets in the palm block's back face, and each cord runs back along the slot on top of the palm to its M3 anchor screw.
4. **Thumb:** distal into proximal (Ø3 × 16), proximal into the carrier's fork (Ø3 × 16).
5. **Carrier into the palm:** push the D-peg into the socket (it only fits one way) until the cone seats. Then tighten the M3 screw into the small hole on the palm side of the socket boss: its tip presses on the peg's flat and holds the carrier.
6. **Clamp the tab to a desk edge** so the hand hangs free and the fingers and thumb can move past the desk top.

## Tests (record in `research/bench/thumb_rig_v0_results.md`, one row per carrier and grip, with a photo)
1. **Pinch** (carriers `opp`, then `opp_m2`, `opp_p2`). Curl the middle fully and tie its tendon off. Leave the thumb at its straight stops, or bent slightly (≈ 8° at the knuckle, as in 04a). Pull the index tendon slowly until the index touches the thumb. Record: do the **pads meet pad to pad**? How far is the contact from the middle of each pad (mm, and which way)? Do the pads face each other, or does the index slide off the thumb?
2. **Tripod** (same carriers). Tie the index and middle tendons together, thumb straight against its stops. Pull. Same records, for the thumb against the space between the two fingertips.
3. **Key grip** (carrier `lat`). Curl the index fully and tie it off; curl the middle. Bend the thumb by hand onto the side of the index (knuckle at its 60° stop, tip joint ≈ 70°). Record where the thumb pad lands on the index. In CAD the pad is about 2–3 mm from the side of the index's middle segment and the thumb tip already touches the index's first segment, so contact may happen there first.
4. **Open thumb** (`opp` and `lat`). Fingers straight, thumb straight: the gap between thumb and index should be ≥ 10 mm (CAD ≈ 21–22 mm).
5. **Thumb bending room** (`opp`). Bend the thumb knuckle fully: it must not hit the palm (the cut-out at the palm's thumb-side edge is there for this).
6. **Optional:** hold a coin, a pen and a key in each grip.

**Reading the results.** If `opp` pinches well, 04a's numbers stand. If `opp_m2` or `opp_p2` is clearly better, move `THUMB_PHI_OPPOSED` in `params/` toward it, re-run `research/calcs/thumb_kinematics.py`, and print a new carrier. To make other variants, add rows to `VARIANTS` in the script (any extra swing angle). If no carrier gives a usable pinch, fall back to study 04's fixed opposed thumb (pinch and tripod only) and tell Claude.

## Checks done in CAD (2026-11-22)
- All parts are single valid solids. Volumes: palm block 68.6 cm³, each carrier 2.4 cm³, thumb links 4.2 + 4.7 cm³.
- **Fits:** every carrier's peg sits in the socket with 0 mm³ overlap (0.15 mm clearance per side); no carrier touches the palm.
- **Poses** (04a joint angles, every part pair checked):

  | Pose | Collisions | Pads (CAD) | 04a model |
  |---|---|---|---|
  | Pinch | none | 4.3 mm apart at 04a's pad points (4.8 between sensor pockets), facing 141° apart | 2.9 mm, 141° |
  | Tripod | none | 4.2 mm to the midpoint of index + middle (5.7 pockets), 147° | 3.5 mm, 147° |
  | Key | thumb tip touches the index's first segment (0.3 mm³, contact) | thumb pad 1.9 mm from the side of the index (3.1 pocket) | 2.8 mm |
  | Open, both stops | none | | |
  | Thumb knuckle bent 0–60°, both stops | none (carrier and palm) | | |

  Every knuckle (index, middle and thumb) stops bending backwards 2–3° past straight: the tongue's heel meets the slot wall of its fork (`cad/finger_v1`). So the thumb now has a hyperextension stop too.

  The facing angles match the model exactly, so the poses are right. The pads come out 0.7–1.4 mm further apart because the finger links put the middle-joint pin 0.6 mm higher and the fingertip 0.65 mm higher than 04a's stick model. In use the index simply closes a little further before it touches. **Phase 2 should re-run 04a with the real finger geometry.**
- **Found: the thumb needs bending room in the palm.** In the opposed stop, bending the thumb knuckle past about 35° drove its first link into the palm's thumb-side edge (42 mm³ at 60°). In the lateral stop it touched at 60° (1 mm³). Both are within the first 10 mm past the knuckle, the zone 04a assumed the palm would leave free. The rig cuts the exact swept space out of the palm; the real palm needs the same cut-out (`notes/DESIGN_RULES.md`).
- **Printability** (augura): carriers print peg-down with only a 3.6 mm² ledge and a brim. The 45° cone between peg and hub replaces a flat shoulder that would have needed supports, and it also centres the carrier. The finger and thumb links print on their backs with no supports (`cad/finger_v1`). The palm block needs supports under the forks and the knuckle cut-outs. The checker also reports a "0.03 mm wall": tiny slivers where the clearance cuts of the three opposed carriers (2° apart) cross. They're inside empty clearance space and thinner than one layer, so the slicer drops them.

## Known limits
- **No thumb tendon.** The thumb is posed by hand; the real tendon path (through the hollow pivot, round the knuckle with the −58° fork angle) is a Phase 2 design job.
- **No swing between the stops:** each carrier is one fixed pose. The swing clearance (1.6 mm in the model) is checked only in CAD.
- The palm is the 04a box (plus the bending cut-out). Ring and little fingers are left out; 04a checked their clearance.
- The finger and thumb links are finger_v1 parts, with the same limits (no sensor wiring yet). The thumb tip link's 14 mm-wide section is 18 mm long (the finger's is 21.6) to fit its tendon knot pocket and cord hole; the tip is straight, so the pad position doesn't change.
- Socket clearance (0.15 mm per side) is a DEFAULT; adjust `SOCKET_CLR` after the coupon.

# Finger v2 (one return cord per joint)

**Provisional (Phase 3). This is the finger to print from now on**, for the Stage 1 rig and the hand. Its outer shape, pins, tendon path, PTFE liners, heels, pad pocket and fingertip are exactly finger_v1's. Only the return cords changed: each joint now has its own elastic cord, clamped under small countersunk screws. The base is the real knuckle block, `cad/knuckle_block_v1`.

| Back of the finger | The two links | Half closed (45° / 45°) | On the print bed |
|---|---|---|---|
| ![back](renders/back_lanes_screws.png) | ![links](renders/back_links_lanes.png) | ![45°](renders/finger_45deg_side.png) | ![bed](renders/print_layout_iso.png) |

## In plain terms
The tendon on the palm side closes the finger. Elastic cords on the back open it again. With one cord over both joints, the knuckle (MCP) always closes first and the middle joint (PIP) only starts once the knuckle is fully bent. Our thumb design needs the index to close in a blend: knuckle first, with the middle joint following slowly (about 11° of middle joint when the knuckle reaches 80°). That needs a separate cord on each joint, with the middle-joint cord about 3–7 times stiffer than the knuckle cord (`research/calcs/return_cords.py`, decision D-033).

So each link now has a small screw on its back that clamps the cords:
- **Knuckle (MCP) cord:** from the screw on the knuckle block to the screw on the first link (proximal).
- **Middle-joint (PIP) cord:** from that screw to the screw on the second link (distal). It can be one strand or two side by side, which doubles its stiffness.

Turning the screw loose, pulling the cord tighter and screwing it down again sets the cord's pre-tension (how hard it pulls with the finger straight).

## Terms
- **MCP / PIP:** the knuckle and the middle joint. The fingertip joint (DIP) is fixed at 20°.
- **Proximal / distal:** the first link (knuckle to middle joint) and the second link (middle joint to fingertip).
- **Return cord:** round elastic (beading) cord on the back of the finger that straightens it when the tendon lets go.
- **Lane:** the open groove on the back of a link that the cord lies in.
- **Countersunk screw:** a screw with a cone-shaped head (90°) that sits flush in a cone-shaped seat. Here the head pinches the cord against the seat.
- **Pilot hole:** a hole slightly smaller than the screw, so the screw cuts its own thread in the plastic.
- **Pre-tension:** how hard a cord pulls when the finger is straight.
- **Stiffness:** how much more a cord pulls per mm it is stretched (N/mm).
- **Teardrop hole / heel / bridge / overhang:** see `cad/finger_v1/README.md`.

## Files
| File | What |
|---|---|
| `finger_v2.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/finger_v2/finger_v2.py` (≈ 30 s; `--no-check` skips the joint-range grid). Reads every shared size from `params/odin_params.py`. Importing it builds nothing. `make_proximal(l_prox, y_clamp)`, `make_distal(l_mid, l_tip, dip, y_clamp)`, `pose()`, `print_pose()` work as in finger_v1. |
| `export/proximal.step`, `export/distal.step` | The links in the finger frame (MCP pin = X axis, finger +Y, back +Z). |
| `export/*_print.stl` | Print files, already lying on their backs. |
| `export/assembly_0/45/90deg.step` | Knuckle block + both links, both joints at 0°, 45° and 90°, for Fusion. |
| `renders/` | The pictures above. |

## What changed from finger_v1, with numbers
| Feature | Where | Size |
|---|---|---|
| MCP lane | proximal back, from over the tongue heel (y −6.45) to the clamp | 1.4 wide × 1.2 deep (`CORD_W` × `CORD_DEPTH`): one cord ≤ 1.0 mm |
| Proximal clamp | centreline, **12.5 mm in front of the MCP pin** | M2 countersunk (`CORD_SCREW`); pilot Ø1.6 (`SCREW_PILOT["M2"]`) to z −2.1 plus a 45° drill point; 90° seat from Ø1.6 at z 3.8 (0.5 below the groove floor) to Ø4.0 (`CSK_HEAD_D["M2"]` + 0.2) at z 5.0, then straight up to the back face (z 5.5) |
| PIP lane | proximal back from the clamp to the PIP fork slot; over the distal tongue's heel; distal back to its clamp | **2.8 wide** × 1.2 deep: two strands ≤ 1.2 mm side by side |
| Distal clamp | centreline, **11.5 mm past the PIP pin** | same screw, pilot (to z −1.3 + point) and seat (z 4.6 → 5.8, back face 6.3) |
| Removed | distal | finger_v1's cord through-hole, its palm-side knot counterbore and the sideways groove jog |

An M2 × 6 head sits fully home 0.6 mm below the back face; the pilot runs 1.0 mm past its tip.

**Free cord lengths (finger straight, clamp to clamp):** MCP 34.5 mm (block M3 anchor 22 mm behind the MCP pin → proximal clamp), PIP 24.4 mm (proximal clamp → 12.9 mm to the PIP pin → 11.5 mm to the distal clamp). These are the lengths `return_cords.py` uses.

## Printing (PETG on the Bambu X1E)
Both links print **on their backs, exactly as in the STL files, supports off**. Same settings as finger_v1: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40 % gyroid, PETG profile, glue stick on smooth PEI. Then:
- **Drill the pin holes round:** 3.0 mm in the proximal's PIP lugs (press fit), 3.2 mm in both tongues (running fit).
- **Don't drill the M2 pilots:** the screw cuts its own thread. If the coupon (row F) shows Ø1.6 is too tight in PETG, change `SCREW_PILOT["M2"]` in params and re-run.

## Bought parts (per finger)
- 2 × **M2 × 6 countersunk** screws (the cord clamps);
- elastic (beading) cord: ≈ 10 cm for the MCP cord, ≈ 15 cm for the PIP cord (2 strands);
- 1 × Ø3 × 16 mm steel pin for the PIP (the MCP dowel, Ø3 × 18, belongs to the knuckle block);
- 1 × 2 mm PTFE liner stubs (3 mm long): 2 in the proximal, 1 in the distal;
- the tendon: PE braid 0.4–0.5 mm.

## Assembly
1. **Joints:** distal tongue into the proximal fork, press in the Ø3 × 16 PIP pin. Proximal tongue into the knuckle block's fork, press in the Ø3 × 18 dowel.
2. **Tendon:** as finger_v1: from the block's sheath socket forward through the block, proximal and distal, up through the hole near the fingertip joint; figure-8 knot in the cone pocket on the back, a drop of glue.
3. **MCP cord** (one strand):
   - Wrap one end round the block's M3 screw shank under the head (one turn, clockwise so tightening pulls it in) and tighten the screw.
   - Lay the cord forward in the block's groove and the proximal's MCP lane, over the heel.
   - Wrap it round the proximal's M2 screw shank, pull it to the pre-tension you want, tighten.
4. **PIP cord:**
   - **One strand:** wrap one end round the proximal M2 screw (with the MCP cord's end), lay it forward in the PIP lane over the distal's heel, wrap round the distal M2 screw, pull, tighten.
   - **Two strands:** loop the middle of a cord round the proximal M2 screw, lay both ends side by side in the 2.8 mm lane, and clamp both ends together under the distal M2 screw.
5. **Adjust:** the block's M3 screw is the MCP cord's adjustable end; the distal M2 screw is the PIP cord's. Loosen, pull the cord, retighten.

**Starting choice: 2 × 1.0 mm PIP + 0.8 mm MCP** (stiffness ratio ≈ 4.4, inside the 3–7 the calculation asks for). **How to tune it:** follow the cord-tuning procedure in `research/bench/stage1_test_sheet.md` (film the finger closing, read the PIP angle when the MCP reaches 80°, target 9.5–13°).

## Checks done in CAD (2026-11-24)
- **Both links are single valid solids:**

  | Part | Volume | Mass (solid PETG) | Bounding box (mm) |
  |---|---|---|---|
  | Proximal | 4.38 cm³ | 5.5 g | 15.2 × 36.8 × 15.2 |
  | Distal | 7.00 cm³ | 8.7 g | 14.0 × 48.3 × 18.5 |

- **Only the cord features changed:** everything that differs between finger_v1 and v2 lies inside v1's or v2's cord cuts (0.0000 mm³ left over in either direction). Volume change: proximal −30.7 mm³, distal −6.6 mm³. The pad centre is identical (32.43 mm along and 10.71 mm below the PIP pin, facing 20° back from straight down), so study 04a and the palm checks still hold.
- **Walls round the clamps** (measured inside the link, MIN_WALL 1.6):

  | From | To | Wall |
  |---|---|---|
  | Proximal clamp | PIP-end liner bore / tendon channel / MCP-end liner bore | 3.11 / 3.25 / 4.11 mm |
  | Proximal clamp | PIP fork slot / MCP pin hole / PIP pin hole | 5.40 / 10.0 / 10.6 mm |
  | Distal clamp | tendon knot pocket (cone at the back face) | **2.00 mm** (the smallest) |
  | Distal clamp | tendon channel / liner bore / PIP pin hole | 2.71 / 3.10 / 9.10 mm |
  | Lanes | MCP pin / PIP pin (under the groove floors) | 2.70 / 3.50 mm |

- **Screw fit:** an M2 × 6 countersunk model placed fully home in each seat overlaps only in the pilot (the thread, 5.7 mm³); the head clears the seat.
- **Joint range with knuckle_block_v1:** zero overlap from 0° to 90° at both joints (10° grid, block–proximal, proximal–distal, block–distal). The joints run into each other at ≈ 95° (21 mm³ block–proximal), the natural bending limit, as in v1.
- **Stops:** hyperextension contact 2.5° past straight at the MCP and 2.0° at the PIP: the heel on the slot wall, as v1. The wider PIP lane only cuts the heel above its chamfer (z ≥ 4.8), so the stop face is unchanged.
- **Printability** (augura, each link on its back, 45° rule):
  - Nothing new needs support. Flagged "flat ceilings" are the lane floors: 1.4 mm (MCP lane) and 2.8 mm (PIP lane) wide grooves that open onto the bed. Their roofs are short bridges across the groove width; v1's 1.4 mm groove got the same flag and the 3.8 mm jog is gone.
  - The clamp seats and pilot ends are 45° cones (no flat roof).
  - Left over, all unchanged from v1 (the proof above shows these features are identical): three ≈ 1.5 mm² strips flagged at 5.7° (the flat caps of the proximal channel's teardrop, tilted with the channel); the distal's 0.025 mm sub-layer lip at the liner bore; the distal's 0.22 mm "thin wall" (also reported on finger_v1's distal). The slicer drops sub-layer features.

## Still unverified
- **Pilot and seat sizes** (`SCREW_PILOT["M2"]` 1.6, `CSK_HEAD_D["M2"]` 3.8) are DEFAULT until the coupon is printed (rows F, G). Too tight a pilot can split the thin back wall; too loose and the clamp slips.
- **Whether a countersunk head grips elastic cord well enough** without slipping or cutting it. Test on the bench; if it slips, add a turn round the shank.
- **Cord stiffness and the closing path:** the real cord's stiffness is unknown until the cord calibration (C1) and the closing-path test (U15) on the rig.
- **The cords' arms rise ≈ 1 mm over the heels when bent** (as v1); `return_cords.py` models this as an estimate.
- **Thumb:** the thumb's distal is shorter (l_mid 18 in `thumb_rig_v0`). The default distal clamp (11.5) would come within 1.6 mm of its tendon knot pocket, so `make_distal` refuses it. The thumb needs `y_clamp` between 5.2 and 8.3 mm. Not built yet.
- No fingertip-sensor wiring yet (as v1).

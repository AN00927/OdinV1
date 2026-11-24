# Knuckle block v1

**Provisional (Phase 3). The real knuckle block: 4 in the hand (one per finger), 1 on the Stage 1 rig.** It holds a finger's knuckle (MCP) joint, the end of the finger's sheath, and the adjustable end of the knuckle's return cord. It is screwed onto a shelf of the palm frame (or the rig's shelf) from the palm side.

| Iso | Back (cord groove + anchor screw) | Palm side (inserts, notch) | Cut along the tendon line |
|---|---|---|---|
| ![iso](renders/block_iso.png) | ![back](renders/block_back.png) | ![palm](renders/block_palm_side.png) | ![section](renders/block_section_tendon_line.png) |

## In plain terms
Each finger hinges on its own small block. The block has two "lugs" (the fork) with a steel dowel through them; the finger's first link turns on that dowel. Behind the fork:
- the **tendon channel** runs back to a **socket** in the rear face, where the PTFE sheath (the tube the tendon slides in) pushes against the socket's floor;
- on the back, a **groove** carries the knuckle's elastic return cord to a **countersunk screw**, whose head pinches the cord. Loosen it, pull the cord, tighten it: that sets how hard the cord pulls;
- a **wire port** takes the fingertip-sensor wire back to the palm;
- two **threaded brass inserts** on the palm side take the screws that hold the block down.

Every interface (outline, shelf notch, insert positions, sheath socket, tendon line, wire port) is exactly where the palm layout has it, so the palm frame still fits.

## Terms
- **Fork / lug / tongue:** the two halves of a hinge. The fork's two lugs hold the dowel; the finger's tongue turns on it between them.
- **Dowel:** a hardened steel pin, pressed in.
- **Heat-set insert:** a small threaded brass sleeve pressed into a printed hole with a hot soldering iron. It gives a strong metal thread in plastic.
- **Sheath / socket:** the 2 × 4 mm PTFE tube the tendon runs in from the forearm, and the blind hole in the block's rear face that it sits in. The sheath carries the tendon's pull back to the forearm as a push.
- **Countersunk screw / pilot hole:** see `cad/finger_v2/README.md`.
- **Shelf notch:** the step on the block's palm side at the rear, which sits on the frame's shelf.

## Files
| File | What |
|---|---|
| `knuckle_block_v1.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/knuckle_block_v1/knuckle_block_v1.py` (≈ 20 s; `--no-check` skips the finger motion grid). Reads every shared size from `params/odin_params.py` and the finger helpers from `cad/finger_v2`. Importing it builds nothing: `make_block()` builds one block; the interface constants (`Z_LO`, `Z_NOTCH`, `Y_NOTCH`, `Z_T`, `BLOCK_INSERTS`, `Y_SOCKET_FLOOR`, `SOCKET_D`, …) are module-level. |
| `export/knuckle_block.step` | The block in the finger frame (MCP pin = X axis through the origin, finger +Y, back +Z). |
| `export/knuckle_block_print.stl` | Print file, lying on its back. |
| `renders/` | The pictures above. The finger + block assemblies are in `cad/finger_v2/export/`. |

## Main dimensions (finger frame, mm)
- Block 19.2 wide (`BLOCK_W`) × 28 behind the pin (`BLOCK_BACK`) to 6.5 in front (lug circle); palm face z −15.1, back face +10.9.
- Shelf notch: from the rear face to y −14.6, 3.5 high (underside z −11.6).
- Tendon line z −7.5. Sheath socket Ø4.05 (`PTFE_LARGE_OD` + `CLEAR_TUBE_PRESS`), from the rear face to its floor at y −18 (10 deep).
- Cord groove 1.4 wide, floor z 4.3: the same lane as finger_v2's MCP lane. It runs from y +7 to the anchor.
- Anchor: M3 countersunk at y −22 on the centreline. Pilot Ø2.5 (`SCREW_PILOT["M3"]`) down to z −1.45 + a 45° drill point (1.0 below an M3 × 6's tip); 90° seat from Ø2.5 at z 3.8 to Ø6.2 (`CSK_HEAD_D["M3"]` + 0.2) at z 5.65, then straight up through the back face.
- Inserts: 2 × Ø4.0 × 5.5 (`INSERT_HOLE["M3"]`) at x ±6, y −23, from the notch face up.
- Wire port: Ø2.5 tunnel at x 6.5, z 6.5 from the rear face to y −9, then a cross slot into the cord groove.

## Printing (PETG on the Bambu X1E)
- **On its back** (back face on the bed), exactly as in the STL. **No supports.**
- 0.4 mm nozzle, 0.2 mm layers, 4 walls, 40 % gyroid, PETG profile.
- **Drill the dowel's teardrop hole round to 3.0 mm** through both lugs (press fit).
- Don't drill the M3 pilot; the screw cuts its own thread.

## Bought parts (per block)
- 1 × Ø3 × 18 mm steel dowel (knuckle pin);
- 1 × M3 × 6 countersunk screw (cord anchor; an M3 × 8 would reach the end of the pilot);
- 2 × M3 heat-set inserts (M3 × 5) + 2 × M3 screws from the frame shelf (or the rig);
- the finger sheath, 2 × 4 mm PTFE tube (length from the palm route; the rig README gives the rig's);
- 1 × 2 mm PTFE liner stub, 3 mm long, at the fork end of the channel.

## Assembly
1. Press the 2 heat-set inserts in from the palm side (soldering iron at the insert maker's PETG temperature), flush with the notch face.
2. Put the finger's proximal tongue into the fork and **press the Ø3 × 18 dowel** through both lugs. It ends 0.6 mm inside each side face.
3. Push the PTFE liner stub into the channel's mouth at the fork end.
4. Push the **sheath into the rear socket until it stops on the floor**.
5. Thread the tendon and fit the return cords as in `cad/finger_v2/README.md`. The M3 anchor is the MCP cord's adjustable end.
6. Screw the block onto the frame's shelf (or the rig's shelf, which copies it): 2 × M3 up through the shelf into the inserts.

## Checks done in CAD (2026-11-24)
- **Single valid solid.** Volume 10.55 cm³ → **5.9 g in PETG at fill 0.45** (13.2 g solid; 9.2 g at fill 0.7, the factor `palm_layout_v0` used for the blocks, which is closer for a part this small with 4 walls).
- **Interface against palm_layout_v0** (the script prints the table): `ZP`, `Z_LO`, `Z_HI`, `BW`, `BB`, `SHELF_T`, `Z_NOTCH`, `Y_NOTCH`, `Z_T`, `SOCKET_D`, `Y_SOCKET_FLOOR`, `Y_ANCHOR`, `Z_CORD`, `INSERT_D`, `INSERT_L`, `BLOCK_INSERTS`, `WIRE_PORT`, `WIRE_Y0` are all identical, and so are the finger helpers it uses (channel, liner, groove width, lug radius, pin hole). A boolean comparison with palm_layout_v0's block finds **0.00 mm³ only in the old block and 55.6 mm³ only in v1, all at the anchor** (x ±3.6, y −25.6 to −18.5): the seat is now sized from the M3 head (Ø6.2, was Ø7.2) and the pilot ends with a drill point instead of a flat end.
- **Walls** (MIN_WALL 1.6):

  | Between | Wall |
  |---|---|
  | Each insert and the sheath socket | 1.97 / 1.98 mm |
  | Each insert and the block's side face | 1.60 mm |
  | Anchor (pilot + point) and the sheath socket | 2.77 mm |
  | Anchor seat and the wire tunnel | 2.15 mm |
  | Wire tunnel and the cord groove | 4.55 mm |
  | Sheath socket and the outside (the notch face below it) | 1.77 mm |
  | Wire tunnel and the outside | 1.85 mm |
  | Inserts and the anchor | 5.3 mm |

- **Sheath socket floor:** the floor annulus (Ø4.05 teardrop minus the Ø1.37 channel) is 11.9 mm². The sheath's own end ring (4 × 2 mm) is 9.42 mm² and sits wholly on it (the channel is smaller than the sheath's bore). **At 40 N the bearing stress is 4.2 MPa** on that ring, as a short peak; held grip (≈ 0.25 × peak) ≈ 1.1 MPa, under the 5 MPa sustained limit. The push runs along the layers (the block prints on its back), the strong direction.
- **Motion with finger_v2:** zero overlap from 0° to 90° at both joints (10° grid); hyperextension stops at 2.5° (MCP) and 2.0° (PIP). At 95° the proximal meets the block (21 mm³): the bending limit.
- **Printability** (augura, on its back, 45° rule): nothing needs support. The bridges are 0.4–1.4 mm (teardrop caps, the cord groove floor). One flag says "16.3 mm², 6.1 mm span": it is the flat caps of the wire tunnel's and the cross slot's teardrops, two 0.66 mm wide strips in an L (the 6.1 mm is their length, not a span). A 0.075 mm sub-layer step is left where the liner bore meets a neighbouring face. finger_v1's base, which has the same liner arrangement, has the same step. The slicer drops it.

## Still unverified
- **Fastener holes** (`SCREW_PILOT["M3"]` 2.5, `CSK_HEAD_D["M3"]` 6.0, `INSERT_HOLE["M3"]` 4.0 × 5.5) are DEFAULT until the coupon is printed (rows F, G).
- **Insert wall to the side face is exactly 1.6 mm.** If the coupon says the insert hole must be bigger than 4.0, this wall drops below MIN_WALL; the inserts would then move inward (that changes the frame's matching holes too).
- **The anchor clamping elastic cord** (slip, cutting) is a bench test.
- **The dowel press fit** depends on the drilled hole (coupon) and the real dowel diameter (T0).
- **The sheath's bearing on the floor** assumes a square-cut sheath end; a slanted cut halves the area. Cut it square.
- **Mass** uses an estimated infill factor (E).

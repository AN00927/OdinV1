# Forearm wrist end v1: the collar and the lid (working draft)

**Provisional (Phase 3).** The forearm's wrist end as two printed PETG parts: the **collar** (the wrist bulkhead the hand bolts to, plus the service bay's floor and side walls up to z = 2, y 0 to −47) and the **lid** (the bay's top half-shell). Brief: `notes/briefs/2026-11-25_wrist-end-and-cradle.md`. Job W1 built the parts and ran checks 1–4 and 7. Job W2 runs the full check set, the renders and the plain-language write-up.

## Progress log (for resuming)
- **Done (W1, 2026-11-25):**
  - `forearm_wrist_v1.py` builds the collar, the lid and envelopes of the bought parts and harnesses. Run time is about 30 s. It writes `export/collar.step`, `lid.step`, `collar_print.stl`, `lid_print.stl`, `envelopes.step`, `assembly_with_hand.step` and `wrist_report.txt`. With `--print-step` it also writes the print-pose STEPs for augura.
  - Params block "forearm wrist end, Phase 3" added to `params/odin_params.py`.
  - Checks 1–4 pass (numbers are in `export/wrist_report.txt`). Check 7 (augura) is in "Printability" below.
- **Check 7 done:** see "Printability". The 0.10 mm and 0.05 mm augura flags on the collar and the 0.39 / 0.45 mm flags on the lid still need locating (augura gives no position).
- **Countersink wall fix (W1, after W2's check 6):**
  - Every countersunk screw now has a 1.0 mm pad on the inside of its wall (`CSK_PAD`). The lid is thicker over its tabs; the collar is thicker over the tray tongues' area, with a 45° front end. The lid tabs and tray tongues moved in by the pad.
  - Lid screws: z 6.5 → 6.9.
  - Joint screws: (y −44, z −2.5) and (y −44, z −9.5) → staggered (y −42.0, z −2.7) and (y −35.8, z −8.5).
  - `TRAY_TONGUE` y: −41 → −32.
  - Tick scale shortened to y −10 … −30 so it stays in front of the pads.
  - Screws are still M3 × 8 countersunk, now 4.35 mm in the insert.
  - Re-run with `--full`: check 6 has nothing under 1.6, and checks 1–4 are unchanged. Augura shows no new flags.
- **Next (W2):** checks 5 (tool lines, especially the lower wrist screws' L-key swing), 6 (walls), 8 (stresses), 9 (mass), the renders, and this README in plain language.
- **Open numbers:** all bought-part sizes are DEFAULT (PHR-12 plug and PH header, the switch, the LED, the harness bundle). The unplug room is 4.0 mm, the same as assumed, so check it on a real PH pair. M3 inserts in teardrop holes (U23) are unverified. Hole sizes stay DEFAULT until the coupon.

## Design choices (W1)
- **Collar outside:** one ruled loft from the y 0 section (62.50 × 43.30, R 10.82) to the y −47 section (70.15 × 51.96, R 12.99), wall 2.5. The bulkhead is solid over y 0 to −5. Behind it, everything above z = 2 belongs to the lid.
- **Wrist face:** 4 × M3 clearance Ø3.4 holes, 2 dowel holes (Ø3.2 through), 5 tendon holes (Ø2.2 along each comb-to-wrist line, with a 0.4 chamfer on the bay side) and the harness opening (27.5 × 6 at (0, 16)). All of them run along Y, so they print round. There is a 0.4 elephant-foot chamfer round the face's outer edge. The palm frame has none, so its first layer may stand out by about 0.2–0.4 at the joint.
- **Wrist screws:** M3 × 10 socket-head screws with an M3 washer (Ø7 × 0.5) under each head. That gives 4.5 mm in the hand's 5 mm insert. The washer keeps the head pressure ≤ 5 MPa up to about 147 N of preload (about 73 N without it). **Dowels:** Ø3 × 10. 6 mm is pressed into the frame and 4 mm sits in the collar's through hole, which is a locating fit.
- **Hand connector:** the hand's 12-pin plug (PHR-12) comes straight through the opening. Its mating half is a 12-pin PH header on a small perfboard (37 × 7.5) standing across the bay at y −16.5. The board is held by 2 × M2 self-tapping screws into two arms on the bulkhead's back face. Mated, the plug runs from y −9 to −15, which leaves 4 mm in front of it to pull it off. The hand's harness has no clips: it is a short straight run from the hand's slot to the plug.
- **Forearm harness:** soldered to the board's back. It goes round under the board, down the bay face between the middle and ring couplers (1.24 / 1.32 mm from their envelopes) in 2 open clips, then along the floor in 2 open clips and out of the back end under the future cartridge. It stays in front of the lower wrist screws' L-key plane (y ≈ −22.4 to −24.9), and it crosses that plane only on the floor, below the screws, where the key never swings.
- **Lid fixing:** 2 × M3 × 8 countersunk screws along X through the lid's flat side walls at (y −13, z 6.5) into M3 inserts in two collar tabs. The tabs grow from the bulkhead's back face. The lid's edges rest on the collar's wall tops, so this one pair holds the whole lid: lifting the back edge would push the front edge down into the wall tops (and pressing the switch only pushes the lid onto them).
- **Mode switch + LED:** on a 26 × 14 perfboard under the lid at y −21 to −35, held by 2 × M2 self-tapping screws into two rails under the lid's ceiling. The switch is at (−1, −28) and the LED at (6, −28). A 3-pin PH pair under the board takes the switch lead. A flying lead runs from the connector board to it, so the lid comes off after you unplug that lead.
- **Joint to the tray at y −47:** 4 × M3 × 8 countersunk screws along X through the collar's side walls at (y −44, z −2.5) and (y −44, z −9.5), into inserts in two tray **tongues**. The tongues reach 6 mm forward into the collar along its side walls and also locate it. Screws along −Y won't work there: the layout's cartridge (plates to x ±29.55 over z ±17, rails at z ±17 to 19) leaves the tray's front face no room for insert bosses.
- **Optional extras built:** engraved T I M R L labels on the bay face, and a 5 mm tick scale on the little-finger side wall (y −10 to −40).

## Printability (check 7, augura, in the print poses)
- **Lid** (standing on its front edge): no supports. The only flat ceilings are teardrop caps (0.8–1.1 mm spans) over the switch, LED and screw holes, and they bridge. Augura flags a 0.39 mm thin spot and a 0.45 mm "smallest vertical feature" but gives no location, so W2 should find them.
- **Collar** (standing on its wrist face): no supports. The flagged items are:
  - the 0.4 mm elephant-foot chamfer on the bed edge, 39–45° (by design; the loft's 4.6° flare makes the chamfer a little flatter than 45°);
  - teardrop and tick-scale caps (0.4–1.1 mm spans), which bridge;
  - a 0.10 mm thin spot. It comes from the joint countersinks: it is present with them and gone without them, and lowering them didn't change it. So it is most likely the knife edge where each countersink cone meets its teardrop's flat cap: an edge artefact, harmless;
  - a 0.05 mm "smallest vertical feature". It comes with the clips or the tick scale (it is gone when both are removed) and only caps augura's layer-height advice. W2 should locate both.
- Fixed during W1:
  - The tendon-hole chamfer cones now run square to the bay face. On the tilted tendon axis they left a 0.04 mm sliver and tilted ledges.
  - The M2 pilots in the connector arms had a 0.01 mm skin.
  - The clip lips were 43° (now 45°).
  - The back lid tabs had no support (see the lid fixing above).
  - Two clip lips hadn't fused to their posts.

# Design rules learned (living list)

Rules that came out of calculations, CAD checks or tests. Every part designed from now on follows them, and each rule says where it came from. Add a rule whenever a check or test teaches something general. If a later test overturns one, strike it through and say why.

## Fingers and joints
1. **Two free joints per finger, tip fixed at ≈ 20°.** A fingertip contact on a 3-free-joint, 1-tendon finger can't balance. (calc `finger_statics.py` §2; D-014)
2. **Moment-arm ratio r_MCP / r_PIP ≈ 1.3–1.4** (7.5 / 5.5 mm). The 6 / 5 pair lets the pad slip at μ 0.6. (calc §2)
3. **Ø3 mm steel pins; sustained PLA bearing stress < 5 MPa.** The same limit applies to PETG and ASA until our own creep test (`SUSTAINED_STRESS_MAX`). (lit. file takeaway 9; D-014; study 11)
4. **Pin holes:** press fit in the outer fork lugs, running fit (+0.2 mm, coupon-confirmed) in the tongue. Drill to size after printing. (lit. takeaway 9; finger_v0)
5. **Pin sits dorsal of the finger's mid-depth** (MCP 2.1 mm, PIP 0.7 mm), so the palm-side tendon gets its moment arm with ≥ 3.9 mm of wall over the pin. (calc §7)
6. **Flexion relief behind every joint:** a link bent 90° swings its palm face to (its depth below the pin) *behind* the pin, about 10 mm at the MCP. The palm must have no material there below the fork-lug circle, and the same goes for each link under the next joint. Otherwise the joint jams at ≈ 50°. (finger_v0 CAD check, 2026-11-22)
7. **Fork-lug ends are circles about the pin, and the next link's body starts ≥ 0.5 mm beyond that circle;** tongue ends are circles too. This gives zero interference over 0–90°. (finger_v0)
8. ~~Hyperextension stop = a bar across the fork slot on the back, 0.2 mm above the tongue.~~ Superseded by 8a: the bar forced the tongue below the back plane (needs supports) and was only 0.7 mm thick. (finger_v0)
8a. **Hyperextension stop = a heel on the tongue behind the pin, on the back side, 0.15 mm from the fork's slot wall when straight.** It engages ≈ 2–2.5° past straight, with contact 3–4 mm above the pin on the solid wall. The fork slot must stay open above the tongue (no bar): the heel rises ≤ 1.3 mm above the link's back as the joint bends. (finger_v1 CAD, 2026-11-22)
9. **Tendon free spans make the moment arm vary** (MCP 5.7–10.3 mm over 0–90°) and need ≈ 25.5 mm of travel instead of 20.4. Either size the actuator for it (current `TENDON_TRAVEL`) or add constant-radius guides at the joints. Phase 2 decides. (finger_v0 geometry calc)
10. **Keep anchor knots out of the tendon path:** cord holes run beside the tendon channel with ≥ 2 mm wall. (finger_v0)
10a. **Relief ceilings sit 0.1 mm above the lug circle, never tangent to it.** Tangent faces make boolean slivers, and at exactly 6.5 mm the 2.05 mm liner counterbore round the tendon (7.5 mm below the pin) broke through the ceiling by 0.025 mm. (finger_v0 / thumb_rig_v0 printability check, 2026-11-22)

## Tendons and friction
11. **Every bend the tendon slides over gets a PTFE liner or a polished steel pin**, never a bare printed edge. A fully bent finger alone wraps ≈ 180°, which costs ≈ 30 % even on PTFE. (calc §4; lit. §2.7)
12. **PE braid PE6–PE10 (0.40–0.52 mm); a way to take up slack on every tendon** (braid creeps): here firmware homing within the coupler's spare travel, then a new tendon crimped at the open mark (a re-crimp in place doesn't work: a crimped loop uses ≈ 10 mm of the tendon's end); see 34. (lit. takeaway 10; D-032)

## Drives
13. **Spool on its own bearing(s):** the N20 shaft takes only 0.25–0.5 kgf of side load. (actuators.md §2)
14. **Spool radius ≤ 3.5 mm**, so 40 N stays ≤ 1.43 kg·cm (generic gear limit assumed 1.5). (01-actuator)
15. **6 V motor windings only** on the 2S pack. (01-actuator)

## Printing and materials (refine after the coupon)
16. **Print the clearance coupon first**; all clearances live in `params/` (`CLEAR_*`). (D-023)
16a. **One coupon per printer + material** used for real parts. The `CLEAR_*` values belong to one pair (`CLEAR_FOR`, X1E + PETG). A fit-critical part printed on another machine or in another material (PC spools, an S5 part) needs that pair's coupon first. Leave the slicer's hole/contour compensation at 0 and print real parts with the coupon's settings. (study 11 §7–8)
17. **Layers along the finger** (finger lying on its side or back), never upright. Z strength is only 30–50 % of XY. This holds for every FDM material: the makers' across-layer figures (67–90 % for solid lab bars) are best case. (lit. takeaway 6; study 11 §3.1)
18. **Forks and tongues printed on their side create unsupported ceilings.** Done in finger_v1: every link prints **on its back**, support-free. (finger_v0 printability check; finger_v1)
18a. **Support-free recipe for links on their back:**
   - Tongues are flush with the back plane (rule 8a).
   - Fork-lug ends are a circle about the pin plus a 45° chamfer up to the back plane.
   - Holes that lie horizontal are teardrops with a 45° roof cut flat at 1.15 × radius. This keeps walls next to surfaces ≥ 1 mm. Drill them round after printing.
   - Pockets that open onto the bed get 45° cone roofs.
   - Back-side long edges are chamfered, not rounded.
   - The fingertip's back is flat, then a 45° bevel; the curl is shaped only on the palm side.
   - Check every part with augura lying in its print pose. (finger_v1, 2026-11-22)
18b. **Coaxial bores:** a liner bore and the channel it lines share one axis. A 6° mismatch left a 0.08 mm sliver and kinked the tendon at each end. Holes that meet should differ in size by ≥ 0.2 mm; equal-ish sizes leave knife-edge lips. (finger_v1 printability check)
18c. **Supports, only where a test fixture can't be support-free:** the S5's second nozzle with PVA (dissolves in water; pairs with PLA or PETG) or Breakaway (PETG), otherwise same-material tree supports. Real parts stay support-free (rule 18a). Keep supports out of pin holes and tendon channels. (study 11 §6)
19. **No PLA near heat:** keep motors and drivers away from load-bearing PLA (creep from ≈ 40 °C). (lit. takeaway 7)
19a. **Material by zone** (D-025, accepted 2026-11-23): hand structure (links, palm, thumb carrier, forearm shell, first wrist plate) **PETG**; anything touching a motor and the spools **PC** (ASA if no PC); pads **TPU 95A**; fixtures and geometry-only test pieces **PLA**. No PLA in the real hand. Materials live in `params/` (`MATERIAL`). (study 11 §6)
19b. **Heat limit: a loaded printed part stays ≥ 15 °C below its HDT at 0.45 MPa** (`SERVICE_T_MARGIN`): PLA ≤ 42 °C, PETG ≤ 54 °C, ASA ≤ 85 °C. Parts touching a motor (up to ≈ 70 °C in T11) are PC, ASA or aluminium. (study 11 §2–3)
19c. **Spool cores carry the highest steady stress of any plastic part:** cord pressure p = T ÷ (r × cord width) ≈ 8 MPa holding to ≈ 31 MPa at 40 N. Print spools in PC; look for grooves and D-bore play after T5. A lathe-turned metal spool is the fix if they fail. (study 11 §2, §5)
19d. **No nylon for parts under steady load:** of six printed plastics tested it creeps the most, 40–100× more than PETG-type CPE at 25 °C (Dogan 2022), despite its toughness. (study 11 §3.2)
19e. **Resin (Form 3) only for low-load parts:** jigs, moulds, covers, one-off fit tests. Never joints, spools, hooks, or parts that get warm or sit in sunlight: resins are brittle, creep and age in UV. (study 11 §4)
19f. **Machined aluminium parts are 2.5D plates:** through-holes, pockets and an outline, cut from one side (flip once at most); inside corners ≥ `CNC_MIN_INSIDE_R` (1.6 mm for a 1/8 in end mill); walls ≥ 1.5 mm; threads tapped straight into the plate (M3, M4, 1/4"-20); thickness = the calipered stock (`AL_STOCK_T`). Machine a plate only after its printed version has proven the layout. The shop teacher machines it, so every machined part gets a Fusion model and a dimensioned drawing (material, stock thickness, holes, threads). (study 11 §5)

## Workflow
20. **Shared dimensions only in `params/`**; CAD scripts import them and run via `uv` (the MCP sandbox can't import them). Inspect in the MCP session. (CLAUDE.md Setup notes)

## Thumb and palm
21. **Use the D-024 frame:** +X toward the little finger, +Y distal, +Z dorsal; the thumb side is −X. Write thumb-side positions with `P.RADIAL`, and take thumb geometry from `P.thumb_frame()`, never from copied numbers. (D-024)
22. **The palm needs a bending cut-out behind the thumb knuckle.** In the opposed stop the thumb's first link hits the palm's thumb-side edge from ≈ 35° of knuckle bend (42 mm³ at 60°); in the lateral stop it touches at 60°. Cut the swept space of the link's first ≈ 18 mm out of the palm (thumb_rig_v0 `knuckle_sweep`, exact: the link at both ends of its swing plus the sector each corner sweeps). 12 mm was enough for the first 04a design; the re-solved thumb grazes the palm edge 14–15 mm out at 50–60°. (thumb_rig_v0 CAD, 2026-11-22)
23. **The thumb knuckle fork needs tongue clearance behind the pin too:** past ≈ 35° the tongue's lower corner swings behind the pin. (thumb_rig_v0 CAD)
24. **Seat a keyed part with a 45° cone, not a flat shoulder,** when the key prints vertically: it prints without supports and centres the part. (thumb_rig_v0 carrier)
25. ~~**The 04a stick model and the finger_v0 links differ:** finger_v0 puts the middle-joint pin 0.6 mm and the fingertip 0.65 mm higher, so CAD pad gaps come out 0.7–1.4 mm larger than 04a's (facing angles identical). Re-run 04a with the real finger geometry before freezing the thumb.~~ Done: 04a now models the finger_v1 links exactly (CAD check within 0.04 mm). (thumb_rig_v0 CAD)
26. **Check the real tip shapes for the touching pair, not just pad points.** With pads facing ≈ 141°, the thumb's tip end reaches the index pad first: at 04a's re-run pinch pose the CAD tips overlap 13 mm³, and first contact comes 1.5° earlier with the pads 3.8 mm apart (limit 3.0). Point pads 6 mm back from the tip can't see this. (thumb_rig_v0 CAD, 2026-11-22)
26a. **Round the fingertip's palm-end corner 4.5 mm (`FINGERTIP_END_R`), and let 04a's tip-shape check (on by default in `thumb_kinematics.py`) score every thumb design.** With R3 no design passed (best −0.010); with R4.5 the pads meet first and the thumb passes (+0.010). The model's first contact matches the CAD within 0.03 mm. Any change to the fingertip outline means re-running `--check`. (04a tip-shape check, D-028, 2026-11-23)
27. **A knuckle pin must be insertable from outside.** With several forks side by side in one part, the inner pins can't be pushed in: the neighbouring forks are in the way. So each finger's fork is its own **knuckle block**, printed on its back (rule 17) and screwed to the palm frame (D-029). (study 12 §2, 2026-11-24)
28. **A tendon that runs along a swing axis needs a sector on the next link when the axis passes close to that link's pin.** The moment arm is the distance from the pin to the tendon's last free span, and the thumb's swing axis is only 1.9 mm from its MCP pin. A sector of radius R centred on the pin gives a constant arm R, and the tendon doesn't slide on it while that joint moves. (study 12 §5)

## Printing palm parts standing up
29. **In a part printed standing, check each cut round an inclined axis for faces that point down more steeply than 45°.** A round cut whose axis is within 45° of the print's vertical has walls at least 45° from horizontal and needs no roof; one whose axis lies flatter needs a 45° roof toward the print's up direction. **Flat end faces of inclined cuts face downward:** run the cut out past the part, or sweep it out along the part's removal direction. The thenar seat (axis 33.5° from vertical) needs no roof, only its end swept out; its layout version had a roof, and ear b's insert had to go where that roof was. (palm_layout_v0 printability check; palm_frame_v1, 2026-11-25)
30. **Check each channel against every neighbouring part's seat and every clearance cut, not only against other channels and the outside.** The first palm layout passed the channel and outer-wall checks while the index sheath tunnel ran straight through the thenar module's seat. (palm_layout_v0, 2026-11-24)
31. **A joint between two parts needs ≥ 2 × MIN_WALL + clearance (≈ 3.4 mm) between the channels on either side.** Where two sheaths run 2 mm apart, keep them in one part: the thumb sheath therefore stops in the frame, not the module. (study 12 §3)

## Tendon routes and closing paths
32. **Sheath fan-out:** use arc – straight – arc at the smallest allowed bend radius (25 mm for 2 × 4 PTFE). The total bend is about twice the angle of the straight middle part, and is set by how far each knuckle sits from its wrist crossing point (38–43° for index, middle and little). (study 12 §4)
33. **One shared return cord over two joints closes them one after the other.** The joint with the lower ratio of cord arm to tendon arm goes first: for finger_v1 that is the MCP (0.65 against 1.04). A blended path, such as 04a's index at θ 6.5–8.5°, needs a return spring per joint with a tuned stiffness ratio. Check every closing path the thumb study assumes against the real return design. (study 12 §5)
34. **A sheath-stop (barrel) adjuster only changes tension where the sheath can change its path (bow).** In fixed tunnels the sheath just slides along its own path and the tendon's total length is unchanged, so put length adjustment on the tendon itself (a re-crimpable loop), or let the drive take it up (firmware homing). (D-032, study 13)
35. **Per-joint return cords: the closing path is set by each joint's cord stiffness × (cord arm)² against its tendon arm.** For finger_v2 the PIP cord needs 3–7 × the MCP cord's stiffness (pre-tension ratio 0.5–1) to put the index through 04a's pinch pose (MCP 80° / PIP 11°). Only the ratio matters, because the cords' real stiffness is measured on the bench. (`research/calcs/return_cords.py`, D-033, study 13)

## The real thumb (cad/thumb_v1, D-034)
36. **A constant tendon arm round a joint is better made with a free pulley on the joint pin than with a fixed sector.** The arm is the same (the pulley radius), but the tendon no longer slides on printed plastic when the next joint moves (rule 11). Split the tongue into cheeks either side of the pulley, and check the cheeks' pin bearing stress and the pulley bore (the thumb's reaches 9 MPa at the burst: print it in PC). (thumb_v1)
37. **Where a hub sits on the back of a knuckle, the tendon coming off the hub passes just behind the heel stop.** Then the return cord can't use the centre of the back: offset it sideways (≥ 1 mm from the pulley, ≥ 2 mm from the tendon), and keep a heel-stop pad on the other side of the slot. (thumb_v1)
38. **Put click-stop features on the turning joint's face, inside the hub's radius, and each wholly in one half of a split part (≥ 1.6 mm from the split plane).** The neighbouring part's clearance cut then doesn't change, and every threaded or pocketed feature prints in one piece. (thumb_v1)
39. **Design a bolt-on module's mounting screws together with the part it bolts into.** The layout's screws through the thenar module didn't survive the real module's bores (best wall 0.58 mm). (thumb_v1)

## The real palm frame (cad/palm_frame_v1)
40. **Mount a module that sits in a cradle in this order: removal direction first, then the screws.**
    - Sweep the module with everything attached (carrier, thumb, tendon) ≥ 25 mm out in candidate directions. The thenar module comes out only within ±5° of psi 102.
    - Put the screws in ears outside the module's core. They should pull the module into the middle of the cradle, so the cradle takes the load and the ears keep a gap (0.4 mm) to the frame.
    - Place them diagonally so together they resist rocking.
    - On a split part printed on its split faces, each screw axis must lie 45–135° from each half's print-up direction (psi 115 here, not the removal direction's 102), or the ears overhang.
    - Check every tool's line of sight with the hand assembled.

    (palm_frame_v1 job A, 2026-11-25)

## The forearm (cad/forearm_wrist_v1, cad/battery_cradle_v1)
41. **A countersunk M3 in a thin printed wall needs a pad.**
    - A 90° M3 head (Ø6) cut into a 2.5 mm wall leaves only ≈ 1 mm under its cone. Thicken the wall on the inside to ≥ 3.5 mm round each one.
    - Keep each rim ≥ 1.6 mm from every edge and face.
    - Space two countersinks ≥ head Ø + 1.6 apart, centre to centre. Stagger them along the part if the flat face is too short to stack them.

    (forearm_wrist_v1: the first joint screws broke out of the collar's back face, D-036)
42. **Plan each plug's path through a removable joint.**
    - A connector on a removable module's harness must pass every opening it goes through when the module comes off. The hand's 12-pin PH plug (≈ 25.9 × 4.5) can't pass its 16 × 3.5 harness slot, so the bulkhead has a 27.5 × 6 opening that the hand's face covers.
    - Put the mating connector right behind the opening, so the module's harness needs no clips.

    (D-036)
43. **In a part printed standing on its mating face, every screw seat must face up or sideways in the print, never toward the bed.** This covers head faces, countersinks and insert entries. Screws whose axis runs across the print direction need teardrop holes (rule 18a; inserts in them are U23). It is why the wrist end's lid and joint screws run along X. (D-036)
44. **Check moving parts with their real shapes, over every pair of positions they can take.** Round stand-ins hide corners: the wrist end's Ø4 rods passed with 1.57–2.01 mm, while the real couplers (4 × 5.29 blocks) overlapped at mid-travel. Neighbouring digits move independently, so scan both positions on a grid, and include any free roll. (coupler_v2, D-038)
45. **A part hung between two pulls on one line has no stiffness against turning about that line**, whatever the tension. Only friction or twist holds it, so design its clearances for a range of roll (± 10° here) or guide it. Releasing a loop off a pin under load costs about π μ T of axial pull per two loops, plus any wall friction: 4–36 N for a coupler at 10–40 N. Test it before calling it a quick release. (coupler_v2, D-038)
46. **A stop near a hinge axis multiplies the push at the lid's edge by (edge distance ÷ stop distance).** A lid stop 3.5 mm from the axis, with the lid's far edge 67 mm out, turns 1 N at the edge into about 19 N on the stop, so a printed stop breaks at about 2 N at the edge, and no stop layout that fitted the bay was strong enough to take a firm push. Put a lid stop far from the axis, or avoid a hinge and use screws. (the hinged lid that was built and dropped, D-038)
47. **Put a part's pull tab where its neighbour's fixed screw tab isn't.** Index's tab ran 1.8 mm into the lid's screw tab, and the screw tab couldn't be cut back because the tab, body and pin filled the whole band. Check every release feature against the lid's fixed parts, not only against the other couplers. The same coupler with a plain pin and a key then needed its own reach check (a key needs a straight path for its short leg). (coupler_v2, D-038)

## build123d modelling
48. **Give the direction when you extrude a flat outline: `extrude(face, amount, dir=...)`.** Without it, build123d extrudes along the face's own normal, which follows the order of the outline's points. Mirroring an outline (`sx * x` in a loop over both sides) reverses that order, so the mirrored copy grows the other way. This has put parts in the wrong place four times, and every check that read the built part passed with it:
    - the lid's board rails (`prism_yz`, fixed 2026-11-25);
    - the battery cradle's cell 1 arrow head;
    - the collar's thumb-side joint pad and two bay-face clip lips;
    - the bay check's thumb-side tray tongue (all fixed 2026-12-08).
    They were found by rebuilding the parts in Fusion (`study/real_history/`). `make_face(Wire(...))` on a `Plane` and `prism_yz()` are safe. A plain `Polygon` or `Face(Wire.make_polygon(...))` extruded without `dir` is not.

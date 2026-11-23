# Design rules learned (living list)

Rules that came out of calculations, CAD checks or tests. Every part designed from now on follows them, and each rule says where it came from. Add a rule whenever a check or test teaches something general. If a later test overturns one, strike it through and say why.

## Fingers and joints
1. **Two free joints per finger, tip fixed at ≈ 20°.** A fingertip contact on a 3-free-joint, 1-tendon finger can't balance. (calc `finger_statics.py` §2; D-014)
2. **Moment-arm ratio r_MCP / r_PIP ≈ 1.3–1.4** (7.5 / 5.5 mm). The 6 / 5 pair lets the pad slip at μ 0.6. (calc §2)
3. **Ø3 mm steel pins; sustained PLA bearing stress < 5 MPa.** (lit. file takeaway 9; D-014)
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
12. **PE braid PE6–PE10 (0.40–0.52 mm); a tension adjuster on every tendon** (braid creeps). (lit. takeaway 10)

## Drives
13. **Spool on its own bearing(s):** the N20 shaft takes only 0.25–0.5 kgf of side load. (actuators.md §2)
14. **Spool radius ≤ 3.5 mm**, so 40 N stays ≤ 1.43 kg·cm (generic gear limit assumed 1.5). (01-actuator)
15. **6 V motor windings only** on the 2S pack. (01-actuator)

## Printing (PLA, school printer: refine after the coupon)
16. **Print the clearance coupon first**; all clearances live in `params/` (`CLEAR_*`). (D-023)
17. **Layers along the finger** (finger lying on its side or back), never upright. Z strength is only 30–50 % of XY. (lit. takeaway 6)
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
19. **No PLA near heat:** keep motors and drivers away from load-bearing PLA (creep from ≈ 40 °C). (lit. takeaway 7)

## Workflow
20. **Shared dimensions only in `params/`**; CAD scripts import them and run via `uv` (the MCP sandbox can't import them). Inspect in the MCP session. (CLAUDE.md Setup notes)

## Thumb and palm
21. **Use the D-024 frame:** +X toward the little finger, +Y distal, +Z dorsal; the thumb side is −X. Write thumb-side positions with `P.RADIAL`, and take thumb geometry from `P.thumb_frame()`, never from copied numbers. (D-024)
22. **The palm needs a bending cut-out behind the thumb knuckle.** In the opposed stop the thumb's first link hits the palm's thumb-side edge from ≈ 35° of knuckle bend (42 mm³ at 60°); in the lateral stop it touches at 60°. Cut the swept space of the link's first ≈ 18 mm out of the palm (thumb_rig_v0 `knuckle_sweep`, exact: the link at both ends of its swing plus the sector each corner sweeps). 12 mm was enough for the first 04a design; the re-solved thumb grazes the palm edge 14–15 mm out at 50–60°. (thumb_rig_v0 CAD, 2026-11-22)
23. **The thumb knuckle fork needs tongue clearance behind the pin too:** past ≈ 35° the tongue's lower corner swings behind the pin. (thumb_rig_v0 CAD)
24. **Seat a keyed part with a 45° cone, not a flat shoulder,** when the key prints vertically: it prints without supports and centres the part. (thumb_rig_v0 carrier)
25. ~~**The 04a stick model and the finger_v0 links differ:** finger_v0 puts the middle-joint pin 0.6 mm and the fingertip 0.65 mm higher, so CAD pad gaps come out 0.7–1.4 mm larger than 04a's (facing angles identical). Re-run 04a with the real finger geometry before freezing the thumb.~~ Done: 04a now models the finger_v1 links exactly (CAD check within 0.04 mm). (thumb_rig_v0 CAD)
26. **Check the real tip shapes for the touching pair, not just pad points.** With pads facing ≈ 141°, the thumb's tip end reaches the index pad first: at 04a's re-run pinch pose the CAD tips overlap 13 mm³, and first contact comes 1.5° earlier with the pads 3.8 mm apart (limit 3.0). Point pads 6 mm back from the tip can't see this. (thumb_rig_v0 CAD, 2026-11-22)

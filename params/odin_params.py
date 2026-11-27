"""Odin Pro V1 — master parameters (single source of truth for shared dimensions).

Every CAD script and calculation imports from here:
    import sys, os; sys.path.insert(0, "<repo>/params"); import odin_params as P
Change a shared dimension HERE, never inside a part file, and commit the change on
its own with the reason (CLAUDE.md, params/ rules).

Status tags in the comments (search for them):
    [MEASURED]     measured on a real person or part (source given)
    [DERIVED]      calculated from other values or a calc script (named)
    [PROVISIONAL]  chosen in Phase 1 / early Phase 2, to be confirmed (the checkpoint, a test, or Phase 2 checks)
    [DEFAULT]      a typical value used until our own test replaces it (coupon T1, parts T0)
All lengths in mm, angles in degrees, forces in N.

Coordinate convention for the hand (right hand D-006, frame D-024), used by every part:
    origin = centre of the wrist joint plane (where the hand meets the forearm)
    +X = ulnar (toward the little finger), +Y = distal (toward the fingertips),
    +Z = dorsal (back of the hand). This is a right-handed frame, as Fusion and build123d use.
    The thumb side is -X (use RADIAL below); the palm faces -Z.
    Seen from the back of the hand (from +Z), fingers pointing up the screen: +X points right
    and the thumb is on the left.
    Left hand: build the right hand, then mirror every part about the YZ plane (MIRROR = True).
"""

# ------------------------------------------------------------------ global
HAND_SIDE = "right"            # D-006
MIRROR = False                 # True -> mirror every finished part about the YZ plane (x -> -x) for a left hand
RADIAL = -1.0                  # [DERIVED] D-024: the thumb (radial) side is -X, so a point d mm toward the
                               # thumb side has x = RADIAL * d. Scripts use it instead of a bare sign.

# ------------------------------------------------------------------ reference body (Ahaan's measurements, notes/PROJECT_BRIEF.md §3)
REF_FINGER_LENGTH = 76.2       # [MEASURED] pointer finger, 3.0 in
REF_FINGER_DIA_BASE = 15.24    # [MEASURED] 0.6 in
REF_FINGER_DIA_TIP = 12.7      # [MEASURED] 0.5 in
REF_SEGMENT = 21.59            # [MEASURED] joint to joint, 0.85 in
REF_PALM_LENGTH = 91.82        # [MEASURED] 3.615 in
REF_PALM_WIDTH = 84.48         # [MEASURED] 3.326 in
REF_PALM_THICKNESS = 25.91     # [MEASURED] 1.02 in
REF_WRIST_WIDTH = 62.51        # [MEASURED] 2.461 in (long direction)
REF_WRIST_THICKNESS = 43.26    # [MEASURED] 1.703 in (short direction)
REF_FOREARM_DIA_MID = 71.68    # [MEASURED] 2.822 in
REF_FOREARM_DIA_ELBOW = 78.23  # [MEASURED] 3.08 in

# ------------------------------------------------------------------ machines (Ahaan 2026-11-23; study 11 §1)
# Sizes are the makers' spec sheets (checked 2026-11-23), not yet measured on the school's machines.
PRINTER_MAIN = "X1E"           # [PROVISIONAL] D-025 (accepted 2026-11-23): every real part; the S5 only for supported or > 256 mm parts
PRINTERS = {                   # build = usable X, Y, Z (mm); filament_d (mm); max nozzle / chamber temperature (°C)
    "X1E": dict(build=(256.0, 256.0, 256.0), filament_d=1.75, nozzle_max=320, chamber_max=60),   # [DEFAULT] Bambu X1E spec sheet: enclosed, heated, filtered
    "S5": dict(build=(330.0, 240.0, 300.0), filament_d=2.85, nozzle_max=280, chamber_max=None),  # [DEFAULT] UltiMaker S5 spec v1.03: dual extrusion (PVA / Breakaway)
    "Form3": dict(build=(145.0, 145.0, 185.0), layer_min=0.025, layer_max=0.300),                # [DEFAULT] Formlabs brochure (S): resin, jigs/moulds/covers only
}
CNC = {                        # travel or cutting area (mm); study 11 §5
    "BenchMill6000": dict(travel=(260.0, 152.0, 180.0), rpm_max=5000, tool_d_max=10.0),  # [DEFAULT] Intelitek sheet (S): small metal mill
    "ShopSabre23": dict(area=(635.0, 914.0), z_clear=127.0),                             # [DEFAULT] 25 x 36 in, launch article (S); units vary
    "ShopSabreRC8": dict(area=(1295.0, 2464.0)),                                          # [DEFAULT] ≈ 51 x 97 in, dealer listings (S): wood
}

# ------------------------------------------------------------------ printing (replace from research/print-tolerances.md after the coupon, T1)
NOZZLE = 0.4                   # [DEFAULT] X1E standard hardened-steel nozzle (S5: AA 0.4 core)
LAYER = 0.2                    # [DEFAULT] standard for a 0.4 nozzle; 0.12-0.16 for spools and other small precise parts
MIN_WALL = 1.6                 # [DEFAULT] 4 perimeters at 0.4 mm
CLEAR_FOR = ("X1E", "PETG")    # [PROVISIONAL] the printer + material the CLEAR_* values below are measured on (rule 16a, D-025)
CLEAR_PIN_RUNNING = 0.20       # [DEFAULT] diametral, printed hole vs steel pin, joint turns freely (lit.: 0.15-0.25)
CLEAR_PIN_PRESS = 0.00         # [DEFAULT] diametral, pin held still (printed holes come out undersize)
CLEAR_TUBE_PRESS = 0.05        # [DEFAULT] diametral, PTFE tube held in a printed hole
LUG_SIDE_GAP = 0.20            # [DEFAULT] per side, between a knuckle lug and its fork
TENDON_HOLE_EXTRA = 0.6        # [DEFAULT] tendon hole = tendon dia + this (coupon row E)

# ------------------------------------------------------------------ materials (study 11; D-025, accepted 2026-11-23)
MATERIAL = dict(               # [PROVISIONAL] D-025: material per part family (study 11 §6)
    links="PETG", palm="PETG", thumb_carrier="PETG", forearm_shell="PETG",
    wrist_plate="PETG",        # 6061 aluminium once its layout is frozen (Stage 3)
    spool="PC", drive_module="PC",   # ASA if the school has no PC
    pads="TPU95A", stand_plate="AL6061", pins="steel", fixtures="PLA",
)
DENSITY = dict(PLA=1.24, PETG=1.25, ABS=1.05, ASA=1.05, TPU95A=1.20,   # [DEFAULT] g/cm3, Bambu data sheets (study 11 §3.1)
               PC=1.20, AL6061=2.70, STEEL=7.85)                      # [DEFAULT] g/cm3, typical handbook values (PC not from a sheet)
HDT_045 = dict(PLA=57.0, PETG=69.0, ABS=87.0, ASA=100.0)  # [DEFAULT] °C at 0.45 MPa, Bambu data sheets; PC not found (> 110 typical, unverified)
SERVICE_T_MARGIN = 15.0        # [PROVISIONAL] loaded printed parts stay this far below HDT_045: PLA ≤ 42, PETG ≤ 54, ASA ≤ 85 °C (rule 19b)
SUSTAINED_STRESS_MAX = 5.0     # [PROVISIONAL] MPa, steady stress in PLA/PETG/ASA parts (rule 3); PC creeps far less (study 11 §3.2), not yet relied on
Z_STRENGTH_FACTOR = 0.4        # [DEFAULT] across-layer / along-layer strength for design (lit. 0.3-0.5; makers' solid bars 0.67-0.90 are best case)
AL_STOCK_T = (3.175, 4.763, 6.35)   # [DEFAULT] 6061-T6 plate, 1/8, 3/16, 1/4 in (US stock; online metric plate is 3/4/5/6 mm). Caliper the real stock
CNC_MIN_INSIDE_R = 1.6         # [DEFAULT] inside-corner radius of a machined pocket or outline (1/8 in end mill), rule 19f

# ------------------------------------------------------------------ bought parts (nominal until calipered, T0)
PIN_D = 3.0                    # [PROVISIONAL] steel dowel pin, finger joints (D-014)
PIN_SMALL_D = 2.0              # [PROVISIONAL] only where 3 mm doesn't fit
TENDON_D = 0.47                # [DEFAULT] PE8 braid (≈ 100 lb), 03 §4
RETURN_CORD_D = 1.0            # [DEFAULT] round elastic cord: one per joint (Q17, D-033); the PIP cord may be 2 strands
RETURN_CORD_D_OPTIONS = (0.6, 0.8, 1.0, 1.2)   # [DEFAULT] elastic cord sizes to buy: the PIP/MCP stiffness ratio needed is
                               # 3-7 (research/calcs/return_cords.py); 2 x 1.0 PIP + 0.8 MCP gives 4.4. The MCP groove takes <= 1.0,
                               # the PIP groove 2 strands <= 1.2 (cad/finger_v2)
CORD_SCREW = "M2"              # [PROVISIONAL] countersunk clamp screws for the cords on the finger links (D-033); the block's is M3
PTFE_SMALL_OD, PTFE_SMALL_ID = 2.0, 1.0    # [DEFAULT] joint liners
PTFE_LARGE_OD, PTFE_LARGE_ID = 4.0, 2.0    # [DEFAULT] wrist sheaths
BEARING_683 = dict(d=3.0, D=7.0, B=3.0)    # [DEFAULT] 683ZZ spool/idler bearing
# fasteners into printed parts (coupon rows F, G pick the real sizes: T1)
SCREW_CLEAR = {"M2": 2.4, "M3": 3.4}      # [DEFAULT] clearance hole diameters
SCREW_PILOT = {"M2": 1.6, "M3": 2.5}      # [DEFAULT] self-tapping pilot hole diameters (coupon row F tests 1.6/1.8 and 2.5/2.7)
INSERT_HOLE = {"M3": (4.0, 5.5)}          # [DEFAULT] heat-set insert hole (diameter, depth) for an M3 x 5 insert; coupon row G
CSK_HEAD_D = {"M2": 3.8, "M3": 6.0}       # [DEFAULT] 90 deg countersunk head diameters (DIN 965 / ISO 10642)
CRIMP_SLEEVE = dict(id=1.0, od=1.6, L=5.0)   # [DEFAULT] fishing crimp sleeve for a tendon loop (doubled PE8); caliper (T0)
FSR_PAD_D = 7.6                # [DEFAULT] RP-C7.6-ST active disc
FSR_POCKET_D = 8.2             # [DERIVED] pad + 0.6
FSR_POCKET_DEPTH = 0.4         # [DEFAULT] sensor 0.3 thick + adhesive
N20 = dict(                    # [DEFAULT] generic GA12-N20 with Hall encoder; caliper on arrival (U9)
    body_w=12.0, body_h=10.0, gearbox_len=9.0, motor_len=15.0, encoder_len=8.0,
    shaft_d=3.0, shaft_flat=2.5, shaft_len=10.0, face_screw="M1.6", face_screw_pitch=9.0,
    encoder_w=12.0, encoder_h=10.0, cable_exit=6.0,   # encoder board + room behind it for the plug and cable bend (study 10)
)
SPOOL_R_OPTIONS = (3.0, 3.5)   # [PROVISIONAL] radius at the tendon centreline, 01 (A: 1:150 / B: 1:250)

# ------------------------------------------------------------------ finger (one design ×4, D-014)
# Lengths are measured along the straight finger from the MCP pin axis.
FINGER_L_PROX = 25.4           # [PROVISIONAL] MCP axis -> PIP axis (≈ ref segment + joint)
FINGER_L_MID = 21.6            # [PROVISIONAL] PIP axis -> (fixed) DIP crease  (= REF_SEGMENT)
FINGER_L_TIP = 21.6            # [PROVISIONAL] DIP crease -> fingertip end, incl. the rounded tip
FINGER_DIP_FIXED = 20.0        # [PROVISIONAL] fixed tip curl (commercial hands ≈ 20°; lit. file §3)
FINGERTIP_END_R = 4.5          # [PROVISIONAL] palm-end corner of every fingertip, rounded in the side outline. 4.5 (not 3)
                               # so thumb and index meet pad-first, not corner-first (04a tip-shape check, rule 26)
FINGER_W_BASE = 15.2           # [PROVISIONAL] width at the MCP (≈ ref dia)
FINGER_W_TIP = 12.7            # [PROVISIONAL]
FINGER_D_BASE = 15.2           # [PROVISIONAL] depth (palm-to-back) at the MCP
FINGER_D_PIP = 14.0            # [PROVISIONAL]
FINGER_D_TIP = 12.7            # [PROVISIONAL]
FINGER_ROM_MCP = (0.0, 90.0)   # [PROVISIONAL] commercial MCP 0-90°
FINGER_ROM_PIP = (0.0, 90.0)   # [PROVISIONAL]
R_MCP = 7.5                    # [DERIVED] tendon moment arm, calc §2 (pinch stays in friction cone) + §7 (fits)
R_PIP = 5.5                    # [DERIVED] ratio ≈ 1.36
MCP_PIN_DORSAL_OFFSET = 2.1    # [DERIVED] calc §7 at 15.2 mm depth: tendon arm 7.5 mm, 3.9 mm wall over the pin
PIP_PIN_DORSAL_OFFSET = 0.7    # [DERIVED] calc §7 at 14.0 mm depth: tendon arm 5.5 mm, 4.7 mm wall
KNUCKLE_LUG_T = 4.0            # [PROVISIONAL] each outer lug of a fork (≥ 2 × pin dia total bearing)
TENDON_TRAVEL = 25.5           # [DERIVED] full close with free tendon spans at the joints (cad/finger_v0 CAD);
                               # 20.4 mm if Phase 2 adds constant-radius guides (r_MCP·90° + r_PIP·90°). Size actuators for 25.5.
TENDON_PULL_PEAK = 40.0        # [PROVISIONAL] at the actuator (03 §5, 01)
TENDON_PULL_FINGER = 30.0      # [PROVISIONAL] reaching the finger after friction

# ------------------------------------------------------------------ hand layout (Phase 2 sets these; first guesses)
FINGER_PITCH = 19.5            # [PROVISIONAL] MCP spacing, index->pinky (4 × 15.2 + 3 × 4.3)
MCP_Y = 91.8                   # [PROVISIONAL] MCP axes this far distal of the wrist plane (= ref palm length)
MCP_Y_OFFSETS = {"index": -2.0, "middle": 0.0, "ring": -2.0, "pinky": -8.0}  # [PROVISIONAL] knuckle arc
PALM_WIDTH = 84.5              # [PROVISIONAL] = ref
PALM_THICKNESS = 26.0          # [PROVISIONAL] ≈ ref 25.9

# ------------------------------------------------------------------ palm and wrist interface (study 12; Ahaan 2026-11-24)
# Palm = a frame printed standing on its wrist face + 4 knuckle blocks (one per finger, printed on
# their backs, screwed to the frame's front) + a bolt-on thumb base (the thenar module).
SHEATH_BEND_R_MIN = 25.0       # [PROVISIONAL] smallest bend radius of a 2 x 4 PTFE sheath in its tunnel; makers list
                               # 13-20 mm for 2 x 4 tube (S: USA Sealing 20, Parker 12.7), so 1.25 x the largest
SHEATH_LEAD = 3.0              # [PROVISIONAL] straight sheath at each end of a tunnel (wrist face, block socket)
SHEATH_TUNNEL_D = PTFE_LARGE_OD + 0.4   # [PROVISIONAL] sheath tunnel in the frame: the sheath slides in from the wrist face
BLOCK_W = 19.2                 # [PROVISIONAL] knuckle block width (FINGER_PITCH - 0.3 mm gap between blocks)
BLOCK_BACK = 28.0              # [PROVISIONAL] MCP pin -> block rear face (fork, relief, liner, channel, sheath socket)
BLOCK_SOCKET_DEPTH = 10.0      # [PROVISIONAL] sheath socket in the block's rear face; its floor is the finger sheath's stop
BLOCK_SCREW = "M3"             # [PROVISIONAL] 2 per block along -Y into heat-set inserts in the frame (heads on the knuckle bevel)
WRIST_SCREWS = ((-23.5, 14.5), (23.5, 14.5), (-23.5, -14.5), (23.5, -14.5))  # [PROVISIONAL] (x, z): 4 x M3 from the forearm's
                               # service bay through the bulkhead into heat-set inserts in the hand's wrist face (Ahaan 2026-11-24)
WRIST_DOWELS = ((-10.0, -16.0), (10.0, -16.0))   # [PROVISIONAL] (x, z): 2 x Ø3 locating dowels across the wrist joint
WRIST_HARNESS_SLOT = (0.0, 16.0, 16.0, 3.5)    # [PROVISIONAL] (x, z, width, height): flat 12-wire harness through the wrist, dorsal,
                               # so it meets the knuckle blocks' wire ports (z +7.6) without crossing the sheaths
COMB_TENDON_XZ = {             # [DERIVED] study 10 (cad/forearm_layout_v0 CHANNEL_Z): where each tendon crosses the forearm's
    "index": (RADIAL * 13.85, 7.5), "thumb": (RADIAL * 13.85, -7.5), "middle": (RADIAL * 13.85, 1.0),   # comb (y = WRIST_BAY_END);
    "ring": (-RADIAL * 13.85, 0.0), "little": (-RADIAL * 13.85, -5.5),   # comb -> WRIST_TENDON_XZ = the sheath's heading at the wrist
}
# Thumb tendon (study 12 §5). t = mm along the swing axis u from the pivot P0 (negative = into the palm).
THUMB_IDLER1_T = -19.0         # [PROVISIONAL] the free tendon meets the swing axis here, over a 683ZZ idler in the thenar module
THUMB_FREE_TO_IDLER = 12.0     # [PROVISIONAL] free tendon from the sheath's tip to idler 1; the sheath stops at the end of its tunnel in
                               # the FRAME (not the thenar module: the index sheath passes 2 mm away, no room for a part joint)
THUMB_SOCKET_DEPTH = 5.0       # [PROVISIONAL] straight last part of the thumb sheath before its stop in the frame
THUMB_BOSS_FACE_T = -5.5       # [PROVISIONAL] thenar module's face where the carrier hub turns against it
THUMB_HUB_END_T = 7.5          # [PROVISIONAL] outer end of the carrier hub (as the rig)
THUMB_G0_T = -4.0              # [PROVISIONAL] the tendon leaves the axis here, over the flared PTFE-lined mouth of the carrier's bore
THUMB_SECTOR_R = 7.5           # [PROVISIONAL] MCP tendon sector on the thumb's first link, centred on the MCP pin: constant moment arm

# ------------------------------------------------------------------ thumb base, Phase 3 (cad/thumb_v1, 2026-11-24)
# The real thenar module, carrier, MCP pulley and thumb links. t = mm along the swing axis u from the pivot P0
# (negative = into the palm); psi = angle round the axis in palm_layout_v0's AX frame (0 = toward the palm face,
# +90 = toward the thumb side), at the opposed stop. Values the frame or another part must share.
THUMB_L_MID = 18.0             # [PROVISIONAL] thumb distal: IP pin -> crease (= thumb_rig_v0 / 04a THUMB_L_MID)
THUMB_HUB_R = 8.0              # [PROVISIONAL] carrier hub radius (= thumb_rig_v0); the frame's hub clearance is this + 0.6
THUMB_HUB_GAP = 0.05           # [PROVISIONAL] carrier's back face to the module face as modelled (they run together)
THUMB_SPIGOT_D = 8.0           # [PROVISIONAL] carrier spigot, turns in the module's socket
THUMB_SPIGOT_CLEAR = 0.3       # [DEFAULT] diametral, printed spigot in a printed socket (0.15 a side, as thumb_rig_v0)
THUMB_SPIGOT_BACK_T = -11.85   # [PROVISIONAL] spigot's back end = the retaining collar's back face (idler 1 behind it)
THUMB_SPIGOT_JOINT_T = -3.45   # [PROVISIONAL] glued joint between the spigot piece's flange and the carrier
THUMB_COLLAR_R = 6.5           # [PROVISIONAL] retaining collar on the spigot: straight part, then a 45 deg cone to the spigot
THUMB_COLLAR_CYL = 0.5         # [PROVISIONAL] straight part of the collar
THUMB_COLLAR_PLAY = 0.15       # [PROVISIONAL] axial play of the collar in its groove (brief: <= 0.2)
THUMB_BOSS_R = 11.5            # [PROVISIONAL] thenar module boss radius (study 12 had 10; 11.5 fits the stop screw, Hall pocket and lock pin with walls)
THUMB_BOSS_BACK_T = -25.0      # [PROVISIONAL] thenar module's rear face (as study 12)
THUMB_PULLEY = dict(w=2.4, r_rim=8.2)   # [PROVISIONAL] MCP pulley: width, rim radius (tendon centre at THUMB_SECTOR_R)
THUMB_MCP_CORD_X = 2.7         # [PROVISIONAL] MCP return cord lane, sideways off the tendon plane (thumb fork frame x)
THUMB_BELL_R = 2.5             # [PROVISIONAL] G0 bell mouth radius (the 1 x 2 liner is flared onto it)
THUMB_MODULE_TRIM = (-89.0, -6.0, 8.13)   # [DERIVED] flat trim of the module beside the index tunnel: (psi, tilt toward +t,
                               # distance from P0) of the plane's normal, AX frame; keeps the frame's 1.6 wall round the index
                               # sheath tunnel (palm_layout_v0.index_keepout(0.2)); cad/thumb_v1 checks it
THUMB_PLUNGER_PSI = 99.25      # [PROVISIONAL] ball plunger (from the module's rear, on the collar's back face): angle, radius
THUMB_PLUNGER_R = 5.25         # [PROVISIONAL]
THUMB_HALL_PSI = 9.5           # [PROVISIONAL] A3144 in the module face = the magnet's angle in the hub face at the opposed stop
THUMB_IDLER_AXLE = (2.3, 5.5)   # [PROVISIONAL] Ø3 steel axle of idler 1: its ends this far from the bearing centre into half B
                               # (short: the flat trim is close) and half A; a Ø3 x 8 dowel (7.8 used), clamped between the halves
# bought parts for the thumb base (sizes nominal until calipered, T0)
THUMB_PLUNGER = dict(thread="M4", L=9.9, ball_d=2.5, reach=0.8, force=(12.0, 22.0), tap_drill=3.3)   # [DEFAULT] (S) TE-Co
                               # 69322 heavy M4 ball plunger (25/64 in body, 2.7 / 4.94 lbf); tapped M4 in a 3.3 hole
THUMB_HALL = dict(w=4.0, h=3.0, t=1.5)   # [DEFAULT] A3144 Hall switch, TO-92UA body (width, height, thickness)
THUMB_MAGNET = (3.0, 2.0)      # [DEFAULT] N35 disc magnet, dia x length, axial
THUMB_STOP_SCREW = ("M3", 12.0)   # [DEFAULT] opposed stop: M3 cup-point set screw + M3 nut (lock)
THUMB_IP_STOP_SCREW = ("M2", 3.0)   # [DEFAULT] IP rest stop: M2 cup-point set screw
THUMB_LOCK_PIN = (2.0, 12.0)   # [DEFAULT] Ø2 steel dowel, length: holds the thumb in opposition (first build)

# ------------------------------------------------------------------ palm frame, Phase 3 (cad/palm_frame_v1, 2026-11-25)
# How the thenar module is held in the real frame. Same t / psi convention as the thumb base block above. The module
# sits in a cradle in the frame that wraps its little-finger side (psi -135..+15) and comes out sideways, toward the
# thumb side. Two M3 screws, one through an ear on each module half, pull it into the cradle; their heads are on
# the outside (thumb side), each screws into an M3 heat-set insert in the frame.
THENAR_REMOVAL_PSI = 102.0     # [PROVISIONAL] the module (with carrier, thumb, tendon) lifts out along this AX direction
                               # (no t component); +-5 deg is clear, palm_frame_v1 checks 25 mm of travel
THENAR_MOUNT_PSI = 115.0       # [PROVISIONAL] mount screw axis, from the insert toward the head (AX psi, no t component).
                               # 51 deg from each half's print-up direction (NS / -NS), so the ears print support-free;
                               # the screws pull along psi -65, the middle of the cradle
THENAR_MOUNT_SCREWS = {        # [PROVISIONAL] per ear: (s, t, b): s = offset from the swing axis along psi
    "a": (14.0, -29.0, 2.0),   #   (THENAR_MOUNT_PSI - 90), t along the axis, b = the frame's floor under the ear along
    "b": (-15.5, -9.0, 0.0),   #   the screw (the insert's top). "a" = half A (palm side, behind the rear face),
}                              #   "b" = half B (back-of-hand side, near the face): diagonal, so they resist rocking
THENAR_EAR = dict(r=3.5, t=4.0, gap=0.4, web={"a": (-31.0, -21.0), "b": (-12.5, -5.5)})   # [PROVISIONAL] ear: lug
                               # radius round the screw, thickness under the head, gap to the frame floor; web = t range
                               # of the ear's root on the boss
THENAR_MOUNT_SCREW = ("M3", 10.0)   # [DEFAULT] socket-head cap screw (5.5 head) into an M3 x 5 heat-set insert (INSERT_HOLE)
HUB_SERVICE_LOOP = 3.5         # [PROVISIONAL] extra radius of the frame's hub clearance on its exposed side for the thumb
                               # pad's wire loop (a reservation: the sensor's tail size is unknown; job B builds it)
INDEX_BLOCK_SCREW2 = (-4.5, -18.0)   # [PROVISIONAL] index knuckle block's second screw, block frame (x, y): an M2 socket-head
                               # screw, self-tapping into a SCREW_PILOT["M2"] pilot in the index variant, from the palm face
                               # through the index shelf (SCREW_CLEAR["M2"] hole, Ø4.2 head counterbore). The thumb's cut
                               # takes the block's thumb-side insert, so this replaces it (palm_frame_v1 job B3 grid search)

# ------------------------------------------------------------------ thumb (D-015; kinematic study 04a)
# The 04a design passes pinch, tripod and key grip, but only by margins smaller than the model error
# (U13). So every value below is PROVISIONAL until the thumb test rig confirms it, and the rig makes
# the most sensitive ones adjustable. Re-run research/calcs/thumb_kinematics.py after any change to
# the finger, palm or thumb sizes: the thumb must be re-solved whenever they change.
THUMB_L_PROX = 24.69           # [PROVISIONAL] MCP axis -> IP axis (04a with real tip shapes; brief 30.0). Passes 24.1-25.4
THUMB_L_DIST = 31.17           # [PROVISIONAL] IP axis -> tip end (04a with real tip shapes; brief 28.0). Passes 30.3-32.1
THUMB_W = 15.2                 # [PROVISIONAL] same section as the fingers so it reuses the knuckle design; "slightly smaller" (Ahaan) = shorter
THUMB_ROM_MCP = (0.0, 60.0)    # [PROVISIONAL]
THUMB_ROM_IP = (0.0, 80.0)     # [PROVISIONAL]
THUMB_DETENTS = ("lateral", "opposed")  # [PROVISIONAL] D-015
# Swing pivot and click-stops (04a "Terms" defines each angle; the angles follow the anatomy, so a
# mirrored left hand keeps them). Pass ranges (one value at a time) in brackets.
THUMB_PIVOT = (RADIAL * 41.90, 54.49, -7.52)  # [PROVISIONAL] 04a: swing-pivot centre P0 = (-41.9, 54.5, -7.5) mm
                                              # [x -42.4..-41.6, y 54.1-55.5, z -8.1..-7.1]
THUMB_SPLAY = 21.49            # [PROVISIONAL] 04a alpha: swing axis turned from +Y toward the thumb side, deg [21.1-21.9]
THUMB_TILT = 26.32             # [PROVISIONAL] 04a elev: swing axis tilted toward the palm (-Z), deg [26.1-26.8]
THUMB_CARRIER_L = 6.30         # [PROVISIONAL] 04a L0: pivot -> thumb MCP pin along the carrier, mm [6.0-6.7]
THUMB_CARRIER_BEND = 17.80     # [PROVISIONAL] 04a beta: angle between the swing axis and the carrier, deg [16.6-19.0]
THUMB_PLANE_TWIST = -194.71    # [PROVISIONAL] 04a psi: twist of the thumb's bending plane, deg [-195.3..-194.0]
THUMB_FORK_ANGLE = -57.03      # [PROVISIONAL] 04a c0: MCP fork angle on the carrier, deg [-59.4..-54.8]
THUMB_PHI_LATERAL = 163.32     # [PROVISIONAL] 04a phi: carrier turn about the axis at the lateral stop, deg [158.0-167.4]
THUMB_PHI_OPPOSED = 38.06      # [PROVISIONAL] 04a phi at the opposed stop, deg [37.5-38.5: build it ADJUSTABLE]
THUMB_DETENT_SWING = 125.3     # [DERIVED] lateral -> opposed, the short way (the other way hits the palm)
INDEX_CLOSE_PATH_THETA = 7.53  # [PROVISIONAL] 04a: index closes MCP-first, PIP at tan(7.5 deg) = 0.13x the MCP rate [6.5-8.5]
THUMB_CLOSE_PATH_THETA = 3.8   # [PROVISIONAL] 04a: thumb IP at tan(3.8 deg) = 0.07x the MCP rate [0-5.7]
# Margin +0.010 (pinch +0.01, tripod +0.09, key +0.03) with the real fingertip shapes and
# FINGERTIP_END_R 4.5; any one value off by its tolerance can make it fail (worst -0.31), so the
# rig decides. Reference values from thumb_frame() below (hand frame), for reading only:
#   MCP pin centre: lateral (-45.6, 58.7, -10.4), opposed (-42.4, 59.4, -11.5)
#   swing axis u = (-0.328, 0.834, -0.443)
#   MCP pin axis: lateral (-0.069, 0.519, 0.852), opposed (-0.769, -0.451, -0.454)

# ------------------------------------------------------------------ forearm and wrist (D-013; study 10, layout B: Ahaan 2026-11-23)
FOREARM_LENGTH = 230.0         # [PROVISIONAL] wrist plane -> stand-mount face at the elbow end (Ahaan, 2026-11-22)
FOREARM_STATIONS = (           # [PROVISIONAL] shell outer (y, width, thickness), lofted straight between stations
    (0.0, 62.5, 43.3),         #   wrist = REF_WRIST_* [MEASURED]
    (-45.0, 70.1, 51.8),       #   drive-bay flare: human 66.1 x 48.8 + 4.0 / + 3.0 (study 10 §5; Ahaan allows +10)
    (-115.0, 71.7, 57.4),      #   width REF_FOREARM_DIA_MID [MEASURED]; thickness ASSUMED 0.80 x width
    (-230.0, 78.2, 66.5),      #   width REF_FOREARM_DIA_ELBOW [MEASURED]; thickness ASSUMED 0.85 x width
)
FOREARM_CORNER_FRAC = 0.25     # [PROVISIONAL] outer corner radius = 0.25 x local thickness (rounded-rectangle sections)
FOREARM_SPLIT_Z = 2.0          # [PROVISIONAL] palmar tray / dorsal covers split height
WRIST_OUTER_W = 62.5           # [PROVISIONAL] = ref (unchanged)
WRIST_OUTER_T = 43.3           # [PROVISIONAL] = ref (unchanged)
SHELL_WALL = 2.5               # [PROVISIONAL] (unchanged)
WRIST_BULKHEAD_T = 5.0         # [PROVISIONAL] forearm side of the wrist joint, y 0 .. -5
WRIST_BAY_END = -47.0          # [PROVISIONAL] kept from study 10 (front face of the drive cartridge's comb plate)
# Tendon hardware (D-032, Ahaan 2026-11-24; study 13): NO barrel adjusters. A sheath in fixed tunnels can't change
# a tendon's tension by moving its end stop, so each hand sheath stops against the bulkhead's front face, round a
# small tendon hole; firmware homing takes up braid creep. Each finger tendon ends in a crimped loop; the coupler is
# a small printed clevis whose steel pin both tendon loops go round.
BULKHEAD_TENDON_HOLE_D = 2.2   # [PROVISIONAL] the crimped loop passes through it when the hand comes off; the sheath bears on
                               # the annulus round it (2.2-4.0 mm: 4.6 MPa at the 40 N burst, 1.1 holding)
COUPLER_L = 5.0                # [PROVISIONAL] coupler body along the tendon (cad/coupler_v1)
COUPLER_W = 4.0                # [PROVISIONAL] across (study 10 kept neighbouring couplers 1.5-2 mm apart at 4 mm)
COUPLER_PIN = (PIN_SMALL_D, 4.0)   # [PROVISIONAL] steel dowel (dia, length) both loops go round; flush with the 4 mm body
                               # (a 5 mm pin sticks out and brings neighbouring forearm couplers within 0.5 mm)
DRIVE_LOOP_KNOT = 2.0          # [DEFAULT] the drive tendon ends in a knotted loop round the coupler pin (no crimp);
                               # its knot travels toward the comb with the coupler
COUPLER_STACK = CRIMP_SLEEVE["L"] + COUPLER_L + DRIVE_LOOP_KNOT   # [DERIVED] 12: the rigid length travelling in the bay =
                               # finger loop crimp + coupler body + drive loop knot
COUPLER_MARGIN = -WRIST_BAY_END - WRIST_BULKHEAD_T - COUPLER_STACK - TENDON_TRAVEL   # [DERIVED] 4.5 mm spare travel
                               # (braid stretch at 40 N ≈ 0.8, E; the rest absorbs creep before a re-crimp)
WRIST_TENDON_XZ = {            # [PROVISIONAL] where each tendon crosses the wrist plane (x, z): the palm starts here
    "thumb": (RADIAL * 13.85, -7.5), "index": (RADIAL * 16.0, 8.0), "middle": (RADIAL * 5.0, 6.0),
    "ring": (-RADIAL * 8.0, -4.0), "little": (-RADIAL * 16.0, -10.0),
}
DRIVE_PITCH = 15.0             # [PROVISIONAL] drive spacing along Y (12 mm body + 3 mm air)
DRIVE_LAYER_Z = 11.0           # [PROVISIONAL] drive axes at z = +-11 -> 12 mm tendon lane between the layers
DRIVE_Y = (-56.5, -71.5, -86.5)  # [DERIVED] drive axes, front to rear
DRIVE_SLOTS = {                # [PROVISIONAL] digit: (layer +1 dorsal / -1 palmar, slot 0 = front, spool side x RADIAL)
    "index": (+1, 0, +1), "ring": (+1, 1, -1), "little": (+1, 2, -1), "thumb": (-1, 0, +1), "middle": (-1, 1, +1),
}
FIREWALL_Y = (-97.0, -100.0)   # [PROVISIONAL]
END_CAP_T = 12.0               # [PROVISIONAL] y -218 .. -230
STAND_THREAD = "1/4-20 UNC"    # [PROVISIONAL] (unchanged) tapped in the aluminium stand plate; inserts in the end cap
STAND_POSE_FIRST = "hand_up"   # [PROVISIONAL] Ahaan 2026-11-23: forearm vertical, hand up, designed and tested first;
                               # the plate also takes a tilt head for the forearm-horizontal pose
STAND_BOLT_SQUARE = 30.0       # [PROVISIONAL] 4 x M4 inserts on a 30 mm square in the end face
CELL_18650 = dict(d=18.5, L=65.2, contact=4.9, mass=46.0)  # [DEFAULT] flat-top cell + spring/button contact per end

# ------------------------------------------------------------------ forearm wrist end, Phase 3 (cad/forearm_wrist_v1, 2026-11-25)
# The collar (bulkhead + the service bay's floor and side walls up to FOREARM_SPLIT_Z, y 0 .. WRIST_BAY_END) and the
# lid (the bay's top half-shell). Values the future palmar tray, drive cover, hand harness or parts list must match.
COLLAR_LOFT_Y = (0.0, WRIST_BAY_END)   # [PROVISIONAL] the collar's (and lid's) outside is ONE ruled loft between the
                               # FOREARM_STATIONS sections at these y (not through the -45 crease; < 0.1 mm from it).
                               # The tray starts from the y = WRIST_BAY_END section
WRIST_SCREW = ("M3", 10.0)     # [DEFAULT] socket-head cap screw + an M3 flat washer (7 x 0.5) under each head:
                               # 0.5 + bulkhead 5 -> 4.5 mm into the hand's 5 mm insert (its hole is 6 deep)
WRIST_WASHER = (7.0, 0.5)      # [DEFAULT] M3 flat washer (OD, thickness): head pressure <= 5 MPa up to ~147 N preload
WRIST_DOWEL_L = 10.0           # [DEFAULT] Ø3 x 10 dowel: 6 pressed into the frame (6.5 deep hole), 4 in the collar's
                               # through hole (Ø3 + CLEAR_PIN_RUNNING), 1 mm short of the bay face
WRIST_HARNESS_OPENING = (0.0, 16.0, 27.5, 6.0)   # [PROVISIONAL] (x, z, width, height): rectangular opening through
                               # the bulkhead, centred on WRIST_HARNESS_SLOT, so the hand's 12-pin plug passes through
HAND_PLUG = dict(w=25.9, t=4.5, L=6.0)   # [DEFAULT] JST PHR-12 housing: across the wires (x), thickness (z), length
                               # along the wires (y). JST's drawing: width = 11 x 2.0 + 3.9. Caliper the bought part
HAND_CONNECTOR = dict(y_plug=-9.0, y_board=-16.5, board=(37.0, 7.5, 1.6), z=(11.5, 19.0), unplug=4.0)   # [PROVISIONAL]
                               # bay-side half = a 12-pin PH header on a small perfboard standing across the bay behind
                               # the harness opening (board front face at y_board, z range, size w x h x t), screwed to two
                               # arms on the bulkhead's back face. Mated, the hand's plug runs y_plug .. y_board; `unplug`
                               # = free room in front of it to pull it off. Hand harness: plug end 9 mm behind the hand's
                               # wrist face + ~10 mm slack
# Lid: a tool-free hinged lid with a magnet catch (job R2, brief notes/briefs/2026-11-26_mechanical-release.md §5-6; the
# release, D-038). It replaces the 2 lid screws, their inserts and the collar's tabs. Fits are DEFAULT until coupon rows F/G.
LID_FRONT_GAP = 0.3            # [DEFAULT] running gap from the lid's front edge to the bulkhead's back face (the lid swings)
LID_HINGE = dict(              # pin hinge on the +X (little-finger) side; the lid swings open over to +X
    axis_xz=(33.2, 3.5),       # [PROVISIONAL] the axis, PARALLEL TO Y (not to the 4.66 deg flared wall: a wall-parallel axis
                               # drives the front edge into the bulkhead). z 3.5 = 1.5 above the split line so every barrel
                               # stays >= 0.8 high: clear of the +X joint countersink's head path (y -42, top z 0.3), the tick
                               # scale (z <= 0) and the tray tongue (top z 1.0). x 33.2: barrels <= 3.0 proud of the shell at the
                               # hinge's front, and the rear collar knuckle stays clear of the tray tongue (cad/forearm_wrist_v1)
    r=2.7,                     # [DERIVED] barrel radius = running bore 1.1 + MIN_WALL 1.6
    gap_r=0.3,                 # [DEFAULT] radial running gap from a knuckle to the other part's relief round it
    gap_u=0.45,                # [DEFAULT] gap between neighbouring knuckles along the axis; the knuckle ends are 45 deg cones
                               # (support-free in both standing prints), so the gap normal to the cone faces is 0.32
    knuckles=(("collar", -17.8, -30.45), ("lid", -30.9, -35.6), ("collar", -36.05, WRIST_BAY_END)),   # [PROVISIONAL]
                               # (part, front, back): y where each knuckle's 45 deg end cones meet the axis. The lid knuckle
                               # stays between the tick scale (y -10 .. -30) and the countersink's head path (y -39 .. -45),
                               # whose walls its relief in the collar would thin
    pin=(PIN_SMALL_D, 20.0),   # [PROVISIONAL] steel dowel Ø2 x 20 (stock ISO 8734 length) or a cut 14 G (2.0 mm) stainless
                               # spoke; pushed in from the collar's back end face (y -47), 0.3 below it
    pin_recess=0.3,            # [DEFAULT]
    snug_hole=PIN_SMALL_D,     # [DEFAULT] front collar knuckle: drill Ø2.0 (through the rear knuckle's 2.2 hole), snug: holds the
                               # pin (no glue, no drive cover needed); the pin stops on a step to a Ø1.5 push-out hole in its tip
    run_hole=PIN_SMALL_D + CLEAR_PIN_RUNNING,   # [DEFAULT] lid knuckle and rear collar knuckle: drill Ø2.2, running
    open_deg=105.0,            # [PROVISIONAL] the lid's outer face rests on a stop shelf on the rear collar knuckle: past top
                               # dead centre (~72 deg) in the horizontal pose, so it stays open
)
LID_MAGNETS = dict(            # magnet catch on the -X (thumb) side: facing pairs, axes along Z, faces at the split line
    magnet=THUMB_MAGNET,       # [DEFAULT] Ø3 x 2 N35 disc, the same part as the thumb's (one purchase); glued with CA
    ys=(-20.4, -24.7, -29.0),  # [PROVISIONAL] pair centres (y): index's tab leaves no room in front; behind, the collar boss
                               # stays >= 0.5 in front of the tray tongue (y -32)
    x_in=-0.2,                 # [PROVISIONAL] magnet centre this far outward of the inner wall face (into the wall)
    pocket_d=3.2,              # [DEFAULT] pocket dia (magnet + CA); teardrop roofs toward the print's up direction
    recess=0.15,               # [DEFAULT] each magnet's face this far below its part's split face: gap 0.3 when shut
    glue=0.05,                 # [DEFAULT] CA layer under each magnet
    floor=0.8,                 # [DEFAULT] boss floor under the pocket
    boss_r=2.4,                # [PROVISIONAL] boss radius round each pocket (0.8 wall)
    hold_pair_N=1.70,          # [DERIVED] research/calcs/magnet_pull.py at 0.3 mm (E, +-20 %); 3 pairs ~ 5.1 N
)
# The future drive cover (behind y WRIST_BAY_END, above the split) must leave the lid's back edge free to swing about
# LID_HINGE's axis: its front face at y <= WRIST_BAY_END - LID_FRONT_GAP wherever the lid's section passes as it opens
# (0 .. open_deg), or a running gap of at least LID_FRONT_GAP to the lid's back face. The hinge pin's entry (x 33.2,
# z 3.5) is in the collar's end face; the cover may cover it but the pin must not rely on it.
CSK_PAD = 1.0                  # [PROVISIONAL] the wall is this much thicker inside under every countersunk screw (the collar over
                               # the tray tongues), so 1.6+ is left under each countersink cone; the tray tongues sit this much
                               # further in
COLLAR_JOINT_SCREWS = ((-42.0, -2.7), (-35.8, -8.5))   # [PROVISIONAL] (y, z), one each side (x = +-): 4 x M3 countersunk
                               # along X through the collar's side walls (heads flush outside) into M3 inserts in the
                               # tray's tongues. Along -Y won't fit: the layout cartridge (plates to x +-29.55 over
                               # z +-17, rails z +-17..19) leaves the tray's front face no room for insert bosses.
                               # Staggered in y: two rims one above the other don't fit the flat side with 1.6 between them,
                               # under the wall top (z 2) and in front of the end face (y -47)
COLLAR_JOINT_SCREW = ("M3", 8.0)   # [DEFAULT] countersunk: collar wall 2.5 + pad 1.0 + gap 0.15 -> 4.35 into a 5 mm insert
TRAY_TONGUE = dict(y=(-32.0, WRIST_BAY_END), z=(-12.0, 1.0), t=6.0, gap=0.15)   # [PROVISIONAL] the tray's two locating
                               # tongues: they reach forward into the collar along its side walls (y range, z range,
                               # thickness, gap to the collar's CSK_PAD pad, i.e. CSK_PAD + gap in from its inner surface)
                               # and carry the joint inserts
MODE_SWITCH_XY = (-1.0, -28.0)   # [PROVISIONAL] mode switch (D-017) in the lid: (x, y) of the button; LED beside it
MODE_LED_XY = (6.0, -28.0)       # [PROVISIONAL] 3 mm bicolour LED (x, y) in the lid
MODE_SWITCH = dict(body=6.0, body_h=3.5, h=8.0, cap_d=3.5)   # [DEFAULT] sealed 6 x 6 tactile switch: body side,
                               # body height, overall height to the button top, button dia. Pick one with h >= 8 so the
                               # button stands ~1 mm proud of the lid

# ------------------------------------------------------------------ coupler v2: pull-tab pin (cad/coupler_v2, 2026-11-26)
# The mechanical release (brief notes/briefs/2026-11-26_mechanical-release.md): each coupler's Ø2 pin is longer and carries
# a printed PC pull tab on its outer end. Pulling the tab STROKE along the pin frees both tendon loops. The body keeps
# COUPLER_L x COUPLER_W and the 12 mm stack. Coupler frame (cad/coupler_v2): pin axis X, tendon line Y (+Y = hand side),
# slot open toward +Z; the tab is on the coupler's -X side ("near wall" = the tab side) and is flipped over for the
# other side. Fits are DEFAULT until coupon rows F/G (T1).
COUPLER_PULL = dict(
    pin=(PIN_SMALL_D, 6.0),        # [PROVISIONAL] steel dowel Ø2 x 6 (stock length): 4.0 through the body + 2.0 in the tab
    near_hole=PIN_SMALL_D,         # [DEFAULT] near wall (tab side): drill Ø2.0, snug: holds the pin when the tendons are slack
    far_hole=PIN_SMALL_D + CLEAR_PIN_RUNNING,   # [DEFAULT] far wall: drill Ø2.2, running fit
    tab_hole=PIN_SMALL_D + CLEAR_PIN_PRESS,     # [DEFAULT] tab bore: drill Ø2.0, pin pressed in and glued (CA)
    stroke=3.0,                    # [DERIVED] pull to free both loops: far wall 1.3 + slot 1.4 + 0.3
    tab_t=3.6,                     # [PROVISIONAL] tab thickness, centred on the pin axis (0.8 wall over the Ø2 bore, 0.65 over
                                   # its teardrop roof); within the body's 4.82 height, so it adds nothing across the tab plane
    tab_hole_d=4.5,                # [PROVISIONAL] ring hole for a fingernail, pen tip or bent paper clip (brief: >= 4.5)
    tab_rim=1.0,                   # [PROVISIONAL] ring rim (2 x 1.0 x 3.6 mm ligaments: 5.6 MPa at a 40 N pull, PC)
    tab_grip=2.0,                  # [PROVISIONAL] pin length inside the tab (the tab's boss); the boss's face is the pin's home stop
    tab_front=7.0,                 # [PROVISIONAL] tab's hand-side edge, coupler frame y: 0.5 behind the stack front (y 7.5), so
                                   # 1.0 from the bay face at the open stop
    tab_ring_xy=(-5.53, 3.75),     # [DERIVED] ring hole centre (coupler frame x, y): 0.8 wall to the bore, clear of the body
)
COUPLER_DIGITS = {                 # [PROVISIONAL] per digit: (roll in deg, tab side in the coupler frame: -1 = -X, +1 = +X,
    # ring end: +1 = the tab's ring toward the hand, -1 = toward the comb: the same tab turned over about the pin).
    # Roll = turn about the tendon line, right-hand rule about the line's hand-ward direction (~+Y): 0 = slot open toward +Z,
    # +90 = slot toward +X (little-finger side). Set by cad/coupler_v2/bay_check.py (pair, fixed-part and access checks).
    # Index and middle meet near the comb one above the other (6.2 apart), so index stays slot-up (the connector board's
    # arms sit 3.6 above its line at the front) and middle turns -30 with its tab down and out. Every ring end is toward the
    # comb except index's and thumb's: in front of the pin the tabs meet the bay-face parts (harness, clips, screw heads, arms).
    "index": (-15.0, -1, 1),       # tab toward -X (outward), tipped 15 deg down; ring toward the hand
    "middle": (-30.0, -1, -1),     # tab toward -X, tipped 30 deg down
    "thumb": (-15.0, 1, 1),        # tab toward +X (inward), tipped 15 deg up; ring toward the hand
    "ring": (135.0, -1, -1),       # slot turned down past the side; tab toward +X, tipped 45 deg up
    "little": (-15.0, -1, -1),     # tab toward -X (inward), tipped 15 deg down
}
COUPLER_RELEASE_ORDER = ("index", "ring", "middle", "little", "thumb")   # [PROVISIONAL] top ones first (bay_check.py)
# For the future drive cartridge's comb plate (its front face is WRIST_BAY_END): middle, ring and little fit their tab's ring
# toward the comb, so at full travel their tabs come 2.57 / 2.19 / 1.36 mm from the comb face (the knots of index and thumb
# stay ~4.0 away). To keep the full spare travel, give the comb plate a shallow pocket behind each of those three tabs: the
# shapes are the "<digit> tab swept" solids in cad/coupler_v2/export/bay_keepout.step (regenerate: bay_check.py --keepout).

# ------------------------------------------------------------------ battery cradle, Phase 3 (cad/battery_cradle_v1, 2026-11-25)
# Two loose 18650 cells side by side in a printed PETG cradle with plate-type spring + button contacts (D-026). Cell 1 has +
# at the rear and cell 2 has - at the rear, so the pack's + and - are both at the rear end and the front contacts are
# linked (the BMS middle tap). Contact sizes are typical listing values: CALIPER THE BOUGHT PARTS, then edit them here.
CELL_PITCH = 20.6              # [PROVISIONAL] cell centre spacing = bore Ø19.0 + a 1.6 rib (MIN_WALL); the layout model used
                               # 20.5 (1.5 rib, 0.1 under MIN_WALL)
CELL_BORE_D = 19.0             # [DEFAULT] trough width round a cell = cell Ø18.5 (CELL_18650) + 0.25 per side
CELL_L_RANGE = (64.8, 65.2)    # [DEFAULT] genuine flat-top cell length range (CELL_18650 L is the top of it)
CELL_NIPPLE = (9.0, 0.8)       # [DEFAULT] + terminal button (dia, height); its height is inside CELL_18650 L
CELL_RIBBON_GROOVE = (5.0, 0.6)  # [PROVISIONAL] pull-ribbon groove under each cell (width, depth): a 4-5 mm ribbon
CONTACT_PLATE = dict(w=14.0, h=14.0, t=0.4, tab_w=3.5, tab_l=4.0)   # [DEFAULT] flat nickel-plated plate with a solder tab
                               # hanging from its bottom edge, the same for the spring and the button type
CONTACT_SPRING = dict(d=9.0, free=8.0, solid=3.0, k=1.5)   # [DEFAULT] spring contact (- end): coil dia, free height above the
                               # plate, solid (fully pressed) height, rate N/mm. Measure free and solid height and the rate
CONTACT_BUTTON = dict(d=8.0, h=1.5)   # [DEFAULT] button contact (+ end): dome dia and height above the plate
CRADLE_Y = (-102.0, -180.0)    # [PROVISIONAL] front and rear faces in the forearm (study 10 §4: dorsal, behind the firewall)
CRADLE_FOAM = 1.5              # [DEFAULT] hatch foam between the cell tops and the hatch (forearm_layout_v0 FOAM)
CRADLE_AXIS_Z = 14.93          # [DERIVED] cell axis height: layout design shell's smallest inner half-height over y -102 .. -180
                               # (25.68 at y -102) - CRADLE_FOAM - cell radius 9.25
CRADLE_END_WALL = 5.2          # [PROVISIONAL] end wall thickness: 1.6 back wall + 2.0 wire slit + 1.6 front lip (MIN_WALL)
CRADLE_PLATE_FRONT = 3.4       # [PROVISIONAL] contact plate's cell-side face, measured from the cradle's end face (1.8 behind
                               # the lip face: the contacts are recessed)
CRADLE_LEN = CRADLE_Y[0] - CRADLE_Y[1]                             # [DERIVED] 78.0 = the layout's tray length
CONTACT_FACE_TO_FACE = CRADLE_LEN - 2 * CRADLE_PLATE_FRONT        # [DERIVED] 71.2 plate face to plate face (the layout model
                               # said 75.0 with no recess). Spring height at the longest cell = this - L 65.2 - button 1.5 = 4.5
CRADLE_BOTTOM_Z = round(CRADLE_AXIS_Z - CELL_BORE_D / 2 - CELL_RIBBON_GROOVE[1] - MIN_WALL, 2)   # [DERIVED] 3.23: underside of
                               # the cradle = the top of the future tray's two bosses (tray top is FOREARM_SPLIT_Z = 2)
CRADLE_SCREWS = ((25.5, -115.0), (-25.5, -167.0))   # [PROVISIONAL] (x, y) of the 2 vertical M3 holes in the cradle's side
                               # tabs, diagonal corners: the tray carries an M3 insert boss at each, top at CRADLE_BOTTOM_Z
CRADLE_SCREW = ("M3", 8.0)     # [DEFAULT] socket-head cap screw + M3 washer (7 x 0.5) through a 3 mm tab into a 5.5 deep insert

# ------------------------------------------------------------------ stand plate, Phase 3 (cad/stand_plate_v1, 2026-11-26)
# The 6061 aluminium plate the shop teacher machines (D-025; study 10 §9, study 11 §5; rule 19f). 2.5D: an outline and through
# holes, all cut from the tripod face. Part frame: origin at the datum corner of the tripod face, x along STAND_PLATE_W, y along
# STAND_PLATE_H, z out of the tripod face (the plate fills z = -T .. 0). The bolt pattern is STAND_BOLT_SQUARE (above); the end
# cap's M4 inserts must match it. The plate is symmetric, so its long side just lies across the forearm's width.
STAND_PLATE_W = 60.0           # [PROVISIONAL] study 10 §9: across the forearm (end face 78.2 wide: 9.1 spare each side)
STAND_PLATE_H = 50.0           # [PROVISIONAL] study 10 §9: along the forearm's thickness (end face 66.5: 8.25 spare each side)
STAND_PLATE_T = AL_STOCK_T[2]  # [DEFAULT] 6.35 = 1/4 in plate; CALIPER THE SCHOOL'S STOCK (Q13) and change AL_STOCK_T / this
STAND_PLATE_CORNER_R = 4.0     # [PROVISIONAL] outside corner radius (convex, so any size is machinable; >= CNC_MIN_INSIDE_R anyway)
STAND_EDGE_BREAK = 0.3         # [DEFAULT] 45 deg edge break all round (outline, both faces; M4 holes on the end-cap face): deburr by hand
STAND_M4_CLEAR = 4.5           # [DEFAULT] M4 clearance hole, ISO 273 "medium" series (4.3 fine, 4.8 coarse)
STAND_M4_HEAD = dict(dk=8.96, k=2.48)   # [DEFAULT] M4 flat-head (countersunk) hex-socket screw, ISO 10642 maxima (dk = 2.24 d, k = 0.62 d)
                               # CALIPER THE BOUGHT SCREWS; DIN 7991 and cheap screws can have smaller heads (about 8.0)
STAND_CSK = dict(d=9.4, angle=90.0)   # [DEFAULT] countersink on the tripod face: surface dia and included angle. 9.4 = head 8.96 + 0.44,
                               # so a max-size head sits 0.22 below the face (a smaller head sits deeper); depth (9.4 - 4.5) / 2 = 2.45
STAND_SCREW = ("M4", 12.0)     # [DEFAULT] flat-head hex-socket screw ISO 10642, overall length (head included, as sold): 6.35 plate +
                               # 5.65 into the end cap's insert. Final length is set when the end cap is designed
STAND_INSERT_L = 5.7           # [DEFAULT] assumed M4 heat-set insert length (common M4 x 5.7), top flush with the end cap's face
STAND_TAP_MAJOR = 6.35         # [DEFAULT] 1/4"-20 UNC thread major diameter (1/4 in)
STAND_TAP_DRILL = 5.105        # [DEFAULT] #7 drill = 0.201 in (study 11 §5.2 says "#7, about 5.1 mm"); through the plate
STAND_TAP_CHAMFER_D = 6.6      # [DEFAULT] 90 deg countersink on both ends of the tapped hole, to just over the thread major


def thumb_frame(stop="opposed", phi=None):
    """Thumb geometry in the hand frame at a click-stop ("lateral"/"opposed") or any swing angle phi
    (deg, 04a reference). Pure maths on the THUMB_* values above; research/calcs/thumb_kinematics.py
    checks that it agrees with the study's own model. Returns a dict of 3-tuples:
        P0       swing-pivot centre (mm)
        u        swing axis, unit vector out of the palm
        e        carrier direction, P0 -> MCP pin centre
        mcp      thumb MCP pin centre (mm)
        n        thumb bending direction at the knuckle (pad side), before the fork angle
        pin      MCP pin axis, unit vector
        open_dir direction of the open thumb's proximal link (fork angle included)
    """
    import math

    def add(*vs):
        return tuple(sum(c) for c in zip(*vs))

    def mul(k, v):
        return tuple(k * c for c in v)

    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

    def unit(v):
        L = math.sqrt(sum(c * c for c in v))
        return tuple(c / L for c in v)

    if phi is None:
        phi = {"lateral": THUMB_PHI_LATERAL, "opposed": THUMB_PHI_OPPOSED}[stop]
    a, el = math.radians(THUMB_SPLAY), math.radians(THUMB_TILT)
    u = (RADIAL * math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), -math.sin(el))
    r = add((-RADIAL, 0.0, 0.0), mul(RADIAL * u[0], u))      # toward the fingers, square to u
    r = unit(r)
    w = cross(u, r)
    if w[2] > 0:                                             # +phi turns toward the palm side
        w = mul(-1.0, w)
    f, b, s = math.radians(phi), math.radians(THUMB_CARRIER_BEND), math.radians(THUMB_PLANE_TWIST)
    m = add(mul(math.cos(f), r), mul(math.sin(f), w))
    e = add(mul(math.cos(b), u), mul(math.sin(b), m))
    k1 = add(mul(-math.sin(b), u), mul(math.cos(b), m))
    k2 = mul(RADIAL, cross(e, k1))
    n = add(mul(math.cos(s), k1), mul(math.sin(s), k2))
    c0 = math.radians(THUMB_FORK_ANGLE)
    return dict(P0=tuple(THUMB_PIVOT), u=u, e=e, mcp=add(THUMB_PIVOT, mul(THUMB_CARRIER_L, e)), n=n,
                pin=unit(mul(RADIAL, cross(e, n))), open_dir=add(mul(math.cos(c0), e), mul(math.sin(c0), n)))


def listing(tag="PROVISIONAL"):
    """Print every parameter line carrying a status tag (for reviews)."""
    import inspect
    src = inspect.getsource(inspect.getmodule(listing))
    for line in src.splitlines():
        if f"[{tag}]" in line and "=" in line and not line.strip().startswith("#"):
            print(line.strip())


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    listing(sys.argv[1] if len(sys.argv) > 1 else "PROVISIONAL")

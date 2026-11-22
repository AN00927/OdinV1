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

# ------------------------------------------------------------------ printing (replace from research/print-tolerances.md after the coupon, T1)
NOZZLE = 0.4                   # [DEFAULT] school printer unknown (Q2)
LAYER = 0.2                    # [DEFAULT]
MIN_WALL = 1.6                 # [DEFAULT] 4 perimeters at 0.4 mm
CLEAR_PIN_RUNNING = 0.20       # [DEFAULT] diametral, printed hole vs steel pin, joint turns freely (lit.: 0.15-0.25)
CLEAR_PIN_PRESS = 0.00         # [DEFAULT] diametral, pin held still (printed holes come out undersize)
CLEAR_TUBE_PRESS = 0.05        # [DEFAULT] diametral, PTFE tube held in a printed hole
LUG_SIDE_GAP = 0.20            # [DEFAULT] per side, between a knuckle lug and its fork
TENDON_HOLE_EXTRA = 0.6        # [DEFAULT] tendon hole = tendon dia + this (coupon row E)

# ------------------------------------------------------------------ bought parts (nominal until calipered, T0)
PIN_D = 3.0                    # [PROVISIONAL] steel dowel pin, finger joints (D-014)
PIN_SMALL_D = 2.0              # [PROVISIONAL] only where 3 mm doesn't fit
TENDON_D = 0.47                # [DEFAULT] PE8 braid (≈ 100 lb), 03 §4
RETURN_CORD_D = 1.0            # [DEFAULT] round elastic cord
PTFE_SMALL_OD, PTFE_SMALL_ID = 2.0, 1.0    # [DEFAULT] joint liners
PTFE_LARGE_OD, PTFE_LARGE_ID = 4.0, 2.0    # [DEFAULT] wrist sheaths
BEARING_683 = dict(d=3.0, D=7.0, B=3.0)    # [DEFAULT] 683ZZ spool/idler bearing
FSR_PAD_D = 7.6                # [DEFAULT] RP-C7.6-ST active disc
FSR_POCKET_D = 8.2             # [DERIVED] pad + 0.6
FSR_POCKET_DEPTH = 0.4         # [DEFAULT] sensor 0.3 thick + adhesive
N20 = dict(                    # [DEFAULT] generic GA12-N20 with Hall encoder; caliper on arrival (U9)
    body_w=12.0, body_h=10.0, gearbox_len=9.0, motor_len=15.0, encoder_len=8.0,
    shaft_d=3.0, shaft_flat=2.5, shaft_len=10.0, face_screw="M1.6", face_screw_pitch=9.0,
)
SPOOL_R_OPTIONS = (3.0, 3.5)   # [PROVISIONAL] radius at the tendon centreline, 01 (A: 1:150 / B: 1:250)

# ------------------------------------------------------------------ finger (one design ×4, D-014)
# Lengths are measured along the straight finger from the MCP pin axis.
FINGER_L_PROX = 25.4           # [PROVISIONAL] MCP axis -> PIP axis (≈ ref segment + joint)
FINGER_L_MID = 21.6            # [PROVISIONAL] PIP axis -> (fixed) DIP crease  (= REF_SEGMENT)
FINGER_L_TIP = 21.6            # [PROVISIONAL] DIP crease -> fingertip end, incl. the rounded tip
FINGER_DIP_FIXED = 20.0        # [PROVISIONAL] fixed tip curl (commercial hands ≈ 20°; lit. file §3)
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

# ------------------------------------------------------------------ thumb (D-015; kinematic check in Phase 2)
THUMB_L_PROX = 30.0            # [PROVISIONAL] CMC-pivot-side joint (MCP) -> IP axis
THUMB_L_DIST = 28.0            # [PROVISIONAL] IP axis -> tip
THUMB_W = 15.2                 # [PROVISIONAL] same section as the fingers so it reuses the knuckle design; "slightly smaller" (Ahaan) = shorter
THUMB_ROM_MCP = (0.0, 60.0)    # [PROVISIONAL]
THUMB_ROM_IP = (0.0, 80.0)     # [PROVISIONAL]
THUMB_DETENTS = ("lateral", "opposed")  # [PROVISIONAL] angles come from the kinematic check

# ------------------------------------------------------------------ forearm and wrist (D-013)
FOREARM_LENGTH = 260.0         # [PROVISIONAL] wrist plane -> elbow end
WRIST_OUTER_W = 62.5           # [PROVISIONAL] = ref
WRIST_OUTER_T = 43.3           # [PROVISIONAL] = ref
SHELL_WALL = 2.5               # [PROVISIONAL]
STAND_THREAD = "1/4-20 UNC"    # [PROVISIONAL] camera-tripod thread at the elbow end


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

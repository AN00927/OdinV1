"""Builds the "find the mistakes" pseudocode exercise for the team's first Odin hand, in two files:

    docs/Odin_Old_Model_Pseudocode_Exercise.docx    for the team (2 pages maximum, no hints)
    docs/Odin_Old_Model_Pseudocode_Answer_Key.docx  for Ahaan to keep or share (every planted mistake explained)

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_old_model_pseudocode.py

The pseudocode is written ONCE, below, as a list of lines. Each line can carry the number of a planted mistake
(its tag), and the answer key reads the line numbers from that list. So if you edit, add or remove a line, the
line numbers in the key follow on their own. Edit the text HERE, not in the .docx files.

What the first Odin hand is (from the team's first model and the original hardware spec and pseudocode in
Inputs/): muscle (EMG) sensors on the forearm, one small motor per finger pulling a tendon, an encoder on each
motor, a pressure sensor in each fingertip, a thumb that turns to face the fingers, a wrist motor, a vibration
motor, a battery, and a mode switch (General Use or Fine Dexterity).
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from docx.enum.section import WD_ORIENT  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

from docx_helpers import (ACCENT, bullets, glossary, heading, new_document, para, plain_terms,  # noqa: E402
                          save, table)

EXERCISE_PATH = os.path.join(ROOT, "docs", "Odin_Old_Model_Pseudocode_Exercise.docx")
KEY_PATH = os.path.join(ROOT, "docs", "Odin_Old_Model_Pseudocode_Answer_Key.docx")

# ------------------------------------------------------------------ the pseudocode (one list, used by both files)
# ("fn", name)                      a function heading (not numbered)
# ("ln", depth, text, tags, label)  a numbered line; tags = planted mistake numbers; label = name for the key text
LISTING = []


def F(name):
    LISTING.append(("fn", name))


def L(depth, text, tags=(), label=None):
    LISTING.append(("ln", depth, text, tuple(tags), label))


F("MAIN LOOP")
L(0, "Start Up Hand")
L(0, "REPEAT every 10 milliseconds, forever")
L(1, "Read Muscle Signals")
L(1, "Read Fingertip Sensors")
L(1, "Check Battery")
L(1, "Check Motor Temperature", [10], "temp_call")
L(1, "Check Mode Switch")
L(1, "Choose Grip")
L(1, "Move Wrist")
L(1, "Check Idle Time")
L(1, "Give Vibration Feedback")

F("Start Up Hand")
L(0, "Turn on the motor drivers")
L(0, "Move every finger to its open position", [1], "open_move")
L(0, "Find Home Position for every finger and the wrist", [1], "home_call")
L(0, "Calibrate Muscle Sensors")
L(0, "Set the mode to General Use (force limit 6 newtons)", [12], "u_start")

F("Find Home Position")
L(0, "FOR EACH finger")
L(1, "Close the finger slowly")
L(1, "REPEAT until the finger stops moving (it has reached its fully closed stop)", [2], "home_repeat")
L(2, "keep closing", [2], "home_keep")
L(1, "Remember this position as \"fully closed\"")
L(1, "Set \"open\" = \"fully closed\" minus the finger's travel")
L(1, "Move the finger to \"open\"")
L(0, "REPEAT turning the wrist slowly until its home sensor sees the magnet", [2], "wrist_repeat")
L(0, "Call this wrist position zero degrees")

F("Calibrate Muscle Sensors")
L(0, "Ask the user to relax, and record each sensor's resting level")
L(0, "FOR EACH of the four muscle sensors")
L(1, "Ask the user to squeeze that muscle firmly")
L(1, "Record the strongest reading as that sensor's \"strong level\"")
L(0, "Save the levels to memory")

F("Read Muscle Signals")
L(0, "FOR EACH of the four muscle sensors")
L(1, "Read the sensor and subtract its resting level")
L(1, "Average the last few readings")
L(1, "Strength = average divided by the strong level (0 = relaxed, 1 = firm squeeze)")
L(1, "IF the strength is under 10 percent, set it to 0")
L(0, "Hand Command = closing-muscle strength minus opening-muscle strength")
L(1, "(above 0 means close the hand, below 0 means open it)")
L(0, "Wrist Command = rotate-in strength minus rotate-out strength")

F("Read Fingertip Sensors")
L(0, "FOR EACH finger")
L(1, "Read the fingertip pressure sensor and convert it to grams of force", [12], "u_grams")
L(1, "IF the force is above the touch level")
L(2, "IF the finger was not already TOUCHING")
L(3, "Click Wanted = YES")
L(2, "Mark the finger as TOUCHING")
L(1, "OTHERWISE")
L(2, "Mark the finger as NOT TOUCHING")

F("Check Battery")
L(0, "Measure the battery voltage")
L(0, "IF the voltage is below the low-battery level")
L(1, "Battery Low = YES", [5], "batt_set")

F("Check Mode Switch")
L(0, "IF the mode switch is pressed", [4], "sw_if")
L(1, "IF the hand is in General Use Mode")
L(2, "Set the mode to Fine Dexterity (force limit 2 newtons, fingers move faster)", [12], "u_fine")
L(1, "OTHERWISE")
L(2, "Set the mode to General Use (force limit 6 newtons, fingers move steadily)", [12], "u_gen")

F("Choose Grip")
L(0, "IF the hand is in General Use Mode")
L(1, "Power Grip")
L(0, "OTHERWISE")
L(1, "Pinch Grip")

F("Power Grip")
L(0, "IF Hand Command is above 0")
L(1, "Drive all five finger motors closed at the speed of Hand Command", [7], "power_drive")

F("Pinch Grip")
L(0, "Curl the middle, ring and little fingers out of the way", [11], "pinch_curl")
L(0, "IF Hand Command is above 0")
L(1, "Close One Finger: the index finger", [11], "pinch_index")

F("Close One Finger")
L(0, "IF this finger's force is less than the force limit", [3], "cmp")
L(1, "Stop its motor")
L(0, "OTHERWISE")
L(1, "Drive its motor closed at the speed of Hand Command")

F("Release Grip")
L(0, "IF Hand Command is below 0", [9], "rel_if")
L(1, "Drive all five finger motors open at the speed of Hand Command")
L(1, "Stop each finger when it reaches its \"open\" position")

F("Move Wrist")
L(0, "IF the hand is in General Use Mode")
L(1, "Turn the wrist at a speed set by Wrist Command, but never past 90 degrees either way")
L(0, "OTHERWISE")
L(1, "Hold the wrist still")

F("Check Idle Time")
L(0, "Add 10 milliseconds to the Idle Timer", [8], "idle_add")
L(0, "IF the Idle Timer is longer than 15 minutes")
L(1, "Stop every motor, save the settings, and turn the power off")

F("Give Vibration Feedback")
L(0, "IF Click Wanted is YES")
L(1, "Turn the vibration motor on")
L(1, "WAIT 1 second", [6], "wait")
L(1, "Turn the vibration motor off")
L(1, "Click Wanted = NO")

# ------------------------------------------------------------------ numbering and look-ups
NUM = {}            # label -> line number
BY_TAG = {}         # mistake number -> [(function, line number, text), ...]
_n = 0
_fn = None
for item in LISTING:
    if item[0] == "fn":
        _fn = item[1]
        continue
    _n += 1
    _, depth, text, tags, label = item
    if label:
        NUM[label] = _n
    for t in tags:
        BY_TAG.setdefault(t, []).append((_fn, _n, text))
LAST_LINE = _n
FUNCTION_NAMES = [i[1] for i in LISTING if i[0] == "fn"]

MAX_CHARS = 96      # longest numbered line (gutter + indent + text) so nothing wraps in the monospace block
for item in LISTING:
    if item[0] == "ln":
        assert 5 + 4 * item[1] + len(item[2]) <= MAX_CHARS, ("line too long for the page", item[2])


def _spans(numbers):
    """[13, 14, 20] -> '13-14, 20'"""
    out, start, prev = [], None, None
    for n in sorted(numbers):
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append((start, prev))
            start = prev = n
    out.append((start, prev))
    return ", ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in out)


def where(tag):
    """'Find Home Position, lines 19-20, 24' built from the tagged lines."""
    groups = {}
    for fn, n, _ in BY_TAG[tag]:
        groups.setdefault(fn, []).append(n)
    parts = []
    for fn, nums in groups.items():
        word = "line" if len(nums) == 1 else "lines"
        parts.append(f"**{fn}**, {word} {_spans(nums)}")
    return "; ".join(parts)


# ------------------------------------------------------------------ the answer key content
# Plain language. {name} fills in a line number from the listing. Pointers are to the team's current design:
# Document 3 (docs/Odin_Pro_V1_Complete_Pseudocode.docx) and firmware/odin_hand/src/.
MISTAKES = [
    dict(n=1, level="Medium",
         kind="Steps in the wrong order",
         wrong="Start Up Hand tells every finger to move to \"open\" (line {open_move}) before it has found home "
               "(line {home_call}). The program only learns where \"open\" is while it is homing: it closes each "
               "finger to the stop, then works out \"open\" from that.",
         why="Before homing, the hand has no idea where the fingers are, so \"open\" means nothing. Motors can drive "
             "a finger hard into its end stop, or unwind the cord past open so the tendon goes slack and can jump "
             "off the spool.",
         fix="Home first, then move to open. Find Home Position already ends by moving each finger to \"open\", so "
             "the early line can simply go. Current design: Document 3, \"STARTUP, CALIBRATION & HOMING\" "
             "(homing before anything else moves; a finger is never unwound past open). Code: `homing.cpp`."),
    dict(n=2, level="Medium",
         kind="Missing safety stop (no timeout, no current limit)",
         wrong="The homing REPEAT (lines {home_repeat}-{home_keep}) has no time limit and no motor-current limit. "
               "If the tendon is broken, the encoder is dead or the stop is never reached, the loop never ends. "
               "The wrist search (line {wrist_repeat}) has the same problem if the magnet is missing.",
         why="The program sits in one loop for ever with the motor running: the motor and gearbox overheat or "
             "strip, a tight tendon can tear out of its anchor, and the whole hand looks frozen.",
         fix="Close slowly at low voltage, stop when the current rises and the count stops changing, and give up "
             "after a time limit with a fault (\"broken tendon or encoder\"). Current design: Document 3, "
             "\"to home a finger\". Code: `home_digit()`, `HOME_TIMEOUT_MS` (8 s) and `HOME_VOLT_V` in `config.h`."),
    dict(n=3, level="Easy",
         kind="Comparison the wrong way round",
         wrong="Line {cmp} stops the motor when the force is LESS than the limit. A finger that is not touching "
               "anything reads about zero, which is below the limit, so the motor stops before it ever moves. "
               "(And a finger squeezing past the limit would not stop.)",
         why="The fingers never close, or in a hand that did move they would squeeze harder and harder past the "
             "safe force (6 N General, 2 N Fine), which can hurt the user or crush what is being held.",
         fix="Stop or ease off when the force is at or above the limit; otherwise keep closing. Current design: "
             "Document 3, \"FINGER GRIP CONTROL\" (\"if the fingertip is at the force limit, ease off slightly\"). "
             "Code: `digit_control()` in `force.cpp`."),
    dict(n=4, level="Easy",
         kind="Mode switch flips on every loop (no debounce)",
         wrong="Line {sw_if} acts on \"the switch is pressed\", not on \"the switch was just pressed\". The loop runs "
               "every 10 ms, so a normal 0.3 s press is about 30 passes and the mode flips about 30 times. "
               "Contact bounce (a switch flickers for a few ms) does the same thing.",
         why="The mode you end up in is random. Each flip also changes the force limit and locks or frees the "
             "wrist, possibly while the hand is holding something.",
         fix="Act once per press (when the switch is released, or the first time it goes down), and ignore changes "
             "shorter than about 20 ms (debounce). Current design: Document 3, \"to check the mode switch\" "
             "(steady for 20 ms; a tap is 0.15 to 0.8 s). Code: `take_switch_event()` in `sensors.cpp`, "
             "`SW_DEBOUNCE_MS`."),
    dict(n=5, level="Subtle",
         kind="Check whose result is never used",
         wrong="Line {batt_set} sets Battery Low = YES, but nothing in the program ever reads Battery Low, and "
               "nothing sets it back to NO.",
         why="The hand carries on at full power until the battery sags. Then the motors stall or the controller "
             "resets (a brownout) in the middle of a grip: the object drops, the hand freezes, or a memory save is "
             "cut off half-way.",
         fix="Use the flag: warn the user, stop starting new grips, let go, then shut down safely. Current design: "
             "Document 3, \"POWER, BATTERY & SAFE SHUTDOWN\" (warning, cut-off and collapse levels). Code: "
             "`safety_update()` in `safety.cpp`; `BATT_WARN_V`, `BATT_CUT_V`."),
    dict(n=6, level="Easy",
         kind="Blocking wait freezes the sensors",
         wrong="Line {wait} (WAIT 1 second) stops the whole program for that second. The main loop is meant to run "
               "every 10 ms.",
         why="For 1 s nothing reads the muscles, checks fingertip force, watches the switch or the battery. The "
             "motors keep running on their last command, so a closing finger keeps squeezing, and the user cannot "
             "open the hand. It happens at every touch.",
         fix="Never wait inside the loop. Switch the buzz on, note the time it should end, and check the clock on "
             "each pass (or keep a queue of buzzes). Current design: Document 3, \"if a buzz is waiting and the "
             "vibration driver is free, play the next buzz\". Code: `haptics_update()` in `haptics.cpp`."),
    dict(n=7, level="Medium",
         kind="Grip that ignores sensor feedback",
         wrong="Line {power_drive} drives all five motors closed straight from the muscle command. It never looks "
               "at the fingertip sensors, the force limit or the motor current. Close One Finger does that check, "
               "but Power Grip does not use it.",
         why="The hand squeezes until the fingers are fully closed or the motors stall, so it crushes soft objects "
             "(or the user's other hand) and the stalled motors draw a large current. The General force limit "
             "(6 N) then means nothing.",
         fix="Each finger moves freely until it touches something, then grips with a limited current up to the "
             "force limit, then holds at a lower current. Current design: Document 3 finger states (moving freely, "
             "gripping, holding). Code: `digit_control()` in `force.cpp`."),
    dict(n=8, level="Subtle",
         kind="Value that is never reset",
         wrong="Line {idle_add} only ever adds to the Idle Timer. No line sets it back to 0 when the user flexes a "
               "muscle, presses the switch or is holding something.",
         why="The hand switches itself off 15 minutes after start-up however busy the user is, perhaps while "
             "carrying a cup.",
         fix="Set the timer to 0 whenever any muscle is active, the switch is pressed or an object is held. "
             "Current design: Document 3, \"every control cycle, for the idle timer\". Code: `idle_since` in "
             "`safety.cpp`."),
    dict(n=9, level="Medium",
         kind="Function defined but never called",
         wrong="Release Grip (it starts at line {rel_if}) is never called. Choose Grip only calls Power Grip or Pinch Grip, "
               "and both only act when Hand Command is above 0.",
         why="Once the hand closes, nothing ever opens it. The user cannot let go of a hot cup or drop something "
             "that is hurting them, which is a safety problem.",
         fix="Call Release Grip from Choose Grip in both modes, and check it first so that opening wins over "
             "closing. Current design: Document 3 (\"if the user is opening, go back to moving freely\"). Code: "
             "`digit_control()` in `force.cpp`."),
    dict(n=10, level="Easy",
         kind="Function called but never defined",
         wrong="Check Motor Temperature (line {temp_call}) is called every loop, but no function with that name is "
               "written anywhere.",
         why="In real code the program would not build. In a design it means there is no protection against "
             "overheating: a motor that stalls or holds a grip for a long time heats up inside a small hand "
             "with a battery nearby.",
         fix="Write it: read a temperature sensor (or estimate from how long the motor has worked hard), lower "
             "the strength to the holding level when warm, and go to the fault state when hot. Current design: "
             "Document 3 (\"if the motor has been working hard for too long, lower its strength to the holding "
             "limit\"). Code: `TEMP_MOTOR_LIMIT_C`, `safety_update()`."),
    dict(n=11, level="Medium",
         kind="Missing thumb step",
         wrong="A pinch is the thumb against the index finger. Pinch Grip curls three fingers (line {pinch_curl}) "
               "and closes the index (line {pinch_index}) but nothing turns the thumb to face the fingers or "
               "closes it. (Power Grip does drive the thumb.)",
         why="The index finger closes against nothing, so the hand cannot pinch anything. That is the whole point "
             "of Fine Dexterity Mode (typing, buttons, small objects).",
         fix="Add steps that turn the thumb to face the fingers (opposed) and close the thumb and index finger "
             "together with Close One Finger. Current design: Document 3, \"grip pattern resting poses\" and the "
             "thumb position. Code: `digit_roles()`, `thumb_commit()` in `modes.cpp`."),
    dict(n=12, level="Subtle",
         kind="Mixed-up units",
         wrong="Fingertip force is converted to grams (line {u_grams}) but the limits are in newtons (lines "
               "{u_start}, {u_fine} and {u_gen}), and Close One Finger (line {cmp}) compares the two as if they "
               "were the same. 1 N is about 102 g, so a reading of \"6\" in grams is only about 0.06 N.",
         why="Once mistake 3 is fixed, the hand thinks it has hit the limit at a feather-light touch (6 g in "
             "General Mode, 2 g in Fine Mode) and stops squeezing, so it cannot hold anything. Mixed up the other "
             "way, it would crush.",
         fix="Use one unit everywhere. Convert the sensor reading to newtons with each finger's calibration table. "
             "Current design: Document 3, \"convert the reading to newtons using that finger's calibration "
             "table\". Code: `FORCE_LIMIT_GENERAL_N` and `FORCE_LIMIT_FINE_N` in `config.h` (the name carries "
             "the unit)."),
]

DISCUSS = [
    "**What do the motors do when the command is 0?** Power Grip and Pinch Grip only handle \"above 0\". No line "
    "says \"stop\", and many motor drivers keep running on the last command. Related question: what holds an "
    "object once the user relaxes? A motor with a gearbox that cannot be pushed backwards, or a lower \"holding\" "
    "current, would. (Document 3 has a holding state.)",
    "**Changing mode while holding something.** Fine Dexterity has a lower force limit, so switching in the middle "
    "of a grip could make the object slip out. Document 3 waits until the hand is open and blinks an amber light "
    "to say \"switch pending\".",
    "**Muscle signal quality.** A single \"under 10 percent\" cut-off will flicker on and off when a signal "
    "hovers near it (Document 3 turns on at 10 percent and off at 7). If the closing and opening muscles are "
    "squeezed together, Hand Command cancels to about 0 here; Document 3 treats that as a deliberate "
    "\"co-contraction\" and ignores it.",
    "**The buzz shakes the muscle sensors.** The vibration motor can put false signals into the muscle readings "
    "while it runs. Document 3 reuses the last readings until the buzz ends.",
    "**Calibration is saved but never loaded.** Calibrate Muscle Sensors saves the levels, yet Start Up always runs "
    "it again. Is that what we want, or should a saved calibration be reused unless the user asks for a new one?",
    "**Fine Dexterity Mode never uses Wrist Command.** The wrist is locked, so the second pair of muscles does "
    "nothing. What could they control instead (the thumb is the obvious candidate)?",
    "**No fault state and no watchdog.** If a sensor or motor fails, or the program freezes, there is nowhere to "
    "go and the motors keep their last command. Document 3 has a fault state and a 100 ms watchdog (a timer "
    "that restarts the controller if the program stops checking in).",
    "**Does homing know the difference between \"reached the stop\" and \"has not started moving yet\"?** At the "
    "very first check the finger has not moved, so \"stops moving\" could be true straight away. Document 3 "
    "looks for the motor current rising as well as the finger stopping.",
    "**Timing.** \"Every 10 milliseconds\" only works if every step finishes in under 10 ms, and the idle timer "
    "adds 10 ms per pass on that assumption. Reading the real clock is safer.",
]

GLOSSARY = [
    ("Pseudocode", "Plain-English steps that describe what a program does, without real code."),
    ("Muscle sensor (EMG)", "A sensor on the skin that measures the tiny electrical signal a muscle makes when it tightens."),
    ("Tendon", "The thin cord that a motor pulls to close a finger."),
    ("Encoder", "A sensor on a motor that counts how far it has turned, so the program knows where a finger is."),
    ("Homing", "Finding a known starting position (here, the fully closed stop) so every later position can be worked out from it."),
    ("Stall", "A motor pushing hard but not turning. It draws a lot of current and heats up quickly."),
    ("Debounce", "Ignoring the tiny rapid flickers a switch makes when pressed, so one press counts as one press."),
    ("Blocking wait", "A WAIT inside the main loop. Nothing else runs until it ends."),
    ("Brownout", "The battery voltage dips so low under load that the controller resets."),
    ("Newton (N)", "The unit of force. 1 N is about the weight of a small apple, or about 102 g of weight."),
]


# ------------------------------------------------------------------ drawing the listing (monospace block)
CODE_FONT = "Consolas"
CODE_FILL = "F2F5F9"
HEAD_FILL = "DCE6F2"
MARK_FILL = "FFE3E0"
GREY = RGBColor(0x80, 0x80, 0x80)
RED = RGBColor(0xB0, 0x1E, 0x1E)


def _shade_paragraph(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def _code_run(p, text, size, bold=False, color=None):
    r = p.add_run(text)
    r.font.name = CODE_FONT
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), CODE_FONT)
    r.font.size = Pt(size)
    r.bold = bold
    if color is not None:
        r.font.color.rgb = color
    return r


def draw_listing(doc, size=9.0, spacing=10.6, marks=False):
    """The pseudocode as shaded monospace paragraphs, line numbers in a grey gutter.

    marks=True (answer key only) tints each planted-mistake line and adds its number at the end."""
    n = 0
    first = True
    for idx, item in enumerate(LISTING):
        p = doc.add_paragraph()
        # keep each function on one page: every line stays with the next, except the last line of the function
        if idx + 1 < len(LISTING) and LISTING[idx + 1][0] == "ln":
            p.paragraph_format.keep_with_next = True
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.line_spacing = Pt(spacing)
        if item[0] == "fn":
            pf.space_before = Pt(0 if first else 6)
            pf.keep_with_next = True
            _shade_paragraph(p, HEAD_FILL)
            _code_run(p, "     " + item[1], size, bold=True, color=ACCENT)
            first = False
            continue
        n += 1
        _, depth, text, tags, _label = item
        pf.space_before = Pt(0)
        marked = marks and tags
        _shade_paragraph(p, MARK_FILL if marked else CODE_FILL)
        _code_run(p, f"{n:>3}  ", size, color=GREY)
        _code_run(p, "    " * depth + text, size)
        if marked:
            _code_run(p, "   <-- mistake " + ", ".join(str(t) for t in tags), size, bold=True, color=RED)
    return n


# ------------------------------------------------------------------ the exercise (2 pages maximum)
def build_exercise():
    doc = new_document("Find the Mistakes: Pseudocode for the First Odin Hand")
    for s in doc.sections:
        s.left_margin = s.right_margin = Inches(0.75)
        s.top_margin = s.bottom_margin = Inches(0.65)
    doc.paragraphs[0].runs[0].font.size = Pt(19)
    doc.paragraphs[0].paragraph_format.space_after = Pt(3)
    doc.core_properties.title = "Find the Mistakes: Pseudocode for the First Odin Hand"
    doc.core_properties.author = "Odin Pro V1 team"

    para(doc,
         "This is **pseudocode** (plain-English steps, not real code) for the first Odin hand: the cone-shaped "
         "forearm, two-plate palm and capsule-shaped fingers in the team's first model. That hand reads four muscle "
         "sensors on the forearm. Each of its five fingers is closed by a small motor that pulls a thin cord (a "
         "tendon), and an encoder on each motor counts its turns so the program knows how far the finger has "
         "closed. Each fingertip has a pressure sensor, the thumb can turn to face the fingers, a motor turns the "
         "wrist, a vibration motor gives feedback, and a battery powers everything. A switch on the hand changes "
         "between two modes: **General Use** (strong, steady grip, wrist free) and **Fine Dexterity** (gentler, "
         "faster fingers, wrist locked). "
         "**This pseudocode has mistakes in it, on purpose.** Read it as if you were about to run it on the real "
         "hand. Find what is wrong and, for each mistake, write down the line number, what is wrong, why it would "
         "matter on a real hand, and how you would fix it.",
         size=10)

    draw_listing(doc)
    save(doc, EXERCISE_PATH)
    return EXERCISE_PATH


# ------------------------------------------------------------------ the answer key
def build_key():
    doc = new_document("Answer Key: Find the Mistakes in the First Odin Hand's Pseudocode",
                       meta_line="For Ahaan to keep or share. Goes with Odin_Old_Model_Pseudocode_Exercise.docx. "
                                 "Line numbers match the listing in the exercise.")
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    sec.left_margin = sec.right_margin = Inches(0.7)
    sec.top_margin = sec.bottom_margin = Inches(0.7)
    doc.paragraphs[0].runs[0].font.size = Pt(19)
    doc.core_properties.title = "Answer Key: Find the Mistakes in the First Odin Hand's Pseudocode"
    doc.core_properties.author = "Odin Pro V1 team"

    plain_terms(doc,
                f"The exercise listing has {len(MISTAKES)} planted mistakes across {LAST_LINE} numbered lines. "
                "Four are easy to see (3, 4, 6, 10), five need some thought about how the hand works "
                "(1, 2, 7, 9, 11), and three only show up when you read two functions side by side (5, 8, 12). "
                "A good way to run it: give the team 15 to 20 minutes on the exercise, ask for line number plus "
                "\"what is wrong\" plus \"why it matters\", then go through this table. Each fix points to where the "
                "team's current design already handles the problem (Document 3 is the complete pseudocode, "
                "`docs/Odin_Pro_V1_Complete_Pseudocode.docx`; the code is `firmware/odin_hand/src/`).")

    heading(doc, "The planted mistakes", 2)
    rows = []
    for m in MISTAKES:
        fmt = {k: v for k, v in NUM.items()}
        rows.append([
            str(m["n"]),
            where(m["n"]) + f"\n({m['level']})",
            f"**{m['kind']}.** " + m["wrong"].format(**fmt),
            m["why"],
            m["fix"],
        ])
    table(doc, ["#", "Where", "What is wrong", "Why it matters on a real hand", "How to fix it"], rows,
          widths_in=[0.3, 1.4, 2.7, 2.6, 2.6], font_size=9)

    heading(doc, "Also worth discussing (not strictly mistakes)", 2)
    para(doc, "These are weaknesses or open questions in the pseudocode rather than errors. They make good "
              "follow-up questions once the main list has been found.", size=10)
    bullets(doc, DISCUSS)

    heading(doc, "Words used in this key", 2)
    glossary(doc, GLOSSARY)

    heading(doc, "The exercise listing with the mistakes marked", 2)
    para(doc, "Shaded lines are the lines the mistakes are tied to. Mistake 1 is about the order of two lines, "
              "mistake 9 is about a function nothing calls, and mistake 12 is spread over several lines. Mistake 3 "
              "and mistake 12 also work together: only the comparison in Close One Finger shows that the limit "
              "and the reading are in different units.", size=10)
    draw_listing(doc, marks=True)

    save(doc, KEY_PATH)
    return KEY_PATH


if __name__ == "__main__":
    assert [m["n"] for m in MISTAKES] == sorted(BY_TAG), "every planted mistake needs at least one tagged line"
    print("lines:", LAST_LINE, "functions:", len(FUNCTION_NAMES), "mistakes:", len(MISTAKES))
    print(build_exercise())
    print(build_key())

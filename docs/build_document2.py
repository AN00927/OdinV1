"""Builds Document 2, the control pseudocode with its rationale for the Odin Pro V1 hand:

    docs/Odin_Pro_V1_Control_Pseudocode_Rationale.docx

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_document2.py

Edit the text HERE, not in the .docx. Every number comes from docs/build_document3.py (the pin map and the constants
table), which is imported below, so Document 2 and Document 3 cannot disagree. Document 3 is the complete pseudocode.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_document3 as D3  # noqa: E402  (also puts tools/ and params/ on the path)
from build_document3 import CONST, CONSTS, PINS, MM_PER_COUNT, SLIP_COUNTS, TRAVEL_COUNTS, cv  # noqa: E402
from docx_helpers import (bullets, decision_box, glossary, heading, new_document, numbered, para,  # noqa: E402
                          plain_terms, save, table, unsure_box)

ROOT = D3.ROOT
OUT = os.path.join(ROOT, "docs", "Odin_Pro_V1_Control_Pseudocode_Rationale.docx")

# numbers used in the text, worked out here once
VB = 7.4                                     # a typical pack voltage in the worked examples
R = float(CONST["R_WINDING_OHM"]["value"])   # 9.0 ohm
GRIP_G = float(CONST["GRIP_I_GENERAL_A"]["value"])
HOLD_G = float(CONST["HOLD_I_GENERAL_A"]["value"])
STALL_A = float(CONST["STALL_CURRENT_A"]["value"])
SPV = float(CONST["SPEED_PER_VOLT"]["value"])
HOME_V = float(CONST["HOME_VOLT_V"]["value"])
HOME_OPEN_V = float(CONST["HOME_OPEN_VOLT_V"]["value"])
CREEP = D3.CREEP_LIMIT_MM
assert abs(GRIP_G / STALL_A - 0.537) < 0.01
T_A, T_B = D3.TRAVEL_COUNTS["A"], D3.TRAVEL_COUNTS["B"]
TIME_CLOSE_6V = {k: D3.TRAVEL_COUNTS[k] / (SPV * 6.0) for k in "AB"}                  # seconds at 6 V, no load
HOME_TIME = {k: D3.TRAVEL_COUNTS[k] / (SPV * HOME_V) + D3.TRAVEL_COUNTS[k] / (SPV * HOME_OPEN_V) for k in "AB"}


def vt(doc, rows):
    """Value table: (constant name, why this value). Value and status are read from the constants table."""
    out = []
    for name, why in rows:
        c = CONST[name]
        out.append([name, cv(name), why, c["how"]])
    table(doc, ["Setting", "Value", "Why this value", "Status"], out, widths_in=[1.45, 0.85, 2.9, 1.5], font_size=8.5)


def sec(doc, n, title, plain):
    heading(doc, f"{n}  {title}", 1)
    plain_terms(doc, plain)


GLOSSARY2 = [
    ("Firmware", "The program stored on the microcontroller that runs the hand."),
    ("Pseudocode", "A plain-English outline of a program's logic, using 'if', 'otherwise', 'for each' and indentation, but no real programming-language rules. Document 3 has the complete listing."),
    ("Microcontroller (ESP32-S3)", "The small computer board that runs the firmware. It has two processor cores, which can each run their own task."),
    ("Digit", "A finger or the thumb. Digit 0 is the thumb, 1 index, 2 middle, 3 ring, 4 little."),
    ("EMG, muscle site", "EMG is the small electrical signal a muscle makes when it tightens. A site is one spot on the forearm where a sensor reads one muscle group. The hand uses two: the flexors (closing) and the extensors (opening)."),
    ("Envelope", "A smoothed 'how hard is the muscle working' signal. The sensor board makes it, so the program only has to read it."),
    ("Effort", "The muscle signal scaled from 0 (at rest) to 1 (the user's own calibrated strong contraction)."),
    ("Calibration", "Measuring the user's resting and contracting levels, so the hand can scale its response to that person on that day."),
    ("Threshold, hysteresis", "A threshold is the level a signal must pass to count. Hysteresis uses a higher turn-on level than turn-off level, so the output does not flicker."),
    ("Co-contraction", "Tightening the closing and opening muscles at the same time."),
    ("Moving average", "The average of the most recent readings. A longer window is smoother but slower."),
    ("Latency", "The delay between the user's muscle starting to work and the hand starting to move."),
    ("State, state machine", "A state is what the hand (or one digit) is doing right now, such as 'gripping'. A state machine is the set of rules for moving from one state to the next."),
    ("Mode", "General mode closes the whole hand together. Fine mode uses a pattern (pinch, tripod, key, point) for small tasks."),
    ("Debounce", "Ignoring the tiny flickers a switch makes when it is pressed, so one press counts once."),
    ("Tendon, spool, coupler", "The tendon is the braided line that pulls a digit closed. A motor winds it onto a spool. The coupler joins the hand's tendon to the drive's tendon in the wrist bay."),
    ("Encoder, count", "A sensor on each motor that sends pulses as it turns. Each pulse counted is one 'count'. At the spool, one count is about 0.003 mm of tendon (spool B) or 0.0045 mm (spool A)."),
    ("Homing", "The start-up routine that finds each digit's closed and open positions."),
    ("Creep", "The slow lengthening of a tendon with use. It makes the open position drift. The wrist bay has a limited spare length for it."),
    ("PWM, duty", "Switching a motor on and off very fast. The fraction of time on is the duty, and it sets the average voltage. Duty 0.5 on 7.4 V is 3.7 V on average."),
    ("Stall", "A motor that is driven but cannot turn. A long stall can overheat the motor or damage its gears."),
    ("Brake, coast", "Two ways to stop driving a motor. Brake joins its wires so it resists turning. Coast leaves them free so it turns easily."),
    ("Back-drive", "The load turning the motor backwards. A gearbox that 'resists back-driving' holds its position without power."),
    ("Contact", "A digit touching something. The program finds it from the fingertip pad, the motor current, or the digit slowing down."),
    ("FSR (pad)", "Force-sensing resistor: a thin pad in each fingertip whose resistance falls when it is pressed. It tells 'touching, light, firm', not exact newtons."),
    ("Hall switch", "A small sensor that switches when a magnet is near. The thumb base has one that tells whether the thumb is at the opposed stop."),
    ("Opposed, lateral (thumb)", "Opposed: the thumb faces the fingertips, as for a pinch. Lateral: the thumb lies along the side of the index finger, as for holding a key."),
    ("Slip", "An object pushing the digit open a little while the hand holds it."),
    ("INA226", "A chip that measures the total motor current and the battery voltage."),
    ("Haptic, ERM", "Haptic means touch feedback. An ERM is a coin-sized vibration motor (a spinning weight)."),
    ("Mux (multiplexer)", "A switch chip that lets one analog pin read many slow signals in turn."),
    ("Watchdog", "A timer that resets the board if the program stops checking in."),
    ("BLE", "Bluetooth Low Energy: the wireless link for logging and tuning from a laptop."),
    ("BMS", "Battery management system: the protection board for the cells. It cuts the supply for over-charge, over-discharge and short circuit."),
    ("Soft-power module", "The push-button power switch that the board can also turn off through an OFF input."),
    ("Fault", "A condition the hand cannot safely carry on through. It stops the motors and tells the user."),
]


def build():
    doc = new_document("Odin Pro V1: Control Pseudocode and Rationale",
                       "What the hand's program does, state by state, and why each value is what it is",
                       "Companion to the Complete Pseudocode (Document 3), which holds the pin map, every constant and the whole program. "
                       "Hardware: ESP32-S3, five N20 gearmotors on DRV8833 drivers, INA226 current sensor, two muscle-sensor envelopes, fingertip pads, "
                       "a thumb Hall switch, a coin vibration motor, a soft-power module. Nothing here has run on hardware yet.")

    # ------------------------------------------------------------- 0
    heading(doc, "0  Glossary", 1)
    plain_terms(doc, "The program has a lot of small words with exact meanings. This list comes first so the sections after it read easily. Each section also explains new words when it first uses them.")
    glossary(doc, GLOSSARY2)

    heading(doc, "0.1  How to read the values", 2)
    para(doc, "Every value in this document has a status. It says where the number came from and what will settle it.")
    table(doc, ["Status", "Meaning"],
          [("Fixed by design", "Set by the hardware or by a decision that is closed. It is not tuned."),
           ("Derived", "Worked out from other design numbers."),
           ("Starting value; tuned in Tn", "A sensible first number. The named test (for example T5) sets the final one."),
           ("First guess; tuned in Tn", "No source for the number. It is a safe first try and the named test replaces it."),
           ("Measured in Tn", "Replaced by a measured number from the named test."),
           ("Undecided", "The team has to settle it. The entry says how.")],
          widths_in=[2.0, 4.7])
    para(doc, "T0 to T13 are the build-stage tests (study 09). K1 is the coupler-travel test on the Stage 1 rig. B1 to B16 are the bring-up stages in section 19. "
              "Calculated and estimated numbers say so. The complete list of values, with units and ceilings, is in Document 3, section 4.", size=10.5)

    # ------------------------------------------------------------- 1
    sec(doc, 1, "The program at a glance",
        "The program reads the muscle sensors, decides what each digit should do, moves the motors and checks safety, over and over. "
        "A fast background task samples the sensors every 5 ms. A slower loop runs every 10 ms and does everything else. "
        "The hand is always in one state, and each digit is in one of its own states.")
    heading(doc, "1.1  Reasoning", 2)
    bullets(doc, [
        "**Two speeds.** The muscle sensors and the multiplexer (the switch chip that shares one analog pin between the fingertip pads, the battery and the thermistors) are read by a task on core 0 every 5 ms. "
        "The control loop on core 1 runs every 10 ms (100 times a second). Splitting the work this way means the muscle signals are never missed and the motors are updated on a fixed schedule. "
        "A third, low-priority task sends the log. It reads from a queue, so a slow Bluetooth link can never delay the motors.",
        "**Why 200 Hz for the muscle signal.** The sensor boards make the envelope in hardware, so the program samples a smooth signal. Raw muscle signal would need about 2,000 readings a second; the envelope needs only 200 (study 07).",
        "**The delay budget.** Users control a hand best when the delay from muscle to movement is about 100 to 125 ms (Farrell and Weir 2007, quoted in study 07). The sensor's envelope already adds about 44 ms. "
        f"A 100 ms moving average in General mode adds about 50 ms on average, the loop up to 10 ms, and the motor's start about 10 ms: about 114 ms in total (an estimate). "
        f"Fine mode uses a 30 ms average, so about 79 ms. Bring-up stage B12 measures both. The targets are {cv('LATENCY_GENERAL_MAX_MS')} and {cv('LATENCY_FINE_MAX_MS')}.",
        "**Voltages and currents are limited in more than one place.** The battery's own protection board, a 7.5 A fuse, the INA226 total-current rule, the stall rule, the duty caps, and the per-digit current limits all act separately. "
        "The cheap DRV8833 driver has no per-motor current output, and its own over-current trip is far above what these motors draw, so a hung program is caught by the watchdog (within 100 ms the board resets and the driver inputs fall low, so every motor coasts) and not by the driver.",
    ])
    heading(doc, "1.2  The states", 2)
    table(doc, ["Hand state", "What is happening"],
          [("BOOT", "Pins set safe, watchdog started, saved data loaded."),
           ("SELF_TEST", "Battery, current sensor, rails, thermistors, muscle inputs and encoders are checked. No motor moves."),
           ("CALIBRATE", "Muscle calibration, or the saved one is loaded."),
           ("HOMING", "Each digit finds its closed and open positions, one at a time."),
           ("RUN", "Normal use. The mode is General or Fine."),
           ("FAULT", "Something is wrong. The motors are stopped and the user is told."),
           ("SHUTTING_DOWN", "The digits are opened (parked), data is saved, and the power is switched off.")],
          widths_in=[1.6, 5.1])
    table(doc, ["Digit state", "What the digit is doing"],
          [("D_FREE", "Moving freely, or releasing. Speed follows the muscle effort."),
           ("D_GRIP", "Touching something. The muscle effort sets the grip force."),
           ("D_HOLD", "Holding steady: the user relaxed. It tightens if the object slips."),
           ("D_POSE", "Held at a pattern's resting place (curled, or the thumb tucked)."),
           ("D_HOMING", "Being homed."),
           ("D_DISABLED", "Switched off after a digit fault (a stall, or a tendon that needs renewing). The other digits carry on.")],
          widths_in=[1.6, 5.1])
    heading(doc, "1.3  What the program talks to", 2)
    table(doc, ["Part", "Used for", "Pins"],
          [("5 N20 gearmotors with Hall encoders, one DRV8833 each", "Moving the digits; counting turns", "10 motor pins, 10 encoder pins"),
           ("INA226", "Total motor current, battery voltage", "I2C (GPIO 8, 9)"),
           ("2 muscle-sensor envelopes", "The user's command", "GPIO 1, 2"),
           ("CD74HC4067 multiplexer", "5 fingertip pads, battery voltage, 2 thermistors, 2 rail monitors, the thumb Hall switch", "GPIO 6 (signal), 7, 10, 3, 0 (select)"),
           ("Mode switch and LED on the bay lid", "Mode and pattern changes; status", "GPIO 44; GPIO 5, 48"),
           ("Coin vibration motor on a MOSFET", "Buzz patterns, force feedback", "GPIO 43"),
           ("Soft-power module", "Power-off by the program", "GPIO 4"),
           ("USB and Bluetooth LE", "Logging, tuning, commands", "GPIO 19, 20; radio")],
          widths_in=[2.6, 2.7, 1.4])
    para(doc, "Document 3, section 3, is the one pin-map table. Document 1 (the hardware specification) uses the same table.", size=10.5)
    unsure_box(doc, "All 36 pins on the board are used. The optional extra muscle channels, the optional per-motor current signals of the better driver, and a driver fault input have no pins of their own. "
                    "Section 20 lists what the team has to settle.")

    # ------------------------------------------------------------- 2
    sec(doc, 2, "Power-up and self-test",
        "When the hand turns on, the program first makes sure no motor can move. Then it checks itself: battery, current sensor, power rails, thermistors, muscle inputs and encoders. "
        "If everything passes it loads or takes the muscle calibration, homes every digit, and gives a double buzz. If anything fails it stops with a fault and tells the user.")
    heading(doc, "2.1  What happens, in order", 2)
    numbered(doc, [
        "**Make everything safe.** The first lines of the program set every motor pin low (the motors coast), the vibration gate low, the power-off pin low and the LED off. "
        "The DRV8833 inputs also have pull-down resistors, so the motors stay off while the board is still starting.",
        "**Note why the board started.** A normal start, a watchdog reset or a brown-out is written to the log. After a watchdog reset the program carries on through the normal start-up. It does not resume a grip.",
        "**Start the watchdog.** From here on, every long wait calls the routine that feeds it, so a freeze during start-up is also caught.",
        "**Load saved data.** The calibration, creep record, parked flags, pad tables and tuned constants come from flash memory.",
        "**Self-test** (table below). The motors do not move during it.",
        "**Muscle calibration.** If a valid calibration is saved and the mode switch is not held, it is loaded. Holding the switch at power-up forces a new calibration. The user must recalibrate whenever the electrodes are put on again.",
        "**Homing** (section 4).",
        "**Start in General mode.** The thumb position is read, a pattern that fits it is chosen, and the hand gives the ready buzz (a double buzz).",
    ])
    heading(doc, "2.2  The self-test", 2)
    table(doc, ["Check", "Passes if", "If it fails"],
          [("Battery voltage", "At least BATT_CUT_V + BATT_START_MARGIN_V (6.5 V). Below BATT_WARN_V (6.8 V) the low-battery warning shows.", "Under 3 V (no battery at all, for example a board on USB power only): F_SELFTEST_BATT. A pack that is present but too low to start: powers off at once."),
           ("INA226", "Found on the I2C bus. Total motor current at rest below IDLE_CURRENT_MAX_A.", "F_SELFTEST_INA"),
           ("5 V and 3.3 V rails", "Each within RAIL_TOL (5 %) of nominal.", "F_SELFTEST_RAIL"),
           ("Thermistors", "Both read a plausible temperature (not open or shorted).", "F_SELFTEST_THERMISTOR"),
           ("Temperatures", "Battery below TEMP_BATT_CUT_C; motor area below TEMP_MOTOR_LIMIT_C.", "F_BATT_HOT or F_MOTOR_HOT"),
           ("Muscle inputs", "Both below EMG_ADC_MAX_MV (not stuck at the top of the range).", "F_SELFTEST_EMG"),
           ("Encoders", "Each changes by at most ENC_NOISE_COUNTS over 200 ms at rest.", "F_SELFTEST_ENCODER")],
          widths_in=[1.4, 3.7, 1.6])
    heading(doc, "2.3  Reasoning", 2)
    bullets(doc, [
        "**Safe first, watchdog second.** The board's pins are in an unknown state for a moment at reset. Making the motor pins low before anything else, with the driver pull-downs behind that, keeps a reset from moving a digit. "
        "Two motor pins (GPIO 45 and 46) and the vibration gate (GPIO 43) share pins the chip reads or drives while it starts. Bring-up stage B2 checks that nothing twitches, and the pins can be swapped if something does.",
        "**Why refuse a low battery.** Homing takes about 20 s of motor running. A pack just above the cut-off could pass the cut-off in the middle of it. Starting needs a small margin above BATT_CUT_V.",
        "**Why a missing battery is a fault, not a power-off.** With only USB power the battery reads about 0 V. Powering off would make a bench board impossible to use, so the hand stays in a fault with the motors off, and the commands (`get`, `mux`, `?`) still work. "
        "A real low battery (3 V up to 6.5 V) still powers off.",
        "**Why not check the pads.** A pad that is unplugged reads the same as a pad with no force on it, so the self-test cannot tell. Bring-up stage B5 presses each pad in turn.",
        "**Quick restart.** A calibration takes about 15 s. The saved one is reused for a power cycle in the same session. It is not reused after the electrodes are moved: the team recalibrates at the start of every test session.",
    ])
    vt(doc, [
        ("BATT_START_MARGIN_V", "Keeps the pack from reaching the cut-off during the 20 s of homing. There is no source for the number."),
        ("IDLE_CURRENT_MAX_A", "A motor that draws current at rest means a wiring or driver fault. The INA226 reads to a few mA."),
        ("ENC_NOISE_COUNTS", "A still encoder should not change. Two counts allows one flicker."),
        ("RAIL_TOL", "The power test (T10) uses plus or minus 5 %."),
    ])

    # ------------------------------------------------------------- 3
    sec(doc, 3, "Muscle signals",
        "Two muscle sensors, one on the flexors (they close the hand) and one on the extensors (they open it), give the hand its command. "
        "The program smooths each signal, scales it to the user's own strength, turns it on and off with a margin so it does not flicker, "
        "and makes one number: how hard, and in which direction. Squeezing harder closes faster, and later grips harder.")
    heading(doc, "3.1  What happens", 2)
    numbered(doc, [
        "**Sample.** The sensing task reads both envelope outputs every 5 ms (200 Hz). The sensor gain is set so the envelope stays below EMG_ADC_MAX_MV, because the board's analog input stops being accurate near 2.9 V.",
        "**Average.** A moving average over 100 ms (General) or 30 ms (Fine) smooths the readings. It is taken over the sensing task's own samples (20 or 6 of them, one every 5 ms), not over one reading per control pass. Averaging one reading per 10 ms pass would make the window twice as long as stated and slow the hand down.",
        "**Scale.** Effort = (average - rest level) / (strong-contraction level - rest level), kept between 0 and 1. The two levels come from the calibration.",
        "**Switch on and off with a margin.** A site turns on above 10 % of its range and off below 7 %. Once on, its effort is rescaled to run from 0 at the off level up to 1.",
        "**Combine.** Command = close effort - open effort. Between -1 (open fully) and +1 (close fully).",
        "**Reject co-contraction.** If both sites are above 30 % at once, the command is 0. The user is not asking for anything clear.",
        "**Fine gain.** In Fine mode the command is multiplied by 1.35 so small taps are quick.",
        "**Freeze during buzzes.** While the vibration motor buzzes, and for 30 ms after, the program keeps the last efforts and the sensing task stops adding samples to the average, because the vibration shakes the sensors and could look like a muscle signal.",
    ])
    heading(doc, "3.2  Calibration", 2)
    para(doc, "The hand has to learn the user's own levels on the day. The sequence is:")
    numbered(doc, [
        "One buzz and an amber blinking LED: relax. The program records both sites for 3 s and keeps the mean as the rest level.",
        "One buzz: contract the closing muscles firmly but comfortably (about 70 to 80 % of maximum, not all-out) for 3 s. The program records the 90th percentile of the readings. It also notes how much the other site reacts (crosstalk).",
        "Two buzzes: the same for the opening muscles. A 2 s rest follows each.",
        "Each site passes if the contraction is at least 3 times the rest level, at least EMG_MIN_SPAN_MV above it, and below the top of the range.",
        "If a site is weak, the red LED blinks slowly with a rejected buzz, and the whole calibration is repeated once so the user can move the electrode. A second failure raises F_EMG_WEAK.",
    ])
    heading(doc, "3.3  Reasoning", 2)
    bullets(doc, [
        "**Why 70 to 80 % and not a maximum.** A comfortable contraction is easier to repeat and less tiring. Using the 90th percentile stops one spike from setting the 'full effort' level.",
        "**Hysteresis.** A signal sitting near one threshold would flicker on and off, and the digit would stutter. Turning on at 10 % and off at 7 % gives a margin. The numbers are tuned on the test subject.",
        "**Why reject co-contraction.** Both muscles tight at once is not a clear command. The same signal is optionally used on purpose: a deliberate co-contraction of 0.2 to 0.4 s can step to the next Fine pattern, hands-free. "
        "It is off by default (COCON_STEP_ENABLED) because the research says it is slow to learn. The mode-switch hold is the main way to change pattern.",
        "**Two sites by default.** Two sites are enough for proportional open and close (study 05). Two more channels for the thumb are supported in the program but have no pins (section 20), and stay off unless a clean thumb site is found.",
        "**Which sensor board.** The first order is three budget single-supply boards with an envelope output. If they cannot pass T6 (contraction at least 3 times rest on both sites, also with the motors running), they are replaced by two MyoWare 2 boards. The firmware is the same, because both give an envelope.",
    ])
    vt(doc, [
        ("SENSE_PERIOD_MS", "200 Hz sampling of a hardware envelope (study 07)."),
        ("EMG_ADC_MAX_MV", "The ESP32-S3's analog input is accurate to about plus or minus 50 mV up to 2.9 V and worse above it (study 06)."),
        ("EMG_AVG_GENERAL_MS", "Smooth steady grips; fits the delay budget (section 1)."),
        ("EMG_AVG_FINE_MS", "Quick taps for typing and small parts."),
        ("EMG_REST_CAL_S", "Long enough to average out noise, short enough not to tire."),
        ("EMG_CONTRACT_CAL_S", "Same."),
        ("EMG_CAL_PERCENTILE", "One random spike cannot set the full-effort level."),
        ("EMG_MIN_RATIO", "The pass number of test T6."),
        ("EMG_MIN_SPAN_MV", "Stops a near-zero rest level passing the ratio test by itself. No source: a guess."),
        ("EMG_ON", "Gentle contractions work without flicker."),
        ("EMG_OFF", "The hysteresis margin."),
        ("EMG_COCONTRACT", "Both muscles clearly active."),
        ("EMG_GAIN_FINE", "Makes Fine mode respond faster. Tuned on the test subject."),
        ("EMG_EFFORT_CURVE", "A straight line from effort to speed to start with."),
        ("VIB_BLANK_EXTRA_MS", "Study 05: the buzz plus 30 ms."),
        ("COCON_STEP_ENABLED", "Study 07: optional and off."),
        ("EMG_THUMB_CH_ENABLED", "Off until a clean thumb-only site is found in the first EMG session (contraction at least 3 times rest and less than 30 % crosstalk)."),
    ])
    unsure_box(doc, "The numbers in this section are starting values. They depend on the test subject and where the electrodes sit, so they are tuned in T6 and T8 with the real person. "
                    "Whether the cheap sensor boards pass T6 is not known until they arrive. If the sensors read badly with the motors running, bring-up stage B4 has the checks and the fixes (a twisted cable, the sensor ground, the star ground).")

    # ------------------------------------------------------------- 4
    sec(doc, 4, "Homing and tendon creep",
        "A tendon can only pull a digit closed. The program cannot feel the open position, because unwinding the spool pushes against nothing. It can feel the closed position: the motor stops. "
        "So each digit closes slowly until it stops, and the program calls that closed. Open is that position minus the digit's travel. Homing also measures how much a tendon has lengthened, and warns when the spare length in the wrist bay is nearly used up.")
    heading(doc, "4.1  What happens", 2)
    numbered(doc, [
        "**Clear the hand.** Nothing may be touching a pad. If something is, the program waits up to HOME_CLEAR_TIMEOUT_S (10 s) and then raises F_HOME_BLOCKED. Homing with an object in the grip would take 'closed' from the object. "
        "If the digit started parked, its parked flag is cleared and saved to flash now, before the digit moves, so that a power cut in the middle of homing cannot leave the flag set for a digit that is no longer at open.",
        "**One digit at a time,** in the order thumb, index, middle, ring, little. One at a time keeps the battery load low.",
        f"**Close slowly.** About {cv('HOME_VOLT_V')}, which is about the bench firmware's duty 0.25 at 7.4 V. At about {HOME_V / R:.2f} A that is a third of stall current. "
        "The motor is told to run at that voltage on every control pass, so the duty rises in small steps (DUTY_SLEW_PER_TICK) rather than jumping. "
        "The digit closes until its encoder speed falls below STALL_SPEED_CPS for STALL_MS (0.3 s). The program brakes the motor and records the closed count. During homing and shut-down waits the program still reads the encoders and the INA226 and still applies the battery, current and temperature rules (every wait runs the same pass as the control loop).",
        "**Check it moved.** If the digit moved fewer than 20 counts, the tendon, encoder or motor wiring is broken: F_HOME_NO_MOVE.",
        "**Set the ends.** Open count = closed count - the digit's travel in counts.",
        "**Measure creep** (below). The new creep value is written to flash as soon as it is measured, so a power cut cannot lose it.",
        f"**Open slowly** to the open count, at {cv('HOME_OPEN_VOLT_V')}. On the way the program learns the digit's free-motion current, and checks its motor model against the INA226 total (one motor runs alone, so the total is that motor's). "
        "The digit never unwinds past its open count, so the tendon is never slack and cannot jump off the spool.",
    ])
    para(doc, "This agrees with step 9 of the Assembly and Tendon-Tensioning Procedure, which runs the same routine on the bench: close slowly, store the closed count, open count = closed count - travel, "
              "never unwind past open, and the open count repeating within about 30 counts over 20 power cycles. On the bench firmware the command is `home <counts>`; the hand firmware's command is `home <d>` and it uses the saved travel.", size=10.5)
    heading(doc, "4.2  The spare travel in the wrist bay, and creep", 2)
    para(doc, "Each finger's tendon ends in a crimped loop at a coupler in the wrist bay (decision D-032). The bay has a fixed length. The coupler stack (12 mm) and the digit's travel (25.5 mm) leave a spare length of "
              f"{D3.MARGIN_MM} mm. Three things use it:")
    table(doc, ["Use of the spare length", "mm", "Source"],
          [("Open stop (the coupler rests this far from the bulkhead)", f"{D3.OPEN_STOP_MM}", "Collar design (cad/forearm_wrist_v1)"),
           ("Braid stretch at the 40 N peak", f"{D3.BRAID_STRETCH_MM}", "Estimate (U17); the rig's K1 and T5 measure it"),
           ("**Left for creep (CREEP_LIMIT_MM)**", f"**{CREEP}**", f"{D3.MARGIN_MM} - {D3.BRAID_STRETCH_MM} - {D3.OPEN_STOP_MM}")],
          widths_in=[3.6, 0.8, 2.3])
    para(doc, "When a tendon lengthens by a creep distance, the spool has to wind that much further to close the digit. Homing handles this without any adjustment: it always sets open = closed - travel, "
              "so the open count moves along with the tendon. The coupler's real position at open drifts by the creep distance toward the drive. The spare length is what lets this happen. When it runs out, the tendon has to be renewed.")
    para(doc, "**How the program measures creep.** The program has no absolute position at power-up. It can only measure creep when it knows where the digit started. "
              "At every clean shut-down it parks each digit at its open position (within OPEN_MARGIN_COUNTS of it, on the closing side) and saves a flag. At the next start, if the flag is set, the spool starts at open. The distance to the closed stop then shows how much the tendon changed since the last shut-down:")
    code = ("creep so far (mm) = creep saved last time + (counts moved from start to the closed stop + OPEN_MARGIN_COUNTS - travel in counts) x mm per count")
    para(doc, code, italic=True, size=10)
    para(doc, f"One count is {MM_PER_COUNT['B']:.4f} mm of tendon on spool B and {MM_PER_COUNT['A']:.4f} mm on spool A. So the {CREEP} mm limit is about {CREEP / MM_PER_COUNT['B']:.0f} counts (spool B) or {CREEP / MM_PER_COUNT['A']:.0f} counts (spool A), "
              f"and the warning at {cv('CREEP_WARN_MM')} is about {2.5 / MM_PER_COUNT['B']:.0f} or {2.5 / MM_PER_COUNT['A']:.0f} counts. "
              f"The aim that the open count repeats within {cv('HOME_REPEAT_COUNTS')} is about {30 * MM_PER_COUNT['B']:.2f} mm (spool B) or {30 * MM_PER_COUNT['A']:.2f} mm (spool A).")
    heading(doc, "4.3  When the spare length runs out", 2)
    bullets(doc, [
        f"**Warning** above {cv('CREEP_WARN_MM')}: a log line and a warning buzz at the next start, so the team can plan the renewal.",
        f"**Limit** above {cv('CREEP_LIMIT_MM')}: the digit is opened to its open count and then disabled (F_CREEP). A disabled digit is held still, its motor coasts, and the other digits carry on. The hand tells the user with the fault buzz and the log.",
        "**What to do.** Renew that finger's tendon (the Assembly Procedure, service card S3): a new tendon crimped at the open mark. Cutting the old loop off and crimping again does not work, because a crimped loop uses about 10 mm of tendon, far more than the few millimetres of creep. "
        "Then type `newtendon <d>` (the operator confirms the coupler sits at the open stop), which sets that digit's creep to 0 and its parked reference, and `home <d>`. `newtendon` does not re-enable a digit: a new tendon changes the open count, so a digit disabled by F_CREEP stays disabled until `home <d>` has measured it again.",
        "**If renewals turn out to be frequent** on the bench, an adjustable fingertip anchor is the fix (D-032's alternative). That is a hardware decision, not a firmware one.",
        "**If the digit did not start parked** (after a reset, a hard power loss, a press of the soft-power module's own button, or a new tendon without `newtendon`), creep cannot be measured at that start. The program logs 'creep unknown' and shows the last saved value. The tick scale on the collar is the manual check.",
    ])
    heading(doc, "4.4  Reasoning", 2)
    bullets(doc, [
        "**Gentle stall.** The N20 gearboxes have no published torque limit, and the team keeps them at 1.5 kg·cm or less. "
        f"At {cv('HOME_VOLT_V')} the stall current is about {HOME_V / R:.2f} A, a third of the motor's {STALL_A} A. The gear torque is then about a third of the stall torque: about 0.9 kg·cm for the 1:250 motor and 0.5 kg·cm for the 1:150 motor (calculated from listing figures). Both are below 1.5 kg·cm. "
        "At the spool this is about 24 N of tendon pull, which is below the 40 N the finger's stops are designed for.",
        "**Why close first.** Closed is the only end the program can feel. A finger's own heel stop (or the sleeve against the comb) is a hard, repeatable stop.",
        "**Why thumb first.** With the fingers open, the thumb's full close is least likely to meet a finger. The thumb's full-close path against the fingers has not been checked in CAD (the thumb model checks only the frame and the index block), so this order is a choice, not a result.",
        f"**How long it takes.** At the homing voltages, a finger takes about {HOME_TIME['A']:.1f} s (spool A) to {HOME_TIME['B']:.1f} s (spool B) to close and open again, from the listing's no-load speeds (an estimate). Five digits take about 18 to 25 s. "
        "Homing two digits at once is possible (the load is small) but is left for B8 to decide.",
        "**A bench `stop` ends homing quietly.** If the operator types `stop` during a bench-started homing, the homing ends without raising a fault.",
        "**Stopping early.** If a digit started parked at open and stops sooner than half its travel, something blocks it: F_HOME_BLOCKED. If it did not start parked, the program cannot tell a partial close from a block. Homing with something in the grip would give a wrong closed position, which is why the pad check comes first.",
    ])
    vt(doc, [
        ("HOME_VOLT_V", "Gentle stall (study 07). About the bench firmware's duty 0.25 at 7.4 V."),
        ("HOME_OPEN_VOLT_V", "Faster than the close, because opening pushes against nothing."),
        ("HOME_TIMEOUT_MS", "Longest close on the bench firmware."),
        ("STALL_SPEED_CPS", "Bench firmware value. About 0.1 mm of tendon per second."),
        ("STALL_MS", "Study 07: stall found within 0.3 s, to protect the gears."),
        ("HOME_MIN_FRACTION", "Half the travel: less than that, from a parked start, is a block. No source: a guess."),
        ("HOME_REPEAT_COUNTS", "The open count must repeat within about 0.1 mm over 20 power cycles."),
        ("COUPLER_MARGIN_MM", "Spare length in the bay (D-032)."),
        ("CREEP_LIMIT_MM", "What is left after the open stop and the braid stretch."),
        ("CREEP_WARN_MM", "Warns before the limit. No source: a guess."),
        ("HOME_ORDER", "See above: needs a CAD check of the thumb's full close."),
    ])
    unsure_box(doc, "Nothing here has run on a real drive. The counts per turn, the true travel in counts, the free-motion speed and the stall behaviour are measured in T2 and K1. "
                    "The braid stretch (0.8 mm) is an estimate. If it is larger, the creep limit is smaller. B8 repeats homing 20 times and compares the creep reading with the collar's tick scale.")

    # ------------------------------------------------------------- 5
    sec(doc, 5, "Idle",
        "Idle is the hand switched on with nobody asking it to do anything. Every digit stays where it is, the LED gives a short green flash every 5 s so you can see it is on, "
        "and a timer counts toward the automatic switch-off after 15 minutes.")
    bullets(doc, [
        "**What the digits do.** Each digit is in D_HOLD. With nothing in the grip, its motor is braked, and if it drifts open by more than the slip distance (about 0.4 mm of tendon) it is nudged back. "
        "With an object in the grip, it holds as in section 12.",
        "**The idle timer** is reset by any muscle command above threshold, any mode-switch event, or the hand holding something. A hand that holds an object never switches itself off.",
        "**Switching off.** After IDLE_TIMEOUT_MIN the program shuts down: it parks the digits (they are open already), saves its data, buzzes once long, and pulses the soft-power module's OFF input. "
        "If the team builds with a plain rocker switch instead of the module, 'off' becomes a light sleep: the motors coast and the board waits for a press of the mode switch. That path is a fallback and has not been tested.",
        "**Why 15 minutes.** It saves the battery without cutting in during a pause in a task. The soft-power module's OFF input and the 100 ms pulse length are unverified parts of the order (study 06): B1 checks them.",
    ])
    vt(doc, [
        ("IDLE_TIMEOUT_MIN", "Study 07: kept at 15 minutes."),
        ("OFF_PULSE_MS", "The module's OFF input needs a short signal above 1 V. Its specifications are unverified, so B1 checks the pulse length."),
        ("LED_HEARTBEAT_MS", "Shows the hand is on without a steady light. A guess; B5 judges it."),
    ])

    # ------------------------------------------------------------- 6
    sec(doc, 6, "The thumb position",
        "The thumb swings between two click-stops, set by the user's other hand: opposed (facing the fingertips, for pinching) and lateral (along the side of the index, for holding a key). "
        "A small Hall switch tells the program which one it is at. The position decides which grasp General mode makes and which Fine patterns are offered.")
    heading(doc, "6.1  What happens", 2)
    bullets(doc, [
        "A Hall switch (A3144) in the thumb base switches on when the magnet in the thumb's hub is next to it, which is at the opposed stop. Its output is read through the multiplexer (channel 15), pulled up to 3.3 V: low means opposed.",
        f"Opposed is reported at or below {cv('HALL_ON_MV')} and lateral at or above {cv('HALL_OFF_MV')}. In between, the previous answer stays.",
        f"A change counts only after the reading has been steady for {cv('THUMB_SETTLE_MS')}. The switch cannot tell 'in the middle of a swing' from 'lateral', so this wait stops a swing from looking like several changes.",
        "If the hand is gripping when the thumb moves, the change is remembered but ignored until the hand opens.",
        "When a change is accepted in Fine mode, the program checks that the current pattern still fits. If not, it moves to the next one that does and plays the thumb-hint buzz followed by the pattern number.",
        "The first thumb is built locked in opposition with a pin (decision D-015). While the pin is in, the switch always reads opposed, so Key is not offered.",
    ])
    table(doc, ["Thumb position", "General mode", "Fine patterns offered"],
          [("Opposed", "Power grasp: all five digits close together.", "Pinch, Tripod, Point"),
           ("Lateral", "Lateral grasp: the fingers close first, the thumb closes onto the side of the index.", "Key, Point")],
          widths_in=[1.4, 3.3, 2.0])
    heading(doc, "6.2  Reasoning", 2)
    bullets(doc, [
        "**Why sense it at all.** Without the sensor the program would not know which grasp to make, and could offer a grip the thumb cannot do. A pinch with the thumb lateral cannot work, and a key grip with the thumb opposed cannot either. Typing is a core task, so the program must not pick an impossible grip (study 07).",
        "**Why ignore a change while gripping.** The thumb is held by a spring plunger. A hard grip can move it a little, and the Hall switch would flip in the middle of a task. Waiting until the hand opens avoids a change of grasp while an object is held.",
        "**Why the Hall switch is powered from 5 V.** The A3144's supply rating starts at about 4.5 V (from its data sheet, not yet checked), so a 3.3 V supply may not switch it reliably. The output is open-collector, so it can still be pulled up to 3.3 V for the multiplexer. U21 checks this on the first thumb.",
    ])
    vt(doc, [
        ("HALL_ON_MV", "Well below 3.3 V, and well above 0. A guess; U21 checks the real output."),
        ("HALL_OFF_MV", "Well above the on level, for hysteresis. A guess."),
        ("THUMB_SETTLE_MS", "A swing by hand takes a fraction of a second. A guess; the thumb rig tests set it."),
    ])
    unsure_box(doc, "The Hall switch only says 'at the opposed stop' or 'not'. It cannot tell the thumb is half way. The real A3144 and magnet sizes and the switching point are unverified (U21).")

    # ------------------------------------------------------------- 7
    sec(doc, 7, "General mode",
        "General mode is for everyday grasping. The hand closes and opens as one, following the muscle command. Squeezing harder closes faster. "
        "When a digit touches something it stops, and from then on squeezing harder grips harder. The thumb position decides the shape of the grasp.")
    heading(doc, "7.1  What happens", 2)
    bullets(doc, [
        "**Free motion.** The command sets the speed of every digit: the motor's average voltage is the command times VCAP_FREE_V, never below the smallest voltage that reliably moves a digit (DUTY_MIN_MOVE). "
        "Each digit slows down as it nears either end of its travel. It stops short of its own closed stop (CLOSE_MARGIN_COUNTS) and short of open (OPEN_MARGIN_COUNTS).",
        "**Contact.** Each digit stops on its own when it touches something (section 10), so the hand wraps round an object and each finger stops where it meets it.",
        "**Grip.** After contact, the command sets the force (section 11).",
        "**Opposed thumb: power grasp.** All five digits follow the command together.",
        f"**Lateral thumb: lateral grasp.** The four fingers follow the command first. The thumb joins once the fingers are {cv('LATERAL_THUMB_START')} of the way closed, or as soon as the index touches something. Opening goes the other way: all digits open together at once.",
        "**Opening** at any time lets go (section 13).",
    ])
    heading(doc, "7.2  Reasoning", 2)
    bullets(doc, [
        f"**Closing time.** The target is about 0.7 to 1.0 s (decision D-021). At 6 V a finger closes in about {TIME_CLOSE_6V['A']:.2f} s (spool A) to {TIME_CLOSE_6V['B']:.2f} s (spool B) from the listing's no-load speeds, a calculation not a result. "
        "The generic N20 gives about 0.42 W at 6 V against the 0.5 W needed for 40 N in 0.8 s (study 01), so closing at up to 7.4 V is an open question (Q11). T5 measures the real time. If it is too slow, VCAP_FREE_V is raised up to its 7.4 V ceiling. Near stall the voltage stays at VCAP_FORCE_V (6.0 V) whatever the speed setting says.",
        "**Why the lateral thumb waits.** In a lateral grasp the thumb closes onto the side of the index finger. If it closed first it would be in the way of the fingers. Waiting for 60 % of the fingers' travel, or for the index to touch, brings it in at about the right moment. The 60 % comes from study 07. The 'or the index touches' part is a rule added so a small object that stops the fingers early does not leave the thumb out.",
        "**Why each digit has its own contact.** A power grasp round a bottle stops each finger at a different closure. The hand adapts to the shape without being told it.",
    ])
    vt(doc, [
        ("VCAP_FREE_V", "6 V is the motor's rating. 7.4 V is allowed only if T5 and Q11 say so."),
        ("DUTY_MIN_MOVE", "The smallest duty that moves a digit on the bench firmware."),
        ("DUTY_SLEW_PER_TICK", "Eases the motor on and off so the digits do not jerk. A guess."),
        ("APPROACH_ZONE_FRAC", "Slow down for the last 5 % of the travel. A guess."),
        ("OPEN_MARGIN_COUNTS", "Keeps the tendon just taut at open, which matches the 30-count aim of homing."),
        ("CLOSE_MARGIN_COUNTS", "A free close should not run the finger onto its own stop."),
        ("LATERAL_THUMB_START", "Study 07."),
        ("EMG_EFFORT_CURVE", "See section 3."),
    ])

    # ------------------------------------------------------------- 8
    sec(doc, 8, "Fine mode and its patterns",
        "Fine mode is for small, careful tasks: typing, pressing buttons, picking up a coin or a key. Instead of closing everything, the hand uses a pattern. "
        "A pattern says which digits the muscles steer and which curl out of the way. The user changes pattern with a hold of the mode switch. Patterns that do not suit the thumb's position are skipped.")
    heading(doc, "8.1  The four patterns", 2)
    table(doc, ["Pattern", "Digits the muscles steer", "Digits held out of the way", "Thumb must be", "Good for"],
          [("1  Pinch", "Index and thumb, together", "Middle, ring and little curled", "Opposed", "Small objects, pens, keys on a keyboard"),
           ("2  Tripod", "Index, middle and thumb, together", "Ring and little curled", "Opposed", "Coins, bricks, round small objects"),
           ("3  Key", "The thumb only", "All four fingers curled", "Lateral", "A key, a card, a flat object held against the index"),
           ("4  Point", "The index only", "Middle, ring and little curled; the thumb tucked", "Either (decided in T8)", "Typing, pressing buttons")],
          widths_in=[0.9, 1.6, 1.7, 1.0, 1.5], font_size=8.5)
    heading(doc, "8.2  What happens", 2)
    bullets(doc, [
        "**Entering Fine mode.** A tap of the mode switch. If the hand is holding something, the change waits (section 9). Otherwise the digits that the pattern does not use move to their resting poses and the hand gives a double buzz.",
        f"**The resting poses.** A curled digit goes to {cv('CURL_POSE_FRAC')} of its travel, not all the way, so it does not sit hard on its own stop. The thumb in Point goes to THUMB_TUCK_FRAC, which is undecided (below).",
        "**Stepping to the next pattern.** A hold of the switch (1.5 to 4 s) moves to the next pattern in the order Pinch, Tripod, Key, Point, skipping any that need the other thumb position. The number of buzzes (1 to 4) says which pattern is chosen. "
        "If some patterns were skipped, a long-short buzz plays first: it tells the user some patterns are hidden and moving the thumb will bring them back. The new pattern takes effect once the hand is open.",
        "**Digits that change role.** A digit that was held curled and is now steered first returns to open, and only then follows the muscles. A digit that was steered and is now curled moves to its pose.",
        "**A digit held in a pose is ignored when the program asks 'is the hand open?'.** Otherwise curled fingers would keep the hand 'closed' for ever and the pattern could never change.",
        "**Force.** In Fine mode the grip current limit and the force limit are lower, and the grip force is set by a loop on the fingertip pad (section 11).",
        "**Hands-free stepping.** If COCON_STEP_ENABLED is turned on, a deliberate co-contraction of 0.2 to 0.4 s steps to the next pattern in the same way.",
    ])
    heading(doc, "8.3  Reasoning", 2)
    bullets(doc, [
        "**Why patterns.** Commercial hands with several grips do the same: two muscle controls and a set of preset grips (study 07). The patterns are chosen for typing, game controllers and small parts.",
        "**Why two muscle sites are enough.** The two sites give one open/close command. In Pinch and Tripod the digits in the pattern all follow it together, each stopping at its own contact. If a clean thumb site is found, the optional thumb channels could steer the thumb on its own (Pinch with the thumb steered separately). That is not part of V1.",
        "**Why skip patterns.** A pinch needs the thumb opposed to the index, and a key grip needs it lateral (study 07). Offering a pattern the thumb cannot do would let the user choose a grip that cannot work.",
        "**Why curl to 90 %.** A finger pressed hard against its own stop draws current while holding. A small margin avoids that and costs nothing.",
    ])
    vt(doc, [
        ("CURL_POSE_FRAC", "Keeps curled fingers off their stops. A guess; tuned with T7 and T8."),
        ("THUMB_TUCK_FRAC", "Point needs the thumb out of the way of the index. Which pose is best is not known."),
        ("OPEN_CLOSED_FRAC", "'Open' means steered digits below 15 % closed and not touching."),
        ("HOLDING_CLOSED_FRAC", "'Holding' means any steered digit touching or above 30 % closed."),
        ("EMG_GAIN_FINE", "See section 3."),
        ("GRIP_I_FINE_A", "Gentler than General mode (section 11)."),
        ("FORCE_LIMIT_FINE_N", "A key press takes about 0.5 to 1.5 N (study 05, study 09 T7)."),
        ("COCON_STEP_MIN_MS", "Study 07: a deliberate co-contraction of 0.2 to 0.4 s."),
        ("COCON_STEP_MAX_MS", "Study 07."),
    ])
    unsure_box(doc, "The Point pattern is not settled. Study 07 leaves two things open for T8 (typing with the real hand): the index's tap speed against its force limit, and where the thumb should be tucked. "
                    "How it gets decided: in T8 the team types a set sentence with the thumb at three candidate tuck positions (open, half closed, curled) and keeps the one with the fewest wrong keys and the least thumb-on-key contact. The tap speed and force are tuned on the same run. "
                    "Whether Point is allowed with the thumb in either position is also decided then. Until T8, Point is offered in both positions.")
    unsure_box(doc, "The thumb's rest stop and the closing path of the index (how far the middle joint lags the knuckle) are still being tuned on the rig (U15). If the real index does not close the way the thumb needs, Pinch and Tripod may need their digit speeds changed.")

    # ------------------------------------------------------------- 9
    sec(doc, 9, "The mode switch and the LED",
        "One small switch in the lid of the wrist bay changes mode and pattern. A short tap changes mode. A long press (1.5 to 4 s) changes the Fine pattern, or clears a fault. "
        "Anything else is ignored, so a bump or a resting palm does nothing. The LED beside it shows the mode and warnings.")
    heading(doc, "9.1  What happens", 2)
    table(doc, ["Press", "In General mode", "In Fine mode", "In FAULT", "At power-up"],
          [("Tap (0.15 to 0.8 s)", "Go to Fine mode, or wait if the hand is holding something (the second tap cancels the wait)", "Go to General mode at once", "Ignored", "-"),
           ("Hold (1.5 to 4 s)", "Try again on any digits that were disabled", "Step to the next pattern", "Try to clear the fault", "Held while switching on: a new muscle calibration"),
           ("Anything else", "Ignored", "Ignored", "Ignored", "-")],
          widths_in=[1.2, 1.7, 1.3, 1.1, 1.4], font_size=8.5)
    bullets(doc, [
        f"**Debounce.** A reading must stay the same for {cv('SW_DEBOUNCE_MS')} before it counts. The press is timed in the 5 ms sensing task, and the result is handed to the control loop and cleared in one step, so an event is never used twice or lost.",
        "**Waiting to change.** A change to Fine mode is held back while the hand is holding something. The LED blinks amber (red and green together) and a three-short buzz plays. The General limits stay in force until the hand opens. Then Fine mode starts. A second tap cancels the wait with a long-short buzz.",
        "**Fine to General is at once.** It only raises the force limits, which is always safe.",
        "**Ignored at other times.** Switch events are ignored during start-up and shut-down.",
        "**Clearing a fault.** A hold while in FAULT re-runs the self-test, re-homes every digit and goes back to General mode. Some faults cannot be cleared (a collapsing or hot battery).",
    ])
    heading(doc, "9.2  The LED", 2)
    table(doc, ["State", "LED"],
          [("Starting up (self-test, calibration, homing)", "Amber, steady. Slow amber blink during the muscle calibration."),
           ("General mode", "Off, with a 50 ms green flash every 5 s"),
           ("Fine mode", "Green, steady"),
           ("A mode change is waiting", "Amber, fast blink"),
           ("Low battery warning", "Red, slow blink"),
           ("Fault", "Red, fast blink, with the fault buzz")],
          widths_in=[3.2, 3.5])
    heading(doc, "9.3  Reasoning", 2)
    bullets(doc, [
        "**Tap and hold.** A tap changes the mode and a hold changes the pattern. A press between the two lengths means nothing, so a bump or the palm resting on a desk does not change anything. Test T9 (10 minutes of rest on a desk and a wrist rest, 20 bumps on a table edge) must show zero false changes.",
        "**Why the switch is in the lid.** The switch and LED are on the lid of the wrist bay, on the dorsal forearm just above the wrist (decisions D-017 and D-036). All their wires stay on the forearm side, so the hand stays a removable module. The back of the wrist does not touch a desk when typing.",
        "**Why wait to switch.** Fine mode has lower grip limits. Switching while holding something could make it slip.",
    ])
    vt(doc, [
        ("SW_DEBOUNCE_MS", "Contact bounce lasts a few milliseconds; 20 ms is safe."),
        ("TAP_MIN_MS", "Study 07: tap 0.15 to 0.8 s."),
        ("TAP_MAX_MS", "Study 07."),
        ("HOLD_MIN_MS", "Study 07: hold 1.5 to 4 s."),
        ("HOLD_MAX_MS", "Study 07."),
        ("LED_SLOW_MS", "A slow blink reads as 'attention'. A guess."),
        ("LED_FAST_MS", "A fast blink reads as 'problem'. A guess."),
    ])
    unsure_box(doc, "The lid's plug is a four-pin PH plug: the switch needs one signal wire, a bicolour LED needs two (red and green), and the three share one ground. "
                    "The LED polarity (common anode or cathode) is also set by the part bought (LED_ACTIVE_LOW).")

    # ------------------------------------------------------------- 10
    sec(doc, 10, "Contact detection",
        "A digit has to know when it has touched something, so it can stop moving and start gripping. The program uses three clues together: a pressure pad in the fingertip, the motor working harder than it should, and the digit slowing down. "
        "Any one of them is enough.")
    heading(doc, "10.1  The three layers", 2)
    table(doc, ["Layer", "What it sees", "Catches", "Misses"],
          [("1. Fingertip pad", f"Pad force above {cv('CONTACT_FSR_ON_N')} (off below {cv('CONTACT_FSR_OFF_N')})", "Light touches with the tip", "Touches on the sides of a finger and in a power grasp"),
           ("2. Current rise", f"Modelled motor current above the learned free-motion current by {cv('CONTACT_CURRENT_MARGIN_A')} for {cv('CONTACT_CURRENT_MS')}", "A firm touch anywhere on the finger", "Light touches (the tendon's own friction hides them)"),
           ("3. Slow-down", f"Speed below {cv('CONTACT_SPEED_FRAC')} of the expected speed for {cv('CONTACT_SPEED_MS')}", "A digit stopped by an object anywhere", "A touch too light to slow it")],
          widths_in=[1.2, 2.3, 1.6, 1.6], font_size=8.5)
    bullets(doc, [
        "**How the current is known.** The DRV8833 boards have no per-motor current output, so the program works it out: current = (duty x battery voltage - speed / speed-per-volt) / winding resistance. "
        "The free-motion current is learned during homing's opening move, when a single motor runs and the INA226's total is that motor's current. The same move checks the model against the INA226 and warns if they differ by more than 30 %.",
        "**Layers 2 and 3 are not independent.** They use the same readings (duty, voltage, speed). The pad and the INA226 total are the independent evidence. Both layers are tuned in T5, and the better DRV8876 driver (which measures each motor's current) is the upgrade if T5 fails.",
        f"**Blanking.** For {cv('CONTACT_BLANK_MS')} after a digit starts moving, layers 2 and 3 are ignored, because accelerating looks like a slow-down.",
        "**Latching.** Once layer 2 or 3 sees a stop, it stays set until the digit is released. A pad flickering at low force cannot break a grip.",
        "**The pads.** Each pad has a 6-point table made by pressing it on a kitchen scale (`fsrcal`). The pads drift and have about 10 % hysteresis, so they report touching, light or firm, not exact newtons. "
        "A pad counts as calibrated once it has two points; the point (0 mV, 0 N) is always there as a starting point, and above the last point the last line is extended. "
        "Until a digit has a table, its pad is used only to detect contact (a raw level, FSR_RAW_CONTACT_MV, measured at the same time as the table) and Fine mode uses duty-based force on that digit.",
        "**A click.** When a pad first reports contact, a short buzz plays (at most one every 150 ms).",
    ])
    heading(doc, "10.2  Reasoning", 2)
    bullets(doc, [
        "A fingertip pad alone misses contacts on the sides of a finger and in a power grasp. Motor current alone misses light touches. Using both gives contact anywhere, plus the tip force levels (study 05).",
        "A false contact in free motion would stop a digit before it reaches the object. A missed contact would let the digit keep pushing. The thresholds are tuned so that closing at every speed in free air gives no false contact, and a firm object is found in under 100 ms (T5).",
    ])
    vt(doc, [
        ("CONTACT_FSR_ON_N", "Starting value, tuned in T5. About the lightest touch a pad reports reliably."),
        ("CONTACT_FSR_OFF_N", "Hysteresis so the touch does not flicker."),
        ("CONTACT_CURRENT_MARGIN_A", "A margin above free-motion noise. The current at stall is 0.67 A, so 0.12 A is about a fifth of it."),
        ("CONTACT_CURRENT_MS", "Two control passes, so one noisy reading does not count."),
        ("CONTACT_SPEED_FRAC", "Study 07."),
        ("CONTACT_SPEED_MS", "Study 07."),
        ("CONTACT_BLANK_MS", "Longer than the motor takes to reach speed. A guess."),
        ("FSR_CAL_POINTS", "Six points cover the pad's curve (study 05)."),
        ("FSR_RAW_CONTACT_MV", "Measured when the pads are first calibrated."),
    ])

    # ------------------------------------------------------------- 11
    sec(doc, 11, "Grip force",
        "Before a digit touches anything, squeezing harder makes it move faster. After it touches, squeezing harder makes it grip harder. "
        "In General mode the grip is set by how hard the motor is driven. In Fine mode it is set by the fingertip pad, where precise low force matters.")
    heading(doc, "11.1  What happens", 2)
    bullets(doc, [
        "**General mode: force from duty.** When a digit has stopped against an object, the motor's back-voltage is zero, so its current = duty x battery voltage / winding resistance. The grip target sets the duty directly: duty = (effort x current limit) x resistance / battery voltage.",
        f"A worked example at {VB} V, with the {R:.0f} ohm winding: a full-effort grip at {GRIP_G} A needs duty {GRIP_G * R / VB:.2f}, which is {GRIP_G * R:.1f} V on average. At a full 8.4 V pack it needs {GRIP_G * R / 8.4:.2f}. The motor never gets more than VCAP_FORCE_V (6.0 V) whatever the battery voltage.",
        "**Fine mode: a loop on the pad force.** The target force is effort x FORCE_LIMIT_FINE_N. A PI loop (proportional plus integral: it keeps adjusting the duty until the measured force matches the target) sets the duty. The duty is still capped by the grip current limit. "
        "If a digit's pad has no calibration table, Fine mode uses the duty-based method on that digit.",
        f"**The boost.** A grip may use the higher current limit for {cv('GRIP_BOOST_S')}. Then it steps down to the hold level. The user must relax or open for {cv('BOOST_REARM_S')} before the next boost.",
        "**The force limit.** If a pad reads above the mode's force limit, the digit eases off.",
        f"**The total.** The INA226 reads the total motor current. Above {cv('I_TOTAL_MAX_A')}, every digit is scaled down by the same factor. Above {cv('I_TOTAL_HARD_A')} for {cv('I_TOTAL_HARD_MS')}, the hand faults and the motors coast.",
        "**Smooth changes.** The duty changes by at most DUTY_SLEW_PER_TICK per control pass, so the grip does not jolt.",
    ])
    heading(doc, "11.2  Reasoning", 2)
    bullets(doc, [
        "**Why duty and not a current loop.** The cheap driver has no per-motor current signal. Setting the duty directly sets the current at a stall. The accuracy is about plus or minus 20 % as the winding warms (copper's resistance rises about 0.4 % per degree, so 50 degrees hotter is about 20 % more resistance and about 17 % less current at the same duty). "
        "That is enough for a light-duty hand. Fine mode, where precision matters, uses the pad. If T5 shows the force cannot be held within 25 % of target, the better DRV8876 driver measures each motor's current directly and the same targets drive a current loop (study 06).",
        f"**Why these current limits.** The generic motor stalls at about {STALL_A} A. The limits are fractions of that: {cv('GRIP_I_GENERAL_A')} is about 54 %, {cv('GRIP_I_FINE_A')} about 27 %. T2 measures the real pull against current for each motor and replaces these numbers. "
        "Grip limits are kept at or below 60 % of stall, and holds at or below 25 %.",
        "**The gears are the limit for the 1:250 motor.** At 0.36 A the gear torque would be about 54 % of the 1:250 motor's stall torque (about 2.6 kg·cm from the listing), which is about 1.4 kg·cm. That is almost at the 1.5 kg·cm limit for these unpublished gearboxes. "
        "For the 1:150 motor (about 1.6 kg·cm at stall) it is about 0.9 kg·cm. T2's torque-versus-current curve may lower the 1:250 motor's limit. "
        "The program enforces the gear limit all the time, not only at start-up: for each digit, the grip current and the hold current in both modes are capped at GEAR_TORQUE_LIMIT_KGCM divided by that digit's torque per amp. "
        "Until T2 measures the torque per amp, it is the listing's stall torque (STALL_TORQUE_KGCM: 3.2 kg·cm for the 1:250 motor, 2.0 for the 1:150) divided by the stall current, so GRIP_I_GENERAL_A of 0.36 A comes out about 0.32 A on the 1:250 motor and the program logs a warning at start-up.",
        "**Why the boost steps down.** Warm printed parts creep, and the motors heat. PETG parts near the motors are kept under 50 degrees (rule 19b, T11). A hold level of 25 % of stall can be sustained. The boost is short enough that the motor does not overheat.",
        "**The force limits.** 6 N in General mode and 2 N in Fine mode. A key press takes only 0.5 to 1.5 N.",
    ])
    vt(doc, [
        ("VCAP_FORCE_V", "Study 07: near stall the voltage cap is 6 V, set by the current limit, never by the speed setting."),
        ("GRIP_I_GENERAL_A", "54 % of the 0.67 A stall current (study 07 scales a stronger motor's 0.8 A limit by 0.45). T2 replaces it."),
        ("GRIP_I_FINE_A", "About half of General."),
        ("GRIP_BOOST_S", "Study 07: 2 to 3 s at the higher level."),
        ("BOOST_REARM_S", "Prevents repeated boosts from overheating the motor. A guess."),
        ("FORCE_LIMIT_GENERAL_N", "The pad force at which a power grip eases off."),
        ("FORCE_LIMIT_FINE_N", "A key press needs 0.5 to 1.5 N."),
        ("FINE_KP", "A first guess for a slow, safe loop. T5 tunes it."),
        ("FINE_KI", "A first guess. T5 tunes it."),
        ("R_WINDING_OHM", "6 V / 0.67 A stall from the listing. T2 measures each motor."),
        ("I_TOTAL_MAX_A", "The power budget: about 5 A peak including logic, against a 7.5 A fuse (study 06)."),
        ("I_TOTAL_HARD_A", "Between the budget and the fuse."),
        ("GEAR_TORQUE_LIMIT_KGCM", "D-012: no published gear limit; stay at or below 1.5 kg·cm."),
    ])
    unsure_box(doc, "The pinch force at the 54 % grip level has not been measured. Study 03's estimate is only 1.9 to 2.5 N at 25 % current and the target is 3 N, so T5 (single finger) and T7 (whole hand) decide the limits. "
                    "T2's pull-versus-current curve replaces the starting numbers before any grip is tuned.")

    # ------------------------------------------------------------- 12
    sec(doc, 12, "Holding",
        "When the user relaxes, the digit holds on at a steady, safe strength. It does not keep squeezing. If the object starts to slip, the digit tightens a little. "
        "Whether it needs power to hold at all depends on whether its gearbox can hold the load by itself: test T3 decides.")
    heading(doc, "12.1  What happens", 2)
    bullets(doc, [
        f"**Steps down.** Holding starts after the user relaxes, or after the boost time. The hold current is at most {cv('HOLD_I_GENERAL_A')} in General mode ({cv('HOLD_I_FINE_A')} in Fine). That is about 25 % of stall, the level the motor can sustain without overheating.",
        "**Two ways to hold,** set by HOLD_MODE after T3. DUTY: the motor is driven at the hold current. BRAKE: the motor is shorted with zero drive and the digit re-tightens only on slip.",
        f"**Slip.** If the digit is pushed open by SLIP_MM ({cv('SLIP_MM')}: about {SLIP_COUNTS['B']:.0f} counts on spool B, {SLIP_COUNTS['A']:.0f} on spool A), it tightens: in DUTY mode the hold current goes up by {cv('SLIP_STEP_A')}, up to the hold limit; in BRAKE mode it starts a closing pulse of at most {cv('RETIGHTEN_MS')} that lasts until the count is back (the pulse runs a little on each control pass, with a timer and a target count, and never waits in a loop). A slip buzz plays once per hold.",
        "**Object gone.** If the digit closes further than twice the slip distance, the object has been taken out. The contact flag is cleared and the motor brakes, so the digit does not close on itself.",
        "**Squeeze again** and it grips harder. **Open** and it releases.",
    ])
    table(doc, ["T3 result", "HOLD_MODE", "What it means"],
          [("Braked, loaded drive creeps 0.5 mm or less of tendon in 60 s", "BRAKE", "The gearbox holds. Zero holding current. Re-tighten only on slip."),
           ("Creeps more", "DUTY", "The drive needs power to hold. The hold current is used, and T11 checks the heat.")],
          widths_in=[3.0, 1.0, 2.7])
    heading(doc, "12.2  Reasoning", 2)
    bullets(doc, [
        "**Battery life and heat.** A continuous grip at the higher level would heat the motor and warm the printed parts. Warm PETG creeps. Stepping down to a quarter of stall keeps the temperatures down.",
        "**Spur gearboxes are not self-locking.** An N20 with spur gears can be turned backwards by the load, so holding may need current. Short-circuiting the motor (brake) adds resistance. T3 measures how much.",
        "**The slip distance.** 0.3 to 0.5 mm of tendon is about the size of a visible slip. A fixed count would be wrong, because a count is a different length on each spool. The program divides the distance by the digit's millimetres per count.",
    ])
    vt(doc, [
        ("HOLD_I_GENERAL_A", "25 % of stall (study 07)."),
        ("HOLD_I_FINE_A", "A little lower. A guess."),
        ("HOLD_MODE", "Decided by T3."),
        ("T3_CREEP_PASS_MM", "The pass number of T3."),
        ("SLIP_MM", "About a visible slip."),
        ("SLIP_STEP_A", "Small steps, so it does not jump to the limit on one slip. A guess."),
        ("RETIGHTEN_MS", "A short pulse. A guess."),
    ])
    unsure_box(doc, "At 25 % of stall, study 03 estimates a pinch of only about 1.9 to 2.5 N, below the 3 N target. Sustained grips may have to rely on the gearbox holding the load (BRAKE mode). "
                    "That is why the T3 hold test comes before any grip tuning (bring-up B9).")

    # ------------------------------------------------------------- 13
    sec(doc, 13, "Release",
        "Releasing means opening the hand. The user lifts the opening muscles, and the digits let go at once and open at a speed that follows how hard they lift. "
        "The digits slow down near the open end and stop just short of it, so a tendon never goes slack.")
    bullets(doc, [
        "**Any opening command** (the command below zero) leaves the grip or the hold immediately and clears the contact flags.",
        "**Speed** follows the command. Each digit slows in the last 5 % of its travel.",
        f"**It stops {cv('OPEN_MARGIN_COUNTS')} short of the open count,** on the closing side. The tendon stays just taut. The return cords hold the finger straight against its stop. The program never unwinds past the open count.",
        "**Mode and pattern changes** that were waiting for the hand to open now go ahead (sections 8 and 9).",
        "**When the hand is 'open'** for those changes: every digit the muscles steer is below 15 % closed and not touching. Digits held in a pose do not count.",
        "**Automatic release** also happens at shut-down (section 15).",
    ])
    para(doc, "Reasoning: opening is always safe and always allowed, even when the battery is low or a mode change is waiting. The 'open count' comes from homing, so the margin is a distance from a measured place, not an assumed one. Values are in sections 7 and 12.", size=10.5)

    # ------------------------------------------------------------- 14
    sec(doc, 14, "Faults",
        "A fault is something the hand cannot safely carry on through. It stops the motors, flashes the LED red and buzzes. A fault that affects one digit disables only that digit. "
        "The user holds the mode switch for 1.5 to 4 s to clear it, if it can be cleared.")
    table(doc, ["Fault", "What went wrong", "How it is noticed", "What the hand does", "To clear"],
          [("F_SELFTEST_* (battery, INA226, rail, thermistor, muscle input, encoder)", "A check at power-up failed (F_SELFTEST_BATT: no battery reading, for example USB power only)", "Section 2", "Brake. Motors stay off.", "Fix it, then hold the switch"),
           ("F_EMG_WEAK", "A muscle site is too weak to calibrate", "Two failed calibrations", "Brake", "Move the electrode, hold the switch"),
           ("F_HOME_NO_MOVE", "A digit did not move in homing: broken tendon, encoder or motor wiring", "Fewer than 20 counts moved", "Brake", "Repair, hold the switch"),
           ("F_HOME_BLOCKED", "Something in the grip, or the digit stopped early", "Pad contact at start, or a parked digit stops short", "Brake", "Clear the hand, hold the switch"),
           ("F_CREEP (digit)", "The spare coupler travel is used up", "Creep above 3.2 mm (section 4)", "That digit is opened and disabled", "Renew the tendon, `newtendon`, `home`"),
           ("F_STALL (digit)", "A digit was driven but did not move, twice in 10 s", "The stall rule (0.3 s)", "That digit coasts and is disabled", "Look for a jam, hold the switch in General mode"),
           ("F_TOTAL_CURRENT", "Total motor current above 5.5 A for 20 ms", "INA226", "All motors coast", "Hold the switch"),
           ("F_MOTOR_HOT", "Motor area 10 degrees above its limit", "Thermistor", "All motors coast", "Cool below the limit, hold the switch"),
           ("F_BATT_HOT", "Battery cells at 55 degrees", "Thermistor", "Power off", "Cannot be cleared"),
           ("F_BATT_COLLAPSE", "Battery below 5.9 V for 2 s under load", "INA226 and the multiplexer", "Power off", "Cannot be cleared")],
          widths_in=[1.7, 1.6, 1.3, 1.1, 1.0], font_size=8)
    heading(doc, "14.1  Reasoning", 2)
    bullets(doc, [
        "**Brake or coast.** Faults about the hand's wiring or logic brake the motors, which slows an object that is slipping. Faults about current, heat or the battery coast them, because the aim is to stop the current.",
        "**Digit faults disable only one digit.** One worn tendon should not end a demo. The other digits carry on, and the log and buzz say what is wrong.",
        "**What is not monitored.** The DRV8833 has a fault output, but no pin is spare for it. Its own over-current trip is far above what these motors draw, so it protects nothing here. "
        "The protection is in layers: the duty caps, the stall rule, the INA226 total-current rule, the 7.5 A fuse, and the battery protection board.",
        "**Clearing.** A hold of the switch re-runs the self-test and re-homes. After F_EMG_WEAK it also repeats the muscle calibration, and after a clear it works out the mode, pattern and digit roles again as at start-up. If the self-test fails again, the fault comes back with a rejected buzz. Faults that mean the battery is unsafe cannot be cleared by a button.",
        "**A fault ends any bench drive.** A digit that a bench command (`d`, `goto`, `t2`, `t3`, `t5`) was driving stops being driven when a hand-level fault is raised. After a fault the motors can be run by hand again after `arm`, for bring-up.",
        "**A faulted hand does not move its own motors to shut down.** If power-down happens while the hand is in a fault (or in any state other than run), it does not drive the digits open first: the motors stay braked or coasted as the fault set them.",
        "**If the INA226 is lost while running** (20 failed reads in a row), the program logs it, takes the battery voltage from the multiplexer, drops the total-current rule, and carries on with the other limits: the duty caps, the stall rule and the fuse. At start-up a missing INA226 is a fault (section 2).",
    ])
    vt(doc, [
        ("I_TOTAL_HARD_A", "Between the 4.5 A budget and the 7.5 A fuse."),
        ("I_TOTAL_HARD_MS", "Long enough to ignore a one-sample spike. A guess."),
        ("STALL_MS", "Study 07."),
        ("TEMP_MOTOR_FAULT_OVER_C", "A fault 10 degrees above the limit. A guess."),
    ])

    # ------------------------------------------------------------- 15
    sec(doc, 15, "Power loss",
        "The hand has to behave well when its battery runs low, and also when its power is cut with no warning. When the battery runs low it gives the user time to put down what they are holding, "
        "then lets go and switches off. If power is lost suddenly, a hand that grips may stay closed. The user can then free each finger by hand (section 15.3).")
    heading(doc, "15.1  What happens", 2)
    table(doc, ["What happens to the power", "What the hand does", "Where the digits end up"],
          [("Battery reaches 6.8 V at rest", "Red LED slow blink (warning).", "Unchanged"),
           ("Battery reaches 6.4 V at rest, hand open", "Powers off at once.", "Open, parked"),
           ("Battery reaches 6.4 V at rest, something in the grip", "New grips are blocked (opening still works). A low-battery buzz every 5 s. The user has 60 s to put the object down and open the hand. "
            "As soon as the hand is open, it powers off. After 60 s it lets go by itself (opens every digit, up to 3 s) and powers off.", "Open, parked"),
           ("Battery below 5.9 V for 2 s while working", "Powers off at once, without letting go (the battery cannot be trusted to open the hand).", "Where they were"),
           ("Battery cells hot", "Powers off at once.", "Where they were"),
           ("The user presses the soft-power module's own button", "The module cuts the supply. The program cannot park the digits.", "Where they were"),
           ("A cell comes loose, the fuse blows, or the protection board cuts out", "Everything loses power at once.", "Where they were"),
           ("The program hangs", "The watchdog resets the board within 100 ms. The motors coast. The program starts again from the top.", "Where they were; homing runs again")],
          widths_in=[2.0, 3.3, 1.4], font_size=8.5)
    heading(doc, "15.2  Reasoning", 2)
    bullets(doc, [
        "**Let go before shutdown.** A hand that switches off with its fingers closed on an object stays closed if its drives cannot be turned backwards (T3). The hand opens itself before it cuts power, and gives the user the 60 s first so an object is not dropped. "
        "The 60 s grace and the 5 s buzz come from study 07. That the hand opens by itself at the end of the grace period is the default chosen here. The team confirms it (section 20).",
        "**Why not let go on a collapsing battery.** Opening a hand uses the motors, and a battery that is collapsing cannot be relied on to do it. The program saves what it can and switches off.",
        "**Why switching the hand on needs a margin.** See section 2.",
        "**Parked flags.** Only a clean shut-down (low battery with time, or idle) parks the digits, and so lets the next start measure creep (section 4).",
    ])
    vt(doc, [
        ("RELEASE_GRACE_S", "Study 07."),
        ("LOW_BATT_BUZZ_S", "Study 07."),
        ("RELEASE_OPEN_TIMEOUT_MS", "A finger opens in about a second at homing speed. A guess for the longest time allowed."),
        ("BATT_COLLAPSE_S", "Study 07: ignores the normal dip during a hard squeeze."),
    ])
    heading(doc, "15.3  The mechanical release", 2)
    para(doc, "If the drives cannot be turned backwards by the load, a hand that loses power while gripping stays closed (study 09, T13). The firmware opens the hand before the battery cuts out, but it cannot do that for a sudden loss (a loose cell, a blown fuse, the protection board cutting out, the soft-power button) or for a collapsing battery. "
              "So the hand has a mechanical release: the user frees each finger by hand, with no power. It works on the couplers, the small parts in the forearm's wrist bay where each finger's tendon joins its motor's tendon.", size=10.5)
    bullets(doc, [
        "**Steps:** take out the bay lid's 2 screws (2.0 mm hex key), unplug the lid's switch lead, lift the lid off. Then free the five couplers in the order index, ring, middle, little, thumb, and lift each one out.",
        "**Four couplers (thumb, middle, ring, little)** have a pull tab on their steel pin. Hook the tab's ring with a fingernail, a pen tip or a bent paper clip and pull it 3 mm along the pin. Both tendon loops come off the pin, and the finger's return cords open the finger.",
        "**Index** has a plain pin and no tab, because its tab would hit the lid's screw tab. Push the pin 3 mm sideways with a 1.5 mm hex key, from the thumb side. The key reaches the pin only when index is at least 5 mm closed.",
        "**What this means for the program:** before a planned hand removal the hand is powered, `arm` is sent and index is parked at about 7 mm of travel (`goto 1 0.27`, because 7 of 25.5 mm is 0.27 of its travel). The normal shut-down parks every digit at the open stop, so this is a deliberate bench step. In an emergency a gripping index is normally closed further than 5 mm; if it is not, that finger is nearly open anyway and the other four are freed.",
        "**It is several actions, not one**, and it is slow. It does not replace the firmware opening the hand first. A one-action release (a sliding drive frame or spool clutches) waits on the real motors (T0).",
    ])
    unsure_box(doc, "**Designed, not yet built or tested.** Unknown until the bench: whether a drive holds a grip without power (T3, B9); how hard a pull tab pulls out, or index's pin pushes out, with the tendon loaded (an estimate of 4 to 36 N plus the pin's snug grip, K2); whether each coupler keeps its angle in the bay (U30); every fit (coupon rows F and G); the real hex key's leg lengths. "
                    "The team must test it (B14) before the hand is used with a person.")

    # ------------------------------------------------------------- 16
    sec(doc, 16, "Battery, temperature and watchdog limits",
        "Three things are watched all the time, in every state: the battery, the temperatures, and the program itself. "
        "The battery limits are checked in a way that ignores the normal voltage dip when the motors squeeze hard. The temperature limits protect the printed parts near the motors. The watchdog restarts the board if the program ever freezes.")
    heading(doc, "16.1  The battery", 2)
    bullets(doc, [
        "**The pack.** Two genuine 18650 cells in series (2S): 8.4 V full, 7.2 V nominal, about 6.0 V empty, with a protection board (BMS) and a 7.5 A fuse. The cells are charged outside the hand as a matched pair (decision D-026), so the program has no charger input.",
        f"**Averaged, and checked at rest.** The program averages the battery voltage over {cv('BATT_AVG_S')}. When all five motors squeeze hard, the voltage dips by a few tenths of a volt. If the program judged the charge during a squeeze it could shut the hand off in the middle of a task. "
        f"So the warning and cut-off levels ({cv('BATT_WARN_V')} and {cv('BATT_CUT_V')}) are only checked when the motors have been resting for {cv('REST_S')}.",
        f"**A separate lower level for a real collapse.** Below {cv('BATT_COLLAPSE_V')} for {cv('BATT_COLLAPSE_S')}, even under load, the hand powers off at once. The battery's own protection board trips near 5.8 V, so this is just above it. Thresholds on cheap protection boards vary between listings, so B1 and B13 check them with a variable supply.",
        "**The reading.** The INA226 gives the battery voltage. If it is missing, the divider on multiplexer channel 10 is used. A reading under 3 V means no battery (USB power only): the collapse and cut-off rules ignore it, because a missing battery is not a collapsing one.",
        "**What counts as resting.** The motors count as resting when no digit has been driven for REST_S. A digit in the hold state (holding an object at a small current) or a disabled digit does not count as driven. Otherwise a held object would stop the low-battery check for ever.",
        "**An emergency power-off** (collapse or hot cells) coasts every motor, saves the data, clears every parked flag and pulses the soft-power module's OFF input. If the board is still powered one second later (no soft-power module fitted), the hand stays in a fault with the motors coasting, and that fault cannot be cleared. A held object stays held: see section 15.3.",
    ])
    heading(doc, "16.2  Temperatures", 2)
    bullets(doc, [
        f"**Motor area: {cv('TEMP_MOTOR_LIMIT_C')} to start.** Above it, grips are limited to the hold level and the LED warns. Ten degrees above it, the hand faults and the motors coast. "
        "The parts next to the motors are polycarbonate and the shell is PETG (decision D-025). Once test T11 has measured the real temperatures, the limit may rise toward 55 degrees. T11's pass numbers are PETG parts under 50 degrees and motors under 70 degrees.",
        f"**Battery cells: {cv('TEMP_BATT_CUT_C')}.** An NTC thermistor bead against one cell is read through the multiplexer. Above the limit the hand powers off. No charging happens in the hand, so there is no charging-temperature rule.",
        f"**The thermistor numbers.** The program assumes a 10 k NTC with a beta of {cv('THERM_BETA')} and a 10 k pull-up, fed from the 3.3 V sensor rail. That rail is read through a 1:2 divider on multiplexer channel 12, so the rail in the formula is twice the reading. The beta is not known until the parts arrive (T0). A reading is checked against a known temperature before it is trusted.",
    ])
    heading(doc, "16.3  The watchdog", 2)
    bullets(doc, [
        f"The board's watchdog is set to {cv('WDT_TIMEOUT_MS')}. The control loop feeds it every pass (every 10 ms), and the start-up and shut-down routines feed it inside every wait. If the program hangs, the board resets within 100 ms.",
        "While the board resets, the DRV8833's input pull-down resistors hold the motor inputs low, so every motor coasts. After the reset the program starts from the top. Nothing resumes a grip.",
        "Writing to flash can take longer than 100 ms (a page erase), so while it writes the watchdog is lengthened to 3 s and then set back. The motors keep their last PWM during that time. Flash is written only at calibration, homing, shut-down and by the `save`, `fsrcal` and `digitcal` commands.",
        f"A control pass longer than {cv('LOOP_OVERRUN_MS')} is counted and logged, so slow code shows up before it causes a reset.",
    ])
    heading(doc, "16.4  Other rails and limits", 2)
    bullets(doc, [
        "**5 V and 3.3 V rails** are read through the multiplexer and must stay within 5 % (test T10). A rail out of range is logged and shown with the slow red blink.",
        "**Total motor current** is limited in section 11. The INA226 reads it for the limit and for the log.",
        "**Muscle inputs** above 2.8 V for 1 s are reported as saturated, so a sensor gain that is too high is noticed.",
    ])
    vt(doc, [
        ("BATT_WARN_V", "3.4 V per cell (study 07)."),
        ("BATT_CUT_V", "3.2 V per cell (study 07)."),
        ("BATT_COLLAPSE_V", "Just above the protection board's trip (about 5.8 V)."),
        ("BATT_AVG_S", "Smooths the normal dip. Study 07."),
        ("REST_S", "Motors count as resting after this long. A guess; T10 checks it."),
        ("TEMP_MOTOR_LIMIT_C", "Study 07: 45 degrees to start. May rise to 55 after T11."),
        ("TEMP_BATT_CUT_C", "Li-ion safety (study 06)."),
        ("WDT_TIMEOUT_MS", "Study 07: 100 ms."),
        ("LOOP_OVERRUN_MS", "Half as long again as the loop period. A guess."),
        ("THERM_BETA", "A common value for a 10 k bead. Measured in T0."),
        ("RAIL_TOL", "Study 09, T10."),
    ])

    # ------------------------------------------------------------- 17
    sec(doc, 17, "Haptics",
        "A small vibration motor tells the user what the hand is doing: a click when a finger touches, a pulse rate that rises with grip force, and short patterns for mode changes and warnings. "
        "A person who cannot feel a grip can still feel how hard it is.")
    heading(doc, "17.1  What happens", 2)
    table(doc, ["Buzz", "When", "Pattern"],
          [("Click", "A pad first reports contact (at most every 150 ms)", "40 ms"),
           ("Ready", "Start-up finished", "Double buzz"),
           ("Fine mode", "Entering Fine mode", "Double buzz"),
           ("General mode", "Entering General mode", "Single buzz"),
           ("Pending", "A mode change is waiting for the hand to open", "Three short"),
           ("Cancelled", "A waiting mode change was cancelled", "Long, short"),
           ("Pattern number", "A Fine pattern was chosen", "1 to 4 buzzes"),
           ("Thumb hint", "Some patterns were skipped for the thumb position", "Long, short, before the pattern number"),
           ("Slip", "A held object slipped", "One short"),
           ("Low battery", "At the cut-off level, every 5 s", "Long, short, long"),
           ("Fault", "A fault", "Three long"),
           ("Rejected", "A fault clear or calibration was refused", "Five short"),
           ("Power off", "Shutting down", "One long")],
          widths_in=[1.4, 3.3, 2.0], font_size=8.5)
    bullets(doc, [
        "**Force feedback.** While the user squeezes a gripping digit, the program pulses the motor at 2 to 10 pulses a second. The rate rises with the highest pad force, from the lightest touch to the force limit. When the user relaxes or the hand holds steady, the pulses stop.",
        "**Muscle readings freeze** during a buzz and for 30 ms after, because the vibration shakes the sensors.",
        "**Queue.** Buzzes wait in a queue. Nothing in the program waits for a buzz to finish.",
    ])
    heading(doc, "17.2  Reasoning", 2)
    bullets(doc, [
        "**One pulse on contact, then a rate that rises with force.** Studies find that vibration feedback on grip force helps the user control force, although how much depends on the task and on training (study 05). It answers the team's top user complaint, that there is no sense of grip force.",
        "**The motor is a coin ERM.** It is cheap, but it takes tens of milliseconds to spin up, so a very short buzz is barely felt. That is why a click is 40 ms and the shortest gap is 150 ms.",
        "**3 V from a 5 V rail.** The 1027 coin motor is rated 3 V and draws about 60 mA. It runs from the 5 V rail through a MOSFET, so the program limits the PWM duty to 60 %, which is 3 V on average.",
        "**Mounting.** In the forearm cuff, at least 30 mm from any electrode (study 05).",
        "**Force pulses only while squeezing.** A buzz that never stops while an object is held would be tiring and would be ignored. This choice is a guess. B5 and T8 show whether users want it.",
    ])
    vt(doc, [
        ("VIB_PWM_HZ", "Same timer as the motors."),
        ("VIB_DUTY_MAX", "3 V average from a 5 V rail."),
        ("VIB_CLICK_MS", "A coin motor needs tens of ms to spin up."),
        ("VIB_MIN_GAP_MS", "One click at most every 150 ms."),
        ("VIB_RATE_MIN_HZ", "Study 07."),
        ("VIB_RATE_MAX_HZ", "Study 07."),
        ("VIB_BLANK_EXTRA_MS", "Study 05."),
    ])

    # ------------------------------------------------------------- 18
    sec(doc, 18, "Logging and commands",
        "The program streams its numbers to a laptop, over USB on the bench and over Bluetooth when someone is wearing the electrodes. The team uses this to tune the thresholds and to keep test data for the review panel. "
        "A short set of text commands changes settings and runs bench tests.")
    heading(doc, "18.1  What is logged", 2)
    bullets(doc, [
        f"**Fast line** at {cv('LOG_HZ')}: time, hand state, mode, pattern, thumb position, fault; both muscle envelopes in mV and the two efforts; battery voltage and total current; and for each digit its encoder count, duty, pad level, contact flags and state. About 150 bytes a line (an estimate), so about 7.5 kB a second.",
        f"**Slow line** every {cv('LOG_SLOW_PERIOD_S')}: temperatures, rails, the longest control pass, overruns, dropped log lines, each digit's creep, and the reset reason.",
        "**Event lines** for faults, warnings, mode changes, pattern changes, thumb position changes and calibration, sent at once. Each time a muscle effort starts a movement, an event line also gives the delay in milliseconds against its target (bring-up B12 reads these).",
        "**A queue sits between the control loop and the log.** If Bluetooth cannot keep up, the oldest lines are dropped and counted. The control loop never waits.",
    ])
    heading(doc, "18.2  The commands", 2)
    para(doc, "The same text commands work over USB and Bluetooth. Document 3, section 5.12, lists them all. The main groups are:")
    bullets(doc, [
        "**Read and tune:** `?`, `get [name]` (with no name it lists every constant), `set`, `save`, `defaults`, `log`, `usb`. `set` refuses a value above a ceiling or below a floor, and any value for a read-only row.",
        "**Bench tests (armed):** `t2`, `t3`, `t5`. `emg` and `mux` only read; `emg <s> m` runs the motors too, so it is armed (unhook the tendons first).",
        "**Set-up and calibration:** `fsrcal` (no arm needed), `cal` (armed), `home` (armed), `newtendon` (armed), `digitcal` (stores a measured number for one digit: no arm needed).",
        "**Armed commands:** these work only after `arm`, and then for ARM_TIMEOUT_S (60 s): `d`, `goto`, `mode`, `pattern`, `cal`, `home`, `newtendon`, `t2`, `t3`, `t5`, `emg <s> m`, and `wdttest`. Anything else needs no `arm`: `help`, `?`, `get`, `set`, `save`, `defaults`, `log`, `usb`, `mux`, `buzz`, `led`, `fsrcal`, `digitcal`, `resume`, `reboot`, `shutdown`.",
        "**Stop:** `stop` (brake every motor) and `coast`. These always work, even in the middle of a test, and while a test or a sequence such as homing is running nothing else is accepted. They also end the arm window and pause the control loop, so the hand does not start again at once: `resume` (or the next `arm`) lets it drive again.",
        "**Bring-up:** `wdttest` freezes the control loop on purpose, so bring-up B2 can show that the watchdog resets the board within 100 ms and that every motor coasts. `reboot` restarts the board and `shutdown` runs the normal power-down.",
    ])
    heading(doc, "18.3  Reasoning", 2)
    bullets(doc, [
        "**Testing is graded as much as the device.** A record of the signals and the states lets the team show what was measured.",
        "**Electrical safety.** While electrodes are on a person, log only over Bluetooth or from a laptop running on battery. Never connect a mains-powered laptop to the hand. This is a rule for the team (study 06, safety rule 4). The program cannot detect it.",
        "**Commands cannot move motors by accident.** A stray Bluetooth write cannot move a digit, because motor commands need `arm` first, and `stop` and `coast` also end the arm window. `set` refuses values past the limits of the safety rows (a ceiling on the force, current and temperature rows, a floor on the two low-voltage cut-offs: the rows marked in Document 3, section 4), so no command can raise a force limit above what the gears and the battery allow, or lower the battery cut-off below its safe level. Rows marked Fixed by design with no limit are read-only.",
        "**Rates.** 50 to 100 Hz is enough to see a muscle signal, and a grip, develop (study 07). Bluetooth throughput is the limit, not the processor.",
    ])
    vt(doc, [
        ("LOG_HZ", "Study 07: 50 to 100 Hz. B6 checks that Bluetooth carries it."),
        ("LOG_SLOW_PERIOD_S", "Temperatures and rails change slowly."),
        ("LOG_RING_LINES", "About a second of the fast stream. A guess."),
        ("ARM_TIMEOUT_S", "A short window, so a forgotten `arm` does not stay open."),
        ("SERIAL_BAUD", "As the bench firmware."),
    ])

    # ------------------------------------------------------------- 19
    heading(doc, "19  Bring-up checklist", 1)
    plain_terms(doc, "'Bring-up' means switching on new hardware and firmware step by step, starting with the simplest checks. Each stage must pass before the next. "
                     "The stages run in order because later ones depend on earlier ones. In particular the drive hold test (B9) comes before any grip tuning. "
                     "Nothing here has been done yet.")
    para(doc, "First power-up of any new board uses the bench supply limited to about 0.3 A (study 06). The muscle-sensor and thumb stages use a teammate or the test subject.", size=10.5)
    table(doc, ["Stage", "What to do", "Pass if"],
          [("B1  Power and rails", "Bench supply at 7.4 V, motors unplugged. Press the power button. Measure the rails. Send the OFF pulse. Check the protection board's thresholds with a variable supply. Read the INA226 and both thermistors.",
            "The switch latches and the OFF pulse turns it off. 5 V and 3.3 V within 5 %. No pin above 3.3 V. The INA226 and thermistors give plausible numbers."),
           ("B2  Pins, drivers, watchdog", "Plug in the motors. Reset and program the board: watch for twitches. Run each motor at plus and minus 20 %: direction, encoder sign. Check brake and coast. Check the LEDC pin swap on reversal (or fall back to MCPWM). "
            "Stop the loop on purpose (arm, then `wdttest`).", "No motor twitches at reset. Each motor runs both ways and its count follows. The board resets within 100 ms of a frozen loop and the motors coast."),
           ("B3  Timing", "Log the sensing-task period, the mux scan time, the longest control pass, the INA226 read time and the Bluetooth throughput, using the program's own timers (no pin is spare for a scope probe).",
            "Sensing every 5 ms within 0.5 %. Control pass under 3 ms typical and under 15 ms worst. The sensing task stays steady when the loop is busy."),
           ("B4  Muscle sensors (T6)", "Electrodes on a teammate. Stream both envelopes with `emg`. Repeat with the motors running and the tendon unhooked. Try a third sensor on the thumb muscles.",
            "Contraction at least 3 times rest on both sites, also with the motors running. Envelope under 2.8 V. No sign of motor noise in the signal. (Thumb site: at least 3 : 1 and under 30 % crosstalk, else the optional channels stay off.)"),
           ("B5  Pads, thumb switch, buzzer, LED", "Press each pad against a kitchen scale and record its table. Move the thumb to each stop and watch the Hall reading. Play every buzz pattern and LED pattern with `buzz` and `led`.",
            "Each pad reports contact by 0.25 N and gives a repeatable table. The Hall switch reads opposed and lateral correctly at both stops. Each buzz can be told apart by feel. Each LED pattern can be told apart."),
           ("B6  Logging and commands", "Connect over USB, then over Bluetooth from a laptop on battery. Stream at 50 Hz for 10 minutes. Try `arm`, `stop`, `set` above a ceiling and below a floor.",
            "No dropped lines at 50 Hz. Motor commands refused without `arm`. `stop` always works. A `set` past a ceiling or below a floor is refused."),
           ("B7  Mode switch (T9)", "Press for 50, 300, 1000, 2500 and 6000 ms. Rest the palm on a desk and a keyboard wrist rest for 10 minutes. Bump the hand against a table edge 20 times.",
            "Only the 300 ms press changes mode. The 2500 ms press changes the Fine pattern. All others are ignored. Zero false changes."),
           ("B8  Homing", "Switch off and on 20 times with the digits in random positions. Compare the creep reading with the collar's tick scale. Time a full homing.",
            "The open count repeats within about 30 counts. The tendon is never slack. No digit unwinds past open. The creep reading agrees with the tick scale to about 0.5 mm."),
           ("B9  Drive hold test (T3)", "Load a drive with about 35 N of hanging weight, then brake it, then coast it. Log creep for 60 s each.",
            "Sets HOLD_MODE: BRAKE if the creep is 0.5 mm or less in 60 s, otherwise DUTY. Must be done before any grip tuning."),
           ("B10  Grip control (T2, T5, T7)", "Measure pull against current (T2). Press a fingertip on a scale while slowly raising effort, then relax. Push the finger open while it holds.",
            "Force rises smoothly with effort. Holding force stays within 15 % for 60 s. The finger tightens when pushed open. A pinch reaches 3 N."),
           ("B11  Safe mode change and thumb behaviour", "Hold a 0.5 kg bottle in General mode and tap the switch. Move the thumb with the hand open and with it gripping. Step through the patterns with the thumb in each position.",
            "The LED shows pending and the bottle is not dropped. Fine mode starts only after the hand opens. A thumb move while gripping is ignored until the hand opens. Patterns that do not fit the thumb are skipped."),
           ("B12  Delay (latency)", "Record the time from the start of a muscle signal to the first encoder count, in each mode. The program measures it itself and logs an event line each time a muscle effort starts a movement.",
            "General within 125 ms. Fine within 90 ms."),
           ("B13  Battery (T10, T12)", "Run the battery down with repeated grips. At low charge, make every finger squeeze hard. Then let it reach the cut-off with an object held.",
            "No false shutdown during a squeeze. Warning at 6.8 V at rest. Let-go and power-off at 6.4 V. Immediate cut only below 5.9 V for 2 s."),
           ("B14  Power loss and release (T13)", "Pull the power while gripping. Then run the mechanical release (section 15.3): lid screws, switch lead, lid, then index (key), ring, middle, little, thumb. Time it and note the force on each tab and on index's pin (bench test K2). Park index at about 7 mm first and repeat with it at 5 mm, then at the open stop.", "The hand's behaviour matches section 15. Every finger opens with no power. Each pull or push can be done by hand (with the tendon loaded at the holding tension, or after pushing the finger a little further closed to ease it). Index's key works from 5 mm of travel and not at the open stop. Record the total time."),
           ("B15  Heat (T11)", "Ten minutes of repeated grip, hold and release. Read the temperatures with an infrared thermometer and the log.",
            "PETG parts under 50 degrees. Motors under 70 degrees. The motor-area limit is set from the result."),
           ("B16  Real tasks (T8)", "Type a set sentence (Point), press controller buttons, pick up 2 x 2 bricks, a coin and a pen, run the Box and Block Test. Both modes, three trials each.",
            "Record the success rate and the time for each task. Fine mode is faster on the small-object tasks.")],
          widths_in=[1.3, 3.0, 2.4], font_size=8)

    # ------------------------------------------------------------- 20
    heading(doc, "20  What the team must settle", 1)
    plain_terms(doc, "These are the open decisions behind this document. Each one says who or what decides it. The program is written so that none of them blocks the others, but the first one is a safety matter.")
    table(doc, ["#", "Open item", "How it gets decided"],
          [("1", "**The mechanical release** for a hand that loses power while gripping (section 15.3): it is designed (pull-tab pins, index's key push, the screwed lid) but not yet built or tested.", "Test it on the rig (K2, U30) and at B14, before the hand is used with a person. Depends on B9 (does the drive hold?): if the drives let go by themselves, the release matters less. The team then decides whether it is quick enough or a one-action release is needed."),
           ("2", "**HOLD_MODE:** hold with current (DUTY) or with the brake (BRAKE).", "The T3 hold test (B9)."),
           ("3", "**The optional thumb muscle channels** have no pins.", "If the first EMG session finds a clean thumb site, use mux channels 5 and 6 (only without the DRV8876 upgrade), or add two pins with an external converter."),
           ("4", "**The Point pattern:** where the thumb tucks, whether it is offered with the thumb in either position, and the index's tap speed against its force limit.", "T8 typing runs (section 8)."),
           ("5", "**Closing voltage:** 6 V or up to 7.4 V while closing.", "T5, and the team's answer to question Q11."),
           ("6", "**The order of homing** and whether to home two digits at once.", "A CAD check of the thumb's full close against the fingers, and B8 timing."),
           ("7", "**Opening by itself at the end of the 60 s grace** after a low battery.", "The team confirms it, with T13."),
           ("8", "**The better motor driver** (DRV8876, per-motor current).", "Test T5: if force cannot be held within 25 % of target, or the stall rule proves unreliable."),
           ("9", "**The soft-power module:** its OFF input, pulse length and whether a rocker switch is used instead.", "B1."),
           ("10", "**The Hall switch's supply and levels** (A3144 from 5 V, the reading levels).", "U21 on the first thumb."),
           ("11", "**The LED part's polarity** (LED_ACTIVE_LOW).", "When the part is bought."),
           ("12", "**Pad calibration tables** (FSR_RAW_CONTACT_MV and the 6-point tables).", "B5 and T5."),
           ("13", "**Whether the cheap muscle sensors pass T6.**", "B4. If not, order two MyoWare 2 boards. The firmware is unchanged.")],
          widths_in=[0.3, 3.3, 3.1], font_size=8.5)

    heading(doc, "References", 1)
    bullets(doc, [
        "Study 05 (muscle sensing, touch, haptics, mode switch), study 06 (electronics and power), study 07 (control behaviour), study 09 (build stages and tests): `research/trade-studies/`.",
        "Decisions D-012 to D-037: `notes/DECISIONS.md`. In particular D-016 to D-018 (sensing, touch, electronics), D-026 (battery), D-030 (thumb click-stops and Hall switch), D-032 (tendon tension and creep), D-033 (return cords), D-036 (the lid's switch and LED).",
        "Component data and the draft pin plan: `research/components/electronics_power.md`. Shared dimensions: `params/odin_params.py`.",
        "The pin map and every constant: Document 3 (Complete Pseudocode), sections 3 and 4.",
        "Assembly and Tendon-Tensioning Procedure, step 9 (homing) and service card S3 (renewing a tendon).",
        "Farrell and Weir 2007, The optimal controller delay for myoelectric prostheses, IEEE Trans. Neural Systems and Rehabilitation Engineering (as quoted in study 07).",
    ])
    return doc


def main():
    doc = build()
    save(doc, OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

"""Builds Document 3, the complete control pseudocode for the Odin Pro V1 hand:

    docs/Odin_Pro_V1_Complete_Pseudocode.docx

Run from the repo root:
    uv run --no-project --python 3.12 --with python-docx python docs/build_document3.py

Edit the text HERE, not in the .docx.

This file is also the ONE place for the pin map and the constants table. docs/build_document2.py
(the control rationale) imports PINS, MUX_CHANNELS, CONSTS and the helpers from here, so both documents
always show the same numbers. Values that come from the design are read from params/odin_params.py (P)
and checked against the numbers quoted from the decisions.
"""

import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "params"))

import odin_params as P  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Pt  # noqa: E402
from docx_helpers import (_shade, bullets, glossary, heading, new_document, para, plain_terms,  # noqa: E402
                          save, table, unsure_box, decision_box)

OUT = os.path.join(ROOT, "docs", "Odin_Pro_V1_Complete_Pseudocode.docx")

# ------------------------------------------------------------------ numbers read from params (checked)
TRAVEL_MM = P.TENDON_TRAVEL                      # 25.5 mm, full close of a finger
MARGIN_MM = P.COUPLER_MARGIN                     # 4.5 mm spare coupler travel (D-032)
OPEN_STOP_MM = 0.5                               # the open stop sits 0.5 mm behind the bulkhead (cad/forearm_wrist_v1)
BRAID_STRETCH_MM = 0.8                           # estimate at 40 N (U17)
CREEP_LIMIT_MM = round(MARGIN_MM - BRAID_STRETCH_MM - OPEN_STOP_MM, 1)   # 3.2 mm (D-032)
THUMB_TRAVEL_MM = 17.7                           # 7.9 (MCP) + 9.8 (IP), D-031
assert (TRAVEL_MM, MARGIN_MM, CREEP_LIMIT_MM) == (25.5, 4.5, 3.2)
assert P.SPOOL_R_OPTIONS == (3.0, 3.5)
COUNTS_TURN = {"A": 4 * 7 * 150, "B": 4 * 7 * 250}           # 4200 / 7000 counts per output turn
SPOOL_R = {"A": 3.0, "B": 3.5}
MM_PER_COUNT = {k: 2 * math.pi * SPOOL_R[k] / COUNTS_TURN[k] for k in COUNTS_TURN}
TRAVEL_COUNTS = {k: TRAVEL_MM / MM_PER_COUNT[k] for k in COUNTS_TURN}
assert round(TRAVEL_COUNTS["A"], -2) == 5700 and round(TRAVEL_COUNTS["B"], -2) == 8100
assert abs(MM_PER_COUNT["B"] - 0.00314) < 1e-4
SLIP_COUNTS = {k: 0.4 / MM_PER_COUNT[k] for k in COUNTS_TURN}  # 0.4 mm of tendon in counts

# ------------------------------------------------------------------ the pin map (ONE table)
# (function, GPIO, how it is used, where it is wired, what bench_stage1 used this pin for)
PINS = [
    ("EMG site 0, flexor (closes)", "1", "ADC1 CH0, analog in", "Muscle sensor envelope output, forearm cuff cable", "same (EMG 1)"),
    ("EMG site 1, extensor (opens)", "2", "ADC1 CH1, analog in", "Muscle sensor envelope output, forearm cuff cable", "same (EMG 2)"),
    ("Mux signal (SIG)", "6", "ADC1 CH5, analog in", "CD74HC4067 common pin", "fingertip pad read directly"),
    ("Mux select S0", "7", "digital out", "CD74HC4067 S0", "not used"),
    ("Mux select S1", "10", "digital out", "CD74HC4067 S1", "not used"),
    ("Mux select S2", "3", "digital out (strapping pin, see note 2)", "CD74HC4067 S2", "not used"),
    ("Mux select S3", "0", "digital out (strapping pin, BOOT button, see note 2)", "CD74HC4067 S3", "emergency-stop button"),
    ("I2C data (SDA)", "8", "I2C, 400 kHz", "INA226 (total motor current, battery voltage)", "same"),
    ("I2C clock (SCL)", "9", "I2C, 400 kHz", "INA226", "same"),
    ("Encoder, thumb (digit 0): A / B", "11 / 12", "PCNT unit 0", "N20 Hall encoder, powered from 3.3 V", "same (the one bench drive)"),
    ("Encoder, index (digit 1): A / B", "13 / 14", "PCNT unit 1", "N20 Hall encoder", "not used"),
    ("Encoder, middle (digit 2): A / B", "15 / 16", "PCNT unit 2", "N20 Hall encoder", "not used"),
    ("Encoder, ring (digit 3): A / B", "17 / 18", "PCNT unit 3", "N20 Hall encoder", "not used"),
    ("Encoder, little (digit 4): A / B", "21 / 47", "pin interrupts (the 5th encoder)", "N20 Hall encoder", "47 = vibration gate (differs)"),
    ("Motor, thumb (digit 0): IN1 / IN2", "39 / 40", "LEDC PWM", "DRV8833 AIN1+BIN1 / AIN2+BIN2", "same (the one bench drive)"),
    ("Motor, index (digit 1): IN1 / IN2", "41 / 42", "LEDC PWM", "DRV8833", "not used"),
    ("Motor, middle (digit 2): IN1 / IN2", "35 / 36", "LEDC PWM", "DRV8833", "not used"),
    ("Motor, ring (digit 3): IN1 / IN2", "37 / 38", "LEDC PWM (38 may carry the board's RGB LED, note 3)", "DRV8833", "not used"),
    ("Motor, little (digit 4): IN1 / IN2", "45 / 46", "LEDC PWM (strapping pins, note 2)", "DRV8833", "not used"),
    ("Vibration motor gate", "43", "LEDC PWM (UART0 TX, note 2)", "Logic-level MOSFET gate, coin ERM on the 5 V rail", "47"),
    ("Mode switch", "44", "digital in, pull-up (UART0 RX)", "Tactile switch to ground, on the bay lid's board", "not used"),
    ("Mode LED, red", "5", "digital out (active level set by LED_ACTIVE_LOW)", "Bicolour LED, on the bay lid's board", "not used"),
    ("Mode LED, green", "48", "digital out (note 3)", "Bicolour LED, on the bay lid's board", "not used"),
    ("Soft-power OFF", "4", "digital out, 10 k pull-down to ground", "OFF input of the soft-power module", "not used"),
    ("USB D- / D+", "19 / 20", "native USB serial", "USB socket on the forearm side panel", "same"),
]
PIN_NAMES = {
    "EMG site 0, flexor (closes)": "PIN_EMG_FLEX", "EMG site 1, extensor (opens)": "PIN_EMG_EXT",
    "Mux signal (SIG)": "PIN_MUX_SIG", "Mux select S0": "PIN_MUX_S0", "Mux select S1": "PIN_MUX_S1",
    "Mux select S2": "PIN_MUX_S2", "Mux select S3": "PIN_MUX_S3", "I2C data (SDA)": "PIN_SDA", "I2C clock (SCL)": "PIN_SCL",
    "Encoder, thumb (digit 0): A / B": "PIN_ENC_A[0] / PIN_ENC_B[0]", "Encoder, index (digit 1): A / B": "PIN_ENC_A[1] / PIN_ENC_B[1]",
    "Encoder, middle (digit 2): A / B": "PIN_ENC_A[2] / PIN_ENC_B[2]", "Encoder, ring (digit 3): A / B": "PIN_ENC_A[3] / PIN_ENC_B[3]",
    "Encoder, little (digit 4): A / B": "PIN_ENC_A[4] / PIN_ENC_B[4]",
    "Motor, thumb (digit 0): IN1 / IN2": "MOTOR_IN1[0] / MOTOR_IN2[0]", "Motor, index (digit 1): IN1 / IN2": "MOTOR_IN1[1] / MOTOR_IN2[1]",
    "Motor, middle (digit 2): IN1 / IN2": "MOTOR_IN1[2] / MOTOR_IN2[2]", "Motor, ring (digit 3): IN1 / IN2": "MOTOR_IN1[3] / MOTOR_IN2[3]",
    "Motor, little (digit 4): IN1 / IN2": "MOTOR_IN1[4] / MOTOR_IN2[4]",
    "Vibration motor gate": "PIN_VIB", "Mode switch": "PIN_MODE_SWITCH", "Mode LED, red": "PIN_LED_RED", "Mode LED, green": "PIN_LED_GREEN",
    "Soft-power OFF": "PIN_POWER_OFF", "USB D- / D+": "(native USB)",
}
assert set(PIN_NAMES) == {r[0] for r in PINS}, "pin names out of step with the pin table"
PIN_NOTES = [
    "**Note 1. Nothing is spare.** All 36 GPIO pins on the board are used (34 usable plus the two USB pins). Nothing in this table can be moved without moving something else.",
    "**Note 2. Strapping and UART pins.** GPIO 0, 3, 45 and 46 are read by the chip when it starts, and GPIO 43 and 44 carry boot messages. "
    "Every one of them is wired to something that is harmless while the board starts (a logic input, a motor driver whose inputs are pulled low, a switch). "
    "Bring-up stage B2 checks that no motor twitches while the board resets or is programmed. If one does, swap its pins with a clean pair.",
    "**Note 3. The board's own RGB LED** sits on GPIO 48 (board version 1.0) or GPIO 38 (version 1.1). It is not used by the program. "
    "It may flash random colours when its pin is toggled; it is inside the forearm, so ignore it or remove it.",
    "**Note 4. Optional thumb muscle channels.** The optional extra muscle channels (EMG_THUMB_CH_ENABLED) have no pins of their own. "
    "If a clean thumb site is found, they go on mux channels 5 and 6, which are free as long as the better motor drivers (the DRV8876 upgrade, which need those channels) are not fitted. "
    "If both are wanted, the team has to find two more pins (for example a small external converter on I2C). This is undecided.",
    "**Note 5. The lid plug.** The mode switch needs one signal wire and the bicolour LED needs two (red, green), and the three share one ground: four wires, so the lid's plug is a four-pin PH plug.",
]

# The 16 channels of the CD74HC4067 multiplexer.
MUX_CHANNELS = [
    ("0, 1, 2, 3, 4", "Fingertip pad force: thumb, index, middle, ring, little", "Pad from 3V3_SENSE to the node, 10 k to ground; 100 nF to ground", "pad_mV[d]"),
    ("5, 6", "Spare. Optional thumb muscle channels 3 and 4 (note 4)", "-", "-"),
    ("7, 8, 9", "Spare. Motor current of digits 2 to 4 if the DRV8876 upgrade is fitted (with 5 and 6: digits 0 to 4)", "-", "-"),
    ("10", "Battery voltage", "100 k / 27 k divider: 8.4 V becomes 1.79 V", "batt_mux_mV"),
    ("11", "Battery cell temperature", "10 k NTC bead against one cell, 10 k pull-up to 3V3_SENSE", "temp_batt_mV"),
    ("12", "3V3_SENSE rail monitor", "1:2 divider (corrects the sensor readings if the rail moves)", "rail_3v3_mV"),
    ("13", "5 V rail monitor", "1:2 divider (assumed ratio, set by the wiring)", "rail_5v_mV"),
    ("14", "Motor-area temperature", "10 k NTC near the drive cartridge, 10 k pull-up to 3V3_SENSE", "temp_motor_mV"),
    ("15", "Thumb position (Hall switch)", "A3144 output, 10 k pull-up to 3V3_SENSE (low = magnet near = opposed stop)", "hall_mV"),
]
MUX_NOTE = ("The motor-current signals use channels 5 to 9 only if the DRV8876 upgrade is fitted (test T5 decides). "
            "The scan reads only the channels in MUX_USED, so unused channels cost nothing.")

# ------------------------------------------------------------------ the constants table (ONE table)
# K(group, name, value, unit, how, note, ceiling, floor)   how: see FIX/ST/MS/GU/UND below. ceiling: a limit `set` cannot go above.
# floor: a limit `set` cannot go below (the two low-voltage cut-offs: for these the safe direction is higher).
def FIX(src=""): return "Fixed by design" + (f" ({src})" if src else "")
def DRV(src): return f"Derived ({src})"
def ST(t): return f"Starting value; tuned in {t}"
def MS(t): return f"Measured in {t}"
def GU(t): return f"First guess; tuned in {t}"
def UND(t): return f"Undecided; settled in {t}"

CONSTS = []
def K(group, name, value, unit, how, note, ceiling="-", floor="-"):
    CONSTS.append(dict(group=group, name=name, value=str(value), unit=unit, how=how, note=note, ceiling=str(ceiling), floor=str(floor)))

G_TIME = "Timing and watchdog"
K(G_TIME, "SENSE_PERIOD_MS", 5, "ms", FIX("study 07"), "Sampling task period. 5 ms = 200 Hz muscle-envelope sampling.")
K(G_TIME, "CONTROL_PERIOD_MS", 10, "ms", ST("the latency test, bring-up B12"), "Control loop period (100 Hz).")
K(G_TIME, "WDT_TIMEOUT_MS", 100, "ms", FIX("study 07"), "Watchdog. The control loop feeds it every pass; if it stops, the board resets.", 100)
K(G_TIME, "LOOP_OVERRUN_MS", 15, "ms", GU("bring-up B3"), "A control pass longer than this is counted and logged.")
K(G_TIME, "LATENCY_GENERAL_MAX_MS", 125, "ms", FIX("study 07: best range 100 to 125 ms"), "Target: muscle onset to first motor movement, General mode.")
K(G_TIME, "LATENCY_FINE_MAX_MS", 90, "ms", ST("bring-up B12"), "Target for Fine mode (estimated 79 ms).")

G_EMG = "Muscle signals"
K(G_EMG, "EMG_ADC_MAX_MV", 2800, "mV", FIX("study 06: the ADC range ends near 2.9 V"), "Sensor gain is set so the envelope stays below this. Above it for EMG_SAT_MS = saturated.")
K(G_EMG, "EMG_SAT_MS", 1000, "ms", GU("T6"), "Time stuck at the top of the range before the sensor is reported as saturated.")
K(G_EMG, "EMG_AVG_GENERAL_MS", 100, "ms", ST("T6 and T8"), "Moving-average window for General mode (20 samples).")
K(G_EMG, "EMG_AVG_FINE_MS", 30, "ms", ST("T6 and T8"), "Moving-average window for Fine mode (6 samples).")
K(G_EMG, "EMG_REST_CAL_S", 3, "s", ST("T6"), "Relaxed recording time during calibration.")
K(G_EMG, "EMG_CONTRACT_CAL_S", 3, "s", ST("T6"), "Contraction recording time per site (70 to 80 % effort, not maximum).")
K(G_EMG, "EMG_CAL_PERCENTILE", 90, "%", ST("T6"), "Level used as 'full effort': one spike cannot set it.")
K(G_EMG, "EMG_MIN_RATIO", 3.0, "x", FIX("study 09, T6"), "Contraction must be at least this many times the rest level.")
K(G_EMG, "EMG_MIN_SPAN_MV", 100, "mV", GU("T6"), "Contraction minus rest must also exceed this, so a near-zero rest level cannot pass the ratio test by itself.")
K(G_EMG, "EMG_CAL_RETRIES", 1, "count", ST("T6"), "How many times calibration repeats after a weak site before the hand reports EMG_WEAK.")
K(G_EMG, "EMG_ON", 0.10, "fraction of range", ST("T6 and T8"), "A site turns on above this.")
K(G_EMG, "EMG_OFF", 0.07, "fraction of range", ST("T6 and T8"), "A site turns off below this (hysteresis).")
K(G_EMG, "EMG_COCONTRACT", 0.30, "fraction of range", ST("T6 and T8"), "Both sites above this at once = co-contraction: the command is 0.")
K(G_EMG, "EMG_GAIN_FINE", 1.35, "x", ST("T8"), "Fine mode makes the command this much stronger, so taps are quick.")
K(G_EMG, "EMG_EFFORT_CURVE", 1.0, "exponent", GU("T8"), "1.0 = straight line from effort to speed. Above 1 makes small efforts gentler.")
K(G_EMG, "COCON_STEP_ENABLED", "false", "on/off", FIX("study 07: off by default"), "A deliberate co-contraction steps to the next Fine pattern (hands-free). The mode switch hold is the main way.")
K(G_EMG, "COCON_STEP_MIN_MS", 200, "ms", ST("T8"), "Shortest co-contraction that counts as a step.")
K(G_EMG, "COCON_STEP_MAX_MS", 400, "ms", ST("T8"), "Longest. A longer one is ignored.")
K(G_EMG, "EMG_THUMB_CH_ENABLED", "false", "on/off", UND("the thumb-site test in the first EMG session"), "Optional thumb channels (study 05). Off unless a clean thumb site is found.")

G_MODE = "Mode switch, modes and patterns"
K(G_MODE, "SW_DEBOUNCE_MS", 20, "ms", ST("T9"), "A switch reading must stay the same this long to count.")
K(G_MODE, "TAP_MIN_MS", 150, "ms", ST("T9"), "Shortest press that counts as a tap (mode change).")
K(G_MODE, "TAP_MAX_MS", 800, "ms", ST("T9"), "Longest tap.")
K(G_MODE, "HOLD_MIN_MS", 1500, "ms", ST("T9"), "Shortest press that counts as a hold (next pattern, or clear a fault).")
K(G_MODE, "HOLD_MAX_MS", 4000, "ms", ST("T9"), "Longest hold. Anything between TAP_MAX_MS and HOLD_MIN_MS, or beyond HOLD_MAX_MS, is ignored.")
K(G_MODE, "OPEN_CLOSED_FRAC", 0.15, "fraction of travel", ST("T8"), "The hand counts as open when no steered digit touches anything and all are below this closure.")
K(G_MODE, "HOLDING_CLOSED_FRAC", 0.30, "fraction of travel", ST("T8"), "The hand counts as holding something when any steered digit touches or is closed past this.")
K(G_MODE, "LATERAL_THUMB_START", 0.60, "fraction of travel", FIX("study 07"), "General mode, thumb lateral: the thumb starts closing once the fingers are this far closed.")
K(G_MODE, "CURL_POSE_FRAC", 0.90, "fraction of travel", GU("T7 and T8"), "Where a curled digit rests. 0.90 leaves a margin so a curled finger does not sit hard on its own stop.")
K(G_MODE, "THUMB_TUCK_FRAC", "to be decided", "fraction of travel", UND("T8, typing"), "Point pattern: how far the thumb flexes to get out of the way.")
K(G_MODE, "THUMB_SETTLE_MS", 300, "ms", GU("the thumb rig tests"), "The thumb switch must read the same this long before the thumb position counts as changed.")
K(G_MODE, "HALL_ON_MV", 1000, "mV", GU("U21"), "Hall output at or below this = magnet near = opposed stop.")
K(G_MODE, "HALL_OFF_MV", 2000, "mV", GU("U21"), "At or above this = lateral. Between the two the previous reading stays (hysteresis).")

G_MOT = "Motors and encoders"
K(G_MOT, "PWM_FREQ_HZ", 20000, "Hz", FIX("study 06"), "Motor and vibration PWM. 20 kHz is above hearing.")
K(G_MOT, "PWM_BITS", 10, "bits", FIX("bench_stage1"), "PWM resolution (0 to 1023).")
K(G_MOT, "VCAP_FREE_V", 6.0, "V average", ST("T5, question Q11"), "Highest average motor voltage while a digit moves freely. May rise to 7.4 V if T5 shows closing is too slow.", 7.4)
K(G_MOT, "VCAP_FORCE_V", 6.0, "V average", FIX("study 07"), "Highest average voltage once a digit touches something. The current limits, not this, set the force.", 6.0)
K(G_MOT, "DUTY_MIN_MOVE", 0.18, "duty", ST("T5"), "Smallest duty that reliably moves a digit (bench_stage1 value). Below it a command is treated as 0.")
K(G_MOT, "DUTY_SLEW_PER_TICK", 0.08, "duty per tick", GU("T5"), "Largest duty change in one control pass, so the motor eases on and off.")
K(G_MOT, "R_WINDING_OHM", 9.0, "ohm (each motor)", MS("T2"), "Winding resistance. 9 ohm = 6 V / 0.67 A stall, from the listing. Each motor is measured.")
K(G_MOT, "STALL_CURRENT_A", 0.67, "A (each motor)", MS("T2"), "Stall current at 6 V, from the listing.")
K(G_MOT, "STALL_TORQUE_KGCM", "2.0 (A) / 3.2 (B)", "kg*cm", MS("T2"), "Stall torque of the gearmotor at 6 V, from the listing until T2 measures it (the listing figure is good to about plus or minus 30 %). torque_per_amp starts as this divided by STALL_CURRENT_A.")
K(G_MOT, "SPEED_PER_VOLT", 1280, "counts/s per V", MS("T2"), "No-load speed per volt (about 7,700 counts/s at 6 V, from the listing's rpm). Stored per motor; the homing opening move re-checks it.")
K(G_MOT, "COUNTS_PER_MOTOR_TURN", 28, "counts", FIX("study 07"), "7 pulses x 4 (quadrature) per motor shaft turn.")
K(G_MOT, "GEAR_RATIO", "150 or 250", "-", MS("T2"), "Real ratio of each gearmotor (spool A with 1:150, spool B with 1:250).")
K(G_MOT, "SPOOL_R_MM", "3.0 or 3.5", "mm", DRV("params SPOOL_R_OPTIONS"), "Spool radius at the tendon centre line. mm per count = 2 pi r / counts per output turn.")
K(G_MOT, "TRAVEL_MM", TRAVEL_MM, "mm of tendon", DRV("params TENDON_TRAVEL"), "Full close of a finger.")
K(G_MOT, "THUMB_TRAVEL_MM", THUMB_TRAVEL_MM, "mm of tendon", DRV("D-031: 7.9 + 9.8"), "Full close of the thumb.")
K(G_MOT, "TRAVEL_COUNTS", "5700 (A) / 8100 (B)", "counts (finger)", MS("T2 and K1"), "TRAVEL_MM / mm per count. The thumb's is 17.7 / mm per count. Measured counts replace the calculated ones.")
K(G_MOT, "OPEN_MARGIN_COUNTS", 30, "counts", ST("bring-up B8"), "Normal opening stops this far on the closing side of the open count, so the tendon never goes slack.")
K(G_MOT, "CLOSE_MARGIN_COUNTS", 50, "counts", GU("T5"), "Normal closing stops this far before the closed count, so a free close never hits the finger's own stop.")
K(G_MOT, "APPROACH_ZONE_FRAC", 0.05, "fraction of travel", GU("T5"), "Digits slow down inside this distance of either end.")
K(G_MOT, "STALL_SPEED_CPS", 30, "counts/s", FIX("bench_stage1"), "Below this speed a driven motor counts as stopped.")
K(G_MOT, "STALL_MS", 300, "ms", FIX("study 07: stall found within 0.3 s"), "Driven but stopped this long (outside a grip) = stall: the motor coasts.", 300)
K(G_MOT, "STALL_DUTY_MIN", 0.15, "duty", FIX("bench_stage1"), "The stall rule only applies above this duty.")
K(G_MOT, "GEAR_TORQUE_LIMIT_KGCM", 1.5, "kg*cm", FIX("D-012"), "No published gear limit for generic N20s. Stay at or below 1.5 kg*cm (about 42 N at a 3.5 mm spool).", 1.5)
K(G_MOT, "BENCH_STALL_MS", 3000, "ms", FIX("the bench firmware's guard command"), "Bench commands t2, t3 and t5 may hold a stall this long, so a hanging weight can be read. Normal running and the `d` command keep STALL_MS.", 3000)
K(G_MOT, "BENCH_DUTY_MAX", 0.6, "duty", FIX("study 01: the gears' design load"), "The longer bench stall applies only at this duty or below.", 0.6)

G_HOME = "Homing"
K(G_HOME, "HOME_ORDER", "thumb, index, middle, ring, little", "-", UND("a CAD check of the thumb's full close against the fingers"), "One digit at a time. Thumb first, while the fingers are open.")
K(G_HOME, "HOME_VOLT_V", 2.0, "V average", FIX("study 07: gentle stall"), "Closing voltage while homing (about the bench's duty 0.25 at 7.4 V). Gives about 0.22 A, a third of stall.", 3.0)
K(G_HOME, "HOME_OPEN_VOLT_V", 3.0, "V average", GU("T5"), "Voltage of the opening move after the closed stop is found. The program learns the free-motion speed and current here.")
K(G_MOT, "POSE_VOLT_V", 3.0, "V average", GU("T7"), "Voltage for moves to a pattern's resting pose (curl, tuck, open).")
K(G_HOME, "HOME_TIMEOUT_MS", 8000, "ms", FIX("bench_stage1"), "Longest a homing close may take.")
K(G_HOME, "HOME_MIN_FRACTION", 0.5, "fraction of travel", GU("bring-up B8"), "If the digit starts parked at open and stops sooner than this, something blocks it (HOME_BLOCKED).")
K(G_HOME, "HOME_REPEAT_COUNTS", 30, "counts", ST("bring-up B8"), "The open count must repeat within this over 20 power cycles (about 0.1 mm of tendon).")
K(G_HOME, "HOME_CLEAR_TIMEOUT_S", 10, "s", GU("bring-up B8"), "How long homing waits for a pad that feels something to be cleared.")
K(G_HOME, "COUPLER_MARGIN_MM", MARGIN_MM, "mm", DRV("params COUPLER_MARGIN, D-032"), "Spare coupler travel in the bay.")
K(G_HOME, "OPEN_STOP_MM", OPEN_STOP_MM, "mm", FIX("cad/forearm_wrist_v1"), "Where the coupler rests at the open stop on the collar's scale.")
K(G_HOME, "BRAID_STRETCH_MM", BRAID_STRETCH_MM, "mm", MS("U17, T5 and K1"), "Estimated tendon stretch at 40 N.")
K(G_HOME, "CREEP_LIMIT_MM", CREEP_LIMIT_MM, "mm", DRV("D-032: 4.5 - 0.8 - 0.5"), "Total creep homing may absorb. Beyond it the tendon is renewed.")
K(G_HOME, "CREEP_WARN_MM", 2.5, "mm", GU("K1, T5"), "Warning level, a little under CREEP_LIMIT_MM, so the team can plan the renewal.")

G_CON = "Contact detection"
K(G_CON, "CONTACT_FSR_ON_N", 0.25, "N", ST("T5"), "Pad level that counts as touching.")
K(G_CON, "CONTACT_FSR_OFF_N", 0.15, "N", ST("T5"), "Pad level below which touching ends (hysteresis).")
K(G_CON, "CONTACT_CURRENT_MARGIN_A", 0.12, "A", ST("T5"), "Modelled motor current above the learned free-motion current at the same speed by this much = contact.")
K(G_CON, "CONTACT_CURRENT_MS", 20, "ms", GU("T5"), "The current layer must hold this long (two control passes) before it counts.")
K(G_CON, "CONTACT_SPEED_FRAC", 0.30, "fraction", FIX("study 07"), "Speed below this fraction of the commanded speed ...")
K(G_CON, "CONTACT_SPEED_MS", 50, "ms", FIX("study 07"), "... for this long = contact.")
K(G_CON, "CONTACT_BLANK_MS", 150, "ms", GU("T5"), "After a digit starts moving, ignore the current and speed layers this long (the start-up looks like a slow-down).")
K(G_CON, "FSR_CAL_POINTS", 6, "points", FIX("study 05"), "Calibration table per pad, made by pressing on a kitchen scale.")
K(G_CON, "FSR_RAW_CONTACT_MV", "to be measured", "mV", MS("T5 pad calibration"), "Raw pad level for 0.25 N, used for contact until a digit has a calibration table.")

G_FORCE = "Grip force and holding"
K(G_FORCE, "GRIP_I_GENERAL_A", 0.36, "A", ST("T2 and T7"), "Highest grip current, General mode: 54 % of the 0.67 A stall (study 07 scales a stronger motor's 0.8 A limit by 0.45). T2's pull-versus-current curve replaces it.", 0.40)
K(G_FORCE, "GRIP_I_FINE_A", 0.18, "A", ST("T2 and T5"), "Highest grip current, Fine mode.", 0.40)
K(G_FORCE, "GRIP_BOOST_S", 2.5, "s", ST("T3 and T11"), "A grip may use the higher level this long (2 to 3 s), then steps down to the hold level.")
K(G_FORCE, "BOOST_REARM_S", 3, "s", GU("T11"), "After a boost the user must relax or open for this long before the next boost.")
K(G_FORCE, "HOLD_I_GENERAL_A", 0.17, "A", ST("T3 and T11"), "Hold current, General mode: 25 % of stall (study 07, thermal limit).", 0.17)
K(G_FORCE, "HOLD_I_FINE_A", 0.12, "A", GU("T3 and T7"), "Hold current, Fine mode.", 0.17)
K(G_FORCE, "FORCE_LIMIT_GENERAL_N", 6, "N", ST("T7"), "Pad force above which a grip eases off, General mode.", 6)
K(G_FORCE, "FORCE_LIMIT_FINE_N", 2, "N", ST("T5 and T8"), "Same for Fine mode. A key press needs 0.5 to 1.5 N.", 2)
K(G_FORCE, "FINE_KP", 0.05, "duty per N", GU("T5"), "Fine mode force loop, proportional gain.")
K(G_FORCE, "FINE_KI", 0.10, "duty per N per s", GU("T5"), "Fine mode force loop, integral gain.")
K(G_FORCE, "HOLD_MODE", "DUTY", "DUTY or BRAKE", UND("T3"), "DUTY: hold with HOLD_I. BRAKE: zero drive with the motor shorted, re-tighten only on slip. BRAKE if T3 shows creep <= T3_CREEP_PASS_MM.")
K(G_FORCE, "T3_CREEP_PASS_MM", 0.5, "mm in 60 s", FIX("study 09, T3"), "Creep a braked, loaded drive may show and still pass.")
K(G_FORCE, "SLIP_MM", 0.4, "mm of tendon", ST("T3 and T7"), "Opening by this much while holding = slip. 0.4 mm is 130 counts (spool B) or 90 (spool A).")
K(G_FORCE, "SLIP_STEP_A", 0.03, "A", GU("T7"), "Each slip raises the hold current by this much, up to HOLD_I.")
K(G_FORCE, "RETIGHTEN_MS", 200, "ms", GU("T7"), "In BRAKE mode, one re-tighten pulse lasts at most this long.")
K(G_FORCE, "I_TOTAL_MAX_A", 4.5, "A", FIX("study 06 power budget"), "Total motor current. Above it all digits are scaled down together.", 4.5)
K(G_FORCE, "I_TOTAL_HARD_A", 5.5, "A", FIX("fuse 7.5 A"), "Above this for I_TOTAL_HARD_MS the hand faults and coasts.", 5.5)
K(G_FORCE, "I_TOTAL_HARD_MS", 20, "ms", GU("T10"), "")

G_SAFE = "Battery, temperature, power"
K(G_SAFE, "BATT_WARN_V", 6.8, "V", FIX("study 07"), "Warning level, checked when the motors rest (3.4 V per cell).")
K(G_SAFE, "BATT_CUT_V", 6.4, "V", FIX("study 07"), "Cut-off level at rest (3.2 V per cell). Starts the let-go sequence. A floor: `set` refuses a lower value.", floor=6.4)
K(G_SAFE, "BATT_START_MARGIN_V", 0.1, "V", GU("B13"), "The hand will not start unless the battery is at least this far above BATT_CUT_V, so it cannot run out in the middle of homing.")
K(G_SAFE, "BATT_COLLAPSE_V", 5.9, "V", FIX("study 07"), "Below this for BATT_COLLAPSE_S, even under load, the hand powers off at once. The cell pack's own protection trips near 5.8 V. A floor: `set` refuses a lower value.", floor=5.9)
K(G_SAFE, "BATT_COLLAPSE_S", 2, "s", FIX("study 07"), "")
K(G_SAFE, "BATT_AVG_S", 2, "s", FIX("study 07"), "Battery readings are averaged over this long.")
K(G_SAFE, "REST_S", 1, "s", GU("T10"), "Motors count as resting after this long with no digit driven.")
K(G_SAFE, "RELEASE_GRACE_S", 60, "s", FIX("study 07"), "After BATT_CUT_V, the user has this long to put the object down before the hand lets go and powers off.")
K(G_SAFE, "LOW_BATT_BUZZ_S", 5, "s", FIX("study 07"), "Warning buzz repeats this often.")
K(G_SAFE, "RELEASE_OPEN_TIMEOUT_MS", 3000, "ms", GU("T13"), "Longest the automatic let-go may take before power-off.")
K(G_SAFE, "TEMP_MOTOR_LIMIT_C", 45, "deg C", ST("T11"), "Motor-area limit. Above it, grips drop to the hold level. May rise to 55 after T11.", 55)
K(G_SAFE, "TEMP_MOTOR_FAULT_OVER_C", 10, "deg C", GU("T11"), "This far above the limit the hand faults and coasts.")
K(G_SAFE, "TEMP_BATT_CUT_C", 55, "deg C", FIX("study 06"), "Battery cell limit.", 55)
K(G_SAFE, "IDLE_TIMEOUT_MIN", 15, "min", FIX("study 07"), "No activity this long: power off.")
K(G_SAFE, "OFF_PULSE_MS", 100, "ms", GU("bring-up B1"), "Length of the OFF pulse to the soft-power module (its input needs above 1 V; the module's specs are unverified).")
K(G_SAFE, "RAIL_TOL", 0.05, "fraction", FIX("study 09, T10"), "5 V and 3.3 V rails must be within this of nominal.")
K(G_SAFE, "IDLE_CURRENT_MAX_A", 0.05, "A", GU("B1"), "Self-test: total motor current at rest must be below this.")
K(G_SAFE, "ENC_NOISE_COUNTS", 2, "counts", GU("B2"), "Self-test: an encoder at rest may change by at most this.")
K(G_SAFE, "INA_ADDR", "0x40", "-", FIX("bench_stage1"), "INA226 I2C address (A0 and A1 to ground).")
K(G_SAFE, "SHUNT_OHM", 0.1, "ohm", FIX("bench_stage1"), "INA226 shunt resistor on common boards.")
K(G_SAFE, "INA_AVG", 4, "samples", GU("T10"), "INA226 averaging. 4 samples of 1.1 ms (two channels) = a new reading every 9 ms. The bench uses 16.")
K(G_SAFE, "BATT_DIV", "27/127", "ratio", FIX("study 06 power tree"), "Battery divider on mux channel 10.")
K(G_SAFE, "THERM_BETA", 3950, "K", MS("T0"), "NTC beta value. Assumed until the thermistors are checked against a known temperature.")
K(G_SAFE, "THERM_R0_OHM", 10000, "ohm", FIX("study 06"), "NTC resistance at 25 deg C.")
K(G_SAFE, "THERM_PULLUP_OHM", 10000, "ohm", FIX("study 06"), "Pull-up for both thermistors.")

G_HAP = "Haptics and LED"
K(G_HAP, "VIB_PWM_HZ", 20000, "Hz", FIX("study 06"), "Vibration motor PWM.")
K(G_HAP, "VIB_DUTY_MAX", 0.60, "duty", FIX("study 05: the 1027 coin motor is rated 3 V"), "The motor runs from the 5 V rail, so 60 % duty is 3 V on average.", 0.60)
K(G_HAP, "VIB_CLICK_MS", 40, "ms", GU("bring-up B5"), "Contact click length. A coin motor needs tens of ms to spin up.")
K(G_HAP, "VIB_MIN_GAP_MS", 150, "ms", ST("bring-up B5"), "Shortest time between contact clicks.")
K(G_HAP, "VIB_RATE_MIN_HZ", 2, "Hz", FIX("study 07"), "Pulse rate at the lightest force.")
K(G_HAP, "VIB_RATE_MAX_HZ", 10, "Hz", FIX("study 07"), "Pulse rate at the force limit.")
K(G_HAP, "VIB_BLANK_EXTRA_MS", 30, "ms", FIX("study 05"), "Muscle signals are frozen during a buzz plus this long after it.")
K(G_HAP, "LED_ACTIVE_LOW", "to be decided", "-", UND("when the LED part is bought"), "Common-anode LED = active low. Set by the part.")
K(G_HAP, "LED_SLOW_MS", 1000, "ms", GU("bring-up B5"), "Slow blink period.")
K(G_HAP, "LED_FAST_MS", 250, "ms", GU("bring-up B5"), "Fast blink period.")
K(G_HAP, "LED_HEARTBEAT_MS", 5000, "ms", GU("bring-up B5"), "In General mode a short green flash this often shows the hand is on. 0 = off.")

G_MUX = "Multiplexer and sensors"
K(G_MUX, "MUX_SETTLE_US", 20, "us", GU("bring-up B3"), "Wait after changing the channel before reading.")
K(G_MUX, "MUX_DISCARD", 1, "reads", FIX("study 05"), "First reading after a channel change is thrown away.")
K(G_MUX, "MUX_AVG", 4, "reads", GU("bring-up B3"), "Readings averaged per channel.")
K(G_MUX, "MUX_USED", "0-4, 10-15", "channels", FIX("pin map"), "Channels the scan reads. The scan takes about 1 ms (estimate).")

G_LOG = "Logging and commands"
K(G_LOG, "LOG_HZ", 50, "Hz", ST("bring-up B6"), "Fast log rate (50 to 100 Hz, study 07). BLE throughput is the limit.")
K(G_LOG, "LOG_SLOW_PERIOD_S", 1, "s", ST("bring-up B6"), "Slow log line: temperatures, rails, counters.")
K(G_LOG, "LOG_RING_LINES", 64, "lines", GU("bring-up B6"), "Log lines kept waiting. If full, the oldest are dropped and counted. The control loop never waits for the log.")
K(G_LOG, "SERIAL_BAUD", 115200, "baud", FIX("bench_stage1"), "Used by the serial monitor (the native USB port ignores it).")
K(G_LOG, "BLE_NAME", "OdinHand", "-", FIX(""), "Bluetooth LE device name.")
K(G_LOG, "ARM_TIMEOUT_S", 60, "s", ST("bring-up B6"), "Motor test commands work only for this long after `arm`.")

CONST = {c["name"]: c for c in CONSTS}
assert len(CONST) == len(CONSTS), "duplicate constant name"


def cv(name):
    """'value unit' text for a constant (used by Document 2's tables)."""
    c = CONST[name]
    u = "" if c["unit"] in ("-", "") else " " + c["unit"]
    return c["value"] + u


def how(name):
    return CONST[name]["how"]


# ------------------------------------------------------------------ pseudocode block helper
WRAP_AT = 104


def wrap_code_line(ln, width=None):
    """Wrap one pseudocode line to fit the page, keeping its indentation.

    A line with a trailing comment (code, two or more spaces, then '# ...') is wrapped in
    two parts: the code, then the comment. If the comment still fits to the right of the
    code it stays there, with its continuation lines lined up under it. Otherwise the
    comment moves to the line below, indented under the code, so the code stays readable.
    """
    import re
    import textwrap
    width = width or WRAP_AT
    if len(ln) <= width:
        return [ln]
    ind = len(ln) - len(ln.lstrip(" "))
    stripped = ln.strip()
    if stripped.startswith("#"):
        cont = " " * (ind + 2) + "# "
        return textwrap.wrap(ln, width=width, subsequent_indent=cont, break_long_words=False,
                             break_on_hyphens=False, drop_whitespace=True) or [ln]
    m = re.search(r"\s{2,}# ", ln)
    if not m:
        # a two-column line (name, gap, description): wrap the description under its own column
        g = re.match(r"^(\s*\S+(?: \S+)*?)(\s{3,})(\S)", ln)
        if g and 10 <= g.end(2) <= 48:
            col = g.end(2)
            parts = textwrap.wrap(ln[col:], width=width - col, break_long_words=False, break_on_hyphens=False)
            return [ln[:col] + parts[0]] + [" " * col + x for x in parts[1:]]
        cont = " " * (ind + 6)
        return textwrap.wrap(ln, width=width, subsequent_indent=cont, break_long_words=False,
                             break_on_hyphens=False, drop_whitespace=True) or [ln]
    code = ln[:m.start()].rstrip()
    comment = ln[m.end():].strip()
    col = m.end() - 2          # column where the '#' sits
    out = []
    if len(code) > width:
        out.extend(textwrap.wrap(code, width=width, subsequent_indent=" " * (ind + 6),
                                 break_long_words=False, break_on_hyphens=False, drop_whitespace=True))
        col = ind + 6
        inline = False
    else:
        out.append(code)
        inline = True
    room = width - col - 2
    if inline and room >= 28:
        parts = textwrap.wrap(comment, width=room, break_long_words=False, break_on_hyphens=False)
        out[-1] = code.ljust(col) + "# " + parts[0]
        out.extend(" " * col + "# " + x for x in parts[1:])
    else:
        c_col = ind + 4
        parts = textwrap.wrap(comment, width=width - c_col - 2, break_long_words=False, break_on_hyphens=False)
        out.extend(" " * c_col + "# " + x for x in parts)
    return out


def code_block(doc, text, size=8):
    """Shaded monospace box. Lines keep their indentation. Lines starting with # are comments."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    cell = t.cell(0, 0)
    _shade(cell, "F3F3F3")
    lines = []
    for ln in text.strip("\n").split("\n"):
        lines.extend(wrap_code_line(ln))
    first = True
    for ln in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        r = p.add_run(ln if ln else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(size)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        if ln.strip().startswith("#"):
            from docx.shared import RGBColor
            r.font.color.rgb = RGBColor(0x2E, 0x6B, 0x2E)
    doc.add_paragraph()
    return t


# =====================================================================================================
# The pseudocode, module by module. Names here are the names the firmware uses.
# =====================================================================================================
TYPES = r"""
enum Digit       : THUMB=0, INDEX=1, MIDDLE=2, RING=3, LITTLE=4
enum HandState   : BOOT, SELF_TEST, CALIBRATE, HOMING, RUN, FAULT, SHUTTING_DOWN
enum Mode        : GENERAL, FINE
enum Pattern     : PINCH, TRIPOD, KEY, POINT            # PATTERN_ORDER, as listed
enum ThumbPos    : OPPOSED, LATERAL
enum DigitState  : D_FREE, D_GRIP, D_HOLD, D_POSE, D_HOMING, D_DISABLED
enum RoleKind    : FOLLOW, FOLLOW_LATE, POSE            # how a digit treats the muscle command
enum SwitchEvent : NONE, TAP, HOLD
enum Fault       : F_NONE,
                   F_SELFTEST_BATT, F_SELFTEST_INA, F_SELFTEST_RAIL, F_SELFTEST_THERMISTOR,
                   F_SELFTEST_EMG, F_SELFTEST_ENCODER,
                   F_EMG_WEAK, F_HOME_NO_MOVE, F_HOME_BLOCKED,
                   F_CREEP, F_STALL,                    # digit faults: only that digit is disabled
                   F_TOTAL_CURRENT, F_BATT_COLLAPSE, F_BATT_HOT, F_MOTOR_HOT

struct Sensors                  # one snapshot, made by the sensing task every SENSE_PERIOD_MS
    emg_mV[2], pad_mV[5], batt_mux_mV, temp_batt_mV, rail_3v3_mV, rail_5v_mV,
    temp_motor_mV, hall_mV, switch_down, stamp_ms

struct EmgSite                  # one per muscle site (0 = flexor, 1 = extensor)
    rest_mV, contr_mV, ok, active, effort            # effort is 0..1

struct Contact                  # one per digit
    pad, stopped, cur_ms, slow_ms                    # pad = touching; stopped = found a stop

struct DigitData                # one per digit
    state, count, count_open, count_closed, travel_counts,
    speed_cps, duty_applied, move_start_ms,
    R_winding, speed_per_volt, torque_per_amp, I_free,   # motor model: R_winding starts at R_WINDING_OHM; T2 measures them; I_free at homing
                                                         # torque_per_amp starts as STALL_TORQUE_KGCM / STALL_CURRENT_A until T2 replaces it
    gear_I_cap,                                          # GEAR_TORQUE_LIMIT_KGCM / torque_per_amp: no grip or hold current goes above it
    hold_target, hold_I, grip_start_ms, boost_blocked_until_ms, slip_reported, integral,
    contact, creep_mm

struct Role                     # what a digit does in the current mode and pattern
    kind, scale, pose_frac                           # scale multiplies the muscle command

struct Saved                    # kept in flash (NVS) across power cycles
    emg_cal[2], cal_valid, creep_mm[5], parked_ok[5], fsr_table[5][FSR_CAL_POINTS],
    travel_counts[5], gear_ratio[5], spool_r_mm[5], R_winding[5], speed_per_volt[5], torque_per_amp[5], enc_sign[5],   # 0 = not measured: use the starting value
    tuned_constants
"""

SENSING = r"""
task sense_task():                                   # runs on core 0, every SENSE_PERIOD_MS
    loop forever, at a fixed period of SENSE_PERIOD_MS:
        s = new Sensors
        s.emg_mV[0]   = adc_read_mV(PIN_EMG_FLEX)
        s.emg_mV[1]   = adc_read_mV(PIN_EMG_EXT)
        for ch in MUX_USED:                          # pads, battery, thermistors, rails, Hall
            s.mux[ch] = mux_read_mV(ch)
        s.switch_down = (digital_read(PIN_MODE_SWITCH) == LOW)
        s.stamp_ms    = millis()
        publish(s)                                   # two buffers: the control loop copies the newest
        switch_update(s.switch_down, s.stamp_ms)     # may set the pending SwitchEvent (below)

function sensors_init():
    ADC: 12 bits, 11 dB attenuation (usable range about 0 to 2.9 V), calibrated millivolt reads
    mux select pins as outputs ; PIN_MODE_SWITCH as an input with a pull-up
    if EMG_THUMB_CH_ENABLED: also read optional sites 2 and 3 on mux channels 5 and 6    # pin map, note 4

function rail_3v3():  return 2 * rail_3v3_mV / 1000     # volts: the monitor on mux channel 12 is a 1:2 divider, so the rail is twice the reading
function rail_5v():   return 2 * rail_5v_mV / 1000      # volts: channel 13, also a 1:2 divider
function temp_C(mV):                                 # 10 k NTC to ground, THERM_PULLUP_OHM up to 3V3_SENSE
    r = THERM_PULLUP_OHM * mV / (2 * rail_3v3_mV - mV)       # the rail in mV is twice the channel-12 reading
    return 1 / (1 / 298.15 + ln(r / THERM_R0_OHM) / THERM_BETA) - 273.15
function battery_mux_V():  return batt_mux_mV / 1000 / BATT_DIV       # BATT_DIV = 27 / 127

function mux_read_mV(ch):
    write PIN_MUX_S0..S3 from the 4 bits of ch
    wait MUX_SETTLE_US
    repeat MUX_DISCARD times: adc_read_mV(PIN_MUX_SIG)       # thrown away: the signal is still settling
    return average of MUX_AVG calls of adc_read_mV(PIN_MUX_SIG)

function switch_update(down, now):                   # debounce and time the press
    if down != raw_switch: raw_switch = down ; raw_since = now ; return
    if now - raw_since < SW_DEBOUNCE_MS: return      # not steady yet (contact bounce)
    if down and not stable_down:  stable_down = true ; press_start = now
    if not down and stable_down:                     # released: classify the press
        stable_down = false
        len = now - press_start
        if   len >= TAP_MIN_MS  and len <= TAP_MAX_MS:  pending_event = TAP
        elif len >= HOLD_MIN_MS and len <= HOLD_MAX_MS: pending_event = HOLD
        else: pending_event = NONE                   # a bump or the palm resting: ignored

function take_switch_event():                        # called by the control loop
    atomically { ev = pending_event ; pending_event = NONE }
    return ev

function switch_held_at_power_up():                  # used once, in startup_sequence
    return stable_down (after the sensing task has run for 100 ms)
"""

EMG = r"""
function emg_update(snap, mode):
    # latency check (B12): from effort rising above EMG_ON to the first encoder count; targets
    # LATENCY_GENERAL_MAX_MS and LATENCY_FINE_MAX_MS. The program measures it and logs an event line each time:
    # "latency N ms (General mode, target 125 ms) ok" (or the failing word)
    if haptics_blanking(): return                    # a buzz shakes the sensors: keep the last efforts
    # (the sensing task also stops adding samples to its history during a buzz plus VIB_BLANK_EXTRA_MS)
    n = (mode == FINE ? EMG_AVG_FINE_MS : EMG_AVG_GENERAL_MS) / SENSE_PERIOD_MS       # 20 or 6 samples
    for k in 0..1:
        site = emg_site[k]
        x      = mean of the last n samples of the sensing task's history for site k       # one sample per 5 ms, so the window is the stated 100 or 30 ms
        scaled = clamp((x - site.rest_mV) / (site.contr_mV - site.rest_mV), 0, 1)
        if site.active:  if scaled < EMG_OFF: site.active = false         # hysteresis
        else:            if scaled >= EMG_ON: site.active = true
        if site.active:
            site.effort = clamp((scaled - EMG_OFF) / (1 - EMG_OFF), 0, 1) ^ EMG_EFFORT_CURVE
        else:
            site.effort = 0
        if snap.emg_mV[k] >= EMG_ADC_MAX_MV for EMG_SAT_MS: warn("EMG saturated", k)

function emg_command(mode):                          # one number, -1 (open) .. +1 (close)
    close = emg_site[0].effort ; open = emg_site[1].effort
    if close > EMG_COCONTRACT and open > EMG_COCONTRACT:
        cocontracting = true ; cmd = 0               # unclear: do nothing
    else:
        cocontracting = false ; cmd = close - open
    if mode == FINE: cmd = clamp(cmd * EMG_GAIN_FINE, -1, 1)
    if power_down_pending: cmd = min(cmd, 0)         # low battery: opening only
    cocontraction_step()                             # optional pattern step, see the modes module
    return cmd

function emg_calibrate():                            # returns true when both sites pass
    repeat up to 1 + EMG_CAL_RETRIES times:
        led(AMBER, blink SLOW) ; buzz(BZ_CAL_RELAX)
        record both sites for EMG_REST_CAL_S           -> rest_mV[k] = mean
        for k in 0..1:                               # site 0 = close muscles, site 1 = open muscles
            buzz(BZ_CAL_SITE, k + 1)                    # one or two short buzzes
            record both sites for EMG_CONTRACT_CAL_S
            contr_mV[k]  = percentile(samples of site k, EMG_CAL_PERCENTILE)
            crosstalk[k] = the other site's mean level during this contraction, as a fraction of its range
            wait 2 s (rest)
        for k in 0..1:
            ok[k] = (contr_mV[k] >= EMG_MIN_RATIO * rest_mV[k])
                    and (contr_mV[k] - rest_mV[k] >= EMG_MIN_SPAN_MV)
                    and (contr_mV[k] < EMG_ADC_MAX_MV)
        if ok[0] and ok[1]: saved.emg_cal = (rest, contr) ; saved.cal_valid = true ; return true
        buzz(BZ_REJECTED) ; led(RED, blink SLOW)        # the user moves the electrode, then it repeats
    return false                                     # the caller raises F_EMG_WEAK
"""

MODES = r"""
# ---- state kept by this module ----
mode = GENERAL ; pattern ; roles[5]
pending_mode = NONE ; pending_pattern = NONE
thumb_pos ; thumb_change_pending ; thumb_go ; cocon_ms ; cocontracting

function handle_switch_event(ev):
    if ev == NONE: return
    if hand_state == FAULT:
        if ev == HOLD: try_clear_fault()
        return
    if hand_state != RUN: return                     # ignored during start-up and shut-down
    if ev == TAP:
        if pending_mode != NONE:
            pending_mode = NONE ; buzz(BZ_CANCELLED) ; led_update() ; return
        if mode == GENERAL:
            if hand_is_holding(): pending_mode = FINE ; buzz(BZ_PENDING) ; led_update()   # waits for open
            else: enter_fine()
        else:
            enter_general()                          # raising the limits is always safe: at once
    elif ev == HOLD:
        if mode == FINE:  step_pattern()
        else:             rehome_disabled_digits()   # General: try again on digits that were disabled

function hand_is_open():       # looks only at digits the muscles steer; posed and disabled digits do not count
    for d where roles[d].kind != POSE and digit[d].state != D_DISABLED:     # a digit disabled by F_STALL is parked open and cannot be steered
        if digit[d].contact.pad or digit[d].contact.stopped: return false
        if position_fraction(d) >= OPEN_CLOSED_FRAC: return false
    return true

function hand_is_holding():
    for d where roles[d].kind != POSE and digit[d].state != D_DISABLED:
        if digit[d].contact.pad or digit[d].contact.stopped: return true
        if position_fraction(d) > HOLDING_CLOSED_FRAC: return true
    return false

function enter_fine():
    mode = FINE ; pending_mode = NONE
    if not pattern_fits(pattern, thumb_pos): pattern = next_fitting_pattern(pattern, thumb_pos)
    roles = digit_roles(mode, pattern, thumb_pos)
    buzz(BZ_MODE_FINE) ; led_update() ; log_event("mode FINE")

function enter_general():
    mode = GENERAL ; pending_mode = NONE ; pending_pattern = NONE
    roles = digit_roles(mode, pattern, thumb_pos)    # posed digits go back to open, then follow the command
    buzz(BZ_MODE_GENERAL) ; led_update() ; log_event("mode GENERAL")

function pattern_fits(p, tp):
    PINCH, TRIPOD: return tp == OPPOSED
    KEY:           return tp == LATERAL
    POINT:         return true                       # which thumb position suits Point is decided in T8

function next_fitting_pattern(p, tp):                # the next pattern in PATTERN_ORDER that fits
    q = p
    repeat PATTERN_COUNT times:
        q = next(q) wrapping round
        if pattern_fits(q, tp): return q
    return p

function step_pattern():
    start = pending_pattern or pattern
    q = next_fitting_pattern(start, thumb_pos)
    if some pattern was passed over between start and q: buzz(BZ_THUMB_HINT)   # "move the thumb to reach the others"
    buzz(BZ_PATTERN_N, index_of(q) + 1)                 # one to four buzzes
    pending_pattern = q
    if hand_is_open(): apply_pattern()               # otherwise apply_deferred() does it when the hand opens

function apply_pattern():
    pattern = pending_pattern ; pending_pattern = NONE
    roles = digit_roles(mode, pattern, thumb_pos)

function apply_deferred():                           # called every control pass
    if pending_mode == FINE and hand_is_open(): enter_fine()
    if pending_pattern != NONE and hand_is_open(): apply_pattern()
    if thumb_change_pending and not hand_is_holding(): thumb_commit()

function digit_roles(mode, pattern, thumb_pos):
    r[0..4] = Role(FOLLOW, scale = 1.0)
    if mode == GENERAL:
        if thumb_pos == LATERAL: r[THUMB].kind = FOLLOW_LATE     # fingers first, then the thumb joins
        return r
    for d in INDEX..LITTLE: r[d] = Role(POSE, pose_frac = CURL_POSE_FRAC)    # Fine: curl everything ...
    r[THUMB] = Role(POSE, pose_frac = THUMB_TUCK_FRAC)
    switch pattern:                                  # ... then free the digits the pattern uses
        PINCH:  r[INDEX] = FOLLOW ; r[THUMB] = FOLLOW
        TRIPOD: r[INDEX] = FOLLOW ; r[MIDDLE] = FOLLOW ; r[THUMB] = FOLLOW
        KEY:    r[THUMB] = FOLLOW                    # fingers stay curled; the thumb closes on the index side
        POINT:  r[INDEX] = FOLLOW                    # thumb tucked, other fingers curled
    return r

function role_command(d, cmd):                       # the command this digit follows, or POSE
    switch roles[d].kind:
        FOLLOW:       return cmd * roles[d].scale
        FOLLOW_LATE:                                 # lateral grasp: the thumb joins late
            if cmd <= 0: thumb_go = false ; return cmd                 # opening: all together
            fingers = mean of position_fraction(f) for f in INDEX..LITTLE
            if fingers >= LATERAL_THUMB_START or in_contact(INDEX): thumb_go = true
            return thumb_go ? cmd : 0
        POSE:         return POSE

function cocontraction_step():                       # optional, off unless COCON_STEP_ENABLED
    if not COCON_STEP_ENABLED or mode != FINE: return
    if cocontracting: cocon_ms += CONTROL_PERIOD_MS
    else:
        if cocon_ms >= COCON_STEP_MIN_MS and cocon_ms <= COCON_STEP_MAX_MS: step_pattern()
        cocon_ms = 0
"""

MOTORS = r"""
function digit_params_refresh():                     # at start-up and whenever `digitcal` or a motor constant changes
    for d: use the saved value if there is one (gear_ratio, spool_r_mm, R_winding, speed_per_volt, torque_per_amp, travel_counts), else the starting value
           gear_I_cap[d] = GEAR_TORQUE_LIMIT_KGCM / torque_per_amp[d]

function motor_init():
    for d: set both motor pins as outputs, LOW (coast) ; digit[d].duty_applied = 0
    encoders_init()                                  # PCNT units 0..3 for digits 0..3; pin interrupts for digit 4
    digit_params_refresh()
    pwm_init(PWM_FREQ_HZ, PWM_BITS)                  # one LEDC channel per motor at PWM_FREQ_HZ ...
    pwm_init_vibration(VIB_PWM_HZ)                   # ... plus one for the vibration gate

function ina_init():
    I2C begin(PIN_SDA, PIN_SCL, 400 kHz)
    write the INA226 configuration at INA_ADDR: averaging INA_AVG, 1.1 ms conversions, continuous
    ina_ok = the device answers

function battery_V():                                # INA226 bus voltage; if it is missing, the mux reading
    return ina_ok ? ina_bus_V : battery_mux_V()

function volt_cap(d):                                # the highest average voltage this digit may get
    return (digit[d].state in {D_GRIP, D_HOLD}) ? VCAP_FORCE_V : VCAP_FREE_V

function motor_apply(d, duty):                       # duty: wanted average-voltage fraction, -1..+1, + = close
    cap  = volt_cap(d) / battery_V()
    duty = clamp(duty * current_scale, -cap, +cap)   # current_scale <= 1 comes from the total-current rule
    duty = move_toward(digit[d].duty_applied, duty, DUTY_SLEW_PER_TICK)    # ease on and off
    if abs(duty) < 0.01: duty = 0
    digit[d].duty_applied = duty
    # DRV8833 slow decay: one input held HIGH, the other pulsed; the motor is driven while the pulsed input is LOW
    if duty > 0:   hold_high(MOTOR_IN1[d]) ; pwm_on(MOTOR_IN2[d], high_fraction = 1 - duty)
    elif duty < 0: hold_high(MOTOR_IN2[d]) ; pwm_on(MOTOR_IN1[d], high_fraction = 1 + duty)
    else:          motor_brake(d)
    # pwm_on() moves the motor's one LEDC channel onto the named pin and makes the other pin a plain output.
    # Reversing a motor passes through one brake pass (both pins HIGH) first.

function motor_brake(d):  both pins HIGH ; duty_applied = 0       # motor shorted: resists turning
function motor_coast(d):  both pins LOW  ; duty_applied = 0       # motor free
function motor_brake_all(): for d: motor_brake(d)
function motor_coast_all(): for d: motor_coast(d)

function read_encoders():                            # every control pass
    for d in 0..3: raw = pcnt_total(d)               # hardware counter, extended past 16 bits in software
    raw[4] = isr_count                               # pin interrupts, 4x quadrature table
    digit[d].count = enc_sign[d] * raw[d]            # enc_sign (+1 or -1, saved by `digitcal`, bring-up B2) makes a positive duty give a rising count
function update_speeds():                            # over a 20 ms window, lightly smoothed
    speed_cps = (count - count_20ms_ago) / 0.020

function position_fraction(d):                       # 0 = open count, 1 = closed count
    return clamp((count - count_open) / (count_closed - count_open), 0, 1)
function count_at(d, frac):  return count_open + frac * (count_closed - count_open)

function mm_per_count(d):  return 2 * pi * SPOOL_R_MM[d] / (COUNTS_PER_MOTOR_TURN * GEAR_RATIO[d])

function stall_rule(d):                              # protects the gears when a digit is driven but not moving
    if abs(duty_applied) > STALL_DUTY_MIN and abs(speed_cps) < STALL_SPEED_CPS:
        stopped_ms += time since the last check                     # a bench test checks every 5 ms, a normal pass every 10 ms
        limit = STALL_MS
        if the digit runs under a bench test (t2, t3, t5) and abs(duty_applied) <= BENCH_DUTY_MAX: limit = BENCH_STALL_MS   # to read a hanging weight
        if stopped_ms > limit:
            motor_coast(d) ; stalls_recent += 1
            if stalls_recent >= 2 within 10 s: raise_digit_fault(F_STALL, d)
            return true
    else: stopped_ms = 0
    return false
    # NOT applied in D_GRIP or D_HOLD: a stop against an object is intended there, and the grip current is limited.

function ina_update():                               # every pass: one I2C read of two registers
    total_current_A = shunt_mV / SHUNT_OHM / 1000 ; ina_bus_V = bus register
    if the read fails 20 passes in a row: ina_ok = false ; total_current_A = 0 ; log_event("INA226 lost: no total-current protection")
        # the battery reading then falls back to the mux (battery_V), and the other limits (duty caps, stall rule, fuse) carry on
    if total_current_A > I_TOTAL_MAX_A: current_scale = max(0.3, current_scale * I_TOTAL_MAX_A / total_current_A)
    else: current_scale = min(1, current_scale + DUTY_SLEW_PER_TICK)
    if total_current_A > I_TOTAL_HARD_A for I_TOTAL_HARD_MS: raise_fault(F_TOTAL_CURRENT)
"""

HOMING = r"""
# Each digit can only be pulled closed, so the program cannot feel "open". It can feel "closed"
# (the stop). So: close slowly to the stop, call that closed, and set open = closed - travel.
# The program never unwinds a digit past its open count, so a tendon never goes slack.

function travel_counts_for(d):                       # measured counts (T2, K1) if saved, else calculated
    if saved.travel_counts[d] is set: return saved.travel_counts[d]
    return (d == THUMB ? THUMB_TRAVEL_MM : TRAVEL_MM) / mm_per_count(d)        # TRAVEL_COUNTS in the table

# CREEP_LIMIT_MM = COUPLER_MARGIN_MM - BRAID_STRETCH_MM - OPEN_STOP_MM        (4.5 - 0.8 - 0.5 = 3.2 mm)
# Bring-up B8: the open count must repeat within HOME_REPEAT_COUNTS over 20 power cycles.

function home_all():
    for d in HOME_ORDER:                             # thumb first, while the fingers are open
        if not home_digit(d): return false           # a hand fault was raised
    return true

function home_digit(d):
    # (a bench `stop` during a bench-started homing ends it without raising a fault)
    digit[d].state = D_HOMING
    # 0. nothing may be touching the hand
    if not wait_until(no pad above CONTACT_FSR_ON_N, HOME_CLEAR_TIMEOUT_S): return raise_fault(F_HOME_BLOCKED)
    parked = saved.parked_ok[d]                      # was this digit left parked at open at the last shut-down?
    if parked: saved.parked_ok[d] = false ; save_to_flash(saved)       # rewritten at the next clean power-down; saved NOW, before the digit moves, so a power cut cannot leave it set
    start = digit[d].count
    # 1. close slowly until the stop
    t0 = millis()
    loop, calling service() each pass:
        motor_apply(d, +HOME_VOLT_V / battery_V())   # every pass: the duty slews up to the homing voltage (DUTY_SLEW_PER_TICK)
        if millis() - t0 > CONTACT_BLANK_MS and abs(speed_cps) < STALL_SPEED_CPS for STALL_MS: break
        if millis() - t0 > HOME_TIMEOUT_MS: break
    motor_brake(d)
    closed = digit[d].count ; moved = closed - start
    if abs(moved) < 20: return raise_fault(F_HOME_NO_MOVE)       # broken tendon, encoder or motor wiring
    if parked and moved < HOME_MIN_FRACTION * travel_counts[d]: return raise_fault(F_HOME_BLOCKED)
    # 2. set the end points
    digit[d].count_closed = closed
    digit[d].count_open   = closed - travel_counts[d]
    # 3. creep: only measurable when the digit started parked at the open position
    creep_fail = false
    if parked:
        # a parked digit rests OPEN_MARGIN_COUNTS on the closing side of its open count
        digit[d].creep_mm = saved.creep_mm[d] + (moved + OPEN_MARGIN_COUNTS - travel_counts[d]) * mm_per_count(d)
        saved.creep_mm[d] = digit[d].creep_mm ; save_to_flash(saved)          # at once: the creep record must survive a power cut
        if digit[d].creep_mm > CREEP_LIMIT_MM: creep_fail = true     # the spare coupler travel is used up
        elif digit[d].creep_mm > CREEP_WARN_MM: warn("tendon creep", d, digit[d].creep_mm)
    else: digit[d].creep_mm = saved.creep_mm[d]     # not measurable this time: show the saved record
    # 4. open slowly to the open count; learn the free-motion current on the way
    move_to_count(d, count_open + OPEN_MARGIN_COUNTS, HOME_OPEN_VOLT_V)
    digit[d].I_free = mean modelled current during that move (formula in contact_update)
    check_motor_model(d)
    enter_hold(d)
    if creep_fail: raise_digit_fault(F_CREEP, d)     # the digit is parked open and disabled: renew its tendon
    return true

function new_tendon(d):                              # command `newtendon`, after a tendon was renewed
    # The operator confirms the coupler sits at the open stop (0.5 mm on the collar's scale).
    saved.creep_mm[d] = 0 ; saved.parked_ok[d] = true ; digit[d].creep_mm = 0 ; save_to_flash(saved)
    # The state does not change: a new tendon changes the open count, so a digit disabled by F_CREEP stays disabled until `home d` has measured it again.

function move_to_count(d, target, volts):            # slow, bounded move used by homing
    loop until within OPEN_MARGIN_COUNTS of target, calling service():
        err = target - digit[d].count
        v = volts * clamp(abs(err) / (APPROACH_ZONE_FRAC * travel_counts[d]), 0.3, 1)
        motor_apply(d, sign(err) * v / battery_V())
        if stall_rule(d) or the move took more than 3 x the travel time at volts: break
    motor_brake(d)
"""

CONTACT = r"""
# A digit "is in contact" when ANY layer says so. Layer 1 is the fingertip pad. Layers 2 and 3 watch the
# motor. Layers 2 and 3 use the same measurements (duty, battery voltage, encoder speed), so they are not
# independent of each other. The pad and the INA226 total are the independent evidence.

function pad_force_N(d):
    # a pad is calibrated with two or more points; (0 mV, 0 N) is an implicit first point; above the last point the last line is extended
    if saved.fsr_table[d] is calibrated: return interpolate(saved.fsr_table[d], pad_mV[d])
    return NOT_CALIBRATED          # contact then uses FSR_RAW_CONTACT_MV, and there is no Fine force loop

function contact_update(d):
    c = digit[d].contact
    # layer 1: the fingertip pad, with hysteresis
    touching = pad_force_N(d) >= CONTACT_FSR_ON_N        (or pad_mV >= FSR_RAW_CONTACT_MV if not calibrated)
    released = pad_force_N(d) <= CONTACT_FSR_OFF_N
    if not c.pad and touching: c.pad = true ; haptic_click(d)
    elif c.pad and released:   c.pad = false
    # layers 2 and 3: only while this digit is driven closed in free motion, after the start-up blanking
    closing = (digit[d].state == D_FREE and digit[d].duty_applied > 0
               and millis() - digit[d].move_start_ms > CONTACT_BLANK_MS)
    if closing:
        v         = digit[d].duty_applied * battery_V()
        i_est     = (v - speed_cps / SPEED_PER_VOLT[d]) / R_winding[d]        # modelled motor current
        expected  = SPEED_PER_VOLT[d] * v                                      # the speed it should have
        cur_hit   = (i_est - digit[d].I_free) > CONTACT_CURRENT_MARGIN_A
        slow_hit  = expected > 3 * STALL_SPEED_CPS and speed_cps < CONTACT_SPEED_FRAC * expected
        c.cur_ms  = cur_hit  ? c.cur_ms  + CONTROL_PERIOD_MS : 0
        c.slow_ms = slow_hit ? c.slow_ms + CONTROL_PERIOD_MS : 0
        if c.cur_ms >= CONTACT_CURRENT_MS or c.slow_ms >= CONTACT_SPEED_MS: c.stopped = true
    else: c.cur_ms = 0 ; c.slow_ms = 0
    # c.stopped stays set until the digit is released (digit_control clears it)

function in_contact(d):  return digit[d].contact.pad or digit[d].contact.stopped

function check_motor_model(d):         # runs in the homing opening move, when one motor runs alone
    model = (duty_applied * battery_V() - speed_cps / SPEED_PER_VOLT[d]) / R_winding[d]
    if abs(total_current_A - model) > 0.30 * max(model, 0.05): warn("motor model off", d)    # re-measure (T2)
"""

FORCE = r"""
# One routine runs each digit. cmd is the muscle command for this digit (-1 open .. +1 close),
# or POSE when the pattern wants the digit held at a fixed place.

function digit_control(d, cmd):
    s = digit[d] ; pos = position_fraction(d)
    if s.state == D_DISABLED: motor_coast(d) ; return
    # a digit that was posed and is now steered first goes back to open
    if cmd != POSE and s.state == D_POSE:
        if move_step(d, 0.0): s.state = D_FREE
        return
    if cmd == POSE and s.state != D_POSE:
        s.state = D_POSE ; s.contact.stopped = false
    switch s.state:

      D_FREE:                                        # moving freely, or releasing
        if cmd == 0: enter_hold(d) ; return
        if cmd > 0:
            if in_contact(d): s.state = D_GRIP ; s.grip_start_ms = now ; s.integral = 0 ; return
            if pos >= 1 - CLOSE_MARGIN_COUNTS / travel_counts[d]: motor_brake(d) ; return
            if s.duty_applied <= 0: s.move_start_ms = now
            motor_apply(d, +free_duty(d, cmd, 1 - pos))
        else:                                        # release: open at a speed that follows the command
            s.contact.stopped = false
            if pos <= OPEN_MARGIN_COUNTS / travel_counts[d]: enter_hold(d) ; return
            motor_apply(d, -free_duty(d, -cmd, pos))
        stall_rule(d)

      D_GRIP:                                        # touching something: the muscles set the force
        if cmd < 0: s.contact.stopped = false ; s.state = D_FREE ; return      # release
        if cmd == 0: enter_hold(d) ; return
        i_max = (mode == FINE) ? GRIP_I_FINE_A : GRIP_I_GENERAL_A
        i_max = min(i_max, gear_I_cap[d])            # the gearbox limit, in both modes
        boost = (now - s.grip_start_ms) <= GRIP_BOOST_S * 1000 and now >= s.boost_blocked_until_ms
        if not boost:
            s.boost_blocked_until_ms = max(s.boost_blocked_until_ms, s.grip_start_ms + (GRIP_BOOST_S + BOOST_REARM_S) * 1000)
        if not boost or motor_area_hot(): i_max = min(i_max, hold_limit(d))
        if mode == FINE and pad_force_N(d) is calibrated:
            err = cmd * FORCE_LIMIT_FINE_N - pad_force_N(d)                    # Fine: loop on the pad force
            s.integral = clamp(s.integral + err * CONTROL_PERIOD_MS / 1000, -2, 2)
            duty = FINE_KP * err + FINE_KI * s.integral
            duty = clamp(duty, 0, i_max * R_winding[d] / battery_V())
        else:                                        # General: force from duty, I = duty * V / R
            duty = (cmd * i_max) * R_winding[d] / battery_V()
        if pad_force_N(d) > force_limit(): duty = 0.9 * s.duty_applied         # over the force limit: ease off
        motor_apply(d, duty)
        s.hold_target = s.count

      D_HOLD:                                        # steady: the user relaxed
        if cmd < 0: s.contact.stopped = false ; s.state = D_FREE ; return
        if cmd > 0:
            s.state = in_contact(d) ? D_GRIP : D_FREE
            s.grip_start_ms = now ; s.integral = 0 ; return
        if in_contact(d):
            if HOLD_MODE == DUTY: motor_apply(d, +s.hold_I * R_winding[d] / battery_V())
            else:                 motor_brake(d)
            slip = s.hold_target - s.count                                      # positive = opened = slipping
            if slip >= slip_counts(d):
                if not s.slip_reported: buzz(BZ_SLIP) ; s.slip_reported = true
                if HOLD_MODE == DUTY: s.hold_I = min(s.hold_I + SLIP_STEP_A, hold_limit(d)) ; s.hold_target = s.count
                else: start a re-tighten pulse (a timer of RETIGHTEN_MS and a target count = hold_target): each pass drives closing at hold_limit(d)
                      until the timer ends or the count has returned to the target, then brakes. It does not wait in a loop.
            elif s.count - s.hold_target > 2 * slip_counts(d):                  # it closed further: object gone
                s.contact.stopped = false ; s.hold_target = s.count ; motor_brake(d)
        else:                                        # no object: just keep the position
            motor_brake(d)
            if s.hold_target - s.count >= slip_counts(d): nudge closed at DUTY_MIN_MOVE until back

      D_POSE:                                        # a pattern's resting place (curl, tuck)
        move_step(d, roles[d].pose_frac)
        stall_rule(d)

function move_step(d, frac):                         # one pass of a bounded move to a fraction of travel; true = arrived
    err = count_at(d, frac) - digit[d].count
    if abs(err) <= OPEN_MARGIN_COUNTS: motor_brake(d) ; return true
    v = POSE_VOLT_V * clamp(abs(err) / (APPROACH_ZONE_FRAC * travel_counts[d]), 0.3, 1)
    motor_apply(d, sign(err) * v / battery_V()) ; return false

function enter_hold(d):
    digit[d].state = D_HOLD ; digit[d].hold_target = digit[d].count
    digit[d].hold_I = min(the last grip current, hold_limit(d)) ; digit[d].slip_reported = false
    motor_brake(d)

function free_duty(d, effort, fraction_left):        # speed follows the effort; slows near either end
    v = max(VCAP_FREE_V * effort, DUTY_MIN_MOVE * battery_V())
    v = v * clamp(fraction_left / APPROACH_ZONE_FRAC, 0.3, 1)
    return v / battery_V()

function hold_limit(d):  return min((mode == FINE) ? HOLD_I_FINE_A : HOLD_I_GENERAL_A, gear_I_cap[d])
function force_limit():  return (mode == FINE) ? FORCE_LIMIT_FINE_N : FORCE_LIMIT_GENERAL_N
function slip_counts(d): return SLIP_MM / mm_per_count(d)
function motor_area_hot(): return temp_motor_C >= TEMP_MOTOR_LIMIT_C
"""

THUMB = r"""
# The thumb swings between two click-stops by hand (the sound hand sets it). A Hall switch in the
# thumb base is ON only at the opposed stop. The thumb motor only flexes the thumb; it never swings it.

function hall_state(snap):                           # with hysteresis
    if snap.hall_mV <= HALL_ON_MV:  return OPPOSED
    if snap.hall_mV >= HALL_OFF_MV: return LATERAL
    return last_hall_state

function thumb_pos_update(snap):                     # every control pass
    h = hall_state(snap)
    if h != hall_candidate: hall_candidate = h ; hall_since = now ; return
    if now - hall_since < THUMB_SETTLE_MS or h == thumb_pos: return
    if hand_is_holding(): thumb_change_pending = true ; return   # ignored until the hand opens
    thumb_commit()

function thumb_commit():
    thumb_pos = hall_candidate ; thumb_change_pending = false ; thumb_go = false
    if mode == FINE and not pattern_fits(pattern, thumb_pos):
        pattern = next_fitting_pattern(pattern, thumb_pos)
        buzz(BZ_THUMB_HINT) ; buzz(BZ_PATTERN_N, index_of(pattern) + 1)
    roles = digit_roles(mode, pattern, thumb_pos)

# General mode, thumb OPPOSED: all five digits follow the command together (power grasp).
# General mode, thumb LATERAL: the fingers close first. The thumb joins once the fingers are
#   LATERAL_THUMB_START closed or the index touches something (role FOLLOW_LATE, in role_command).
# Fine mode: the pattern decides (digit_roles). Patterns that need the other thumb position are skipped.
# While the first thumb is built locked in opposition (lock pin), the switch always reads OPPOSED.
"""

HAPTICS = r"""
# A buzz pattern is a list of times in ms: on, off, on, off, ... (starting with on). The names carry a BZ_ prefix so they cannot clash with the fault codes (F_FAULT and the like).
BUZZ = {
    BZ_CLICK      : [VIB_CLICK_MS],
    BZ_READY      : [80, 80, 80],                    # double buzz
    BZ_MODE_FINE  : [80, 80, 80],                    # double
    BZ_MODE_GENERAL : [80],                          # single
    BZ_PENDING    : [40, 60, 40, 60, 40],            # three short
    BZ_CANCELLED  : [200, 60, 60],                   # long, short
    BZ_PATTERN_N  : N x [80, 100],                   # N buzzes (1 to 4)
    BZ_THUMB_HINT : [250, 100, 60],                  # long, short: other patterns need the other thumb position
    BZ_SLIP       : [60],
    BZ_LOW_BATT   : [200, 100, 60, 100, 200],
    BZ_FAULT      : [300, 150, 300, 150, 300],
    BZ_REJECTED   : [60, 60, 60, 60, 60],
    BZ_POWER_OFF  : [500],
    BZ_CAL_RELAX  : [400],
    BZ_CAL_SITE   : N x [100, 150],                  # 1 = closing muscles, 2 = opening muscles
}

function buzz(name, n = 1):                          # queue it; never blocks
    queue_push(expand(BUZZ[name], n)) ; vib_busy_until = now + (total time) + VIB_BLANK_EXTRA_MS

function haptics_update():                           # every control pass
    if a buzz is playing: set the gate from the pattern's clock ; return
    if the queue is not empty: start the next buzz ; return
    f = highest pad_force_N over digits in D_GRIP while the user is squeezing (cmd > 0)
    if f > 0:                                        # force feedback: the pulse rate rises with the force
        rate = VIB_RATE_MIN_HZ + (VIB_RATE_MAX_HZ - VIB_RATE_MIN_HZ) * clamp(f / force_limit(), 0, 1)
        pulse the gate for VIB_CLICK_MS at that rate
    else: gate off

function vib_gate(on):  pwm_write(PIN_VIB, on ? VIB_DUTY_MAX : 0)      # 60 % of 5 V = 3 V average
function haptics_blanking(): return now < vib_busy_until or a force pulse is playing
function haptic_click(d):  if now - last_click_ms >= VIB_MIN_GAP_MS: buzz(BZ_CLICK) ; last_click_ms = now

# ---- the mode LED (red and green, on the lid) ----
function led_update():                               # the first line that matches wins
    if hand_state == FAULT:                         led(RED, blink FAST)
    elif power_down_pending or warn_low:            led(RED, blink SLOW)
    elif hand_state != RUN:                         led(AMBER, steady)         # starting up
    elif pending_mode != NONE:                      led(AMBER, blink FAST)     # a mode change is waiting
    elif mode == FINE:                              led(GREEN, steady)
    else:                                           led(GREEN, 50 ms flash every LED_HEARTBEAT_MS)
# AMBER = red and green together. FAST = LED_FAST_MS period, SLOW = LED_SLOW_MS period.
function led(colour, pattern):                       # writes PIN_LED_RED and PIN_LED_GREEN
    level(on) = LED_ACTIVE_LOW ? LOW : HIGH
"""

SAFETY = r"""
function startup_sequence():                         # called once from setup()
    hand_state = SELF_TEST ; led(AMBER, steady)
    held = switch_held_at_power_up()
    if not self_test(): return                       # a fault was raised: the motors stay off
    hand_state = CALIBRATE
    if saved.cal_valid and not held: load emg_cal
    elif not emg_calibrate(): raise_fault(F_EMG_WEAK) ; return
    hand_state = HOMING
    if not home_all(): return                        # a hand fault was raised
    check_limits_against_gears()
    mode = GENERAL ; thumb_pos = hall_state(latest_sensors()) ; pattern = first pattern that fits
    roles = digit_roles(mode, pattern, thumb_pos)
    idle_since = now ; hand_state = RUN
    buzz(BZ_READY) ; led_update()

function check_limits_against_gears():               # at start-up, once T2 has measured torque_per_amp
    for d: if GRIP_I_GENERAL_A * torque_per_amp[d] > GEAR_TORQUE_LIMIT_KGCM: warn("grip limit above the gear limit", d, gear_I_cap[d])
    # the cap itself is applied all the time, in digit_control and hold_limit, in General and Fine mode
    # torque_per_amp defaults to (stall torque from the listing) / STALL_CURRENT_A until T2 replaces it

function self_test():
    wait 200 ms for the sensing task to fill its buffers
    v = battery_V()
    if v < 3.0: return raise_fault(F_SELFTEST_BATT)             # no battery reading at all (USB power only): the motors stay off, commands still work
    if v < BATT_CUT_V + BATT_START_MARGIN_V: shutdown(park = false) ; return false           # too low to start
    if v < BATT_WARN_V: warn_low = true
    if not ina_ok:                                              return raise_fault(F_SELFTEST_INA)
    if total_current_A > IDLE_CURRENT_MAX_A:                    return raise_fault(F_SELFTEST_INA)
    if abs(rail_5v / 5.0 - 1) > RAIL_TOL or abs(rail_3v3 / 3.3 - 1) > RAIL_TOL: return raise_fault(F_SELFTEST_RAIL)
    for t in (temp_batt_C, temp_motor_C):
        if t is not a plausible number (open or shorted thermistor): return raise_fault(F_SELFTEST_THERMISTOR)
    if temp_batt_C >= TEMP_BATT_CUT_C:                          return raise_fault(F_BATT_HOT)
    if temp_motor_C >= TEMP_MOTOR_LIMIT_C:                      return raise_fault(F_MOTOR_HOT)
    for k in 0..1: if emg_mV[k] >= EMG_ADC_MAX_MV:              return raise_fault(F_SELFTEST_EMG)
    for d: if abs(change in count over 200 ms) > ENC_NOISE_COUNTS: return raise_fault(F_SELFTEST_ENCODER)
    return true

function safety_update(snap):                        # every control pass, in every state
    v = average of battery_V() over BATT_AVG_S
    resting = no digit driven for REST_S             # a digit in D_HOLD (a held object) or D_DISABLED does not count as driven
    # 1. the battery is collapsing under load: cut at once (no time to let go)
    if v < BATT_COLLAPSE_V and battery_V() > 3.0: collapse_ms += CONTROL_PERIOD_MS else collapse_ms = 0     # a reading near 0 is "no battery reading", not a collapse
    if collapse_ms >= BATT_COLLAPSE_S * 1000: emergency_power_off(F_BATT_COLLAPSE)
    # 2. low battery at rest: let go, then power off
    if resting and v <= BATT_CUT_V and battery_V() > 3.0 and not power_down_pending:
        power_down_pending = true ; pd_start = now ; buzz(BZ_LOW_BATT) ; last_low_buzz = now   # grips are blocked (emg_command)
    elif resting and v <= BATT_WARN_V: warn_low = true
    if power_down_pending:
        if now - last_low_buzz >= LOW_BATT_BUZZ_S * 1000: buzz(BZ_LOW_BATT) ; last_low_buzz = now
        if hand_state != RUN: shutdown(park = false)        # a faulted hand does not drive its motors to open itself
        elif hand_is_open(): shutdown(park = true)
        elif now - pd_start >= RELEASE_GRACE_S * 1000: shutdown(park = true)   # park = open the digits first
    # 3. temperatures
    if temp_batt_C >= TEMP_BATT_CUT_C: emergency_power_off(F_BATT_HOT)
    if temp_motor_C >= TEMP_MOTOR_LIMIT_C + TEMP_MOTOR_FAULT_OVER_C: raise_fault(F_MOTOR_HOT)
    # (TEMP_MOTOR_LIMIT_C alone only lowers grips to the hold level: see motor_area_hot in digit_control)
    # 4. rails
    if a rail is outside RAIL_TOL: log_event("rail out of range") ; warn_low = true
    # 5. idle timer
    if emg_command != 0 or a switch event or hand_is_holding(): idle_since = now
    if now - idle_since >= IDLE_TIMEOUT_MIN * 60000: shutdown(park = true)

function shutdown(park):
    if hand_state != RUN: park = false               # a faulted hand does not drive its motors to park itself
    hand_state = SHUTTING_DOWN
    if park:                                         # "let go": open every digit, bounded in time
        t0 = now
        for d: roles[d] = FOLLOW ; digit[d].contact.stopped = false
        until every digit is within OPEN_MARGIN_COUNTS of open, or now - t0 > RELEASE_OPEN_TIMEOUT_MS:
            for d: move_step(d, 0.0) ; service()
        for d: saved.parked_ok[d] = (digit[d] reached open)
    motor_brake_all() ; save_to_flash(saved)         # calibration, creep, parked flags, pad tables
    buzz(BZ_POWER_OFF) ; led(OFF) ; wait for the buzz, calling service()
    motor_coast_all()
    pulse PIN_POWER_OFF HIGH for OFF_PULSE_MS        # the soft-power module cuts the supply
    if still running 1 s later (no soft-power module): light_sleep_until_switch() ; restart

function emergency_power_off(code):                  # collapsing battery or hot cells: no time, or no safety, to move
    motor_coast_all() ; log_event(code) ; save_to_flash(saved)     # parked flags stay false
    pulse PIN_POWER_OFF HIGH for OFF_PULSE_MS
    wait 1 s ; if the board is still powered (no soft-power module): fault_code = code ; hand_state = FAULT      # the motors coast, and the fault cannot be cleared
    # An object held at this moment stays held until the user frees each finger by hand: see the mechanical release (Document 2 section 15.3).

# ---- faults ----
FAULT_ACTION = { F_SELFTEST_*: BRAKE, F_EMG_WEAK: BRAKE, F_HOME_NO_MOVE: BRAKE, F_HOME_BLOCKED: BRAKE,
                 F_TOTAL_CURRENT: COAST, F_BATT_COLLAPSE: COAST, F_BATT_HOT: COAST, F_MOTOR_HOT: COAST }

function raise_fault(code):                          # a hand-level fault; always returns false
    fault_code = code ; hand_state = FAULT
    for d: end any bench drive (a bench drive does not survive a fault)
    apply FAULT_ACTION[code] to every digit
    buzz(BZ_FAULT) ; led_update() ; log_event(code) ; return false

function raise_digit_fault(code, d):                 # only this digit is disabled; the hand carries on
    digit[d].state = D_DISABLED ; motor_coast(d) ; buzz(BZ_FAULT) ; log_event(code, d)

function try_clear_fault():                          # a HOLD of the mode switch while in FAULT
    if fault_code in {F_BATT_COLLAPSE, F_BATT_HOT}: buzz(BZ_REJECTED) ; return
    if fault_code == F_MOTOR_HOT and temp_motor_C >= TEMP_MOTOR_LIMIT_C: buzz(BZ_REJECTED) ; return
    was = fault_code ; fault_code = F_NONE
    if not self_test(): buzz(BZ_REJECTED) ; return      # it raises its own fault again
    if was == F_EMG_WEAK:                            # the muscle calibration has to be redone
        hand_state = CALIBRATE
        if not emg_calibrate(): raise_fault(F_EMG_WEAK) ; return
    hand_state = HOMING
    if home_all(): recompute the mode, pattern and roles as at start-up ; idle_since = now ; hand_state = RUN ; led_update()

function rehome_disabled_digits():                   # a HOLD in General mode, or the command `home`
    for d where digit[d].state == D_DISABLED: home_digit(d)      # after F_CREEP the tendon must be renewed first (`newtendon`)

# ---- the watchdog ----
# wdt_start(WDT_TIMEOUT_MS) in setup(). wdt_feed() runs at the end of every control pass and inside service().
# save_to_flash() lengthens the watchdog to 3 s while it writes and then restores WDT_TIMEOUT_MS: a flash page erase can take longer than 100 ms.
# The motors keep their last PWM during that time. Flash is written only at calibration, homing and shut-down (and by `save`, `fsrcal`, `digitcal`).
# If the program hangs, the board resets. The DRV8833 inputs have pull-downs, so every motor then coasts.
# After any reset the program starts from the top (the power-up sequence). The parked flags are false then,
# so the creep check is skipped once.
"""

LOGGING = r"""
function log_fast():                                 # every 1000 / LOG_HZ ms, called from control_tick
    line = ms, hand_state, mode, pattern, thumb_pos, fault_code,
           emg_mV[0], emg_mV[1], effort_close * 1000, effort_open * 1000, battery_mV, total_current_mA,
           and for d in 0..4: count, duty_applied * 1000, pad_mV, contact bits (pad, stopped), digit state
    ring_push(line)                      # the ring holds LOG_RING_LINES lines; if full: drop the oldest, dropped_lines += 1

function log_slow():                                 # every LOG_SLOW_PERIOD_S
    line = "S", ms, temp_batt_C, temp_motor_C, rail_5v, rail_3v3, loop_max_us, loop_overruns,
           dropped_lines, creep_mm[0..4], reset_reason

function log_event(text, ...):  ring_push("# EVENT " + ms + " " + text)      # also printed at once

task log_task():                                     # low priority, core 1; never blocks the control loop
    loop: line = ring_pop()
          if usb_log_on and a USB host is connected: serial_write(line)
          if a BLE client is connected:              ble_notify(line, in pieces of MTU - 3 bytes)

function ble_begin(BLE_NAME):                        # a UART-style Bluetooth LE service
    one characteristic the hand notifies on (log lines), one the laptop writes to (commands)
    ask for the largest MTU the laptop allows
# While muscle electrodes are on a person, log over Bluetooth or from a laptop on battery, never a mains-powered laptop.
"""

COMMANDS = r"""
# One parser for both serial and Bluetooth. Lines end with a newline. Every command prints "ok" or "# error ...".
# Commands that move a motor, and the other ones marked (armed), work only after `arm` (and then for ARM_TIMEOUT_S).
# `stop` and `coast` always work, even while a test or sequence is running: while one runs, nothing else is accepted.

help                        list the commands
?                           one status line (the fast log fields, with a header)
get [name]                  print a constant (and its limit, if it has one); with no name, list every constant's name
set <name> <value>          change a constant now; refused above its ceiling or below its floor (the rows marked in the constants table)
save | defaults             write the tuned constants to flash | restore the starting values
log <hz|off> | usb on|off   log rate | USB logging on or off
arm | disarm                allow or forbid the commands marked (armed)
stop | coast                brake every motor | let every motor run free (always allowed). Both also end the arm window and PAUSE the control
                            loop, so the hand does not drive again at once, until `resume` or the next `arm`
resume                      let the hand drive again after `stop` or `coast`
mode g|f | pattern <1-4>    change mode | pick a pattern (skips ones that do not fit the thumb) (armed)
cal                         run the muscle calibration (armed)
fsrcal <d> <newtons>        record one pad calibration point for digit d (press with a known force); `fsrcal <d> clear`
home [d|all]                home one digit or all (armed)
newtendon <d>               after renewing a digit's tendon at the open mark: creep = 0, parked reference set (armed); then `home d`
d <d> <duty>                drive digit d at a duty (armed, subject to the stall rule; `stop` ends it)
goto <d> <fraction>         move digit d to a fraction of its travel (armed; the digit must be homed)
t2 <d> <duty> <ms>          T2 run, CSV every 5 ms (armed)
t3 <d> <duty> <ms> <s> b|c  T3 hold test: pull, then brake (b) or coast (c), and log the creep (armed);
                            it passes if the creep is at most T3_CREEP_PASS_MM in 60 s
t5 <d> <n> [duty]           T5 cycling between the open and closed counts (armed)
emg <s> [m]                 stream both muscle envelopes at 200 Hz for s seconds (m = motors running: armed; unhook the tendons first)
mux                         print every mux channel in mV
buzz <name> [n] | led <name>   play a buzz pattern | show an LED pattern (for the bring-up check)
digitcal <d> R|spv|tpa|gear|spool|travel|sign <value> | digitcal <d> clear
                            store a measured number for digit d in flash (T2, K1, B2): winding ohms, no-load counts/s per volt,
                            kg*cm per amp, gear ratio, spool radius in mm, counts of a full close, encoder sign (+1 or -1)
reboot | shutdown           restart | the normal power-down (parks the digits)
wdttest                     freeze the control loop on purpose, to prove that the watchdog resets the board and the motors coast (armed; bring-up B2)
"""

MAINLOOP = r"""
function setup():
    pins_safe()                          # FIRST: every motor pin LOW (coast), vibration gate LOW, OFF pin LOW, LED off
    reset_reason = read_reset_reason()
    serial_begin(SERIAL_BAUD) ; ble_begin(BLE_NAME)
    wdt_start(WDT_TIMEOUT_MS)            # from here on, any long wait must call service()
    saved = load_from_flash()
    start sense_task on core 0 ; start log_task
    motor_init() ; ina_init() ; mux_init() ; haptics_init()
    startup_sequence()

function loop():                         # core 1, repeats every CONTROL_PERIOD_MS
    control_tick()

function service():                      # called by every wait inside the start-up and shut-down sequences
    wdt_feed() ; haptics_update() ; led_update() ; log_fast() ; log_slow() ; handle_commands()

function run_pass():                     # one pass of every wait: pace to the next boundary, then
    sensors_latest() ; read_encoders() ; update_speeds() ; ina_update()
    safety_update()                      # the total-current, battery and temperature rules stay on during homing and shut-down
    service()
    # safety_update does nothing while the hand is SHUTTING_DOWN (or still BOOT), so it cannot start a second shut-down
function wait_ms(ms):  repeat run_pass() until ms have passed

function control_tick():
    t0 = micros()
    snap = latest_sensors()
    read_encoders() ; update_speeds() ; ina_update()
    safety_update(snap)
    handle_commands()
    switch hand_state:
        RUN:
            handle_switch_event(take_switch_event())
            thumb_pos_update(snap)
            emg_update(snap, mode)
            cmd = emg_command(mode)
            for d: contact_update(d)
            for d: digit_control(d, role_command(d, cmd))      # a posed digit gets the value POSE
            apply_deferred()
        FAULT:
            handle_switch_event(take_switch_event())           # only a HOLD does anything: try_clear_fault()
            leave the motors as the fault's action set them
        others: pass                     # start-up and shut-down run their own sequences, calling service()
    haptics_update() ; led_update()
    log_fast() (every 1000 / LOG_HZ ms) ; log_slow() (every LOG_SLOW_PERIOD_S)
    wdt_feed()
    loop_us = micros() - t0 ; track loop_max_us ; if loop_us > LOOP_OVERRUN_MS * 1000: loop_overruns += 1
    wait until the next CONTROL_PERIOD_MS boundary
"""

TIMING = [
    ("Sensing task (core 0)", "Every 5 ms", "Two direct EMG reads, a mux scan of 11 channels, the switch", "About 1 ms (estimate): 11 channels at about 60 us each, plus settling", "bring-up B3"),
    ("Control loop (core 1)", "Every 10 ms", "Encoders and speeds, INA226 read, safety, switch, EMG, contact, five digit controllers, haptics, log", "Aim: under 3 ms of the 10 ms (estimate)", "bring-up B3"),
    ("Fifth encoder", "Pin interrupts, up to 15,400 edges per s", "Little finger, 4x quadrature table", "About 3 % of one core (study 06 calculation)", "bring-up B3"),
    ("Log task", "Low priority", "Format, USB write, BLE notify", "Never blocks the control loop", "bring-up B6"),
    ("INA226", "A new reading every 9 ms (INA_AVG = 4)", "Total motor current, battery voltage", "About 0.3 ms of I2C per read at 400 kHz (estimate)", "T10"),
    ("Watchdog", "Fed every pass", "Resets the board if the control loop stops for WDT_TIMEOUT_MS", "100 ms", "bring-up B2"),
]


# =====================================================================================================
# The document
# =====================================================================================================
GLOSSARY3 = [
    ("Pseudocode", "A plain outline of a program's logic: 'if', 'otherwise', 'for each', 'repeat', with indentation, but no real programming-language rules. The real code follows it name for name."),
    ("Firmware", "The program stored on the hand's microcontroller."),
    ("Microcontroller, ESP32-S3", "The small computer board that runs the firmware. It has two processor cores, called core 0 and core 1."),
    ("GPIO", "A numbered pin on the board that the program can switch on and off, or read."),
    ("ADC, mV", "Analog-to-digital converter: it turns a voltage into a number. Readings here are in millivolts (mV, thousandths of a volt)."),
    ("Mux (multiplexer)", "A switch chip that lets one ADC pin read many slow signals, one after another. The program picks the channel with four select pins."),
    ("PWM, duty", "Switching a motor on and off very fast. The fraction of time it is on is the duty; it sets the average voltage the motor sees. Duty 0.5 on a 7.4 V supply is 3.7 V on average."),
    ("LEDC, PCNT", "Two hardware blocks inside the chip. LEDC makes the PWM signals. PCNT counts encoder pulses without using processor time."),
    ("Encoder, count", "A sensor on the motor that sends pulses as it turns. Each pulse counted is one 'count'. About 0.003 mm of tendon per count."),
    ("Slow decay, brake, coast", "The way the motor driver is switched. Brake: both motor wires joined, so the motor resists turning. Coast: both wires free, so the motor turns freely."),
    ("Digit", "A finger or the thumb. Digit 0 is the thumb, 1 index, 2 middle, 3 ring, 4 little."),
    ("Tendon, spool, coupler", "The tendon is the braided line that pulls a digit closed. Each motor winds it onto a spool. The coupler joins the hand's tendon to the drive's tendon in the wrist bay."),
    ("Open count, closed count", "The encoder counts at which a digit is fully open and fully closed. Homing finds them every time the hand starts."),
    ("Creep", "A slow lengthening of the tendon with use. It makes the digit's open position drift toward the drive. The wrist bay has a limited spare length for it."),
    ("Parked", "A digit is parked when the last shut-down left it at its open position. Only then can the next start-up measure creep."),
    ("Envelope (muscle)", "A smoothed 'how hard is the muscle working' signal made by the sensor board from the raw muscle signal."),
    ("Effort", "The muscle signal scaled from 0 (rest) to 1 (the user's calibrated strong contraction)."),
    ("Hysteresis", "A turn-on level higher than the turn-off level, so a signal near the level does not flicker on and off."),
    ("Co-contraction", "Tightening the closing and opening muscles at once."),
    ("FSR (pad)", "Force-sensing resistor: a thin pad in each fingertip whose resistance falls when it is pressed."),
    ("Hall switch", "A small sensor that switches when a magnet is near. The thumb base uses one to tell whether the thumb is at the opposed stop."),
    ("ERM", "Coin-shaped vibration motor (a spinning weight), used as the buzzer that talks to the user."),
    ("INA226", "A chip that measures the total motor current and the battery voltage."),
    ("Stall", "A motor that is driven but cannot turn."),
    ("NVS (flash)", "Memory that keeps its contents when the power is off. It holds the calibration, the creep record and the pad tables."),
    ("Watchdog", "A timer that resets the board if the program stops checking in."),
    ("BLE", "Bluetooth Low Energy: the wireless link used for logging and tuning from a laptop."),
    ("NTC", "A thermistor (a resistor whose value changes with temperature). It is read through the mux."),
    ("Soft-power module", "The push-button power switch that the board can also turn off through an OFF input."),
    ("Control pass", "One run of the control loop, every 10 ms."),
]


def module(doc, number, title, plain, code, notes=None):
    heading(doc, f"{number}  {title}", 2)
    plain_terms(doc, plain)
    code_block(doc, code)
    if notes:
        bullets(doc, notes)


def build():
    doc = new_document("Odin Pro V1: Complete Control Pseudocode",
                       "The whole hand program as structured pseudocode, with the pin map and every constant in one place",
                       "Companion to the Control Pseudocode and Rationale (Document 2), which gives the reason for every value. "
                       "Hardware: ESP32-S3-DevKitC-1 (N8R2 or N8), five N20 gearmotors on DRV8833 drivers, INA226, muscle sensor envelopes on two sites, "
                       "fingertip pads on a CD74HC4067 multiplexer, a thumb Hall switch, a coin vibration motor, a soft-power module.")

    # ------------------------------------------------------------- 1
    heading(doc, "1  What this document is", 1)
    plain_terms(doc, "This is the whole control program written out in plain, structured steps, one part (module) at a time. "
                     "The people who write the real code use the same names, so you can follow one into the other. "
                     "It has one table for every pin and one table for every number the program uses. "
                     "Document 2 explains why each number has the value it has.")
    para(doc, "How to read it:")
    bullets(doc, [
        "**Names.** Values in CAPITAL_LETTERS are constants from section 4 (for example EMG_ON). Digits are numbered 0 to 4 (thumb, index, middle, ring, little). "
        "Words in lower case with brackets are functions (for example `digit_control(d, cmd)`). A line starting with # is a comment.",
        "**Units.** Time in ms (or s where the name says so). Voltage in V or mV. Current in A. Distances in mm. Positions in encoder counts, or as a fraction of a digit's travel (0 = open, 1 = closed).",
        "**Sign.** For a motor, a positive duty winds the tendon in, which closes the digit. A positive muscle command means close.",
        "**Status of the numbers.** Every constant says how it was set: *Fixed by design*, *Derived*, *Starting value* (tuned in a named test), *First guess* (no source; tuned in a named test), *Measured* (replaced by a measured number) or *Undecided* (the team has to settle it). "
        "Nothing here has been run on hardware. Every number marked Starting, First guess or Measured is a plan, not a result.",
        "**Tests.** T0 to T13 are the build-stage tests (study 09). K1 is the coupler-travel test. B1 to B16 are the bring-up stages in Document 2, section 19.",
        "**Rows marked with a triangle** in the constants table have a limit: ▲ a ceiling, ▼ a floor. The `set` command cannot push them past it, because they protect people, gears or the battery. Rows with no limit that are Fixed by design or Derived are read-only.",
    ])

    heading(doc, "1.1  How the program is organised", 2)
    para(doc, "Two tasks run at two speeds. A fast sensing task on core 0 reads the muscle sensors and the multiplexer every 5 ms. "
              "The control loop on core 1 runs every 10 ms and does everything else: it reads the encoders and the current sensor, "
              "decides what each digit should do, and drives the motors. A low-priority log task sends data out and never delays either of them. "
              "The whole hand is in one of seven states (HandState). Inside RUN it is in General or Fine mode, and each digit is in one of its own states (DigitState).")
    table(doc, ["Module", "What it does", "Suggested file", "Runs"],
          [("Config and pins", "Pin map, every constant, the enums and structs", "config.h, pins.h", "-"),
           ("Sensing", "Muscle inputs, mux scan, switch timing", "sensors", "core 0, every 5 ms"),
           ("Muscle signals (EMG)", "Averaging, calibration, thresholds, effort and command", "emg", "core 1, every 10 ms"),
           ("Modes and patterns", "Switch events, General and Fine, pattern list, digit roles", "modes", "core 1"),
           ("Motors and encoders", "PWM, brake and coast, counts, speeds, stall rule, INA226", "motors", "core 1"),
           ("Homing", "Closed stop, open count, creep, free-motion learning", "homing", "start-up, and on command"),
           ("Contact", "Pad, current and speed layers", "contact", "core 1"),
           ("Force and hold", "One controller per digit: free, grip, hold, pose, release", "force", "core 1"),
           ("Thumb", "Hall reading, position changes, lateral rule", "thumb", "core 1"),
           ("Haptics and LED", "Buzz patterns, force pulses, the lid LED", "haptics", "core 1"),
           ("Safety", "Self-test, battery, temperature, power-down, faults, watchdog", "safety", "core 1, every pass"),
           ("Logging", "Fast and slow lines, USB and BLE", "logging", "log task, low priority"),
           ("Commands", "Serial and Bluetooth commands", "commands", "core 1"),
           ("Main", "setup, loop, service, timing", "main", "core 1")],
          widths_in=[1.4, 3.0, 1.2, 1.1])

    # ------------------------------------------------------------- 2
    heading(doc, "2  Names and types", 1)
    plain_terms(doc, "The word lists (enums) and the bundles of data (structs) the program uses. Fault names start with F_, digit states with D_.")
    code_block(doc, TYPES)

    # ------------------------------------------------------------- 3
    heading(doc, "3  Pin map", 1)
    plain_terms(doc, "Every pin of the ESP32-S3 board, and what is wired to it. All 36 pins are used. The two bench-test columns show where this map differs from the pins the Stage 1 bench firmware uses, "
                     "so a board wired for the bench is not wired for the hand.")
    table(doc, ["Function", "Program name", "GPIO", "How it is used", "Wired to", "Stage 1 bench firmware"],
          [[r[0], PIN_NAMES[r[0]], r[1], r[2], r[3], r[4]] for r in PINS], widths_in=[1.35, 1.3, 0.5, 1.35, 1.4, 0.8], font_size=7.5)
    bullets(doc, PIN_NOTES)
    heading(doc, "3.1  Multiplexer channels", 2)
    table(doc, ["Channel", "Signal", "Wiring", "Program name"], [list(r) for r in MUX_CHANNELS], widths_in=[0.8, 2.4, 2.5, 1.0], font_size=8.5)
    para(doc, MUX_NOTE, size=10)
    heading(doc, "3.2  Peripherals used", 2)
    table(doc, ["Block", "Use", "Count"],
          [("ADC1", "EMG 0 and 1, mux signal", "3 of 10 inputs. ADC2 is unused, so Wi-Fi logging would stay possible."),
           ("PCNT (pulse counters)", "Encoders of digits 0 to 3", "4 of 4"),
           ("LEDC (PWM)", "Five motors, one vibration gate", "6 of 8 channels. One channel per motor, moved to the other pin when it reverses (MCPWM is the fallback)."),
           ("Pin interrupts", "Encoder of digit 4 (little)", "2 pins, up to 15,400 edges per second"),
           ("I2C", "INA226", "1 bus, 400 kHz"),
           ("Native USB", "Programming and logging", "GPIO 19, 20"),
           ("Bluetooth LE", "Logging and commands", "-")],
          widths_in=[1.6, 2.6, 2.5])

    # ------------------------------------------------------------- 4/5
    heading(doc, "4  Constants", 1)
    plain_terms(doc, "Every number the program uses, in one table, with the unit, the starting value and how that value gets settled. "
                     "A triangle pointing up after the name (▲) marks a safety limit with a ceiling that the `set` command cannot go above. A triangle pointing down (▼) marks a floor it cannot go below: "
                     "the two low-voltage cut-offs, where the safe direction is higher, not lower. "
                     "A row marked Fixed by design or Derived, with no limit, is read-only: `set` refuses it, and it changes only in the program's configuration file followed by a rebuild. "
                     "A row with a ceiling can be lowered but not raised. BRAID_STRETCH_MM and CREEP_LIMIT_MM are read-only too: when test K1 measures the braid's stretch, change both together in the configuration file.")
    groups = []
    for c in CONSTS:
        if c["group"] not in groups:
            groups.append(c["group"])
    for g in groups:
        heading(doc, g, 3)
        rows = []
        for c in CONSTS:
            if c["group"] != g:
                continue
            nm = c["name"] + (" ▲" if c["ceiling"] != "-" else "") + (" ▼" if c["floor"] != "-" else "")
            lim = ("ceiling " + c["ceiling"]) if c["ceiling"] != "-" else (("floor " + c["floor"]) if c["floor"] != "-" else "-")
            rows.append([nm, c["value"], c["unit"], c["how"], lim, c["note"]])
        table(doc, ["Name", "Starting value", "Unit", "How it is set", "Limit", "What it does"], rows,
              widths_in=[1.45, 0.8, 0.7, 1.15, 0.5, 2.1], font_size=7.5)

    # ------------------------------------------------------------- 6 modules
    heading(doc, "5  The program, module by module", 1)
    module(doc, "5.1", "Sensing (core 0)",
           "A fast background task reads the two muscle sensors and, through the multiplexer, the fingertip pads, the battery, the thermistors, the rails and the thumb switch. "
           "It also times each press of the mode switch, so a tap, a hold and a bump are told apart.",
           SENSING,
           ["The task never uses I2C or the USB port and does no slow maths, so it always finishes inside its 5 ms.",
            "The pending switch event is read and cleared in one protected step, so an event is never used twice or lost."])
    module(doc, "5.2", "Muscle signals (EMG)",
           "Turns the two muscle envelopes into one command between -1 (open) and +1 (close). It averages over a short window, scales each site by the user's calibration, "
           "turns a site on and off with hysteresis, and ignores a contraction of both muscles at once.",
           EMG,
           ["The optional thumb channels (EMG_THUMB_CH_ENABLED) would run the same code for two more sites. They have no pins yet (pin map, note 4)."])
    module(doc, "5.3", "Modes, patterns and the mode switch",
           "Decides what each digit does. In General mode all five digits follow the command, and the thumb position decides the grasp. "
           "In Fine mode a pattern picks which digits follow and which curl out of the way. A tap changes mode, a hold changes pattern.",
           MODES,
           ["A digit held in a pattern's resting pose is ignored when the program asks 'is the hand open?'. Otherwise a curled finger would keep the hand 'closed' for ever.",
            "A pattern that does not fit the thumb position is skipped. The long-short THUMB_HINT buzz tells the user some patterns were passed over."])
    module(doc, "5.4", "Motors and encoders",
           "Drives each motor through its DRV8833 with slow-decay PWM, counts the encoder pulses, works out the speed, and protects the gears with a stall rule. "
           "It also reads the INA226 and scales every digit down together if the total current is too high.",
           MOTORS,
           ["The first start-up check of the pins (bring-up B2) decides between the LEDC pin swap shown here and the MCPWM units.",
            "The DRV8833 has no per-motor current output. Per-motor current is modelled from duty, battery voltage and encoder speed. The INA226 gives the total."])
    module(doc, "5.5", "Homing",
           "Finds where each digit is fully closed and fully open each time the hand starts, one digit at a time. "
           "It also measures tendon creep when it can, and flags the digit if the spare coupler travel is used up.",
           HOMING,
           ["Creep is only measurable when the digit was parked at open at the last shut-down. After a reset or a hard power loss the creep check is skipped once.",
            "The creep limit is the number from the tendon-tension decision (D-032): 4.5 mm spare, less 0.8 mm of braid stretch, less 0.5 mm open stop = 3.2 mm. Past it, the tendon is renewed (a new tendon, crimped at the open mark). It is not re-crimped in place.",
            "The thumb's full-close path against the fingers has not been checked in CAD, so HOME_ORDER (thumb first) is a choice, not a result."])
    module(doc, "5.6", "Contact detection",
           "Decides when a digit has touched something. Three layers: the fingertip pad, a rise in the (modelled) motor current, and the encoder slowing down.",
           CONTACT,
           ["With no calibration table, a pad is used only to detect contact, and Fine mode falls back to duty-based force."])
    module(doc, "5.7", "Force, holding and release",
           "One controller for each digit. Before contact the muscle effort sets the speed. After contact it sets the grip force: in General mode by duty (current = duty x voltage / resistance), "
           "in Fine mode by a loop on the fingertip pad. When the user relaxes the digit holds, and it tightens if it slips. An opening command lets go.",
           FORCE,
           ["HOLD_MODE is DUTY until T3 shows the drive holds when braked.",
            "The hold current may be too low to keep a pinch at 3 N on its own (study 03). Sustained grips then rely on the gearbox holding the load (T3, HOLD_MODE = BRAKE)."])
    module(doc, "5.8", "Thumb position",
           "Reads the Hall switch, decides whether the thumb is opposed or lateral, and ignores a change while the hand is gripping.",
           THUMB)
    module(doc, "5.9", "Haptics and the lid LED",
           "Plays buzz patterns on the coin vibration motor, gives a pulse rate that rises with grip force, and shows the mode and warnings on the lid LED.",
           HAPTICS,
           ["Muscle readings are frozen during a buzz plus VIB_BLANK_EXTRA_MS, because the vibration shakes the sensors.",
            "The LED needs two control pins and one ground, and the switch one more wire. See pin map, note 5."])
    module(doc, "5.10", "Safety: start-up, battery, temperature, power-down, faults, watchdog",
           "Checks the hand before it moves, watches the battery and temperatures all the time, lets go and powers off when the battery is low, "
           "handles faults, and keeps the watchdog fed.",
           SAFETY,
           ["Charging happens outside the hand (the cells are charged as a pair in a separate charger), so the program has no charger input.",
            "A press on the soft-power module's own button cuts the supply directly. The hand cannot park its digits first in that case."])
    module(doc, "5.11", "Logging",
           "Streams the numbers the team needs to tune the thresholds, to USB when a laptop is plugged in and to Bluetooth LE. The control loop only puts lines in a queue.",
           LOGGING)
    module(doc, "5.12", "Commands",
           "A short text command set for tuning and bench tests, over USB or Bluetooth. Commands that move motors need `arm` first.",
           COMMANDS)
    module(doc, "5.13", "Main program and timing",
           "Sets everything to a safe state first, starts the watchdog, runs the start-up sequence once, then repeats the control pass every 10 ms.",
           MAINLOOP)
    heading(doc, "5.14  Timing budget", 2)
    table(doc, ["What", "How often", "Work", "Cost", "Checked in"], [list(r) for r in TIMING], widths_in=[1.3, 1.2, 2.1, 1.5, 0.7], font_size=8.5)
    unsure_box(doc, "The costs in this table are estimates. Bring-up B3 measures the real sensing-task time, the loop time and the BLE throughput, using the program's own timers (no pin is spare for an oscilloscope probe).")

    # ------------------------------------------------------------- glossary
    heading(doc, "6  Glossary", 1)
    glossary(doc, GLOSSARY3)
    return doc


def main():
    doc = build()
    save(doc, OUT)
    print("wrote", OUT, "-", len(CONSTS), "constants,", len(PINS), "pin rows")


if __name__ == "__main__":
    main()

// config.h - EVERY tunable value of the hand program, in one table (Document 3, section 4).
//
// Each row is:   KIND(type, NAME, starting value, [limit,] "how it is set")
// The "how it is set" text names the test that sets the value (T0..T13 = build-stage tests, K1 = coupler
// travel test, B1..B16 = bring-up stages in Document 2 section 19, Q/U = open question / unknown).
//
//   FIXD  fixed by design (or derived): readable with `get`, never changed at run time.
//   TUNE  starting value or first guess: `set NAME value` changes it now, `save` keeps it in flash.
//   CAPD  like TUNE, but `set` refuses a value ABOVE the limit (the rows with a triangle in Document 3).
//   FLOR  like TUNE, but `set` refuses a value BELOW the limit (low-voltage thresholds: the safe side is
//         higher, not lower. Document 3 calls this limit a "ceiling" for all rows; for these two
//         it can only sensibly be a floor. See notes/README).
//
// Values are plain global variables with the SAME NAME as in Document 3 (EMG_ON, HOLD_I_GENERAL_A ...),
// so the code reads like the pseudocode. Names, units and meaning: Document 3 section 4.
#pragma once
#include <Arduino.h>
#include "pins.h"

// Wording of the "how it is set" column (same as Document 3's table).
#define H_FIX(src) "Fixed by design (" src ")"
#define H_DRV(src) "Derived (" src ")"
#define H_ST(t)    "Starting value; tuned in " t
#define H_MS(t)    "Measured in " t
#define H_GU(t)    "First guess; tuned in " t
#define H_UND(t)   "Undecided; settled in " t
#define H_ADD(t)   "Added by the firmware, not in Document 3: " t

// ---- compile-time sizes (also listed by `get`) ----
constexpr int FSR_CAL_POINTS        = 6;    // calibration table per pad, made by pressing on a kitchen scale (study 05)
constexpr int LOG_RING_LINES        = 64;   // log lines kept waiting (first guess, bring-up B6)
constexpr int COUNTS_PER_MOTOR_TURN = 28;   // 7 pulses x 4 (quadrature) per motor shaft turn (study 07)

// ---- which motor/spool the starting values assume (T2 measures the real one; `digitcal` stores it) ----
// Option B (study 01): ~1:250 gearmotor on a 3.5 mm spool. Option A: ~1:150 on a 3.0 mm spool.
// The stall torque is the LISTING's figure (study 01: 40 N is 45 % of stall on B, 61 % on A), +-30 %, until T2.
#define ODIN_DRIVE_VARIANT 'B'
#if ODIN_DRIVE_VARIANT == 'A'
constexpr float DEF_GEAR_RATIO = 150.0f, DEF_SPOOL_R_MM = 3.0f, DEF_STALL_TORQUE_KGCM = 2.0f;
#else
constexpr float DEF_GEAR_RATIO = 250.0f, DEF_SPOOL_R_MM = 3.5f, DEF_STALL_TORQUE_KGCM = 3.2f;
#endif

// ---------------------------------------------------------------------------------------------------
#define CONFIG_ROWS(FIXD, TUNE, CAPD, FLOR) \
  /* ---- Timing and watchdog ---- */ \
  FIXD(uint32_t, SENSE_PERIOD_MS, 5, H_FIX("study 07"))                       /* ms: sampling task period, 200 Hz */ \
  TUNE(uint32_t, CONTROL_PERIOD_MS, 10, H_ST("the latency test, bring-up B12")) /* ms: control loop, 100 Hz */ \
  CAPD(uint32_t, WDT_TIMEOUT_MS, 100, 100, H_FIX("study 07"))                 /* ms: watchdog */ \
  TUNE(uint32_t, LOOP_OVERRUN_MS, 15, H_GU("bring-up B3")) \
  FIXD(uint32_t, LATENCY_GENERAL_MAX_MS, 125, H_FIX("study 07: best range 100 to 125 ms")) \
  TUNE(uint32_t, LATENCY_FINE_MAX_MS, 90, H_ST("bring-up B12")) \
  /* ---- Muscle signals ---- */ \
  FIXD(float,    EMG_ADC_MAX_MV, 2800, H_FIX("study 06: the ADC range ends near 2.9 V")) /* mV */ \
  TUNE(uint32_t, EMG_SAT_MS, 1000, H_GU("T6")) \
  TUNE(uint32_t, EMG_AVG_GENERAL_MS, 100, H_ST("T6 and T8")) \
  TUNE(uint32_t, EMG_AVG_FINE_MS, 30, H_ST("T6 and T8")) \
  TUNE(float,    EMG_REST_CAL_S, 3, H_ST("T6")) \
  TUNE(float,    EMG_CONTRACT_CAL_S, 3, H_ST("T6")) \
  TUNE(float,    EMG_CAL_PERCENTILE, 90, H_ST("T6")) \
  FIXD(float,    EMG_MIN_RATIO, 3.0f, H_FIX("study 09, T6")) \
  TUNE(float,    EMG_MIN_SPAN_MV, 100, H_GU("T6")) \
  TUNE(uint32_t, EMG_CAL_RETRIES, 1, H_ST("T6")) \
  TUNE(float,    EMG_ON, 0.10f, H_ST("T6 and T8")) \
  TUNE(float,    EMG_OFF, 0.07f, H_ST("T6 and T8")) \
  TUNE(float,    EMG_COCONTRACT, 0.30f, H_ST("T6 and T8")) \
  TUNE(float,    EMG_GAIN_FINE, 1.35f, H_ST("T8")) \
  TUNE(float,    EMG_EFFORT_CURVE, 1.0f, H_GU("T8")) \
  TUNE(bool,     COCON_STEP_ENABLED, false, H_FIX("study 07: off by default")) \
  TUNE(uint32_t, COCON_STEP_MIN_MS, 200, H_ST("T8")) \
  TUNE(uint32_t, COCON_STEP_MAX_MS, 400, H_ST("T8")) \
  TUNE(bool,     EMG_THUMB_CH_ENABLED, false, H_UND("the thumb-site test in the first EMG session")) \
  /* ---- Mode switch, modes and patterns ---- */ \
  TUNE(uint32_t, SW_DEBOUNCE_MS, 20, H_ST("T9")) \
  TUNE(uint32_t, TAP_MIN_MS, 150, H_ST("T9")) \
  TUNE(uint32_t, TAP_MAX_MS, 800, H_ST("T9")) \
  TUNE(uint32_t, HOLD_MIN_MS, 1500, H_ST("T9")) \
  TUNE(uint32_t, HOLD_MAX_MS, 4000, H_ST("T9")) \
  TUNE(float,    OPEN_CLOSED_FRAC, 0.15f, H_ST("T8")) \
  TUNE(float,    HOLDING_CLOSED_FRAC, 0.30f, H_ST("T8")) \
  FIXD(float,    LATERAL_THUMB_START, 0.60f, H_FIX("study 07")) \
  TUNE(float,    CURL_POSE_FRAC, 0.90f, H_GU("T7 and T8")) \
  /* THUMB_TUCK_FRAC is UNDECIDED (Document 3: "to be decided", T8 typing). 0.5 is a placeholder so the code can run. */ \
  TUNE(float,    THUMB_TUCK_FRAC, 0.50f, H_UND("T8, typing; 0.5 is a placeholder")) \
  TUNE(uint32_t, THUMB_SETTLE_MS, 300, H_GU("the thumb rig tests")) \
  TUNE(float,    HALL_ON_MV, 1000, H_GU("U21")) \
  TUNE(float,    HALL_OFF_MV, 2000, H_GU("U21")) \
  /* ---- Motors and encoders ---- */ \
  FIXD(uint32_t, PWM_FREQ_HZ, 20000, H_FIX("study 06")) \
  FIXD(uint32_t, PWM_BITS, 10, H_FIX("bench_stage1")) \
  CAPD(float,    VCAP_FREE_V, 6.0f, 7.4f, H_ST("T5, question Q11")) \
  CAPD(float,    VCAP_FORCE_V, 6.0f, 6.0f, H_FIX("study 07")) \
  TUNE(float,    DUTY_MIN_MOVE, 0.18f, H_ST("T5")) \
  TUNE(float,    DUTY_SLEW_PER_TICK, 0.08f, H_GU("T5")) \
  TUNE(float,    R_WINDING_OHM, 9.0f, H_MS("T2")) \
  TUNE(float,    STALL_CURRENT_A, 0.67f, H_MS("T2")) \
  TUNE(float,    SPEED_PER_VOLT, 1280, H_MS("T2")) \
  TUNE(float,    STALL_TORQUE_KGCM, DEF_STALL_TORQUE_KGCM, H_MS("T2 (the listing's figure until then)")) \
  FIXD(float,    TRAVEL_MM, 25.5f, H_DRV("params TENDON_TRAVEL")) \
  FIXD(float,    THUMB_TRAVEL_MM, 17.7f, H_DRV("D-031: 7.9 + 9.8")) \
  TUNE(uint32_t, OPEN_MARGIN_COUNTS, 30, H_ST("bring-up B8")) \
  TUNE(uint32_t, CLOSE_MARGIN_COUNTS, 50, H_GU("T5")) \
  TUNE(float,    APPROACH_ZONE_FRAC, 0.05f, H_GU("T5")) \
  FIXD(float,    STALL_SPEED_CPS, 30, H_FIX("bench_stage1")) \
  CAPD(uint32_t, STALL_MS, 300, 300, H_FIX("study 07: stall found within 0.3 s")) \
  FIXD(float,    STALL_DUTY_MIN, 0.15f, H_FIX("bench_stage1")) \
  CAPD(float,    GEAR_TORQUE_LIMIT_KGCM, 1.5f, 1.5f, H_FIX("D-012")) \
  /* ---- Homing ---- */ \
  CAPD(float,    HOME_VOLT_V, 2.0f, 3.0f, H_FIX("study 07: gentle stall")) \
  TUNE(float,    HOME_OPEN_VOLT_V, 3.0f, H_GU("T5")) \
  TUNE(float,    POSE_VOLT_V, 3.0f, H_GU("T7")) \
  FIXD(uint32_t, HOME_TIMEOUT_MS, 8000, H_FIX("bench_stage1")) \
  TUNE(float,    HOME_MIN_FRACTION, 0.5f, H_GU("bring-up B8")) \
  TUNE(uint32_t, HOME_REPEAT_COUNTS, 30, H_ST("bring-up B8"))                /* a pass mark for B8, not used by the code */ \
  TUNE(uint32_t, HOME_CLEAR_TIMEOUT_S, 10, H_GU("bring-up B8")) \
  FIXD(float,    COUPLER_MARGIN_MM, 4.5f, H_DRV("params COUPLER_MARGIN, D-032")) \
  FIXD(float,    OPEN_STOP_MM, 0.5f, H_FIX("cad/forearm_wrist_v1")) \
  FIXD(float,    BRAID_STRETCH_MM, 0.8f, H_MS("U17, T5 and K1; edit here and CREEP_LIMIT_MM when measured")) \
  FIXD(float,    CREEP_LIMIT_MM, 3.2f, H_DRV("D-032: 4.5 - 0.8 - 0.5")) \
  TUNE(float,    CREEP_WARN_MM, 2.5f, H_GU("K1, T5")) \
  /* ---- Contact detection ---- */ \
  TUNE(float,    CONTACT_FSR_ON_N, 0.25f, H_ST("T5")) \
  TUNE(float,    CONTACT_FSR_OFF_N, 0.15f, H_ST("T5")) \
  TUNE(float,    CONTACT_CURRENT_MARGIN_A, 0.12f, H_ST("T5")) \
  TUNE(uint32_t, CONTACT_CURRENT_MS, 20, H_GU("T5")) \
  FIXD(float,    CONTACT_SPEED_FRAC, 0.30f, H_FIX("study 07")) \
  FIXD(uint32_t, CONTACT_SPEED_MS, 50, H_FIX("study 07")) \
  TUNE(uint32_t, CONTACT_BLANK_MS, 150, H_GU("T5")) \
  /* FSR_RAW_CONTACT_MV is UNMEASURED (Document 3: "to be measured", B5/T5). 1500 mV is a deliberately high placeholder: */ \
  /* an uncalibrated pad then reports contact only for a firm press, and the motor layers cover the rest. */ \
  TUNE(float,    FSR_RAW_CONTACT_MV, 1500, H_MS("T5 pad calibration; 1500 is a placeholder")) \
  /* ---- Grip force and holding ---- */ \
  CAPD(float,    GRIP_I_GENERAL_A, 0.36f, 0.40f, H_ST("T2 and T7")) \
  CAPD(float,    GRIP_I_FINE_A, 0.18f, 0.40f, H_ST("T2 and T5")) \
  TUNE(float,    GRIP_BOOST_S, 2.5f, H_ST("T3 and T11")) \
  TUNE(float,    BOOST_REARM_S, 3, H_GU("T11")) \
  CAPD(float,    HOLD_I_GENERAL_A, 0.17f, 0.17f, H_ST("T3 and T11")) \
  CAPD(float,    HOLD_I_FINE_A, 0.12f, 0.17f, H_GU("T3 and T7")) \
  CAPD(float,    FORCE_LIMIT_GENERAL_N, 6, 6, H_ST("T7")) \
  CAPD(float,    FORCE_LIMIT_FINE_N, 2, 2, H_ST("T5 and T8")) \
  TUNE(float,    FINE_KP, 0.05f, H_GU("T5")) \
  TUNE(float,    FINE_KI, 0.10f, H_GU("T5")) \
  FIXD(float,    T3_CREEP_PASS_MM, 0.5f, H_FIX("study 09, T3")) \
  TUNE(float,    SLIP_MM, 0.4f, H_ST("T3 and T7")) \
  TUNE(float,    SLIP_STEP_A, 0.03f, H_GU("T7")) \
  TUNE(uint32_t, RETIGHTEN_MS, 200, H_GU("T7")) \
  CAPD(float,    I_TOTAL_MAX_A, 4.5f, 4.5f, H_FIX("study 06 power budget")) \
  CAPD(float,    I_TOTAL_HARD_A, 5.5f, 5.5f, H_FIX("fuse 7.5 A")) \
  TUNE(uint32_t, I_TOTAL_HARD_MS, 20, H_GU("T10")) \
  /* ---- Battery, temperature, power ---- */ \
  FIXD(float,    BATT_WARN_V, 6.8f, H_FIX("study 07")) \
  FLOR(float,    BATT_CUT_V, 6.4f, 6.4f, H_FIX("study 07")) \
  TUNE(float,    BATT_START_MARGIN_V, 0.1f, H_GU("B13")) \
  FLOR(float,    BATT_COLLAPSE_V, 5.9f, 5.9f, H_FIX("study 07")) \
  FIXD(float,    BATT_COLLAPSE_S, 2, H_FIX("study 07")) \
  FIXD(float,    BATT_AVG_S, 2, H_FIX("study 07")) \
  TUNE(float,    REST_S, 1, H_GU("T10")) \
  FIXD(float,    RELEASE_GRACE_S, 60, H_FIX("study 07")) \
  FIXD(float,    LOW_BATT_BUZZ_S, 5, H_FIX("study 07")) \
  TUNE(uint32_t, RELEASE_OPEN_TIMEOUT_MS, 3000, H_GU("T13")) \
  CAPD(float,    TEMP_MOTOR_LIMIT_C, 45, 55, H_ST("T11")) \
  TUNE(float,    TEMP_MOTOR_FAULT_OVER_C, 10, H_GU("T11")) \
  CAPD(float,    TEMP_BATT_CUT_C, 55, 55, H_FIX("study 06")) \
  FIXD(float,    IDLE_TIMEOUT_MIN, 15, H_FIX("study 07")) \
  TUNE(uint32_t, OFF_PULSE_MS, 100, H_GU("bring-up B1")) \
  FIXD(float,    RAIL_TOL, 0.05f, H_FIX("study 09, T10")) \
  TUNE(float,    IDLE_CURRENT_MAX_A, 0.05f, H_GU("B1")) \
  TUNE(uint32_t, ENC_NOISE_COUNTS, 2, H_GU("B2")) \
  FIXD(uint32_t, INA_ADDR, 0x40, H_FIX("bench_stage1")) \
  FIXD(float,    SHUNT_OHM, 0.1f, H_FIX("bench_stage1")) \
  TUNE(uint32_t, INA_AVG, 4, H_GU("T10")) \
  FIXD(float,    BATT_DIV, 27.0f / 127.0f, H_FIX("study 06 power tree")) \
  FIXD(float,    THERM_BETA, 3950, H_MS("T0"))                              /* assumed until the thermistors are checked */ \
  FIXD(float,    THERM_R0_OHM, 10000, H_FIX("study 06")) \
  FIXD(float,    THERM_PULLUP_OHM, 10000, H_FIX("study 06")) \
  /* ---- Haptics and LED ---- */ \
  FIXD(uint32_t, VIB_PWM_HZ, 20000, H_FIX("study 06")) \
  CAPD(float,    VIB_DUTY_MAX, 0.60f, 0.60f, H_FIX("study 05: the 1027 coin motor is rated 3 V")) \
  TUNE(uint32_t, VIB_CLICK_MS, 40, H_GU("bring-up B5")) \
  TUNE(uint32_t, VIB_MIN_GAP_MS, 150, H_ST("bring-up B5")) \
  FIXD(float,    VIB_RATE_MIN_HZ, 2, H_FIX("study 07")) \
  FIXD(float,    VIB_RATE_MAX_HZ, 10, H_FIX("study 07")) \
  FIXD(uint32_t, VIB_BLANK_EXTRA_MS, 30, H_FIX("study 05")) \
  TUNE(bool,     LED_ACTIVE_LOW, false, H_UND("when the LED part is bought; false = active high is a placeholder")) \
  TUNE(uint32_t, LED_SLOW_MS, 1000, H_GU("bring-up B5")) \
  TUNE(uint32_t, LED_FAST_MS, 250, H_GU("bring-up B5")) \
  TUNE(uint32_t, LED_HEARTBEAT_MS, 5000, H_GU("bring-up B5")) \
  /* ---- Multiplexer and sensors ---- */ \
  TUNE(uint32_t, MUX_SETTLE_US, 20, H_GU("bring-up B3")) \
  FIXD(uint32_t, MUX_DISCARD, 1, H_FIX("study 05")) \
  TUNE(uint32_t, MUX_AVG, 4, H_GU("bring-up B3")) \
  /* ---- Logging and commands ---- */ \
  TUNE(uint32_t, LOG_HZ, 50, H_ST("bring-up B6"))                              /* 0 = fast log off */ \
  TUNE(uint32_t, LOG_SLOW_PERIOD_S, 1, H_ST("bring-up B6")) \
  FIXD(uint32_t, SERIAL_BAUD, 115200, H_FIX("bench_stage1")) \
  TUNE(uint32_t, ARM_TIMEOUT_S, 60, H_ST("bring-up B6")) \
  /* ---- Added by the firmware (Document 3 does not list them; see the README) ---- */ \
  CAPD(uint32_t, BENCH_STALL_MS, 3000, 3000, H_ADD("longest stall the bench commands t2 and t3 allow, as the bench firmware's `guard`")) \
  CAPD(float,    BENCH_DUTY_MAX, 0.6f, 0.6f, H_ADD("highest duty the bench commands t2 and t3 accept (the gears' design load, study 01)"))

// ---- declarations: plain global variables with the Document 3 names ----
#define CFG_DECL_FIXD(T, N, V, H)      extern const T N;
#define CFG_DECL_TUNE(T, N, V, H)      extern T N;
#define CFG_DECL_CAPD(T, N, V, L, H)   extern T N;
#define CFG_DECL_FLOR(T, N, V, L, H)   extern T N;
CONFIG_ROWS(CFG_DECL_FIXD, CFG_DECL_TUNE, CFG_DECL_CAPD, CFG_DECL_FLOR)

// HOLD_MODE: hold with current (DUTY) or with the brake (BRAKE). UNDECIDED until T3 (bring-up B9).
enum HoldMode : uint8_t { HOLD_DUTY = 0, HOLD_BRAKE = 1 };
extern HoldMode HOLD_MODE;

// Not numbers in the table:
constexpr const char* BLE_NAME = "OdinHand";
constexpr uint8_t HOME_ORDER[N_DIGITS] = {0, 1, 2, 3, 4};   // UNDECIDED: thumb first, while the fingers are open (CAD check pending)
constexpr uint8_t MUX_USED[] = {0, 1, 2, 3, 4, 10, 11, 12, 13, 14, 15};   // channels the scan reads (5, 6 added if EMG_THUMB_CH_ENABLED)

// ---- reading and changing constants by name (the `get`, `set`, `save`, `defaults` commands) ----
enum TunableKind : uint8_t { K_FIXED = 0, K_TUNE = 1, K_MAX = 2, K_MIN = 3 };
struct Tunable {
  const char* name;
  char type;            // 'f' float, 'u' uint32, 'b' bool, 'h' hold mode
  void* ptr;
  TunableKind kind;
  float limit;          // ceiling (K_MAX) or floor (K_MIN)
  float defv;           // starting value
  const char* how;      // how it is set (names the test)
};
extern const Tunable TUNABLES[];
extern const int N_TUNABLES;

const Tunable* tunable_find(const char* name);
float tunable_value(const Tunable* t);
// Returns nullptr on success, else a short reason. `value` is text so booleans and HOLD_MODE can be words.
const char* tunable_set(const Tunable* t, const char* value);
void tunable_defaults();                                // restore every starting value
size_t tunable_describe(const Tunable* t, char* out, size_t n);

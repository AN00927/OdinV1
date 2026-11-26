// types.h - names and types (Document 3, section 2): the word lists (enums) and bundles of data (structs).
#pragma once
#include <Arduino.h>
#include "config.h"

enum Digit       : uint8_t { THUMB = 0, INDEX = 1, MIDDLE = 2, RING = 3, LITTLE = 4 };
enum HandState   : uint8_t { BOOT, SELF_TEST, CALIBRATE, HOMING, RUN, FAULT, SHUTTING_DOWN };
enum Mode        : uint8_t { GENERAL, FINE };
enum Pattern     : uint8_t { PINCH, TRIPOD, KEY, POINT };          // PATTERN_ORDER, as listed
constexpr int PATTERN_COUNT = 4;
enum ThumbPos    : uint8_t { OPPOSED, LATERAL };
enum DigitState  : uint8_t { D_FREE, D_GRIP, D_HOLD, D_POSE, D_HOMING, D_DISABLED };
enum RoleKind    : uint8_t { FOLLOW, FOLLOW_LATE, POSE };           // how a digit treats the muscle command
enum SwitchEvent : uint8_t { NONE, TAP, HOLD };
enum Fault : uint8_t {
  F_NONE,
  F_SELFTEST_BATT, F_SELFTEST_INA, F_SELFTEST_RAIL, F_SELFTEST_THERMISTOR,
  F_SELFTEST_EMG, F_SELFTEST_ENCODER,
  F_EMG_WEAK, F_HOME_NO_MOVE, F_HOME_BLOCKED,
  F_CREEP, F_STALL,                                                 // digit faults: only that digit is disabled
  F_TOTAL_CURRENT, F_BATT_COLLAPSE, F_BATT_HOT, F_MOTOR_HOT
};
const char* fault_name(Fault f);

struct Sensors {                  // one snapshot, made by the sensing task every SENSE_PERIOD_MS
  float emg_mV[2];
  float emg_extra_mV[2];          // optional thumb muscle channels (mux 5, 6); read only if EMG_THUMB_CH_ENABLED
  float pad_mV[N_DIGITS];
  float batt_mux_mV, temp_batt_mV, rail_3v3_mV, rail_5v_mV, temp_motor_mV, hall_mV;
  bool  switch_down;
  uint32_t stamp_ms;
};

struct EmgSite {                  // one per muscle site (0 = flexor, 1 = extensor)
  float rest_mV, contr_mV;
  bool  ok, active;
  float effort;                   // 0..1
  float crosstalk;                // other site's level during this site's calibration contraction (logged only)
};

struct Contact {                  // one per digit
  bool pad, stopped;              // pad = touching; stopped = found a stop
  uint32_t cur_ms, slow_ms;
};

struct FsrCal {                   // fingertip pad calibration: pairs of (pad mV, newtons), sorted by mV
  uint8_t n;
  float mV[FSR_CAL_POINTS];
  float N[FSR_CAL_POINTS];
};

struct DigitData {                // one per digit
  DigitState state;
  int32_t count, count_open, count_closed;
  float travel_counts;
  float speed_cps, duty_applied;
  uint32_t move_start_ms;
  float R_winding, speed_per_volt, torque_per_amp, I_free;   // motor model: R_winding starts at R_WINDING_OHM; T2 measures them; I_free at homing
  int32_t hold_target;
  float hold_I;
  uint32_t grip_start_ms, boost_blocked_until_ms;
  bool slip_reported;
  float integral;
  Contact contact;
  float creep_mm;
  // ---- additions (implementation detail, not in Document 3's struct) ----
  bool homed;                     // count_open / count_closed are valid
  float gear_ratio, spool_r_mm;   // per-digit drive (T2 / `digitcal`)
  float gear_I_cap;               // grip current cap from GEAR_TORQUE_LIMIT_KGCM / torque_per_amp (check_limits_against_gears)
  float last_grip_I;              // the last grip current, used by enter_hold
  uint32_t stopped_ms;            // stall rule: how long driven but not moving
  uint32_t stall_t[2];            // times of the last two stalls (two within 10 s = F_STALL)
  uint8_t bench;                  // 0 = control loop owns the digit; 1 = bench `d` duty; 2 = bench `goto`; 3 = a blocking test (t2, t3, t5)
  float bench_value;              // the duty (bench 1) or the fraction (bench 2)
  uint32_t retighten_until;       // HOLD_MODE = BRAKE: a re-tighten pulse is running until this time (0 = none)
  int32_t  retighten_target;      // ... and stops when the count is back at this value
};

struct Role {                     // what a digit does in the current mode and pattern
  RoleKind kind;
  float scale;                    // scales the muscle command
  float pose_frac;
};

struct Saved {                    // kept in flash (NVS) across power cycles
  uint32_t magic, version;
  bool  cal_valid;
  float emg_rest[2], emg_contr[2];                 // emg_cal
  float creep_mm[N_DIGITS];
  bool  parked_ok[N_DIGITS];
  FsrCal fsr[N_DIGITS];
  float travel_counts[N_DIGITS];                   // 0 = not measured: use the calculated number
  float gear_ratio[N_DIGITS];                      // 0 = use the starting value
  float spool_r_mm[N_DIGITS];
  float R_winding[N_DIGITS];
  float speed_per_volt[N_DIGITS];
  float torque_per_amp[N_DIGITS];
  int8_t enc_sign[N_DIGITS];                       // +1 or -1 so that a positive duty gives a rising count (B2); 0 = +1
  uint32_t check;                                  // hash of the bytes above, so a half-written record is ignored
};

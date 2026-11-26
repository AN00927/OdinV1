#include "state.h"

HandState hand_state = BOOT;
Fault     fault_code = F_NONE;
Mode      mode = GENERAL;
Pattern   pattern = PINCH;
ThumbPos  thumb_pos = OPPOSED;
DigitData digit[N_DIGITS];
Role      roles[N_DIGITS];
Saved     saved;
EmgSite   emg_site[2];
Sensors   snap;
bool      warn_low = false;
bool      power_down_pending = false;
bool      cocontracting = false;
float     last_cmd = 0;
uint32_t  idle_since = 0;
uint32_t  loop_max_us = 0, loop_overruns = 0;
uint8_t   reset_reason = 0;

const char* fault_name(Fault f) {
  switch (f) {
    case F_NONE: return "F_NONE";
    case F_SELFTEST_BATT: return "F_SELFTEST_BATT";
    case F_SELFTEST_INA: return "F_SELFTEST_INA";
    case F_SELFTEST_RAIL: return "F_SELFTEST_RAIL";
    case F_SELFTEST_THERMISTOR: return "F_SELFTEST_THERMISTOR";
    case F_SELFTEST_EMG: return "F_SELFTEST_EMG";
    case F_SELFTEST_ENCODER: return "F_SELFTEST_ENCODER";
    case F_EMG_WEAK: return "F_EMG_WEAK";
    case F_HOME_NO_MOVE: return "F_HOME_NO_MOVE";
    case F_HOME_BLOCKED: return "F_HOME_BLOCKED";
    case F_CREEP: return "F_CREEP";
    case F_STALL: return "F_STALL";
    case F_TOTAL_CURRENT: return "F_TOTAL_CURRENT";
    case F_BATT_COLLAPSE: return "F_BATT_COLLAPSE";
    case F_BATT_HOT: return "F_BATT_HOT";
    case F_MOTOR_HOT: return "F_MOTOR_HOT";
  }
  return "F_?";
}

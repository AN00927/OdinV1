// homing.cpp - Document 3, section 5.5 (Homing).
//
// CREEP_LIMIT_MM = COUPLER_MARGIN_MM - BRAID_STRETCH_MM - OPEN_STOP_MM   (4.5 - 0.8 - 0.5 = 3.2 mm, D-032)
// Bring-up B8: the open count must repeat within HOME_REPEAT_COUNTS over 20 power cycles.
#include "homing.h"
#include "state.h"
#include "config.h"
#include "motors.h"
#include "contact.h"
#include "force.h"
#include "safety.h"
#include "storage.h"
#include "logging.h"
#include "main.h"
#include "commands.h"
#include <math.h>

static bool homing_aborted() {                       // the bench `stop` during a bench-started homing, or a fault
  return bench_abort() || hand_state == FAULT || hand_state == SHUTTING_DOWN;
}

static bool wait_hand_clear() {                      // 0. nothing may be touching the hand
  uint32_t t0 = millis();
  for (;;) {
    bool touching = false;
    for (int d = 0; d < N_DIGITS; d++) if (pad_touching_now(d)) touching = true;
    if (!touching) return true;
    if (millis() - t0 > HOME_CLEAR_TIMEOUT_S * 1000UL) return false;
    run_pass();
  }
}

bool move_to_count(int d, int32_t target, float volts, float* mean_abs_I) {
  DigitData& s = digit[d];
  uint32_t t0 = millis();
  // The move may take at most 3 x the time the travel needs at this voltage (plus a little start-up allowance).
  float free_cps = s.speed_per_volt * volts;
  uint32_t max_ms = 500 + (uint32_t)(3000.0f * s.travel_counts / (free_cps > 50.0f ? free_cps : 50.0f));
  float sum = 0; int n = 0;
  bool ok = false;
  for (;;) {
    run_pass();
    if (homing_aborted()) break;
    float err = (float)(target - s.count);
    if (fabsf(err) <= (float)OPEN_MARGIN_COUNTS) { ok = true; break; }
    float z = fabsf(err) / (APPROACH_ZONE_FRAC * s.travel_counts);
    float v = volts * (z < 0.3f ? 0.3f : (z > 1 ? 1 : z));
    motor_apply(d, (err > 0 ? 1.0f : -1.0f) * v / battery_V_safe());
    if (mean_abs_I && millis() - t0 > CONTACT_BLANK_MS) {          // modelled current on the way (formula in contact_update)
      float i = (s.duty_applied * battery_V() - s.speed_cps / s.speed_per_volt) / s.R_winding;
      sum += fabsf(i); n++;
    }
    if (stall_rule(d) || millis() - t0 > max_ms) break;
  }
  motor_brake(d);
  if (mean_abs_I) *mean_abs_I = n ? sum / (float)n : 0.0f;
  return ok;
}

bool home_digit(int d) {
  DigitData& s = digit[d];
  s.state = D_HOMING; s.contact.pad = false; s.contact.stopped = false; s.stopped_ms = 0;
  if (!wait_hand_clear()) return raise_fault(F_HOME_BLOCKED);
  bool parked = saved.parked_ok[d];                  // was this digit left parked at open at the last shut-down?
  if (parked) { saved.parked_ok[d] = false; storage_save(); }   // rewritten at the next clean power-down (saved now, so a power cut cannot leave it set)
  int32_t start = s.count;

  // 1. close slowly until the stop
  uint32_t t0 = millis(), still_ms = 0;
  for (;;) {
    run_pass();
    if (homing_aborted()) { motor_brake(d); s.state = D_HOLD; return false; }
    motor_apply(d, +HOME_VOLT_V / battery_V_safe()); // called every pass so the duty slews up to the homing voltage
    uint32_t el = millis() - t0;
    if (el > CONTACT_BLANK_MS) {
      still_ms = fabsf(s.speed_cps) < STALL_SPEED_CPS ? still_ms + CONTROL_PERIOD_MS : 0;
      if (still_ms >= STALL_MS) break;
    }
    if (el > HOME_TIMEOUT_MS) break;
  }
  motor_brake(d);
  int32_t closed = s.count, moved = closed - start;
  if (abs(moved) < 20) return raise_fault(F_HOME_NO_MOVE);        // broken tendon, encoder or motor wiring
  if (parked && (float)moved < HOME_MIN_FRACTION * s.travel_counts) return raise_fault(F_HOME_BLOCKED);

  // 2. set the end points
  s.count_closed = closed;
  s.count_open = closed - (int32_t)s.travel_counts;
  s.homed = true;

  // 3. creep: only measurable when the digit started parked at the open position
  bool creep_fail = false;
  if (parked) {
    // a parked digit rests OPEN_MARGIN_COUNTS on the closing side of its open count
    s.creep_mm = saved.creep_mm[d] + ((float)moved + (float)OPEN_MARGIN_COUNTS - s.travel_counts) * mm_per_count(d);
    saved.creep_mm[d] = s.creep_mm;
    storage_save();                                  // the creep record must survive a power cut
    if (s.creep_mm > CREEP_LIMIT_MM) creep_fail = true;           // the spare coupler travel is used up
    else if (s.creep_mm > CREEP_WARN_MM) log_warn("tendon creep", d, s.creep_mm);
  } else s.creep_mm = saved.creep_mm[d];             // not measurable this time: show the record

  // 4. open slowly to the open count; learn the free-motion current on the way
  float mean_I = 0;
  move_to_count(d, s.count_open + (int32_t)OPEN_MARGIN_COUNTS, HOME_OPEN_VOLT_V, &mean_I);
  s.I_free = mean_I;
  s.state = D_HOMING;
  check_motor_model(d);
  enter_hold(d);
  if (creep_fail) raise_digit_fault(F_CREEP, d);     // the digit is parked open and disabled: renew its tendon
  return true;
}

bool home_all() {
  for (int i = 0; i < N_DIGITS; i++) {               // thumb first, while the fingers are open
    int d = HOME_ORDER[i];
    if (!home_digit(d)) return false;                // a hand fault was raised
  }
  return true;
}

void new_tendon(int d) {                             // command `newtendon`, after a tendon was renewed
  // The operator confirms the coupler sits at the open stop (0.5 mm on the collar's scale).
  saved.creep_mm[d] = 0; saved.parked_ok[d] = true; digit[d].creep_mm = 0;
  // Document 3 sets the digit to D_FREE here. A new tendon changes the open count, so a disabled digit stays
  // disabled until `home d` has measured it again (the fault table says: newtendon, then home).
  storage_save();
}

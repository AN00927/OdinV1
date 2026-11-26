// contact.cpp - Document 3, section 5.6 (Contact detection).
// A digit "is in contact" when ANY layer says so. Layer 1 is the fingertip pad. Layers 2 and 3 watch the motor
// and use the same measurements (duty, battery voltage, encoder speed), so they are not independent of each
// other. The pad and the INA226 total are the independent evidence.
#include "contact.h"
#include "state.h"
#include "config.h"
#include "motors.h"
#include "haptics.h"
#include "logging.h"
#include <math.h>

bool pad_calibrated(int d) { return saved.fsr[d].n >= 2; }   // (Document 3 does not say how many points: 2 is the least that makes a line)

// Linear interpolation through the table, with an implicit (0 mV, 0 N) point (an unpressed pad reads about 0 mV
// with the 10 k to ground), and straight-line extension above the last point.
float pad_force_N(int d) {
  if (!pad_calibrated(d)) return NAN;                // NOT_CALIBRATED: contact then uses FSR_RAW_CONTACT_MV
  const FsrCal& t = saved.fsr[d];
  float mV = snap.pad_mV[d];
  if (mV <= 0) return 0;
  float pm = 0, pn = 0;
  for (int i = 0; i < t.n; i++) {
    if (mV <= t.mV[i]) {
      float span = t.mV[i] - pm;
      return span > 0 ? pn + (t.N[i] - pn) * (mV - pm) / span : t.N[i];
    }
    pm = t.mV[i]; pn = t.N[i];
  }
  float pm2 = t.n >= 2 ? t.mV[t.n - 2] : 0, pn2 = t.n >= 2 ? t.N[t.n - 2] : 0;
  float span = pm - pm2;
  float f = span > 0 ? pn + (pn - pn2) * (mV - pm) / span : pn;
  return f < 0 ? 0 : f;
}

bool fsr_add_point(int d, float newtons) {
  FsrCal& t = saved.fsr[d];
  float mV = snap.pad_mV[d];
  for (int i = 0; i < t.n; i++)                      // same pad level again: replace
    if (fabsf(t.mV[i] - mV) < 1.0f) { t.N[i] = newtons; return true; }
  if (t.n >= FSR_CAL_POINTS) return false;
  int i = t.n++;
  while (i > 0 && t.mV[i - 1] > mV) { t.mV[i] = t.mV[i - 1]; t.N[i] = t.N[i - 1]; i--; }   // keep sorted by mV
  t.mV[i] = mV; t.N[i] = newtons;
  return true;
}
void fsr_clear(int d) { saved.fsr[d].n = 0; }

bool pad_touching_now(int d) {
  return pad_calibrated(d) ? pad_force_N(d) >= CONTACT_FSR_ON_N : snap.pad_mV[d] >= FSR_RAW_CONTACT_MV;
}

void contact_update(int d) {
  DigitData& s = digit[d];
  Contact& c = s.contact;
  // layer 1: the fingertip pad, with hysteresis
  bool touching = pad_touching_now(d);
  bool released = pad_calibrated(d) ? pad_force_N(d) <= CONTACT_FSR_OFF_N
                                    : snap.pad_mV[d] < FSR_RAW_CONTACT_MV * (CONTACT_FSR_OFF_N / CONTACT_FSR_ON_N);
  if (!c.pad && touching) { c.pad = true; haptic_click(d); }
  else if (c.pad && released) c.pad = false;
  // layers 2 and 3: only while this digit is driven closed in free motion, after the start-up blanking
  bool closing = s.state == D_FREE && s.duty_applied > 0 && (millis() - s.move_start_ms) > CONTACT_BLANK_MS;
  if (closing) {
    float v = s.duty_applied * battery_V();
    float i_est = (v - s.speed_cps / s.speed_per_volt) / s.R_winding;       // modelled motor current
    float expected = s.speed_per_volt * v;                                  // the speed it should have
    bool cur_hit = (i_est - s.I_free) > CONTACT_CURRENT_MARGIN_A;
    bool slow_hit = expected > 3 * STALL_SPEED_CPS && s.speed_cps < CONTACT_SPEED_FRAC * expected;
    c.cur_ms = cur_hit ? c.cur_ms + CONTROL_PERIOD_MS : 0;
    c.slow_ms = slow_hit ? c.slow_ms + CONTROL_PERIOD_MS : 0;
    if (c.cur_ms >= CONTACT_CURRENT_MS || c.slow_ms >= CONTACT_SPEED_MS) c.stopped = true;
  } else { c.cur_ms = 0; c.slow_ms = 0; }
  // c.stopped stays set until the digit is released (digit_control clears it)
}

bool in_contact(int d) { return digit[d].contact.pad || digit[d].contact.stopped; }

void check_motor_model(int d) {                      // runs in the homing opening move, when one motor runs alone
  const DigitData& s = digit[d];
  float model = fabsf((s.duty_applied * battery_V() - s.speed_cps / s.speed_per_volt) / s.R_winding);
  if (fabsf(total_current_A - model) > 0.30f * fmaxf(model, 0.05f)) log_warn("motor model off (re-measure in T2)", d);
}

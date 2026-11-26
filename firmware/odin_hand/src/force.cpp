// force.cpp - Document 3, section 5.7 (Force, holding and release).
#include "force.h"
#include "state.h"
#include "config.h"
#include "motors.h"
#include "contact.h"
#include "sensors.h"
#include "haptics.h"
#include <math.h>

float hold_limit(int d) {
  float h = (mode == FINE) ? HOLD_I_FINE_A : HOLD_I_GENERAL_A;
  return h < digit[d].gear_I_cap ? h : digit[d].gear_I_cap;
}
float force_limit() { return (mode == FINE) ? FORCE_LIMIT_FINE_N : FORCE_LIMIT_GENERAL_N; }
float slip_counts(int d) { return SLIP_MM / mm_per_count(d); }
bool  motor_area_hot() { float t = temp_motor_C(); return !isnan(t) && t >= TEMP_MOTOR_LIMIT_C; }

float free_duty(int d, float effort, float fraction_left) {
  float vb = battery_V_safe();
  float v = fmaxf(VCAP_FREE_V * effort, DUTY_MIN_MOVE * vb);
  float z = fraction_left / APPROACH_ZONE_FRAC;
  v *= z < 0.3f ? 0.3f : (z > 1 ? 1 : z);
  (void)d;
  return v / vb;
}

bool move_step(int d, float frac) {                    // one pass of a bounded move to a fraction of travel; true = arrived
  DigitData& s = digit[d];
  float err = (float)(count_at(d, frac) - s.count);
  if (fabsf(err) <= (float)OPEN_MARGIN_COUNTS) { motor_brake(d); return true; }
  float z = fabsf(err) / (APPROACH_ZONE_FRAC * s.travel_counts);
  float v = POSE_VOLT_V * (z < 0.3f ? 0.3f : (z > 1 ? 1 : z));
  motor_apply(d, (err > 0 ? 1.0f : -1.0f) * v / battery_V_safe());
  return false;
}

void enter_hold(int d) {
  DigitData& s = digit[d];
  s.state = D_HOLD; s.hold_target = s.count;
  float h = hold_limit(d);
  s.hold_I = s.last_grip_I < h ? s.last_grip_I : h;    // min(the last grip current, hold_limit())
  s.slip_reported = false; s.retighten_until = 0;
  motor_brake(d);
}

void digit_control(int d, Cmd cmd) {
  DigitData& s = digit[d];
  uint32_t now = millis();
  float pos = position_fraction(d);
  if (s.state == D_DISABLED) { motor_coast(d); return; }
  // a digit that was posed and is now steered first goes back to open
  if (!cmd.pose && s.state == D_POSE) {
    if (move_step(d, 0.0f)) s.state = D_FREE;
    return;
  }
  if (cmd.pose && s.state != D_POSE) { s.state = D_POSE; s.contact.stopped = false; }
  float c = cmd.v;
  switch (s.state) {

    case D_FREE:                                       // moving freely, or releasing
      if (c == 0) { enter_hold(d); return; }
      if (c > 0) {
        if (in_contact(d)) { s.state = D_GRIP; s.grip_start_ms = now; s.integral = 0; return; }
        if (pos >= 1.0f - (float)CLOSE_MARGIN_COUNTS / s.travel_counts) { motor_brake(d); return; }
        if (s.duty_applied <= 0) s.move_start_ms = now;
        motor_apply(d, +free_duty(d, c, 1.0f - pos));
      } else {                                         // release: open at a speed that follows the command
        s.contact.stopped = false;
        if (pos <= (float)OPEN_MARGIN_COUNTS / s.travel_counts) { enter_hold(d); return; }
        motor_apply(d, -free_duty(d, -c, pos));
      }
      stall_rule(d);
      break;

    case D_GRIP: {                                     // touching something: the muscles set the force
      s.stopped_ms = 0;                                // the stall rule does not apply while gripping
      if (c < 0) { s.contact.stopped = false; s.state = D_FREE; return; }          // release
      if (c == 0) { enter_hold(d); return; }
      float i_max = (mode == FINE) ? GRIP_I_FINE_A : GRIP_I_GENERAL_A;
      if (i_max > s.gear_I_cap) i_max = s.gear_I_cap;  // the gearbox limit (check_limits_against_gears)
      bool boost = (now - s.grip_start_ms) <= (uint32_t)(GRIP_BOOST_S * 1000) && (int32_t)(now - s.boost_blocked_until_ms) >= 0;
      if (!boost) {
        uint32_t until = s.grip_start_ms + (uint32_t)((GRIP_BOOST_S + BOOST_REARM_S) * 1000);
        if ((int32_t)(until - s.boost_blocked_until_ms) > 0) s.boost_blocked_until_ms = until;
      }
      if (!boost || motor_area_hot()) i_max = fminf(i_max, hold_limit(d));
      float vb = battery_V_safe();
      float duty;
      if (mode == FINE && pad_calibrated(d)) {
        float err = c * FORCE_LIMIT_FINE_N - pad_force_N(d);                       // Fine: loop on the pad force
        s.integral += err * (float)CONTROL_PERIOD_MS / 1000.0f;
        s.integral = s.integral < -2 ? -2 : (s.integral > 2 ? 2 : s.integral);
        duty = FINE_KP * err + FINE_KI * s.integral;
        float hi = i_max * s.R_winding / vb;
        duty = duty < 0 ? 0 : (duty > hi ? hi : duty);
      } else {                                         // General: force from duty, I = duty * V / R
        duty = (c * i_max) * s.R_winding / vb;
      }
      s.last_grip_I = duty * vb / s.R_winding;
      if (pad_calibrated(d) && pad_force_N(d) > force_limit()) duty = 0.9f * s.duty_applied;   // over the force limit: ease off
      motor_apply(d, duty);
      s.hold_target = s.count;
      break;
    }

    case D_HOLD:                                       // steady: the user relaxed
      s.stopped_ms = 0;
      if (c < 0) { s.contact.stopped = false; s.state = D_FREE; return; }
      if (c > 0) {
        s.state = in_contact(d) ? D_GRIP : D_FREE;
        s.grip_start_ms = now; s.integral = 0; return;
      }
      if (in_contact(d)) {
        float vb = battery_V_safe();
        if (s.retighten_until != 0) {                  // BRAKE mode: a re-tighten pulse is running (non-blocking)
          if ((int32_t)(s.retighten_until - now) > 0 && s.count < s.retighten_target) {
            motor_apply(d, +hold_limit(d) * s.R_winding / vb);
            return;
          }
          s.retighten_until = 0; s.hold_target = s.count; motor_brake(d);
          return;
        }
        if (HOLD_MODE == HOLD_DUTY) motor_apply(d, +s.hold_I * s.R_winding / vb);
        else motor_brake(d);
        float slip = (float)(s.hold_target - s.count);                             // positive = opened = slipping
        if (slip >= slip_counts(d)) {
          if (!s.slip_reported) { buzz(BZ_SLIP); s.slip_reported = true; }
          if (HOLD_MODE == HOLD_DUTY) {
            s.hold_I = fminf(s.hold_I + SLIP_STEP_A, hold_limit(d));
            s.hold_target = s.count;
          } else {                                     // pulse closing at hold_limit() for up to RETIGHTEN_MS, or until the count returns
            s.retighten_until = now + RETIGHTEN_MS; s.retighten_target = s.hold_target;
          }
        } else if ((float)(s.count - s.hold_target) > 2 * slip_counts(d)) {          // it closed further: object gone
          s.contact.stopped = false; s.hold_target = s.count; motor_brake(d);
        }
      } else {                                         // no object: just keep the position
        motor_brake(d);
        if ((float)(s.hold_target - s.count) >= slip_counts(d)) motor_apply(d, +DUTY_MIN_MOVE);   // nudge closed until back
      }
      break;

    case D_POSE:                                       // a pattern's resting place (curl, tuck)
      move_step(d, roles[d].pose_frac);
      stall_rule(d);
      break;

    default: break;
  }
}

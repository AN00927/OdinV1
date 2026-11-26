// modes.cpp - Document 3, section 5.3 (Modes, patterns and the mode switch) and 5.8 (Thumb position).
#include "modes.h"
#include "state.h"
#include "config.h"
#include "motors.h"
#include "contact.h"
#include "haptics.h"
#include "sensors.h"
#include "homing.h"
#include "safety.h"
#include "logging.h"

// ---- state kept by this module ----
static int  pending_mode = -1;                 // -1 = NONE, else a Mode
static int  pending_pattern = -1;              // -1 = NONE, else a Pattern
static uint32_t cocon_ms = 0;
bool thumb_change_pending = false;
bool thumb_go = false;
static ThumbPos last_hall_state = LATERAL, hall_candidate = LATERAL;
static uint32_t hall_since = 0;

bool mode_change_pending() { return pending_mode >= 0; }

const char* pattern_name(Pattern p) {
  switch (p) { case PINCH: return "PINCH"; case TRIPOD: return "TRIPOD"; case KEY: return "KEY"; case POINT: return "POINT"; }
  return "?";
}

void modes_init() {
  mode = GENERAL; pending_mode = -1; pending_pattern = -1; thumb_change_pending = false; thumb_go = false;
  if (snap.hall_mV > (HALL_ON_MV + HALL_OFF_MV) / 2) last_hall_state = LATERAL; else last_hall_state = OPPOSED;   // first reading, between the levels: nearer one
  thumb_pos = hall_state(); hall_candidate = thumb_pos; hall_since = millis();
  pattern = PINCH;
  if (!pattern_fits(pattern, thumb_pos)) pattern = next_fitting_pattern(pattern, thumb_pos);   // first pattern that fits
  digit_roles(mode, pattern, thumb_pos);
}

bool hand_is_open() {            // looks only at digits the muscles steer; posed digits do not count
  for (int d = 0; d < N_DIGITS; d++) {
    if (roles[d].kind == POSE) continue;
    if (digit[d].state == D_DISABLED) continue;    // a disabled digit is parked open and cannot be steered
    if (in_contact(d)) return false;
    if (position_fraction(d) >= OPEN_CLOSED_FRAC) return false;
  }
  return true;
}

bool hand_is_holding() {
  for (int d = 0; d < N_DIGITS; d++) {
    if (roles[d].kind == POSE) continue;
    if (digit[d].state == D_DISABLED) continue;
    if (in_contact(d)) return true;
    if (position_fraction(d) > HOLDING_CLOSED_FRAC) return true;
  }
  return false;
}

bool pattern_fits(Pattern p, ThumbPos tp) {
  switch (p) {
    case PINCH: case TRIPOD: return tp == OPPOSED;
    case KEY:                return tp == LATERAL;
    case POINT:              return true;          // which thumb position suits Point is decided in T8
  }
  return true;
}

Pattern next_fitting_pattern(Pattern p, ThumbPos tp) {   // the next pattern in PATTERN_ORDER that fits
  Pattern q = p;
  for (int i = 0; i < PATTERN_COUNT; i++) {
    q = (Pattern)((q + 1) % PATTERN_COUNT);
    if (pattern_fits(q, tp)) return q;
  }
  return p;
}

void digit_roles(Mode m, Pattern p, ThumbPos tp) {
  for (int d = 0; d < N_DIGITS; d++) { roles[d].kind = FOLLOW; roles[d].scale = 1.0f; roles[d].pose_frac = 0; }
  if (m == GENERAL) {
    if (tp == LATERAL) roles[THUMB].kind = FOLLOW_LATE;     // fingers first, then the thumb joins
    return;
  }
  for (int d = INDEX; d <= LITTLE; d++) { roles[d].kind = POSE; roles[d].pose_frac = CURL_POSE_FRAC; }   // Fine: curl everything ...
  roles[THUMB].kind = POSE; roles[THUMB].pose_frac = THUMB_TUCK_FRAC;
  switch (p) {                                     // ... then free the digits the pattern uses
    case PINCH:  roles[INDEX].kind = FOLLOW; roles[THUMB].kind = FOLLOW; break;
    case TRIPOD: roles[INDEX].kind = FOLLOW; roles[MIDDLE].kind = FOLLOW; roles[THUMB].kind = FOLLOW; break;
    case KEY:    roles[THUMB].kind = FOLLOW; break;       // fingers stay curled; the thumb closes on the index side
    case POINT:  roles[INDEX].kind = FOLLOW; break;       // thumb tucked, other fingers curled
  }
}

void enter_fine() {
  mode = FINE; pending_mode = -1;
  if (!pattern_fits(pattern, thumb_pos)) pattern = next_fitting_pattern(pattern, thumb_pos);
  digit_roles(mode, pattern, thumb_pos);
  buzz(BZ_MODE_FINE); led_update(); log_event("mode FINE");
}

void enter_general() {
  mode = GENERAL; pending_mode = -1; pending_pattern = -1;
  digit_roles(mode, pattern, thumb_pos);           // posed digits go back to open, then follow the command
  buzz(BZ_MODE_GENERAL); led_update(); log_event("mode GENERAL");
}

void apply_pattern() {
  pattern = (Pattern)pending_pattern; pending_pattern = -1;
  log_eventf("pattern %s", pattern_name(pattern));
  digit_roles(mode, pattern, thumb_pos);
}

void step_pattern() {
  Pattern start = pending_pattern >= 0 ? (Pattern)pending_pattern : pattern;
  Pattern q = next_fitting_pattern(start, thumb_pos);
  bool passed = false;                             // was some pattern passed over between start and q?
  for (Pattern t = (Pattern)((start + 1) % PATTERN_COUNT); t != q; t = (Pattern)((t + 1) % PATTERN_COUNT)) passed = true;
  if (passed) buzz(BZ_THUMB_HINT);                 // "move the thumb to reach the others"
  buzz(BZ_PATTERN_N, (int)q + 1);                  // one to four buzzes
  pending_pattern = q;
  if (hand_is_open()) apply_pattern();             // otherwise apply_deferred() does it when the hand opens
}

void apply_deferred() {                            // called every control pass
  if (pending_mode == FINE && hand_is_open()) enter_fine();
  if (pending_pattern >= 0 && hand_is_open()) apply_pattern();
  if (thumb_change_pending && !hand_is_holding()) thumb_commit();
}

void handle_switch_event(SwitchEvent ev) {
  if (ev == NONE) return;
  if (hand_state == FAULT) {
    if (ev == HOLD) try_clear_fault();
    return;
  }
  if (hand_state != RUN) return;                   // ignored during start-up and shut-down
  if (ev == TAP) {
    if (pending_mode >= 0) { pending_mode = -1; buzz(BZ_CANCELLED); led_update(); return; }
    if (mode == GENERAL) {
      if (hand_is_holding()) { pending_mode = FINE; buzz(BZ_PENDING); led_update(); }   // waits for open
      else enter_fine();
    } else enter_general();                        // raising the limits is always safe: at once
  } else if (ev == HOLD) {
    if (mode == FINE) step_pattern();
    else rehome_disabled_digits();                 // General: try again on digits that were disabled
  }
}

void request_mode(Mode m) {                        // the `mode` command: same as a tap
  if (hand_state != RUN) return;
  if (m == FINE) {
    if (mode == FINE) return;
    if (hand_is_holding()) { pending_mode = FINE; buzz(BZ_PENDING); led_update(); } else enter_fine();
  } else if (mode == FINE) enter_general();
  else pending_mode = -1;
}

void request_pattern(int n) {                      // the `pattern` command: 1..4, skips ones that do not fit the thumb
  if (hand_state != RUN || mode != FINE || n < 1 || n > PATTERN_COUNT) return;
  Pattern q = (Pattern)(n - 1);
  if (!pattern_fits(q, thumb_pos)) { buzz(BZ_THUMB_HINT); q = next_fitting_pattern(q, thumb_pos); }
  buzz(BZ_PATTERN_N, (int)q + 1);
  pending_pattern = q;
  if (hand_is_open()) apply_pattern();
}

Cmd role_command(int d, float cmd) {               // the command this digit follows, or POSE
  switch (roles[d].kind) {
    case FOLLOW: return cmd_value(cmd * roles[d].scale);
    case FOLLOW_LATE: {                            // lateral grasp: the thumb joins late
      if (cmd <= 0) { thumb_go = false; return cmd_value(cmd); }               // opening: all together
      float fingers = 0;
      for (int f = INDEX; f <= LITTLE; f++) fingers += position_fraction(f);
      fingers /= 4.0f;
      if (fingers >= LATERAL_THUMB_START || in_contact(INDEX)) thumb_go = true;
      return cmd_value(thumb_go ? cmd : 0.0f);
    }
    case POSE: return cmd_pose();
  }
  return cmd_value(0);
}

void cocontraction_step() {                        // optional, off unless COCON_STEP_ENABLED
  if (!COCON_STEP_ENABLED || mode != FINE) return;
  if (cocontracting) cocon_ms += CONTROL_PERIOD_MS;
  else {
    if (cocon_ms >= COCON_STEP_MIN_MS && cocon_ms <= COCON_STEP_MAX_MS) step_pattern();
    cocon_ms = 0;
  }
}

// =====================================================================================================
// The thumb (Document 3, section 5.8)
// =====================================================================================================
// The thumb swings between two click-stops by hand. A Hall switch in the thumb base is ON only at the opposed
// stop. The thumb motor only flexes the thumb; it never swings it.
ThumbPos hall_state() {                            // with hysteresis
  if (snap.hall_mV <= HALL_ON_MV)  last_hall_state = OPPOSED;
  else if (snap.hall_mV >= HALL_OFF_MV) last_hall_state = LATERAL;
  return last_hall_state;                          // between the two levels the previous reading stays
}

void thumb_pos_update() {                          // every control pass
  ThumbPos h = hall_state();
  uint32_t now = millis();
  if (h != hall_candidate) { hall_candidate = h; hall_since = now; return; }
  if (now - hall_since < THUMB_SETTLE_MS || h == thumb_pos) return;
  if (hand_is_holding()) { thumb_change_pending = true; return; }    // ignored until the hand opens
  thumb_commit();
}

void thumb_commit() {
  thumb_pos = hall_candidate; thumb_change_pending = false; thumb_go = false;
  log_eventf("thumb %s", thumb_pos == OPPOSED ? "OPPOSED" : "LATERAL");
  if (mode == FINE && !pattern_fits(pattern, thumb_pos)) {
    pattern = next_fitting_pattern(pattern, thumb_pos);
    buzz(BZ_THUMB_HINT); buzz(BZ_PATTERN_N, (int)pattern + 1);
  }
  digit_roles(mode, pattern, thumb_pos);
}

// While the first thumb is built locked in opposition (lock pin), the switch always reads OPPOSED.
void rehome_disabled_digits() {                    // a HOLD in General mode, or the command `home`
  for (int d = 0; d < N_DIGITS; d++)
    if (digit[d].state == D_DISABLED) home_digit(d);    // after F_CREEP the tendon must be renewed first (`newtendon`)
}

// safety.cpp - Document 3, section 5.10 (Safety: start-up, battery, temperature, power-down, faults, watchdog).
#include "safety.h"
#include "state.h"
#include "config.h"
#include "pins.h"
#include "motors.h"
#include "sensors.h"
#include "emg.h"
#include "modes.h"
#include "homing.h"
#include "haptics.h"
#include "storage.h"
#include "logging.h"
#include "main.h"
#include "contact.h"
#include <math.h>
#include "driver/gpio.h"
#include "esp_sleep.h"
#include "esp_system.h"

static float batt_avg = 0;
static uint32_t collapse_ms = 0, pd_start = 0, last_low_buzz = 0, last_driven_ms = 0, last_safety_ms = 0;

void pins_safe() {                                   // FIRST: motors coast, vibration off, OFF pin low, LED off
  motor_pins_safe();
  pinMode(PIN_VIB, OUTPUT); digitalWrite(PIN_VIB, LOW);
  pinMode(PIN_POWER_OFF, OUTPUT); digitalWrite(PIN_POWER_OFF, LOW);
  pinMode(PIN_LED_RED, OUTPUT); pinMode(PIN_LED_GREEN, OUTPUT);
  digitalWrite(PIN_LED_RED, LED_ACTIVE_LOW ? HIGH : LOW);
  digitalWrite(PIN_LED_GREEN, LED_ACTIVE_LOW ? HIGH : LOW);
}

// =====================================================================================================
// Faults
// =====================================================================================================
bool raise_fault(Fault code) {                       // a hand-level fault; always returns false
  if (hand_state == SHUTTING_DOWN) return false;
  fault_code = code; hand_state = FAULT;
  // FAULT_ACTION: faults about the hand's wiring or logic BRAKE (slows an object that is slipping);
  // faults about current, heat or the battery COAST (the aim is to stop the current).
  bool coast = (code == F_TOTAL_CURRENT || code == F_BATT_HOT || code == F_MOTOR_HOT || code == F_BATT_COLLAPSE);
  for (int d = 0; d < N_DIGITS; d++) {
    digit[d].bench = 0;                              // a bench drive does not survive a fault
    if (coast) motor_coast(d); else motor_brake(d);
  }
  buzz(BZ_FAULT); led_update(); log_event(fault_name(code));
  return false;
}

void raise_digit_fault(Fault code, int d) {          // only this digit is disabled; the hand carries on
  digit[d].state = D_DISABLED; digit[d].bench = 0; motor_coast(d);
  buzz(BZ_FAULT); log_event(fault_name(code), d);
}

void try_clear_fault() {                             // a HOLD of the mode switch while in FAULT
  if (fault_code == F_BATT_COLLAPSE || fault_code == F_BATT_HOT) { buzz(BZ_REJECTED); return; }
  float tm = temp_motor_C();
  if (fault_code == F_MOTOR_HOT && (isnan(tm) || tm >= TEMP_MOTOR_LIMIT_C)) { buzz(BZ_REJECTED); return; }
  Fault was = fault_code;
  fault_code = F_NONE;
  if (!self_test()) { buzz(BZ_REJECTED); return; }   // it raises its own fault again
  if (was == F_EMG_WEAK) {                           // (not in Document 3) the muscle calibration has to be redone
    hand_state = CALIBRATE;
    if (!emg_calibrate()) { raise_fault(F_EMG_WEAK); return; }
  }
  hand_state = HOMING;
  if (home_all()) { modes_init(); idle_since = millis(); hand_state = RUN; led_update(); }
}

// =====================================================================================================
// Power-down
// =====================================================================================================
static void light_sleep_until_switch() {             // no soft-power module fitted: sleep until the switch is pressed
  uint32_t t0 = millis();
  while (digitalRead(PIN_MODE_SWITCH) == LOW && millis() - t0 < 3000) { wdt_feed(); delay(10); }
  wdt_stop();                                        // the watchdog must not fire while asleep
  gpio_wakeup_enable((gpio_num_t)PIN_MODE_SWITCH, GPIO_INTR_LOW_LEVEL);
  esp_sleep_enable_gpio_wakeup();
  esp_light_sleep_start();
  esp_restart();                                     // start again from the top (the power-up sequence)
}

static void pulse_power_off() {
  digitalWrite(PIN_POWER_OFF, HIGH);
  wait_ms(OFF_PULSE_MS);
  digitalWrite(PIN_POWER_OFF, LOW);
}

void shutdown(bool park) {
  if (hand_state == SHUTTING_DOWN) return;
  bool was_run = hand_state == RUN;
  hand_state = SHUTTING_DOWN;
  led_update();
  if (park && !was_run) park = false;                // (Document 3 does not say) a faulted hand does not drive its motors by itself
  if (park) {                                        // "let go": open every digit, bounded in time
    for (int d = 0; d < N_DIGITS; d++) {
      roles[d].kind = FOLLOW; digit[d].contact.stopped = false;
      if (digit[d].state != D_DISABLED) digit[d].state = D_POSE;
    }
    uint32_t t0 = millis();
    for (;;) {                                       // until every digit is within OPEN_MARGIN_COUNTS of open, or timeout
      run_pass();
      bool all = true;
      for (int d = 0; d < N_DIGITS; d++) {
        if (digit[d].state == D_DISABLED || !digit[d].homed) continue;
        if (!move_step(d, 0.0f)) { all = false; stall_rule(d); }
      }
      if (all || millis() - t0 > RELEASE_OPEN_TIMEOUT_MS) break;
    }
    for (int d = 0; d < N_DIGITS; d++)
      saved.parked_ok[d] = digit[d].homed && digit[d].state != D_DISABLED &&
                           digit[d].count <= digit[d].count_open + (int32_t)OPEN_MARGIN_COUNTS;
  }
  motor_brake_all(); storage_save();                 // calibration, creep, parked flags, pad tables
  buzz(BZ_POWER_OFF); led_force(LED_OFF, LP_STEADY, 10000);
  uint32_t t1 = millis();
  while (buzz_busy() && millis() - t1 < 2000) run_pass();
  motor_coast_all();
  pulse_power_off();                                 // the soft-power module cuts the supply
  wait_ms(1000);
  light_sleep_until_switch();                        // still running 1 s later: no soft-power module
}

void emergency_power_off(Fault code) {               // collapsing battery or hot cells: no time, or no safety, to move
  if (hand_state == SHUTTING_DOWN) return;
  hand_state = SHUTTING_DOWN;
  motor_coast_all(); log_event(fault_name(code));
  for (int d = 0; d < N_DIGITS; d++) saved.parked_ok[d] = false;   // parked flags stay false
  storage_save();
  pulse_power_off();
  // An object held at this moment stays held: free it with the mechanical release (D-038, Document 2 section 15.3).
  wait_ms(1000);                                     // (Document 3 stops here) still running: no soft-power module
  fault_code = code; hand_state = FAULT;             // coast, and the fault cannot be cleared (try_clear_fault refuses it)
  buzz(BZ_FAULT); log_event("still powered after the OFF pulse: held in FAULT");
}

// =====================================================================================================
// Start-up
// =====================================================================================================
void check_limits_against_gears() {                  // once T2 has measured torque_per_amp
  for (int d = 0; d < N_DIGITS; d++) {
    DigitData& s = digit[d];
    if (GRIP_I_GENERAL_A * s.torque_per_amp > GEAR_TORQUE_LIMIT_KGCM) {
      log_warn("grip limit above the gear limit: lowered to", d, s.gear_I_cap);   // grip current is capped at gear_I_cap in digit_control
    }
  }
}

static bool plausible_C(float t) { return !isnan(t) && t > -40.0f && t < 120.0f; }

bool self_test() {
  int32_t c0[N_DIGITS];
  wait_ms(200);                                      // the sensing task fills its buffers
  for (int d = 0; d < N_DIGITS; d++) c0[d] = digit[d].count;
  float v = battery_V();
  if (v < 3.0f) { log_event("no battery voltage reading (USB power only?)"); return raise_fault(F_SELFTEST_BATT); }   // (not in Document 3: keeps a bench board usable)
  if (v < BATT_CUT_V + BATT_START_MARGIN_V) { log_event("battery too low to start"); shutdown(false); return false; }   // too low to start
  if (v < BATT_WARN_V) warn_low = true;
  if (!ina_ok) return raise_fault(F_SELFTEST_INA);
  if (total_current_A > IDLE_CURRENT_MAX_A) return raise_fault(F_SELFTEST_INA);
  if (fabsf(rail_5v() / 5.0f - 1.0f) > RAIL_TOL || fabsf(rail_3v3() / 3.3f - 1.0f) > RAIL_TOL) return raise_fault(F_SELFTEST_RAIL);
  float tb = temp_batt_C(), tm = temp_motor_C();
  if (!plausible_C(tb) || !plausible_C(tm)) return raise_fault(F_SELFTEST_THERMISTOR);   // open or shorted thermistor
  if (tb >= TEMP_BATT_CUT_C) return raise_fault(F_BATT_HOT);
  if (tm >= TEMP_MOTOR_LIMIT_C) return raise_fault(F_MOTOR_HOT);
  for (int k = 0; k < 2; k++) if (snap.emg_mV[k] >= EMG_ADC_MAX_MV) return raise_fault(F_SELFTEST_EMG);
  wait_ms(200);                                      // an encoder at rest may change by at most ENC_NOISE_COUNTS over 200 ms
  for (int d = 0; d < N_DIGITS; d++)
    if (abs(digit[d].count - c0[d]) > (int32_t)ENC_NOISE_COUNTS) return raise_fault(F_SELFTEST_ENCODER);
  return true;
}

void startup_sequence() {                            // called once from setup()
  hand_state = SELF_TEST; led_update();
  wait_ms(120);                                      // the sensing task has run for 100 ms: the switch reading is valid
  bool held = switch_held_at_power_up();
  if (!self_test()) return;                          // a fault was raised: the motors stay off
  hand_state = CALIBRATE;
  if (saved.cal_valid && !held) emg_load_saved();
  else if (!emg_calibrate()) { raise_fault(F_EMG_WEAK); return; }
  hand_state = HOMING;
  if (!home_all()) return;                           // a hand fault was raised
  check_limits_against_gears();
  modes_init();                                      // mode = GENERAL, thumb position, first pattern that fits, roles
  idle_since = millis(); hand_state = RUN;
  buzz(BZ_READY); led_update();
}

// =====================================================================================================
// Every pass
// =====================================================================================================
void safety_update() {                               // every control pass, in every state
  if (hand_state == SHUTTING_DOWN || hand_state == BOOT) return;
  uint32_t now = millis();
  uint32_t dt = last_safety_ms ? now - last_safety_ms : CONTROL_PERIOD_MS;
  last_safety_ms = now;
  // the battery, averaged over BATT_AVG_S (a simple running average)
  float vb = battery_V();
  if (batt_avg <= 0) batt_avg = vb;
  float a = (float)dt / (BATT_AVG_S * 1000.0f);
  batt_avg += (vb - batt_avg) * (a > 1 ? 1 : a);
  float v = batt_avg;
  // "resting" = no digit has been driven for REST_S. A digit in D_HOLD holds at a small current and does not count
  // as driven (Document 3 does not say; otherwise a held object would stop the battery check for ever).
  for (int d = 0; d < N_DIGITS; d++)
    if (digit[d].state != D_HOLD && digit[d].state != D_DISABLED && fabsf(digit[d].duty_applied) > 0.01f) last_driven_ms = now;
  bool resting = (now - last_driven_ms) > (uint32_t)(REST_S * 1000.0f);

  // 1. the battery is collapsing under load: cut at once (no time to let go)
  if (batt_avg > 0 && v < BATT_COLLAPSE_V && vb > 3.0f) collapse_ms += dt; else collapse_ms = 0;   // (a reading of 0 = no battery reading, not a collapse)
  if (collapse_ms >= (uint32_t)(BATT_COLLAPSE_S * 1000.0f)) { emergency_power_off(F_BATT_COLLAPSE); return; }

  // 2. low battery at rest: let go, then power off
  if (resting && vb > 3.0f && v <= BATT_CUT_V && !power_down_pending) {
    power_down_pending = true; pd_start = now; buzz(BZ_LOW_BATT); last_low_buzz = now;   // grips are blocked (emg_command)
    log_event("battery at the cut-off level: let go and power off");
  } else if (resting && vb > 3.0f && v <= BATT_WARN_V && !warn_low) { warn_low = true; log_event("battery warning level"); }
  if (power_down_pending) {
    if (now - last_low_buzz >= (uint32_t)(LOW_BATT_BUZZ_S * 1000.0f)) { buzz(BZ_LOW_BATT); last_low_buzz = now; }
    if (hand_state == RUN) {
      if (hand_is_open()) { shutdown(true); return; }
      if (now - pd_start >= (uint32_t)(RELEASE_GRACE_S * 1000.0f)) { shutdown(true); return; }   // park = open the digits first
    } else { shutdown(false); return; }
  }

  // 3. temperatures
  float tb = temp_batt_C(), tm = temp_motor_C();
  if (!isnan(tb) && tb >= TEMP_BATT_CUT_C) { emergency_power_off(F_BATT_HOT); return; }
  if (!isnan(tm) && tm >= TEMP_MOTOR_LIMIT_C + TEMP_MOTOR_FAULT_OVER_C && hand_state != FAULT) raise_fault(F_MOTOR_HOT);
  // (TEMP_MOTOR_LIMIT_C alone only lowers grips to the hold level: see motor_area_hot in digit_control)

  // 4. rails
  static bool rail_logged = false;
  bool rail_bad = hand_state >= RUN && (fabsf(rail_5v() / 5.0f - 1.0f) > RAIL_TOL || fabsf(rail_3v3() / 3.3f - 1.0f) > RAIL_TOL);
  if (rail_bad && !rail_logged) { log_event("rail out of range"); warn_low = true; }
  rail_logged = rail_bad;

  // 5. idle timer (idle_since is refreshed by the control loop whenever anything happens)
  if ((hand_state == RUN || hand_state == FAULT) && now - idle_since >= (uint32_t)(IDLE_TIMEOUT_MIN * 60000.0f)) shutdown(true);
}

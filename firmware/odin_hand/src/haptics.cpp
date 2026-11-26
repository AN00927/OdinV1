// haptics.cpp - Document 3, section 5.9 (Haptics and the lid LED).
#include "haptics.h"
#include "state.h"
#include "config.h"
#include "pins.h"
#include "motors.h"
#include "sensors.h"
#include "contact.h"
#include "modes.h"
#include <strings.h>

// A buzz pattern is a list of times in ms: on, off, on, off, ... (starting with on).
constexpr int SEQ_MAX = 16;
struct Seq { uint16_t t[SEQ_MAX]; uint8_t len; };
static Seq queue_[6];
static uint8_t q_head = 0, q_n = 0;
static Seq playing; static uint8_t play_i = 0; static bool is_playing = false;
static uint32_t seg_start = 0, vib_busy_until = 0, last_click_ms = 0, queued_end_ms = 0;
static bool force_pulse_on = false; static uint32_t force_pulse_start = 0;

static void expand(BuzzName name, int n, Seq& s) {
  s.len = 0;
  auto add = [&](uint16_t v) { if (s.len < SEQ_MAX) s.t[s.len++] = v; };
  if (n < 1) n = 1;
  switch (name) {
    case BZ_CLICK:        add(VIB_CLICK_MS); break;
    case BZ_READY:        add(80); add(80); add(80); break;                 // double buzz
    case BZ_MODE_FINE:    add(80); add(80); add(80); break;                 // double
    case BZ_MODE_GENERAL: add(80); break;                                   // single
    case BZ_PENDING:      add(40); add(60); add(40); add(60); add(40); break;   // three short
    case BZ_CANCELLED:    add(200); add(60); add(60); break;                // long, short
    case BZ_PATTERN_N:    for (int i = 0; i < n && i < 4; i++) { add(80); add(100); } break;
    case BZ_THUMB_HINT:   add(250); add(100); add(60); break;               // long, short: other patterns need the other thumb position
    case BZ_SLIP:         add(60); break;
    case BZ_LOW_BATT:     add(200); add(100); add(60); add(100); add(200); break;
    case BZ_FAULT:        add(300); add(150); add(300); add(150); add(300); break;
    case BZ_REJECTED:     add(60); add(60); add(60); add(60); add(60); break;
    case BZ_POWER_OFF:    add(500); break;
    case BZ_CAL_RELAX:    add(400); break;
    case BZ_CAL_SITE:     for (int i = 0; i < n && i < 2; i++) { add(100); add(150); } break;   // 1 = closing muscles, 2 = opening muscles
    default: break;
  }
}

static void vib_gate(bool on) { pwm_vib(on ? VIB_DUTY_MAX : 0.0f); }           // 60 % of 5 V = 3 V average

void haptics_init() { vib_gate(false); }

void buzz(BuzzName name, int n) {                      // queue it; never blocks
  Seq s; expand(name, n, s);
  if (s.len == 0 || q_n >= 6) return;                  // queue full: drop it (a buzz is never worth waiting for)
  queue_[(q_head + q_n) % 6] = s; q_n++;
  uint32_t total = 0; for (int i = 0; i < s.len; i++) total += s.t[i];
  uint32_t now = millis();
  if ((int32_t)(queued_end_ms - now) < 0) queued_end_ms = now;
  queued_end_ms += total;
  vib_busy_until = queued_end_ms + VIB_BLANK_EXTRA_MS;
}

bool buzz_busy() { return is_playing || q_n > 0; }

bool haptics_blanking() { return (int32_t)(vib_busy_until - millis()) > 0 || is_playing || force_pulse_on; }

void haptic_click(int) {
  uint32_t now = millis();
  if (now - last_click_ms >= VIB_MIN_GAP_MS) { buzz(BZ_CLICK); last_click_ms = now; }
}

void haptics_update() {                                // every control pass
  uint32_t now = millis();
  if (is_playing) {                                    // set the gate from the pattern's clock
    if (now - seg_start >= playing.t[play_i]) {
      play_i++; seg_start = now;
      if (play_i >= playing.len) { is_playing = false; vib_gate(false); }
      else vib_gate((play_i & 1) == 0);
    }
    if (is_playing) { sensors_emg_freeze(true); return; }
  }
  if (q_n > 0) {                                       // start the next buzz
    playing = queue_[q_head]; q_head = (q_head + 1) % 6; q_n--;
    is_playing = true; play_i = 0; seg_start = now; vib_gate(true);
    force_pulse_on = false;
    sensors_emg_freeze(true);
    return;
  }
  // Force feedback: while the user squeezes a gripping digit, pulse at a rate that rises with the force.
  float f = 0;
  if (last_cmd > 0) {
    for (int d = 0; d < N_DIGITS; d++)
      if (digit[d].state == D_GRIP && pad_calibrated(d)) { float pf = pad_force_N(d); if (pf > f) f = pf; }
  }
  if (f > 0) {
    float lim = (mode == FINE) ? FORCE_LIMIT_FINE_N : FORCE_LIMIT_GENERAL_N;
    float x = f / lim; x = x < 0 ? 0 : (x > 1 ? 1 : x);
    float rate = VIB_RATE_MIN_HZ + (VIB_RATE_MAX_HZ - VIB_RATE_MIN_HZ) * x;
    uint32_t period = (uint32_t)(1000.0f / rate);
    if (force_pulse_on) {
      if (now - force_pulse_start >= VIB_CLICK_MS) { force_pulse_on = false; vib_gate(false); }
    } else if (now - force_pulse_start >= period) {
      force_pulse_on = true; force_pulse_start = now; vib_gate(true);
    }
  } else if (force_pulse_on) { force_pulse_on = false; vib_gate(false); }
  else vib_gate(false);
  sensors_emg_freeze(haptics_blanking());
}

// =====================================================================================================
// The mode LED (red and green, on the lid)
// =====================================================================================================
static LedColour want_c = LED_OFF; static LedPattern want_p = LP_STEADY;
static LedColour ovr_c = LED_OFF; static LedPattern ovr_p = LP_STEADY; static uint32_t ovr_until = 0; static bool ovr_on = false;

static void led_write(bool red, bool green) {
  bool lvl = !LED_ACTIVE_LOW;
  digitalWrite(PIN_LED_RED, red ? lvl : !lvl);
  digitalWrite(PIN_LED_GREEN, green ? lvl : !lvl);
}

void led(LedColour c, LedPattern p) { want_c = c; want_p = p; }

void led_force(LedColour c, LedPattern p, uint32_t ms) {
  if (ms == 0) { ovr_on = false; return; }
  ovr_c = c; ovr_p = p; ovr_until = millis() + ms; ovr_on = true;
}

void led_update() {                                    // the first line that matches wins
  uint32_t now = millis();
  if (ovr_on && (int32_t)(ovr_until - now) > 0) led(ovr_c, ovr_p);
  else {
    ovr_on = false;
    if (hand_state == FAULT)                       led(LED_RED, LP_FAST);
    else if (power_down_pending || warn_low)       led(LED_RED, LP_SLOW);
    else if (hand_state != RUN)                    led(LED_AMBER, LP_STEADY);     // starting up
    else if (mode_change_pending())                led(LED_AMBER, LP_FAST);       // a mode change is waiting
    else if (mode == FINE)                         led(LED_GREEN, LP_STEADY);
    else                                           led(LED_GREEN, LP_FLASH);      // General: a short flash every LED_HEARTBEAT_MS
  }
  bool on = true;
  switch (want_p) {
    case LP_STEADY: on = true; break;
    case LP_SLOW:   on = (now % LED_SLOW_MS) < LED_SLOW_MS / 2; break;
    case LP_FAST:   on = (now % LED_FAST_MS) < LED_FAST_MS / 2; break;
    case LP_FLASH:  on = LED_HEARTBEAT_MS > 0 && (now % LED_HEARTBEAT_MS) < 50; break;    // short flash: the hand is on
  }
  if (want_c == LED_OFF || !on) led_write(false, false);
  else led_write(want_c == LED_RED || want_c == LED_AMBER, want_c == LED_GREEN || want_c == LED_AMBER);
}

bool buzz_by_name(const char* t, int n) {
  static const char* names[BZ_COUNT] = {"click", "ready", "mode_fine", "mode_general", "pending", "cancelled", "pattern", "thumb_hint",
                                        "slip", "low_batt", "fault", "rejected", "power_off", "cal_relax", "cal_site"};
  for (int i = 0; i < BZ_COUNT; i++)
    if (!strcasecmp(t, names[i])) { buzz((BuzzName)i, n); return true; }
  return false;
}

bool led_by_name(const char* t) {
  struct E { const char* n; LedColour c; LedPattern p; };
  static const E e[] = {{"off", LED_OFF, LP_STEADY}, {"red", LED_RED, LP_STEADY}, {"red_slow", LED_RED, LP_SLOW}, {"red_fast", LED_RED, LP_FAST},
                        {"green", LED_GREEN, LP_STEADY}, {"heartbeat", LED_GREEN, LP_FLASH}, {"amber", LED_AMBER, LP_STEADY},
                        {"amber_fast", LED_AMBER, LP_FAST}};
  if (!strcasecmp(t, "auto")) { ovr_on = false; return true; }
  for (const E& x : e)
    if (!strcasecmp(t, x.n)) { ovr_c = x.c; ovr_p = x.p; ovr_until = millis() + 10000; ovr_on = true; return true; }
  return false;
}

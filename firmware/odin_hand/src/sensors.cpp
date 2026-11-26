// sensors.cpp - Document 3, section 5.1 (Sensing, core 0).
#include "sensors.h"
#include "state.h"
#include "config.h"
#include "pins.h"
#include <math.h>
#include <string.h>

// ---- the snapshot: two buffers, the sensing task writes the one nobody reads, then flips ----
static Sensors buf[2];
static volatile uint8_t newest = 0;
static volatile bool have_data = false;
static portMUX_TYPE snapLock = portMUX_INITIALIZER_UNLOCKED;

// ---- muscle samples: the control loop averages the last N samples of the 5 ms stream ----
constexpr uint32_t EMG_RING = 256;                 // 1.28 s of samples: more than any averaging window
static float emg_ring[2][EMG_RING];
static volatile uint32_t emg_head = 0;
static volatile bool emg_frozen = false;

// ---- the mode switch (debounce and timing, runs in the sensing task) ----
static bool raw_switch = false, stable_down = false;
static uint32_t raw_since = 0, press_start = 0;
static volatile SwitchEvent pending_event = NONE;
static portMUX_TYPE swLock = portMUX_INITIALIZER_UNLOCKED;

// ---- mux scan on request ----
static volatile bool scan_req = false, scan_done = false;
static float scan_all[16];

uint32_t sense_us_max = 0, mux_scan_us = 0, sense_overruns = 0;

static float mux_read_mV(int ch) {
  digitalWrite(PIN_MUX_S0, ch & 1);
  digitalWrite(PIN_MUX_S1, (ch >> 1) & 1);
  digitalWrite(PIN_MUX_S2, (ch >> 2) & 1);
  digitalWrite(PIN_MUX_S3, (ch >> 3) & 1);
  delayMicroseconds(MUX_SETTLE_US);
  for (uint32_t i = 0; i < MUX_DISCARD; i++) analogReadMilliVolts(PIN_MUX_SIG);   // thrown away: the signal is still settling
  uint32_t n = MUX_AVG < 1 ? 1 : MUX_AVG, sum = 0;
  for (uint32_t i = 0; i < n; i++) sum += analogReadMilliVolts(PIN_MUX_SIG);
  return (float)sum / (float)n;
}

static void switch_update(bool down, uint32_t now) {       // debounce and time the press
  if (down != raw_switch) { raw_switch = down; raw_since = now; return; }
  if (now - raw_since < SW_DEBOUNCE_MS) return;            // not steady yet (contact bounce)
  if (down && !stable_down) { stable_down = true; press_start = now; }
  if (!down && stable_down) {                              // released: classify the press
    stable_down = false;
    uint32_t len = now - press_start;
    SwitchEvent ev = NONE;                                 // a bump or the palm resting: ignored
    if (len >= TAP_MIN_MS && len <= TAP_MAX_MS) ev = TAP;
    else if (len >= HOLD_MIN_MS && len <= HOLD_MAX_MS) ev = HOLD;
    portENTER_CRITICAL(&swLock);
    pending_event = ev;
    portEXIT_CRITICAL(&swLock);
  }
}

SwitchEvent take_switch_event() {
  portENTER_CRITICAL(&swLock);
  SwitchEvent ev = pending_event;
  pending_event = NONE;
  portEXIT_CRITICAL(&swLock);
  return ev;
}

bool switch_held_at_power_up() { return stable_down; }

void sensors_init() {
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);                          // usable range about 0 to 2.9 V
  pinMode(PIN_MUX_S0, OUTPUT); pinMode(PIN_MUX_S1, OUTPUT);
  pinMode(PIN_MUX_S2, OUTPUT); pinMode(PIN_MUX_S3, OUTPUT);
  pinMode(PIN_MODE_SWITCH, INPUT_PULLUP);
}

static void sense_task(void*) {
  TickType_t period = pdMS_TO_TICKS(SENSE_PERIOD_MS);
  if (period < 1) period = 1;
  TickType_t last = xTaskGetTickCount();
  for (;;) {
    vTaskDelayUntil(&last, period);
    uint32_t t0 = micros();
    Sensors& s = buf[1 - newest];
    s = buf[newest];                                       // keep the old values for channels not read this time
    s.emg_mV[0] = (float)analogReadMilliVolts(PIN_EMG_FLEX);
    s.emg_mV[1] = (float)analogReadMilliVolts(PIN_EMG_EXT);
    uint32_t m0 = micros();
    auto read_into = [&](int ch) {
      float v = mux_read_mV(ch);
      switch (ch) {
        case MUX_PAD0: case MUX_PAD1: case MUX_PAD2: case MUX_PAD3: case MUX_PAD4: s.pad_mV[ch] = v; break;
        case MUX_EMG_THUMB_A: s.emg_extra_mV[0] = v; break;
        case MUX_EMG_THUMB_B: s.emg_extra_mV[1] = v; break;
        case MUX_BATT: s.batt_mux_mV = v; break;
        case MUX_TEMP_BATT: s.temp_batt_mV = v; break;
        case MUX_RAIL_3V3: s.rail_3v3_mV = v; break;
        case MUX_RAIL_5V: s.rail_5v_mV = v; break;
        case MUX_TEMP_MOTOR: s.temp_motor_mV = v; break;
        case MUX_HALL: s.hall_mV = v; break;
        default: break;
      }
    };
    for (uint8_t ch : MUX_USED) read_into(ch);             // pads, battery, thermistors, rails, Hall
    if (EMG_THUMB_CH_ENABLED) { read_into(MUX_EMG_THUMB_A); read_into(MUX_EMG_THUMB_B); }   // pin map, note 4
    mux_scan_us = micros() - m0;
    if (scan_req) {                                        // the mux command: every channel once
      for (int ch = 0; ch < 16; ch++) scan_all[ch] = mux_read_mV(ch);
      scan_req = false; scan_done = true;
    }
    bool down = digitalRead(PIN_MODE_SWITCH) == LOW;
    s.switch_down = down;
    s.stamp_ms = millis();
    if (!emg_frozen) {
      uint32_t h = emg_head;
      emg_ring[0][h % EMG_RING] = s.emg_mV[0];
      emg_ring[1][h % EMG_RING] = s.emg_mV[1];
      emg_head = h + 1;
    }
    portENTER_CRITICAL(&snapLock);                         // publish: the control loop copies the newest
    newest = 1 - newest;
    have_data = true;
    portEXIT_CRITICAL(&snapLock);
    switch_update(down, s.stamp_ms);                       // may set the pending SwitchEvent
    uint32_t us = micros() - t0;
    if (us > sense_us_max) sense_us_max = us;
    if (us > SENSE_PERIOD_MS * 1000UL) sense_overruns++;
  }
}

void sensors_start_task() {
  xTaskCreatePinnedToCore(sense_task, "sense", 4096, nullptr, 5, nullptr, 0);
}

bool sensors_latest(Sensors& out) {
  portENTER_CRITICAL(&snapLock);
  out = buf[newest];
  bool ok = have_data;
  portEXIT_CRITICAL(&snapLock);
  return ok;
}

float sensors_emg_mean(int site, uint32_t window_ms) {
  uint32_t n = window_ms / SENSE_PERIOD_MS;
  if (n < 1) n = 1;
  if (n > EMG_RING) n = EMG_RING;
  uint32_t h = emg_head;
  if (h < n) n = h > 0 ? h : 1;
  float sum = 0;
  for (uint32_t i = 1; i <= n; i++) sum += emg_ring[site][(h - i) % EMG_RING];
  return sum / (float)n;
}

void sensors_emg_freeze(bool freeze) { emg_frozen = freeze; }

void sensors_request_mux_scan() { scan_done = false; scan_req = true; }
bool sensors_mux_scan_ready(float out[16]) {
  if (!scan_done) return false;
  memcpy(out, scan_all, sizeof scan_all);
  return true;
}

// ---- readings derived from the snapshot ----
float rail_3v3() { return snap.rail_3v3_mV * 2.0f / 1000.0f; }
float rail_5v()  { return snap.rail_5v_mV * 2.0f / 1000.0f; }
float battery_mux_V() { return snap.batt_mux_mV / 1000.0f / BATT_DIV; }       // BATT_DIV = 27 / 127

// NTC 10 k to ground, pull-up THERM_PULLUP_OHM from 3V3_SENSE. The rail monitor (mux 12) reads HALF the rail,
// so the rail in mV is twice the reading (Document 3 writes rail_3v3_mV in the formula and does not say this).
// Returns NAN for an open or shorted thermistor.
float temp_C(float mV, float rail_mV) {
  if (rail_mV < 500 || mV < 20 || mV > rail_mV - 20) return NAN;
  float r = THERM_PULLUP_OHM * mV / (rail_mV - mV);
  return 1.0f / (1.0f / 298.15f + logf(r / THERM_R0_OHM) / THERM_BETA) - 273.15f;
}
float temp_batt_C()  { return temp_C(snap.temp_batt_mV, snap.rail_3v3_mV * 2.0f); }
float temp_motor_C() { return temp_C(snap.temp_motor_mV, snap.rail_3v3_mV * 2.0f); }

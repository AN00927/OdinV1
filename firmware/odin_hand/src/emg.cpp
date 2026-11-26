// emg.cpp - Document 3, section 5.2 (Muscle signals).
#include "emg.h"
#include "state.h"
#include "config.h"
#include "sensors.h"
#include "haptics.h"
#include "modes.h"
#include "main.h"
#include "storage.h"
#include "logging.h"
#include <math.h>
#include <stdlib.h>

static uint32_t sat_since[2] = {0, 0};
static bool sat_warned[2] = {false, false};

void emg_load_saved() {
  for (int k = 0; k < 2; k++) {
    emg_site[k].rest_mV = saved.emg_rest[k]; emg_site[k].contr_mV = saved.emg_contr[k];
    emg_site[k].ok = true; emg_site[k].active = false; emg_site[k].effort = 0;
  }
}

void emg_update(Mode m) {
  // latency check (B12): from effort rising above EMG_ON to the first encoder count; targets
  // LATENCY_GENERAL_MAX_MS and LATENCY_FINE_MAX_MS (measured by the bench test, see the README)
  if (haptics_blanking()) return;                  // a buzz shakes the sensors: keep the last efforts
  uint32_t window = (m == FINE) ? EMG_AVG_FINE_MS : EMG_AVG_GENERAL_MS;
  uint32_t now = millis();
  for (int k = 0; k < 2; k++) {
    EmgSite& site = emg_site[k];
    float x = sensors_emg_mean(k, window);         // moving average over the last `window` ms of 5 ms samples
    float span = site.contr_mV - site.rest_mV;
    float scaled = span > 1.0f ? (x - site.rest_mV) / span : 0.0f;
    scaled = scaled < 0 ? 0 : (scaled > 1 ? 1 : scaled);
    if (site.active) { if (scaled < EMG_OFF) site.active = false; }               // hysteresis
    else             { if (scaled >= EMG_ON) site.active = true; }
    if (site.active) {
      float e = (scaled - EMG_OFF) / (1.0f - EMG_OFF);
      e = e < 0 ? 0 : (e > 1 ? 1 : e);
      site.effort = powf(e, EMG_EFFORT_CURVE);
    } else site.effort = 0;
    if (snap.emg_mV[k] >= EMG_ADC_MAX_MV) {        // stuck at the top of the range: the sensor gain is too high
      if (sat_since[k] == 0) sat_since[k] = now ? now : 1;
      if (now - sat_since[k] >= EMG_SAT_MS && !sat_warned[k]) { log_warn("EMG saturated", k); sat_warned[k] = true; }
    } else { sat_since[k] = 0; sat_warned[k] = false; }
  }
}

float emg_command(Mode m) {                        // one number, -1 (open) .. +1 (close)
  float close = emg_site[0].effort, open = emg_site[1].effort, cmd;
  if (close > EMG_COCONTRACT && open > EMG_COCONTRACT) { cocontracting = true; cmd = 0; }   // unclear: do nothing
  else { cocontracting = false; cmd = close - open; }
  if (m == FINE) { cmd *= EMG_GAIN_FINE; cmd = cmd < -1 ? -1 : (cmd > 1 ? 1 : cmd); }
  if (power_down_pending && cmd > 0) cmd = 0;      // low battery: opening only
  cocontraction_step();                            // optional pattern step, see the modes module
  return cmd;
}

// ---- calibration ----
constexpr int CAL_MAX = 1024;                      // samples per site per recording (5 s at 200 Hz)
static float cal_buf[2][CAL_MAX];

static int cmpf(const void* a, const void* b) { float x = *(const float*)a, y = *(const float*)b; return x < y ? -1 : (x > y); }

// Records both sites for `seconds`. Skips samples while a buzz is playing (the vibration shakes the sensors).
static int record(float seconds) {
  int n = 0;
  uint32_t t0 = millis(), last_stamp = 0;
  while ((millis() - t0) < (uint32_t)(seconds * 1000.0f) && n < CAL_MAX) {
    run_pass(SENSE_PERIOD_MS);
    if (haptics_blanking() || snap.stamp_ms == last_stamp) continue;
    last_stamp = snap.stamp_ms;
    cal_buf[0][n] = snap.emg_mV[0]; cal_buf[1][n] = snap.emg_mV[1]; n++;
  }
  return n;
}
static float mean_of(int k, int n) { float s = 0; for (int i = 0; i < n; i++) s += cal_buf[k][i]; return n ? s / n : 0; }

bool emg_calibrate() {                             // returns true when both sites pass
  float rest[2], contr[2], other_mean[2];
  for (uint32_t attempt = 0; attempt < 1 + EMG_CAL_RETRIES; attempt++) {
    led_force(LED_AMBER, LP_SLOW, 60000); buzz(BZ_CAL_RELAX);
    int n = record(EMG_REST_CAL_S);                // relaxed
    for (int k = 0; k < 2; k++) rest[k] = mean_of(k, n);
    for (int k = 0; k < 2; k++) {                  // site 0 = close muscles, site 1 = open muscles
      buzz(BZ_CAL_SITE, k + 1);                    // one or two short buzzes
      n = record(EMG_CONTRACT_CAL_S);
      other_mean[k] = mean_of(1 - k, n);
      if (n > 0) {
        qsort(cal_buf[k], n, sizeof(float), cmpf);
        int idx = (int)((EMG_CAL_PERCENTILE / 100.0f) * (float)(n - 1) + 0.5f);
        contr[k] = cal_buf[k][idx];                // the level used as 'full effort': one spike cannot set it
      } else contr[k] = rest[k];
      wait_ms(2000);                               // rest
    }
    bool ok[2];
    for (int k = 0; k < 2; k++) {
      ok[k] = (contr[k] >= EMG_MIN_RATIO * rest[k]) && (contr[k] - rest[k] >= EMG_MIN_SPAN_MV) && (contr[k] < EMG_ADC_MAX_MV);
      emg_site[k].ok = ok[k];
      float orange = contr[1 - k] - rest[1 - k];   // crosstalk: the other site's level during this contraction, as a fraction of its range
      emg_site[k].crosstalk = orange > 1 ? (other_mean[k] - rest[1 - k]) / orange : 0;
    }
    log_eventf("cal attempt %u: rest %.0f/%.0f mV, contraction %.0f/%.0f mV, ok %d/%d, crosstalk %.2f/%.2f",
          (unsigned)attempt + 1, (double)rest[0], (double)rest[1], (double)contr[0], (double)contr[1], ok[0], ok[1],
          (double)emg_site[0].crosstalk, (double)emg_site[1].crosstalk);
    if (ok[0] && ok[1]) {
      for (int k = 0; k < 2; k++) {
        saved.emg_rest[k] = rest[k]; saved.emg_contr[k] = contr[k];
        emg_site[k].rest_mV = rest[k]; emg_site[k].contr_mV = contr[k]; emg_site[k].active = false; emg_site[k].effort = 0;
      }
      saved.cal_valid = true;
      storage_save();                              // kept at once: a power cut should not lose a calibration
      led_force(LED_OFF, LP_STEADY, 0);
      return true;
    }
    buzz(BZ_REJECTED); led_force(LED_RED, LP_SLOW, 60000);   // the user moves the electrode, then it repeats
  }
  led_force(LED_OFF, LP_STEADY, 0);
  return false;                                    // the caller raises F_EMG_WEAK
}

// ---- latency check (bring-up B12): from effort rising above EMG_ON to the first encoder count ----
// Targets: LATENCY_GENERAL_MAX_MS and LATENCY_FINE_MAX_MS. The result is an event line in the log.
void emg_latency_track() {
  static bool waiting = false, prev_on = false;
  static uint32_t t0 = 0;
  static int32_t c0[N_DIGITS];
  uint32_t now = millis();
  bool on = emg_site[0].effort > 0 || emg_site[1].effort > 0;
  if (on && !prev_on && !waiting) { waiting = true; t0 = now; for (int d = 0; d < N_DIGITS; d++) c0[d] = digit[d].count; }
  prev_on = on;
  if (!waiting) return;
  for (int d = 0; d < N_DIGITS; d++) {
    if (abs(digit[d].count - c0[d]) >= 2) {
      uint32_t ms = now - t0;
      uint32_t limit = mode == FINE ? LATENCY_FINE_MAX_MS : LATENCY_GENERAL_MAX_MS;
      log_eventf("latency %lu ms (%s mode, target %lu ms) %s", (unsigned long)ms, mode == FINE ? "Fine" : "General",
                 (unsigned long)limit, ms <= limit ? "ok" : "TOO SLOW");
      waiting = false;
      return;
    }
  }
  if (now - t0 > 500) waiting = false;               // nothing moved (a digit that cannot move, or a hand-held digit)
}

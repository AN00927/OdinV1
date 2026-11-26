// commands.cpp - Document 3, section 5.12 (Commands). One parser for both serial and Bluetooth.
// Lines end with a newline. Every command prints "ok" or "# error ...".
// Commands that move a motor work only after `arm` (and then for ARM_TIMEOUT_S). `stop` always works.
#include "commands.h"
#include "state.h"
#include "config.h"
#include "pins.h"
#include "sensors.h"
#include "emg.h"
#include "modes.h"
#include "motors.h"
#include "contact.h"
#include "force.h"
#include "homing.h"
#include "haptics.h"
#include "safety.h"
#include "storage.h"
#include "logging.h"
#include "main.h"
#include <string.h>
#include <strings.h>
#include <stdlib.h>
#include <math.h>
#include "esp_system.h"

static LogSrc   cur_src = SRC_SERIAL;
static bool     in_cmd = false, stop_flag = false, inhibited = false;
static uint32_t armed_until = 0;
static char     lineS[120], lineB[120];
static size_t   nS = 0, nB = 0;

#define R(...) reply(cur_src, __VA_ARGS__)

bool bench_abort() { return in_cmd && stop_flag; }
bool motion_inhibited() { return inhibited; }
static bool armed() { return armed_until != 0 && (int32_t)(armed_until - millis()) > 0; }

// ---- helpers ----
static bool need_armed() {
  if (armed()) return true;
  R("# error not armed: type `arm` first (it lasts %lu s)", (unsigned long)ARM_TIMEOUT_S);
  return false;
}
static bool need_ready() {
  if (hand_state == RUN || hand_state == FAULT) return true;
  R("# error the hand is not ready yet (state %d)", (int)hand_state);
  return false;
}
static bool arg_digit(const char* s, int& d) {
  char* end; long v = strtol(s, &end, 10);
  if (end == s || *end || v < 0 || v >= N_DIGITS) { R("# error digit must be 0..4 (0 thumb, 1 index, 2 middle, 3 ring, 4 little)"); return false; }
  d = (int)v; return true;
}
static bool arg_num(const char* s, float& v) {
  char* end; v = strtof(s, &end);
  if (end == s || *end || isnan(v)) { R("# error '%s' is not a number", s); return false; }
  return true;
}

void bench_drive(int d) {                            // called each pass for a digit under bench control
  DigitData& s = digit[d];
  if (!armed()) { s.bench = 0; enter_hold(d); return; }          // the arm window ended: the bench drive ends
  if (s.bench == 1) { motor_apply(d, s.bench_value); stall_rule(d); }
  else if (s.bench == 2) {
    if (move_step(d, s.bench_value)) { s.bench = 0; enter_hold(d); } else stall_rule(d);
  }
}

static void bench_end(int d) { digit[d].bench = 0; enter_hold(d); }

// =====================================================================================================
// Commands
// =====================================================================================================
static void cmd_help() {
  R("Odin hand commands (every one prints ok or # error ...). Motor commands need `arm` first.\n"
    "  help | ?                one status line, with the column names\n"
    "  get [name] | set <name> <value> | save | defaults    read / change / keep / restore constants\n"
    "  log <hz|off> | usb on|off          fast log rate | USB logging\n"
    "  arm | disarm | stop | coast | resume   allow motor commands | forbid | brake all | coast all | let the hand drive again\n"
    "  mode g|f | pattern <1-4>           change mode | pick a Fine pattern (armed)\n"
    "  cal | fsrcal <d> <N>|clear         muscle calibration (armed) | one pad calibration point\n"
    "  home [d|all] | newtendon <d>       homing | after a tendon was renewed (armed)\n"
    "  d <d> <duty> | goto <d> <frac>     drive a digit at a duty | move to a fraction of travel (armed)\n"
    "  t2 <d> <duty> <ms> | t3 <d> <duty> <ms> <s> b|c | t5 <d> <n> [duty]   bench tests (armed)\n"
    "  emg <s> [m] | mux                  stream the muscle sensors | print every mux channel\n"
    "  buzz <name> [n] | led <name>       play a buzz | show an LED pattern\n"
    "  digitcal <d> R|spv|tpa|gear|spool|travel|sign <value> | digitcal <d> clear   measured numbers per digit (T2, K1, B2)\n"
    "  reboot | shutdown | wdttest        restart | the normal power-down (parks the digits) | freeze the loop on purpose (armed; bring-up B2)");
}

static void on_tunable_changed(const Tunable* t) {
  if (!strcmp(t->name, "INA_AVG")) ina_init();
  else if (!strcmp(t->name, "WDT_TIMEOUT_MS")) wdt_start(WDT_TIMEOUT_MS);
  else if (!strcmp(t->name, "R_WINDING_OHM") || !strcmp(t->name, "STALL_CURRENT_A") || !strcmp(t->name, "SPEED_PER_VOLT") ||
           !strcmp(t->name, "STALL_TORQUE_KGCM") || !strcmp(t->name, "GEAR_TORQUE_LIMIT_KGCM")) digit_params_refresh();
}

static void cmd_get(int argc, char** argv) {
  if (argc < 2) {                                    // list the names, a few per line
    char b[200]; int k = 0;
    for (int i = 0; i < N_TUNABLES; i++) {
      k += snprintf(b + k, sizeof b - k, "%s ", TUNABLES[i].name);
      if (k > 150 || i == N_TUNABLES - 1) { R("# %s", b); k = 0; }
    }
    return;
  }
  const Tunable* t = tunable_find(argv[1]);
  if (!t) { R("# error no constant called %s", argv[1]); return; }
  char b[300]; tunable_describe(t, b, sizeof b);
  R("%s", b);
}

static void cmd_set(int argc, char** argv) {
  if (argc < 3) { R("# error usage: set <name> <value>"); return; }
  const Tunable* t = tunable_find(argv[1]);
  if (!t) { R("# error no constant called %s", argv[1]); return; }
  const char* e = tunable_set(t, argv[2]);
  if (e) {
    if (t->kind == K_MAX) R("# error %s (ceiling %g)", e, (double)t->limit);
    else if (t->kind == K_MIN) R("# error %s (floor %g)", e, (double)t->limit);
    else R("# error %s", e);
    return;
  }
  on_tunable_changed(t);
  char b[300]; tunable_describe(t, b, sizeof b);
  R("ok %s", b);
}

static void cmd_stop(bool brake) {
  stop_flag = true; inhibited = true; armed_until = 0;
  for (int d = 0; d < N_DIGITS; d++) digit[d].bench = 0;
  if (brake) motor_brake_all(); else motor_coast_all();
  R("ok %s; the hand will not drive until `resume` or `arm`", brake ? "all motors braked" : "all motors coasting");
}

static void cmd_mux() {
  sensors_request_mux_scan();
  float v[16]; uint32_t t0 = millis();
  while (!sensors_mux_scan_ready(v)) { run_pass(); if (millis() - t0 > 200) { R("# error the sensing task did not answer"); return; } }
  char b[260]; int k = 0;
  for (int ch = 0; ch < 16; ch++) k += snprintf(b + k, sizeof b - k, "%d:%.0f ", ch, (double)v[ch]);
  R("# mux mV  %s", b);
}

static void cmd_cal() {
  if (!need_armed() || !need_ready()) return;
  HandState prior = hand_state;
  motor_brake_all();
  hand_state = CALIBRATE;
  bool ok = emg_calibrate();
  hand_state = prior;
  if (ok) R("ok calibrated"); else { raise_fault(F_EMG_WEAK); R("# error a muscle site is too weak: move the electrode and try again"); }
}

static void cmd_fsrcal(int argc, char** argv) {
  int d; if (argc < 3 || !arg_digit(argv[1], d)) { if (argc < 3) R("# error usage: fsrcal <d> <newtons>|clear"); return; }
  if (!strcasecmp(argv[2], "clear")) { fsr_clear(d); storage_save(); R("ok"); return; }
  float n; if (!arg_num(argv[2], n)) return;
  if (!fsr_add_point(d, n)) { R("# error the table is full (%d points): `fsrcal %d clear` first", FSR_CAL_POINTS, d); return; }
  storage_save();
  R("ok pad %d: %d point(s); this one is %.0f mV = %.2f N", d, saved.fsr[d].n, (double)snap.pad_mV[d], (double)n);
}

static void cmd_home(int argc, char** argv) {
  if (!need_armed() || !need_ready()) return;
  motor_brake_all(); stop_flag = false;
  bool ok;
  if (argc < 2 || !strcasecmp(argv[1], "all")) ok = home_all();
  else { int d; if (!arg_digit(argv[1], d)) return; ok = home_digit(d); }
  if (ok) {
    for (int d = 0; d < N_DIGITS; d++)
      R("# digit %d: open %ld closed %ld creep %.2f mm%s", d, (long)digit[d].count_open, (long)digit[d].count_closed,
        (double)digit[d].creep_mm, digit[d].state == D_DISABLED ? " (DISABLED)" : "");
    R("ok");
  } else R("# error homing did not finish (fault %s)", fault_name(fault_code));
}

static void cmd_d(int argc, char** argv) {
  int d; float duty;
  if (argc < 3 || !arg_digit(argv[1], d) || !arg_num(argv[2], duty)) { if (argc < 3) R("# error usage: d <digit> <duty>"); return; }
  if (!need_armed() || !need_ready()) return;
  inhibited = false;
  duty = duty > 1 ? 1 : (duty < -1 ? -1 : duty);
  digit[d].bench = 1; digit[d].bench_value = duty;
  R("ok digit %d at duty %.3f (cap %.2f V at %.2f V); `stop` ends it", d, (double)duty, (double)volt_cap(d), (double)battery_V());
}

static void cmd_goto(int argc, char** argv) {
  int d; float f;
  if (argc < 3 || !arg_digit(argv[1], d) || !arg_num(argv[2], f)) { if (argc < 3) R("# error usage: goto <digit> <fraction 0..1>"); return; }
  if (!need_armed() || !need_ready()) return;
  if (!digit[d].homed) { R("# error digit %d is not homed", d); return; }
  inhibited = false;
  digit[d].bench = 2; digit[d].bench_value = f < 0 ? 0 : (f > 1 ? 1 : f); digit[d].state = D_POSE;
  R("ok");
}

// T2: run at a duty for a time, CSV every pass (5 ms). No load: speed and no-load current. Against a hanging
// weight: pull against current, and the stall.
static void cmd_t2(int argc, char** argv) {
  int d; float duty, ms;
  if (argc < 4 || !arg_digit(argv[1], d) || !arg_num(argv[2], duty) || !arg_num(argv[3], ms)) { if (argc < 4) R("# error usage: t2 <digit> <duty> <ms>"); return; }
  if (!need_armed() || !need_ready()) return;
  motor_brake_all(); stop_flag = false; inhibited = false;
  duty = duty > 1 ? 1 : (duty < -1 ? -1 : duty);
  R("# T2 start\nms,count,speed_cps,duty,mA_supply,vbat,pad_mV,emg1_mV,emg2_mV");
  digit[d].bench = 3; digit[d].bench_value = duty;
  uint32_t t0 = millis();
  while (millis() - t0 < (uint32_t)ms && !stop_flag) {
    run_pass(5);
    motor_apply(d, duty);
    bool stalled = stall_rule(d);
    R("%lu,%ld,%.0f,%.3f,%.1f,%.3f,%.0f,%.0f,%.0f", (unsigned long)(millis() - t0), (long)digit[d].count, (double)digit[d].speed_cps,
      (double)digit[d].duty_applied, (double)(total_current_A * 1000), (double)battery_V(), (double)snap.pad_mV[d],
      (double)snap.emg_mV[0], (double)snap.emg_mV[1]);
    if (stalled || hand_state == FAULT) break;
  }
  bench_end(d);
  R("# T2 end\nok");
}

// T3: pull against the load for driveMs, then brake (or coast) and log creep for holdS seconds.
// Pass: creep <= T3_CREEP_PASS_MM of tendon in 60 s braked (study 09).
static void cmd_t3(int argc, char** argv) {
  int d; float duty, drive_ms, hold_s;
  if (argc < 6 || !arg_digit(argv[1], d) || !arg_num(argv[2], duty) || !arg_num(argv[3], drive_ms) || !arg_num(argv[4], hold_s)) {
    if (argc < 6) R("# error usage: t3 <digit> <duty> <ms> <s> b|c");
    return;
  }
  bool brake = argv[5][0] == 'b' || argv[5][0] == 'B';
  if (!need_armed() || !need_ready()) return;
  motor_brake_all(); stop_flag = false; inhibited = false;
  duty = duty > 1 ? 1 : (duty < -1 ? -1 : duty);
  R("# T3 start: pulling");
  digit[d].bench = 3; digit[d].bench_value = duty;
  uint32_t t0 = millis();
  while (millis() - t0 < (uint32_t)drive_ms && !stop_flag) { run_pass(); motor_apply(d, duty); stall_rule(d); }
  if (stop_flag) { bench_end(d); R("# T3 stopped"); return; }
  digit[d].bench = 0;
  int32_t c0 = digit[d].count;
  if (brake) motor_brake(d); else motor_coast(d);
  R("# T3 %s now; start count %ld\ns,count,creep_counts,creep_mm", brake ? "BRAKED" : "COASTING", (long)c0);
  uint32_t t1 = millis(); int32_t last = c0; uint32_t sec = 0;
  while (!stop_flag) {
    run_pass();
    uint32_t el = millis() - t1;
    if (el >= sec * 1000UL) {
      last = digit[d].count;
      R("%lu,%ld,%ld,%.3f", (unsigned long)sec, (long)last, (long)(last - c0), (double)fabsf((float)(last - c0) * mm_per_count(d)));
      if (sec >= (uint32_t)hold_s) break;
      sec++;
    }
  }
  float creep = fabsf((float)(last - c0)) * mm_per_count(d);
  if (hold_s >= 60) R("# T3 creep %.3f mm in %.0f s: %s (pass is %.1f mm in 60 s)", (double)creep, (double)hold_s,
                      creep <= T3_CREEP_PASS_MM ? "PASS" : "FAIL", (double)T3_CREEP_PASS_MM);
  else R("# T3 creep %.3f mm in %.0f s (run 60 s or more for a verdict)", (double)creep, (double)hold_s);
  bench_end(d);
  R("ok");
}

// T5: cycle between the open and closed counts n times; log the close time of each cycle.
static bool bench_move(int d, int32_t target, float dmax, uint32_t timeout_ms) {
  uint32_t t0 = millis();
  while (millis() - t0 < timeout_ms && !stop_flag) {
    run_pass();
    float e = (float)(target - digit[d].count);
    if (fabsf(e) < 40) { motor_brake(d); return true; }
    float duty = dmax * constrain(e / 600.0f, -1.0f, 1.0f);
    if (fabsf(duty) < DUTY_MIN_MOVE) duty = duty > 0 ? DUTY_MIN_MOVE : -DUTY_MIN_MOVE;
    digit[d].bench_value = duty;
    motor_apply(d, duty);
    if (stall_rule(d)) return false;
  }
  motor_brake(d);
  return false;
}
static void cmd_t5(int argc, char** argv) {
  int d; float n, duty = 0.6f;
  if (argc < 3 || !arg_digit(argv[1], d) || !arg_num(argv[2], n)) { if (argc < 3) R("# error usage: t5 <digit> <cycles> [duty]"); return; }
  if (argc >= 4 && !arg_num(argv[3], duty)) return;
  if (!need_armed() || !need_ready()) return;
  if (!digit[d].homed) { R("# error digit %d is not homed", d); return; }
  motor_brake_all(); stop_flag = false; inhibited = false;
  int32_t open_c = digit[d].count_open + (int32_t)OPEN_MARGIN_COUNTS, closed_c = digit[d].count_closed - (int32_t)CLOSE_MARGIN_COUNTS;
  digit[d].bench = 3; digit[d].bench_value = 0;
  R("cycle,close_ms,open_ms,peak_mA");
  for (int i = 1; i <= (int)n && !stop_flag; i++) {
    uint32_t t0 = millis(); float peak = 0;
    bool ok = false;
    // close, tracking the peak current
    uint32_t tt = millis();
    while (true) {
      ok = bench_move(d, closed_c, duty, 200);
      if (total_current_A * 1000 > peak) peak = total_current_A * 1000;
      if (ok || stop_flag || millis() - tt > 4000 || digit[d].duty_applied == 0) break;
    }
    if (!ok) { R("# T5: close failed (stall, timeout or stop)"); break; }
    uint32_t tc = millis() - t0;
    wait_ms(150);
    t0 = millis();
    if (!bench_move(d, open_c, duty, 4000)) { R("# T5: open failed"); break; }
    R("%d,%lu,%lu,%.0f", i, (unsigned long)tc, (unsigned long)(millis() - t0), (double)peak);
    wait_ms(150);
  }
  bench_end(d);
  R("ok");
}

// T6: stream both muscle-sensor envelopes at 200 Hz. With `m` the motors run (UNHOOK THE TENDONS: the point is
// to see whether motor noise reaches the muscle sensors).
static void cmd_emg(int argc, char** argv) {
  float s; bool motors = argc >= 3 && !strcasecmp(argv[2], "m");
  if (argc < 2 || !arg_num(argv[1], s)) { if (argc < 2) R("# error usage: emg <seconds> [m]"); return; }
  if (motors && (!need_armed() || !need_ready())) return;
  stop_flag = false;
  if (motors) { inhibited = false; for (int d = 0; d < N_DIGITS; d++) { digit[d].bench = 1; digit[d].bench_value = 0.4f; } }
  R("ms,emg1_mV,emg2_mV");
  uint32_t t0 = millis(), last = 0;
  while (millis() - t0 < (uint32_t)(s * 1000.0f) && !stop_flag) {
    run_pass(SENSE_PERIOD_MS);
    if (motors) for (int d = 0; d < N_DIGITS; d++) { motor_apply(d, 0.4f); stall_rule(d); }
    if (snap.stamp_ms != last) { last = snap.stamp_ms; R("%lu,%.0f,%.0f", (unsigned long)(millis() - t0), (double)snap.emg_mV[0], (double)snap.emg_mV[1]); }
  }
  if (motors) for (int d = 0; d < N_DIGITS; d++) bench_end(d);
  R("ok");
}

static void cmd_digitcal(int argc, char** argv) {
  int d; if (argc < 3 || !arg_digit(argv[1], d)) { if (argc < 3) R("# error usage: digitcal <d> R|spv|tpa|gear|spool|travel|sign <value>  (or clear)"); return; }
  if (!strcasecmp(argv[2], "clear")) {
    saved.gear_ratio[d] = saved.spool_r_mm[d] = saved.R_winding[d] = saved.speed_per_volt[d] = saved.torque_per_amp[d] = 0;
    saved.travel_counts[d] = 0; saved.enc_sign[d] = 0;
  } else {
    float v; if (argc < 4 || !arg_num(argv[3], v)) { if (argc < 4) R("# error a value is needed"); return; }
    if (!strcasecmp(argv[2], "R")) saved.R_winding[d] = v;
    else if (!strcasecmp(argv[2], "spv")) saved.speed_per_volt[d] = v;
    else if (!strcasecmp(argv[2], "tpa")) saved.torque_per_amp[d] = v;
    else if (!strcasecmp(argv[2], "gear")) saved.gear_ratio[d] = v;
    else if (!strcasecmp(argv[2], "spool")) saved.spool_r_mm[d] = v;
    else if (!strcasecmp(argv[2], "travel")) saved.travel_counts[d] = v;
    else if (!strcasecmp(argv[2], "sign")) saved.enc_sign[d] = v < 0 ? -1 : 1;
    else { R("# error field must be R, spv, tpa, gear, spool, travel or sign"); return; }
  }
  digit_params_refresh(); storage_save();
  const DigitData& s = digit[d];
  R("ok digit %d: R %.2f ohm, %.0f cps/V, %.2f kgcm/A, gear 1:%.0f, spool %.2f mm, travel %.0f counts (%.5f mm/count), sign %d",
    d, (double)s.R_winding, (double)s.speed_per_volt, (double)s.torque_per_amp, (double)s.gear_ratio, (double)s.spool_r_mm,
    (double)s.travel_counts, (double)mm_per_count(d), saved.enc_sign[d] < 0 ? -1 : 1);
}

// =====================================================================================================
// Dispatch
// =====================================================================================================
static void run_command(char* line, bool restricted) {
  char* argv[8]; int argc = 0;
  char* save = nullptr;
  for (char* t = strtok_r(line, " \t\r", &save); t && argc < 8; t = strtok_r(nullptr, " \t\r", &save)) argv[argc++] = t;
  if (argc == 0) return;
  const char* c = argv[0];
  if (!strcasecmp(c, "stop")) { cmd_stop(true); return; }                  // always allowed, even while a test runs
  if (!strcasecmp(c, "coast")) { cmd_stop(false); return; }
  if (restricted) { R("# busy: only `stop` and `coast` work while a test or sequence is running"); return; }
  in_cmd = true;
  if (!strcmp(c, "?")) { log_fast_header(cur_src); log_fast_now(cur_src); }
  else if (!strcasecmp(c, "help")) cmd_help();
  else if (!strcasecmp(c, "get")) cmd_get(argc, argv);
  else if (!strcasecmp(c, "set")) cmd_set(argc, argv);
  else if (!strcasecmp(c, "save")) { bool a = storage_save_tuned(); storage_save(); if (a) R("ok saved"); else R("# error flash write failed"); }
  else if (!strcasecmp(c, "defaults")) { tunable_defaults(); storage_clear_tuned(); digit_params_refresh(); R("ok starting values restored"); }
  else if (!strcasecmp(c, "log")) {
    if (argc < 2) R("# error usage: log <hz|off>");
    else if (!strcasecmp(argv[1], "off")) { LOG_HZ = 0; R("ok"); }
    else { float v; if (arg_num(argv[1], v)) { LOG_HZ = (uint32_t)(v < 0 ? 0 : (v > 200 ? 200 : v)); R("ok %lu Hz", (unsigned long)LOG_HZ); } }
  }
  else if (!strcasecmp(c, "usb")) { if (argc < 2) R("# error usage: usb on|off"); else { usb_log_on = !strcasecmp(argv[1], "on"); R("ok"); } }
  else if (!strcasecmp(c, "arm")) { armed_until = millis() + ARM_TIMEOUT_S * 1000UL; inhibited = false; R("ok armed for %lu s", (unsigned long)ARM_TIMEOUT_S); }
  else if (!strcasecmp(c, "disarm")) { armed_until = 0; for (int d = 0; d < N_DIGITS; d++) if (digit[d].bench) { digit[d].bench = 0; enter_hold(d); } R("ok"); }
  else if (!strcasecmp(c, "resume")) { inhibited = false; R("ok"); }
  else if (!strcasecmp(c, "mode")) {
    if (argc < 2 || !need_armed() || !need_ready()) { if (argc < 2) R("# error usage: mode g|f"); }
    else { request_mode(tolower(argv[1][0]) == 'f' ? FINE : GENERAL); R("ok"); }
  }
  else if (!strcasecmp(c, "pattern")) {
    float n;
    if (argc < 2 || !arg_num(argv[1], n)) { if (argc < 2) R("# error usage: pattern <1-4>"); }
    else if (need_armed() && need_ready()) { request_pattern((int)n); R("ok"); }
  }
  else if (!strcasecmp(c, "cal")) cmd_cal();
  else if (!strcasecmp(c, "fsrcal")) cmd_fsrcal(argc, argv);
  else if (!strcasecmp(c, "home")) cmd_home(argc, argv);
  else if (!strcasecmp(c, "newtendon")) {
    int d; if (argc < 2) R("# error usage: newtendon <digit>");
    else if (arg_digit(argv[1], d) && need_armed()) { new_tendon(d); R("ok digit %d: creep 0, parked reference set. Run `home %d` next.", d, d); }
  }
  else if (!strcasecmp(c, "d")) cmd_d(argc, argv);
  else if (!strcasecmp(c, "goto")) cmd_goto(argc, argv);
  else if (!strcasecmp(c, "t2")) cmd_t2(argc, argv);
  else if (!strcasecmp(c, "t3")) cmd_t3(argc, argv);
  else if (!strcasecmp(c, "t5")) cmd_t5(argc, argv);
  else if (!strcasecmp(c, "emg")) cmd_emg(argc, argv);
  else if (!strcasecmp(c, "mux")) cmd_mux();
  else if (!strcasecmp(c, "buzz")) {
    if (argc < 2) R("# error usage: buzz <click|ready|mode_fine|mode_general|pending|cancelled|pattern [n]|thumb_hint|slip|low_batt|fault|rejected|power_off|cal_relax|cal_site [n]>");
    else if (buzz_by_name(argv[1], argc >= 3 ? atoi(argv[2]) : 1)) R("ok"); else R("# error unknown buzz name");
  }
  else if (!strcasecmp(c, "led")) {
    if (argc < 2) R("# error usage: led <off|red|red_slow|red_fast|green|heartbeat|amber|amber_fast|auto>");
    else if (led_by_name(argv[1])) R("ok"); else R("# error unknown LED pattern");
  }
  else if (!strcasecmp(c, "digitcal")) cmd_digitcal(argc, argv);
  else if (!strcasecmp(c, "wdttest")) {                  // bring-up B2: the board must reset within WDT_TIMEOUT_MS and every motor must coast
    if (need_armed()) { R("# freezing the control loop: the board should reset within %lu ms", (unsigned long)WDT_TIMEOUT_MS); wait_ms(50); for (;;) { } }
  }
  else if (!strcasecmp(c, "reboot")) { motor_coast_all(); R("ok restarting"); wait_ms(150); esp_restart(); }
  else if (!strcasecmp(c, "shutdown")) { R("ok shutting down"); shutdown(true); }
  else R("# error unknown command '%s'; type help", c);
  in_cmd = false;
}

static void feed_char(char ch, char* line, size_t& n, size_t cap, LogSrc src) {
  if (ch == '\n' || ch == '\r') {
    if (n == 0) return;
    line[n] = 0; n = 0;
    LogSrc keep = cur_src; cur_src = src;
    run_command(line, in_cmd);                       // inside a running command only stop and coast get through
    cur_src = keep;
  } else if (n + 1 < cap) line[n++] = ch;
}

void handle_commands() {
  while (Serial.available()) feed_char((char)Serial.read(), lineS, nS, sizeof lineS, SRC_SERIAL);
  char tmp[64]; size_t k;
  while ((k = ble_rx_read(tmp, sizeof tmp)) > 0) for (size_t i = 0; i < k; i++) feed_char(tmp[i], lineB, nB, sizeof lineB, SRC_BLE);
}

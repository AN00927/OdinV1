// motors.cpp - Document 3, section 5.4 (Motors and encoders).
//
// PWM: one LEDC channel per motor, moved to the other pin when the motor reverses (Document 3, section 3.2);
// MCPWM is the fallback if bring-up B2 finds the pin swap unsatisfactory. Raw ESP-IDF LEDC and GPIO-matrix
// calls are used so that no Arduino pin bookkeeping gets in the way of moving a channel between pins.
// Encoders: PCNT units 0..3 (hardware counting, extended past 16 bits by the driver) for digits 0..3, pin
// interrupts with the bench firmware's quadrature table for digit 4.
#include "motors.h"
#include "state.h"
#include "config.h"
#include "pins.h"
#include "sensors.h"
#include "safety.h"
#include "logging.h"
#include <Wire.h>
#include <math.h>
#include "driver/ledc.h"
#include "driver/gpio.h"
#include "driver/pulse_cnt.h"
#include "esp_rom_gpio.h"
#include "soc/gpio_sig_map.h"

bool  ina_ok = false;
float total_current_A = 0, ina_bus_V = 0, current_scale = 1.0f;
uint32_t ina_us_max = 0;
static uint8_t ina_fail = 0;

// =====================================================================================================
// Pins and PWM
// =====================================================================================================
static const ledc_mode_t LMODE = LEDC_LOW_SPEED_MODE;
static const int VIB_CH = N_DIGITS;                  // LEDC channel 5 = vibration gate
static int8_t  dir_applied[N_DIGITS];                // 0 = both pins static (brake or coast), +1 / -1 = PWM running
static int     routed[N_DIGITS];                     // pin that currently carries the LEDC channel, or -1

static void pin_static(int pin, int level) {         // a plain output at a fixed level (takes the pin off LEDC)
  gpio_set_level((gpio_num_t)pin, level);
  esp_rom_gpio_connect_out_signal(pin, SIG_GPIO_OUT_IDX, false, false);
  gpio_set_direction((gpio_num_t)pin, GPIO_MODE_OUTPUT);
}

static uint32_t pwm_max() { return (1u << PWM_BITS) - 1; }

static void pwm_set(int ch, float frac_high) {       // frac_high = fraction of the period the pin is HIGH
  if (frac_high < 0) frac_high = 0;
  if (frac_high > 1) frac_high = 1;
  ledc_set_duty(LMODE, (ledc_channel_t)ch, (uint32_t)(frac_high * (float)pwm_max() + 0.5f));
  ledc_update_duty(LMODE, (ledc_channel_t)ch);
}

void motor_pins_safe() {
  for (int d = 0; d < N_DIGITS; d++) {
    pinMode(MOTOR_IN1[d], OUTPUT); digitalWrite(MOTOR_IN1[d], LOW);
    pinMode(MOTOR_IN2[d], OUTPUT); digitalWrite(MOTOR_IN2[d], LOW);
    dir_applied[d] = 0; routed[d] = -1;
  }
}

static void pwm_init() {
  ledc_timer_config_t t = {};
  t.speed_mode = LMODE; t.duty_resolution = (ledc_timer_bit_t)PWM_BITS; t.timer_num = LEDC_TIMER_0;
  t.freq_hz = PWM_FREQ_HZ; t.clk_cfg = LEDC_AUTO_CLK;
  ledc_timer_config(&t);
  ledc_timer_config_t tv = t;                         // the vibration gate has its own timer (same 20 kHz by default)
  tv.timer_num = LEDC_TIMER_1; tv.freq_hz = VIB_PWM_HZ;
  ledc_timer_config(&tv);
  for (int ch = 0; ch <= N_DIGITS; ch++) {
    ledc_channel_config_t c = {};
    c.gpio_num = ch < N_DIGITS ? MOTOR_IN2[ch] : PIN_VIB;
    c.speed_mode = LMODE; c.channel = (ledc_channel_t)ch;
    c.timer_sel = ch < N_DIGITS ? LEDC_TIMER_0 : LEDC_TIMER_1;
    c.duty = 0; c.hpoint = 0;
    ledc_channel_config(&c);
  }
  for (int d = 0; d < N_DIGITS; d++) {                // park every motor channel: both pins static LOW (coast)
    pin_static(MOTOR_IN2[d], LOW);
    pin_static(MOTOR_IN1[d], LOW);
    routed[d] = -1; dir_applied[d] = 0;
  }
}

void pwm_vib(float duty) { pwm_set(VIB_CH, duty); }

// =====================================================================================================
// Encoders
// =====================================================================================================
static pcnt_unit_handle_t pcnt_unit[4];
static volatile int32_t isr_count = 0;
static volatile uint8_t isr_state = 0;
static const int8_t QDEC[16] = {0, -1, +1, 0, +1, 0, 0, -1, -1, 0, 0, +1, 0, +1, -1, 0};

static void IRAM_ATTR enc4_isr() {                     // digit 4: the 5th encoder, 4x quadrature table
  uint8_t s = (digitalRead(PIN_ENC_A[4]) << 1) | digitalRead(PIN_ENC_B[4]);
  isr_count += QDEC[(isr_state << 2) | s];
  isr_state = s;
}

static void encoders_init() {
  for (int d = 0; d < 4; d++) {
    pcnt_unit_config_t uc = {};
    uc.low_limit = -32768; uc.high_limit = 32767; uc.flags.accum_count = 1;
    if (pcnt_new_unit(&uc, &pcnt_unit[d]) != ESP_OK) { log_event("PCNT unit failed", d); continue; }
    pcnt_glitch_filter_config_t fc = {};
    fc.max_glitch_ns = 1000;                           // ignore pulses shorter than 1 us (edge noise)
    pcnt_unit_set_glitch_filter(pcnt_unit[d], &fc);
    pcnt_chan_config_t ca = {}; ca.edge_gpio_num = PIN_ENC_A[d]; ca.level_gpio_num = PIN_ENC_B[d];
    pcnt_chan_config_t cb = {}; cb.edge_gpio_num = PIN_ENC_B[d]; cb.level_gpio_num = PIN_ENC_A[d];
    pcnt_channel_handle_t cha, chb;
    pcnt_new_channel(pcnt_unit[d], &ca, &cha);
    pcnt_new_channel(pcnt_unit[d], &cb, &chb);
    // The standard 4x quadrature setup: A edges counted with B as the direction level, and the reverse.
    pcnt_channel_set_edge_action(cha, PCNT_CHANNEL_EDGE_ACTION_DECREASE, PCNT_CHANNEL_EDGE_ACTION_INCREASE);
    pcnt_channel_set_level_action(cha, PCNT_CHANNEL_LEVEL_ACTION_KEEP, PCNT_CHANNEL_LEVEL_ACTION_INVERSE);
    pcnt_channel_set_edge_action(chb, PCNT_CHANNEL_EDGE_ACTION_INCREASE, PCNT_CHANNEL_EDGE_ACTION_DECREASE);
    pcnt_channel_set_level_action(chb, PCNT_CHANNEL_LEVEL_ACTION_KEEP, PCNT_CHANNEL_LEVEL_ACTION_INVERSE);
    // Watch points at both limits make the driver accumulate overflows (errors ignored if it already did).
    pcnt_unit_add_watch_point(pcnt_unit[d], uc.high_limit);
    pcnt_unit_add_watch_point(pcnt_unit[d], uc.low_limit);
    pcnt_unit_enable(pcnt_unit[d]);
    pcnt_unit_clear_count(pcnt_unit[d]);
    pcnt_unit_start(pcnt_unit[d]);
  }
  pinMode(PIN_ENC_A[4], INPUT_PULLUP); pinMode(PIN_ENC_B[4], INPUT_PULLUP);
  isr_state = (digitalRead(PIN_ENC_A[4]) << 1) | digitalRead(PIN_ENC_B[4]);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A[4]), enc4_isr, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B[4]), enc4_isr, CHANGE);
}

void read_encoders() {                                 // every control pass
  for (int d = 0; d < N_DIGITS; d++) {
    int32_t raw = 0;
    if (d < 4) { int v = 0; if (pcnt_unit[d]) pcnt_unit_get_count(pcnt_unit[d], &v); raw = v; }
    else { noInterrupts(); raw = isr_count; interrupts(); }
    int sign = saved.enc_sign[d] < 0 ? -1 : 1;         // bring-up B2 sets this so + duty gives a rising count
    digit[d].count = sign * raw;
  }
}

struct SpeedHist { int32_t c[8]; uint32_t t[8]; uint8_t head; uint8_t n; };
static SpeedHist sh[N_DIGITS];

void update_speeds() {                                 // over a ~20 ms window, lightly smoothed
  uint32_t now = micros();
  for (int d = 0; d < N_DIGITS; d++) {
    SpeedHist& h = sh[d];
    h.head = (h.head + 1) & 7; h.c[h.head] = digit[d].count; h.t[h.head] = now; if (h.n < 8) h.n++;
    int32_t c0 = digit[d].count; uint32_t dt = 0;
    for (uint8_t k = 1; k < h.n; k++) {                // walk back to the entry that is at least 18 ms old
      uint8_t i = (h.head - k) & 7;
      dt = now - h.t[i]; c0 = h.c[i];
      if (dt >= 18000) break;
    }
    float raw = dt > 0 ? (float)(digit[d].count - c0) * 1e6f / (float)dt : 0.0f;
    digit[d].speed_cps = 0.5f * digit[d].speed_cps + 0.5f * raw;
  }
}

float mm_per_count(int d) {
  return 2.0f * (float)M_PI * digit[d].spool_r_mm / ((float)COUNTS_PER_MOTOR_TURN * digit[d].gear_ratio);
}
float position_fraction(int d) {                       // 0 = open count, 1 = closed count
  float span = (float)(digit[d].count_closed - digit[d].count_open);
  if (fabsf(span) < 1.0f) return 0;
  float f = (float)(digit[d].count - digit[d].count_open) / span;
  return f < 0 ? 0 : (f > 1 ? 1 : f);
}
int32_t count_at(int d, float frac) {
  return digit[d].count_open + (int32_t)(frac * (float)(digit[d].count_closed - digit[d].count_open));
}

void digit_params_refresh() {
  for (int d = 0; d < N_DIGITS; d++) {
    DigitData& s = digit[d];
    s.gear_ratio = saved.gear_ratio[d] > 0 ? saved.gear_ratio[d] : DEF_GEAR_RATIO;
    s.spool_r_mm = saved.spool_r_mm[d] > 0 ? saved.spool_r_mm[d] : DEF_SPOOL_R_MM;
    s.R_winding = saved.R_winding[d] > 0 ? saved.R_winding[d] : R_WINDING_OHM;
    s.speed_per_volt = saved.speed_per_volt[d] > 0 ? saved.speed_per_volt[d] : SPEED_PER_VOLT;
    // torque_per_amp defaults to (stall torque from the listing) / STALL_CURRENT_A until T2 replaces it
    s.torque_per_amp = saved.torque_per_amp[d] > 0 ? saved.torque_per_amp[d] : STALL_TORQUE_KGCM / STALL_CURRENT_A;
    s.gear_I_cap = GEAR_TORQUE_LIMIT_KGCM / s.torque_per_amp;
    // travel_counts_for(d): measured counts (T2, K1) if saved, else calculated (TRAVEL_COUNTS in the table)
    s.travel_counts = saved.travel_counts[d] > 0 ? saved.travel_counts[d]
                      : (d == THUMB ? THUMB_TRAVEL_MM : TRAVEL_MM) / mm_per_count(d);
  }
}

// =====================================================================================================
// Motor drive
// =====================================================================================================
float battery_V() {
  if (ina_ok && ina_bus_V >= 3.0f) return ina_bus_V;
  return battery_mux_V();
}
float battery_V_safe() { float v = battery_V(); return v < 3.0f ? 3.0f : v; }

float volt_cap(int d) {
  return (digit[d].state == D_GRIP || digit[d].state == D_HOLD) ? VCAP_FORCE_V : VCAP_FREE_V;
}

void motor_brake(int d) {                              // both pins HIGH
  if (routed[d] >= 0) { pin_static(routed[d], HIGH); routed[d] = -1; }
  pin_static(MOTOR_IN1[d], HIGH); pin_static(MOTOR_IN2[d], HIGH);
  dir_applied[d] = 0; digit[d].duty_applied = 0;
}
void motor_coast(int d) {                              // both pins LOW
  if (routed[d] >= 0) { pin_static(routed[d], LOW); routed[d] = -1; }
  pin_static(MOTOR_IN1[d], LOW); pin_static(MOTOR_IN2[d], LOW);
  dir_applied[d] = 0; digit[d].duty_applied = 0;
}
void motor_brake_all() { for (int d = 0; d < N_DIGITS; d++) motor_brake(d); }
void motor_coast_all() { for (int d = 0; d < N_DIGITS; d++) motor_coast(d); }

static float move_toward(float cur, float target, float step) {
  if (target > cur + step) return cur + step;
  if (target < cur - step) return cur - step;
  return target;
}

void motor_apply(int d, float duty) {                  // duty: wanted average-voltage fraction, -1..+1, + = close
  float cap = volt_cap(d) / battery_V_safe();
  if (cap > 1.0f) cap = 1.0f;
  duty *= current_scale;                               // <= 1, from the total-current rule
  duty = duty > cap ? cap : (duty < -cap ? -cap : duty);
  duty = move_toward(digit[d].duty_applied, duty, DUTY_SLEW_PER_TICK);   // ease on and off
  if (fabsf(duty) < 0.01f) duty = 0;
  int8_t want = duty > 0 ? 1 : (duty < 0 ? -1 : 0);
  if (want == 0) { motor_brake(d); return; }
  if (dir_applied[d] != 0 && want != dir_applied[d]) { motor_brake(d); return; }   // reversing: one brake pass first
  digit[d].duty_applied = duty;
  // DRV8833 slow decay: one input held HIGH, the other pulsed; the motor is driven while the pulsed input is LOW.
  if (want > 0) {
    pwm_set(d, 1.0f - duty);
    if (routed[d] != MOTOR_IN2[d]) { pin_static(MOTOR_IN1[d], HIGH); ledc_set_pin(MOTOR_IN2[d], LMODE, (ledc_channel_t)d); routed[d] = MOTOR_IN2[d]; }
  } else {
    pwm_set(d, 1.0f + duty);
    if (routed[d] != MOTOR_IN1[d]) { pin_static(MOTOR_IN2[d], HIGH); ledc_set_pin(MOTOR_IN1[d], LMODE, (ledc_channel_t)d); routed[d] = MOTOR_IN1[d]; }
  }
  dir_applied[d] = want;
}

void motor_init() {
  for (int d = 0; d < N_DIGITS; d++) {
    digit[d].duty_applied = 0;
    sh[d].head = 0; sh[d].n = 0;
  }
  encoders_init();
  pwm_init();
  digit_params_refresh();
}

// =====================================================================================================
// Stall rule
// =====================================================================================================
static uint32_t stall_last[N_DIGITS];

bool stall_rule(int d) {                               // protects the gears when a digit is driven but not moving
  DigitData& s = digit[d];
  // NOT applied in D_GRIP or D_HOLD (the callers skip it): a stop against an object is intended there.
  if (fabsf(s.duty_applied) > STALL_DUTY_MIN && fabsf(s.speed_cps) < STALL_SPEED_CPS) {
    uint32_t t = millis(), dt = t - stall_last[d];     // real time since the last check (a bench test passes every 5 ms)
    if (dt > 50) dt = CONTROL_PERIOD_MS;               // first check after a gap
    stall_last[d] = t;
    s.stopped_ms += dt;
    uint32_t limit = (s.bench == 3 && fabsf(s.duty_applied) <= BENCH_DUTY_MAX) ? BENCH_STALL_MS : STALL_MS;   // t2/t3/t5 hold loads longer, as the bench firmware guard
    if (s.stopped_ms > limit) {
      motor_coast(d);
      s.stopped_ms = 0;
      uint32_t now = millis();
      bool twice = s.stall_t[1] != 0 && (now - s.stall_t[1]) < 10000;   // two stalls within 10 s
      s.stall_t[0] = s.stall_t[1]; s.stall_t[1] = now;
      log_event("stall rule: coast", d);
      if (twice) raise_digit_fault(F_STALL, d);
      return true;
    }
  } else { s.stopped_ms = 0; stall_last[d] = millis(); }
  return false;
}

// =====================================================================================================
// INA226 (no library), as bench_stage1
// =====================================================================================================
static bool inaWrite(uint8_t reg, uint16_t v) {
  Wire.beginTransmission((uint8_t)INA_ADDR); Wire.write(reg); Wire.write(v >> 8); Wire.write(v & 0xFF);
  return Wire.endTransmission() == 0;
}
static bool inaRead(uint8_t reg, int16_t& out) {
  Wire.beginTransmission((uint8_t)INA_ADDR); Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)INA_ADDR, 2) != 2) return false;
  int hi = Wire.read(), lo = Wire.read();
  out = (int16_t)((hi << 8) | lo);
  return true;
}

void ina_init() {
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  Wire.setTimeOut(5);                                  // a missing chip must not stall the control loop
  // Configuration: averaging INA_AVG (1, 4, 16, 64 ...), 1.1 ms bus and shunt conversions, continuous.
  // The averaging smooths the 20 kHz PWM ripple (slow decay: reading is about duty x motor current).
  uint16_t avg = INA_AVG >= 64 ? 3 : (INA_AVG >= 16 ? 2 : (INA_AVG >= 4 ? 1 : 0));
  uint16_t cfg = 0x4000 | (avg << 9) | (4 << 6) | (4 << 3) | 7;     // 16 samples gives the bench value 0x4527
  int16_t id = 0;
  ina_ok = inaWrite(0x00, cfg) && inaRead(0xFE, id) && (uint16_t)id == 0x5449;   // the device answers (TI id)
  ina_fail = 0;
}
bool ina_present() { return ina_ok; }

void ina_update() {                                    // every pass: one I2C read of two registers
  static uint32_t hard_since = 0;
  if (ina_ok) {
    uint32_t t0 = micros();
    int16_t sh_raw, bus_raw;
    if (inaRead(0x01, sh_raw) && inaRead(0x02, bus_raw)) {
      float shunt_mV = (float)sh_raw * 0.0025f;        // 2.5 uV per count
      total_current_A = fabsf(shunt_mV / SHUNT_OHM / 1000.0f);
      ina_bus_V = (float)bus_raw * 0.00125f;           // 1.25 mV per count
      ina_fail = 0;
    } else if (++ina_fail >= 20) {
      // Document 3 does not say what a vanished INA226 means mid-run. Closest safe behaviour: say so, fall back
      // to the mux battery reading, and keep running on the other limits (duty caps, stall rule, fuse).
      ina_ok = false; total_current_A = 0;
      log_event("INA226 lost: no total-current protection");
    }
    uint32_t us = micros() - t0;
    if (us > ina_us_max) ina_us_max = us;
  }
  if (total_current_A > I_TOTAL_MAX_A) {
    float s = current_scale * I_TOTAL_MAX_A / total_current_A;
    current_scale = s < 0.3f ? 0.3f : s;
  } else {
    current_scale += DUTY_SLEW_PER_TICK;
    if (current_scale > 1.0f) current_scale = 1.0f;
  }
  uint32_t now = millis();
  if (total_current_A > I_TOTAL_HARD_A) {
    if (hard_since == 0) hard_since = now ? now : 1;
    if (now - hard_since >= I_TOTAL_HARD_MS && hand_state != FAULT && hand_state != SHUTTING_DOWN) {
      hard_since = 0;
      raise_fault(F_TOTAL_CURRENT);
    }
  } else hard_since = 0;
}

// =====================================================================================
// Odin Pro V1 — Stage 1 bench firmware (one finger + one N20 drive + muscle sensors)
// =====================================================================================
// What it is: a test harness, not the hand's control program. It drives ONE motor through
// a DRV8833 board, counts its encoder, reads an INA226 (motor current + battery voltage),
// one fingertip pad and two muscle sensors, and runs the Stage 1 bench tests from typed
// commands, printing CSV lines you can paste into a spreadsheet.
//   T2  pull vs current, speed   -> "t2"
//   T3  hold without power       -> "t3"
//   T5  close time, cycling      -> "t5"
//   T6  muscle-signal quality    -> "emg"
// Board: ESP32-S3-DevKitC-1 (N8R2/N8), Arduino-ESP32 core 2.x or 3.x.
// STATUS: compiles cleanly (2026-11-22, PlatformIO espressif32 8.0.0 / Arduino-ESP32 3.3.12).
//         NOT YET RUN ON HARDWARE. One harmless warning on encISR (see firmware/README.md).
// Hardware design: research/trade-studies/06 and 07; tests: research/trade-studies/09.
// Type "help" in the Serial Monitor (115200 baud, "Newline" line ending).
// =====================================================================================

#include <Arduino.h>
#include <Wire.h>
#include <esp_task_wdt.h>

// ----------------------------------------------------------------- pins (Stage 1 only)
// The full hand uses a different pin map (research/components/electronics_power.md §3.2).
const int PIN_IN1   = 39;   // DRV8833 AIN1+BIN1 tied together (bridges in parallel)
const int PIN_IN2   = 40;   // DRV8833 AIN2+BIN2 tied together
const int PIN_ENC_A = 11;   // N20 Hall encoder A (power the encoder board from 3.3 V!)
const int PIN_ENC_B = 12;   // N20 Hall encoder B
const int PIN_EMG1  = 1;    // ADC1: flexor sensor envelope (keep it below ~2.8 V)
const int PIN_EMG2  = 2;    // ADC1: extensor sensor envelope
const int PIN_FSR   = 6;    // ADC1: fingertip pad divider (pad to 3.3 V, 10 k to GND)
const int PIN_SDA   = 8;    // I2C to the INA226
const int PIN_SCL   = 9;
const int PIN_BUZZ  = 47;   // vibration motor MOSFET gate
const int PIN_STOP  = 0;    // BOOT button = emergency stop (motor coasts)

// ----------------------------------------------------------------- settings (change here)
const uint32_t PWM_FREQ   = 20000;  // 20 kHz: silent
const uint8_t  PWM_BITS   = 10;     // 0..1023
const float    VCAP_DEF   = 6.0f;   // motor average-voltage cap (6 V motors; study 01, Q11)
const float    VBAT_NO_INA = 7.4f;  // assumed supply if no INA226 is found
const float    STALL_SPEED = 30.0f; // counts/s: below this the motor counts as stopped
const uint32_t STALL_MS_DEF = 300;  // stopped this long while driving = stall -> coast (gear safety)
const uint32_t STALL_MS_MAX = 3000; // longest stall the 'guard' command allows (bench holds: T2 weights, T5 scale)
const float    STALL_DUTY = 0.15f;  // stall guard only acts above this duty
const uint8_t  INA_ADDR   = 0x40;   // INA226 default address (A0, A1 to GND)
const float    SHUNT_OHM  = 0.1f;   // "R100" shunt on common INA226 boards

// ----------------------------------------------------------------- state
uint32_t stallMs = STALL_MS_DEF;    // stall guard time; the 'guard' command changes it (reset restores it)
volatile int32_t encCount = 0;
volatile uint8_t encState = 0;
float vcap = VCAP_DEF;
float duty = 0.0f;               // commanded duty, -1..+1 (+ = close/wind the tendon)
bool  brakeWhenIdle = true;      // idle = brake (true) or coast (false)
bool  inaOk = false;
uint32_t logEveryMs = 0, lastLog = 0;
int32_t lastCountForSpeed = 0; uint32_t lastSpeedMs = 0; float speedCps = 0.0f;
uint32_t stoppedSinceMs = 0;
int32_t homedClosed = 0; bool homed = false;
String line;

// ----------------------------------------------------------------- encoder (4x quadrature)
// One finger only, so pin interrupts are fine (<= ~15 k edges/s). The full hand uses the
// ESP32-S3 hardware pulse counters for four of the five motors (study 07).
static const int8_t QDEC[16] = {0, -1, +1, 0, +1, 0, 0, -1, -1, 0, 0, +1, 0, +1, -1, 0};
void IRAM_ATTR encISR() {
  uint8_t s = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
  encCount += QDEC[(encState << 2) | s];
  encState = s;
}
int32_t count() { noInterrupts(); int32_t c = encCount; interrupts(); return c; }
void zeroCount() { noInterrupts(); encCount = 0; interrupts(); }

// ----------------------------------------------------------------- PWM (core 2.x and 3.x)
const int CH_IN1 = 0, CH_IN2 = 1;   // used only by core 2.x
void pwmSetup() {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(PIN_IN1, PWM_FREQ, PWM_BITS);
  ledcAttach(PIN_IN2, PWM_FREQ, PWM_BITS);
#else
  ledcSetup(CH_IN1, PWM_FREQ, PWM_BITS); ledcAttachPin(PIN_IN1, CH_IN1);
  ledcSetup(CH_IN2, PWM_FREQ, PWM_BITS); ledcAttachPin(PIN_IN2, CH_IN2);
#endif
}
void pwmWrite(int pin, uint32_t v) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(pin, v);
#else
  ledcWrite(pin == PIN_IN1 ? CH_IN1 : CH_IN2, v);
#endif
}

// ----------------------------------------------------------------- INA226 (no library)
bool inaWrite(uint8_t reg, uint16_t v) {
  Wire.beginTransmission(INA_ADDR); Wire.write(reg); Wire.write(v >> 8); Wire.write(v & 0xFF);
  return Wire.endTransmission() == 0;
}
bool inaRead(uint8_t reg, int16_t &out) {
  Wire.beginTransmission(INA_ADDR); Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)INA_ADDR, 2) != 2) return false;
  out = (int16_t)((Wire.read() << 8) | Wire.read());
  return true;
}
void inaSetup() {
  // Config: average 16 samples, 1.1 ms bus + shunt conversion, continuous. The averaging
  // smooths the 20 kHz PWM ripple; reading ≈ duty × motor current (slow-decay PWM, study 06).
  inaOk = inaWrite(0x00, 0x4527);
}
float inaShuntmA() { int16_t r; return (inaOk && inaRead(0x01, r)) ? r * 0.0025f / SHUNT_OHM : NAN; }  // 2.5 µV/LSB
float inaBusV()    { int16_t r; return (inaOk && inaRead(0x02, r)) ? r * 0.00125f : NAN; }            // 1.25 mV/LSB
float vbat() { float v = inaBusV(); return (isnan(v) || v < 3.0f) ? VBAT_NO_INA : v; }

// ----------------------------------------------------------------- motor (slow-decay PWM)
// DRV8833: hold one input HIGH and PWM the other; the motor is driven while the PWM input is
// LOW, so drive fraction = 1 - PWM duty (study 06 §2). Both HIGH = brake, both LOW = coast.
const uint32_t PWM_MAX = (1u << PWM_BITS) - 1;
void motorRaw(float d) {
  float lim = vcap / vbat(); if (lim > 1.0f) lim = 1.0f;
  if (d > lim) d = lim; if (d < -lim) d = -lim;
  duty = d;
  if (d > 0.0f)      { pwmWrite(PIN_IN1, PWM_MAX); pwmWrite(PIN_IN2, (uint32_t)((1.0f - d) * PWM_MAX)); }
  else if (d < 0.0f) { pwmWrite(PIN_IN2, PWM_MAX); pwmWrite(PIN_IN1, (uint32_t)((1.0f + d) * PWM_MAX)); }
  else if (brakeWhenIdle) { pwmWrite(PIN_IN1, PWM_MAX); pwmWrite(PIN_IN2, PWM_MAX); }
  else               { pwmWrite(PIN_IN1, 0); pwmWrite(PIN_IN2, 0); }
}
void motorBrake() { bool b = brakeWhenIdle; brakeWhenIdle = true;  motorRaw(0); brakeWhenIdle = b; }
void motorCoast() { bool b = brakeWhenIdle; brakeWhenIdle = false; motorRaw(0); brakeWhenIdle = b; }

// ----------------------------------------------------------------- housekeeping (call often)
void service() {
  esp_task_wdt_reset();
  uint32_t now = millis();
  if (now - lastSpeedMs >= 20) {                       // speed over 20 ms windows
    int32_t c = count();
    speedCps = (c - lastCountForSpeed) * 1000.0f / (now - lastSpeedMs);
    lastCountForSpeed = c; lastSpeedMs = now;
  }
  // stall guard: protects the N20 gearbox (design rule: never stall > 0.3 s at high duty)
  if (fabsf(duty) > STALL_DUTY && fabsf(speedCps) < STALL_SPEED) {
    if (stoppedSinceMs == 0) stoppedSinceMs = now;
    if (now - stoppedSinceMs > stallMs) { motorCoast(); Serial.println("# STALL -> coast"); stoppedSinceMs = 0; }
  } else stoppedSinceMs = 0;
  if (digitalRead(PIN_STOP) == LOW && duty != 0.0f) { motorCoast(); Serial.println("# STOP button -> coast"); }
}
void waitMs(uint32_t ms) { uint32_t t0 = millis(); while (millis() - t0 < ms) { service(); delay(1); } }
float mV(int pin) { return analogReadMilliVolts(pin); }

void printStatusHeader() { Serial.println("ms,count,speed_cps,duty,mA_supply,vbat,fsr_mV,emg1_mV,emg2_mV"); }
void printStatus() {
  Serial.printf("%lu,%ld,%.0f,%.3f,%.1f,%.3f,%.0f,%.0f,%.0f\n", (unsigned long)millis(), (long)count(),
                speedCps, duty, inaShuntmA(), vbat(), mV(PIN_FSR), mV(PIN_EMG1), mV(PIN_EMG2));
}

// ----------------------------------------------------------------- tests
// T2: run at a duty for a time and log every 5 ms. With no load: speed and no-load current.
// Against a hanging weight (water bottle on the tendon): pull vs current, and the stall.
void testT2(float d, uint32_t ms) {
  Serial.println("# T2 start"); printStatusHeader();
  motorRaw(d); uint32_t t0 = millis(), tl = 0;
  while (millis() - t0 < ms && duty != 0.0f) { service(); if (millis() - tl >= 5) { tl = millis(); printStatus(); } delay(1); }
  motorBrake(); Serial.println("# T2 end");
}
// T3: pull against the load for driveMs, then brake (or coast) and log encoder creep for holdS.
// Pass: creep <= 0.5 mm of tendon in 60 s braked (study 09). Convert counts with mm_per_count.
void testT3(float d, uint32_t driveMs, uint32_t holdS, bool brake) {
  Serial.println("# T3 start: pulling"); motorRaw(d); waitMs(driveMs);
  int32_t c0 = count();
  if (brake) motorBrake(); else motorCoast();
  Serial.printf("# T3 %s now; start count %ld\n", brake ? "BRAKED" : "COASTING", (long)c0);
  Serial.println("s,count,creep_counts");
  for (uint32_t s = 0; s <= holdS; s++) { Serial.printf("%lu,%ld,%ld\n", (unsigned long)s, (long)count(), (long)(count() - c0)); waitMs(1000); }
  Serial.println("# T3 end");
}
// Simple position move used by homing and cycling: bang-bang with a slow-down zone.
bool moveTo(int32_t target, float dmax, uint32_t timeoutMs) {
  uint32_t t0 = millis();
  while (millis() - t0 < timeoutMs) {
    service();
    int32_t e = target - count();
    if (abs(e) < 40) { motorBrake(); return true; }
    float d = dmax * constrain(e / 600.0f, -1.0f, 1.0f);
    if (fabsf(d) < 0.18f) d = (d > 0 ? 0.18f : -0.18f);
    motorRaw(d);
    if (duty == 0.0f) return false;                   // stall guard fired
    delay(1);
  }
  motorBrake(); return false;
}
// Homing (study 07): close slowly until the stall guard fires = fully closed. The open
// position is then closed - travel counts. Never unwind past open (slack tendon).
void home(int32_t travelCounts) {
  Serial.println("# HOME: closing slowly to the stop");
  zeroCount(); motorRaw(0.25f);
  uint32_t t0 = millis();
  while (duty != 0.0f && millis() - t0 < 8000) { service(); delay(1); }
  motorBrake();
  homedClosed = count(); homed = true;
  Serial.printf("# HOME: closed = %ld; opening by %ld counts\n", (long)homedClosed, (long)travelCounts);
  moveTo(homedClosed - travelCounts, 0.5f, 5000);
  Serial.printf("# HOME done: open = %ld\n", (long)count());
}
// T5: cycle between open and closed counts n times; log the close time of each cycle.
void testT5(int n, int32_t openC, int32_t closedC, float d) {
  Serial.println("cycle,close_ms,open_ms,peak_mA");
  for (int i = 1; i <= n; i++) {
    float peak = 0; uint32_t t0 = millis();
    if (!moveTo(closedC, d, 4000)) { Serial.println("# T5: close failed (stall/timeout)"); break; }
    uint32_t tc = millis() - t0; float ma = inaShuntmA(); if (!isnan(ma)) peak = ma;
    waitMs(150);
    t0 = millis();
    if (!moveTo(openC, d, 4000)) { Serial.println("# T5: open failed"); break; }
    Serial.printf("%d,%lu,%lu,%.0f\n", i, (unsigned long)tc, (unsigned long)(millis() - t0), peak);
    waitMs(150);
    if (Serial.available()) { Serial.println("# T5 stopped by key"); break; }
  }
  motorBrake();
}
// T6: stream both muscle-sensor envelopes at 200 Hz. Record rest, then strong contraction,
// with the motor off and then running. Pass: contraction / rest >= 3 on both.
// For the "motor running" run, UNHOOK THE TENDON so the spool spins freely (the point is to
// see whether motor noise reaches the muscle sensors, not to move the finger).
void testEMG(uint32_t seconds, bool withMotor) {
  if (withMotor) motorRaw(0.4f);
  Serial.println("ms,emg1_mV,emg2_mV");
  uint32_t t0 = millis(), next = t0;
  while (millis() - t0 < seconds * 1000UL) {
    service();
    if (millis() >= next) { next += 5; Serial.printf("%lu,%.0f,%.0f\n", (unsigned long)(millis() - t0), mV(PIN_EMG1), mV(PIN_EMG2)); }
  }
  motorBrake();
}

// ----------------------------------------------------------------- commands
void help() {
  Serial.println(F(
    "Odin Stage 1 bench firmware (not the hand program). Commands:\n"
    "  d <x>            drive at duty x (-1..1, + closes), until 's'\n"
    "  s | c            stop: brake | coast\n"
    "  idle b|c         what 0 duty does: brake or coast\n"
    "  z                zero the encoder count\n"
    "  cap <V>          motor average-voltage cap (default 6.0)\n"
    "  guard <ms>       stall guard time 100..3000 ms (default 300; reset restores it).\n"
    "                   Longer only to read a held load (T2 weights, T5 scale), duty <= 0.6\n"
    "  log <ms>         print status every ms (0 = off)\n"
    "  t2 <x> <ms>      run at duty x for ms, logging every 5 ms\n"
    "  t3 <x> <ms> <s> b|c   pull for ms, then brake/coast and log creep for s seconds\n"
    "  home <travel>    close to the stop, then open by travel counts\n"
    "  goto <counts>    move to a position\n"
    "  t5 <n> <open> <closed> [x]   cycle n times between counts (duty x, default 0.6)\n"
    "  emg <s> [m]      stream muscle sensors for s seconds (m = motor running, tendon unhooked)\n"
    "  buzz <ms>        run the vibration motor\n"
    "  ?                one status line"));
}
void handle(String cmd) {
  cmd.trim(); if (cmd.length() == 0) return;
  char op[12] = {0}; float a = 0, b = 0, c = 0; char m[4] = {0};
  int n = sscanf(cmd.c_str(), "%11s %f %f %f %3s", op, &a, &b, &c, m);
  String o(op);
  if (o == "help") help();
  else if (o == "d") { motorRaw(a); Serial.printf("# duty %.3f (cap %.2f V at %.2f V)\n", duty, vcap, vbat()); }
  else if (o == "s") motorBrake();
  else if (o == "c") motorCoast();
  else if (o == "idle") { brakeWhenIdle = (cmd.indexOf('b', 4) > 0); Serial.printf("# idle = %s\n", brakeWhenIdle ? "brake" : "coast"); }
  else if (o == "z") { zeroCount(); Serial.println("# count = 0"); }
  else if (o == "guard") {
    stallMs = (uint32_t)constrain(a, 100.0f, (float)STALL_MS_MAX);
    Serial.printf("# stall guard %lu ms%s\n", (unsigned long)stallMs,
                  stallMs > STALL_MS_DEF ? " (bench hold: keep duty <= 0.6, type s once read)" : "");
  }
  else if (o == "cap") { vcap = constrain(a, 1.0f, 8.4f); Serial.printf("# cap %.2f V\n", vcap); }
  else if (o == "log") { logEveryMs = (uint32_t)a; if (logEveryMs) printStatusHeader(); }
  else if (o == "t2") testT2(a, (uint32_t)b);
  else if (o == "t3") testT3(a, (uint32_t)b, (uint32_t)c, cmd.endsWith("b"));
  else if (o == "home") home((int32_t)a);
  else if (o == "goto") Serial.println(moveTo((int32_t)a, 0.6f, 5000) ? "# reached" : "# not reached");
  else if (o == "t5") testT5((int)a, (int32_t)b, (int32_t)c, n >= 5 ? atof(m) : 0.6f);
  else if (o == "emg") testEMG((uint32_t)a, cmd.endsWith(" m"));
  else if (o == "buzz") { digitalWrite(PIN_BUZZ, HIGH); waitMs((uint32_t)a); digitalWrite(PIN_BUZZ, LOW); }
  else if (o == "?") { printStatusHeader(); printStatus(); }
  else Serial.println("# unknown command; type help");
}

// ----------------------------------------------------------------- setup / loop
void setup() {
  Serial.begin(115200);
  pinMode(PIN_ENC_A, INPUT_PULLUP); pinMode(PIN_ENC_B, INPUT_PULLUP);
  pinMode(PIN_STOP, INPUT_PULLUP); pinMode(PIN_BUZZ, OUTPUT); digitalWrite(PIN_BUZZ, LOW);
  pwmSetup(); motorCoast();
  encState = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), encISR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B), encISR, CHANGE);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);                     // 0–~2.9 V usable range (study 06)
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  inaSetup();
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  esp_task_wdt_config_t wdt = {.timeout_ms = 1000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&wdt);
#else
  esp_task_wdt_init(1, true);
#endif
  esp_task_wdt_add(NULL);
  delay(500);
  Serial.printf("\n# Odin Stage 1 bench. INA226 %s, battery %.2f V. Type help.\n", inaOk ? "found" : "NOT found", vbat());
}

void loop() {
  service();
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { handle(line); line = ""; } else if (line.length() < 80) line += ch;
  }
  if (logEveryMs && millis() - lastLog >= logEveryMs) { lastLog = millis(); printStatus(); }
  delay(1);
}

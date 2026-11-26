// =====================================================================================================
// Odin Pro V1 - the hand control program (written from Document 3, "Complete Pseudocode").
//
// STATUS: compiles (PlatformIO, espressif32 8.0.0 / Arduino-ESP32 3.3.12). NOT YET RUN ON HARDWARE.
//
// Modules (Document 3, section 1.1):
//   config.h/.cpp   every tunable value, one table          pins.h        the pin map
//   types.h         enums and structs                       state.h/.cpp  the shared state
//   sensors         sensing task (core 0), mux, switch      emg           muscle signals
//   modes           modes, patterns, switch events, thumb   motors        PWM, encoders, stall rule, INA226
//   homing          closed stop, open count, creep          contact       pad, current, speed layers
//   force           grip, hold, release, pose               haptics       buzz patterns, force pulses, LED
//   safety          start-up, battery, faults, power-down   storage       what is kept in flash
//   logging         fast/slow/event lines, USB + BLE        commands      serial and BLE commands
//   main            setup, loop, service, watchdog
// =====================================================================================================
#include <Arduino.h>
#include <esp_task_wdt.h>
#include <esp_system.h>
#include "main.h"
#include "state.h"
#include "config.h"
#include "pins.h"
#include "sensors.h"
#include "emg.h"
#include "modes.h"
#include "motors.h"
#include "contact.h"
#include "force.h"
#include "haptics.h"
#include "safety.h"
#include "storage.h"
#include "logging.h"
#include "commands.h"

// The control loop and every blocking command nest deeply (command -> test -> pass -> service -> command), so give it a big stack.
SET_LOOP_TASK_STACK_SIZE(16 * 1024);

// ---- the watchdog ----
// If the program hangs, the board resets. The DRV8833 inputs have pull-downs, so every motor then coasts.
// After any reset the program starts from the top (the power-up sequence). The parked flags are false then,
// so the creep check is skipped once.
static uint32_t wdt_ms_now = 0;
static bool wdt_added = false;

static void wdt_config(uint32_t ms) {
  esp_task_wdt_config_t c = {};
  c.timeout_ms = ms; c.idle_core_mask = 0; c.trigger_panic = true;
  esp_task_wdt_reconfigure(&c);
  wdt_ms_now = ms;
}
void wdt_start(uint32_t ms) {
  wdt_config(ms);
  if (!wdt_added) { esp_task_wdt_add(NULL); wdt_added = true; }
}
void wdt_feed() { if (wdt_added) esp_task_wdt_reset(); }
void wdt_stop() { if (wdt_added) { esp_task_wdt_delete(NULL); wdt_added = false; } }
void wdt_relax() { if (wdt_added) { wdt_config(3000); esp_task_wdt_reset(); } }
void wdt_restore() { if (wdt_added) { wdt_config(WDT_TIMEOUT_MS); esp_task_wdt_reset(); } }

// ---- timing: control passes start on CONTROL_PERIOD_MS boundaries ----
static uint32_t next_pass_us = 0;

static void pace(uint32_t period_us) {               // wait until the next boundary
  uint32_t now = micros();
  if (next_pass_us == 0 || (int32_t)(now - next_pass_us) > (int32_t)(period_us * 4)) next_pass_us = now;   // lost step after a long wait
  next_pass_us += period_us;
  while ((int32_t)(next_pass_us - micros()) > 1500) { wdt_feed(); delay(1); }   // yields to the log task
  while ((int32_t)(next_pass_us - micros()) > 0) { }
  if ((int32_t)(micros() - next_pass_us) > (int32_t)period_us) next_pass_us = micros();
}

void service() {                                     // wdt_feed, haptics, LED, the fast log line, commands
  wdt_feed();
  haptics_update();
  led_update();
  log_fast();
  log_slow();
  handle_commands();
}

void run_pass(uint32_t period_ms) {
  pace((period_ms ? period_ms : CONTROL_PERIOD_MS) * 1000UL);
  sensors_latest(snap);
  read_encoders(); update_speeds(); ina_update();
  safety_update();                                   // watched in every state, including inside start-up and shut-down waits
  service();
}

void wait_ms(uint32_t ms) {
  uint32_t t0 = millis();
  while (millis() - t0 < ms) run_pass();
}

// ---- the control pass ----
void control_tick() {
  uint32_t t0 = micros();
  sensors_latest(snap);
  read_encoders(); update_speeds(); ina_update();
  safety_update();
  handle_commands();
  switch (hand_state) {
    case RUN: {
      SwitchEvent ev = take_switch_event();
      handle_switch_event(ev);
      thumb_pos_update();
      emg_update(mode);
      float cmd = emg_command(mode);
      last_cmd = cmd;
      emg_latency_track();                                       // bring-up B12
      uint32_t now = millis();
      if (cmd != 0 || ev != NONE || hand_is_holding()) idle_since = now;
      for (int d = 0; d < N_DIGITS; d++) contact_update(d);
      if (!motion_inhibited()) {
        for (int d = 0; d < N_DIGITS; d++) {
          if (digit[d].bench) bench_drive(d);
          else digit_control(d, role_command(d, cmd));          // a posed digit gets the value POSE
        }
      }
      apply_deferred();
      break;
    }
    case FAULT: {
      handle_switch_event(take_switch_event());                  // only a HOLD does anything: try_clear_fault()
      for (int d = 0; d < N_DIGITS; d++) if (digit[d].bench) bench_drive(d);   // bring-up: motors can be run by hand after `arm`
      break;                                                     // otherwise the motors stay as the fault's action set them
    }
    default: break;                                              // start-up and shut-down run their own sequences, calling service()
  }
  haptics_update(); led_update();
  log_fast(); log_slow();
  wdt_feed();
  uint32_t loop_us = micros() - t0;
  if (loop_us > loop_max_us) loop_max_us = loop_us;
  if (loop_us > LOOP_OVERRUN_MS * 1000UL) loop_overruns++;
  pace(CONTROL_PERIOD_MS * 1000UL);                              // wait until the next CONTROL_PERIOD_MS boundary
}

// ---- setup and loop ----
void setup() {
  pins_safe();                                       // FIRST: every motor pin LOW (coast), vibration gate LOW, OFF pin LOW, LED off
  reset_reason = (uint8_t)esp_reset_reason();
  Serial.setTxBufferSize(4096);                       // room for the fast log lines (this board uses the chip's own USB serial port)
  Serial.setRxBufferSize(512);
  Serial.begin(SERIAL_BAUD);
  sensors_init();
  storage_init();
  storage_load();                                    // `saved`: calibration, creep record, parked flags, pad tables
  logging_init();                                    // Bluetooth, the log ring, the log task
  storage_load_tuned();                              // tuned constants kept by `save` (checked against the ceilings)
  wdt_start(WDT_TIMEOUT_MS);                         // from here on, any long wait must call service()
  sensors_start_task();                              // sense_task on core 0
  motor_init();                                      // encoders, PWM, per-digit drive numbers
  ina_init();
  haptics_init();
  reply(SRC_SERIAL, "# Odin hand firmware. Compiled, NOT yet run on hardware. Type help. (log is streaming: `log off` stops it)");
  startup_sequence();
}

void loop() {
  control_tick();
}

// main.h - setup, loop, service, timing and the watchdog (Document 3, section 5.13).
#pragma once
#include <Arduino.h>

void control_tick();                           // one control pass, every CONTROL_PERIOD_MS
void service();                                // called by every wait inside the start-up and shut-down sequences
void run_pass(uint32_t period_ms = 0);         // one paced pass of the inputs (encoders, speeds, INA226, safety) + service()
void wait_ms(uint32_t ms);                     // wait, passing run_pass() so nothing stops being watched

// the watchdog: wdt_start(WDT_TIMEOUT_MS) in setup(); wdt_feed() at the end of every control pass and inside service()
void wdt_start(uint32_t ms);
void wdt_feed();
void wdt_stop();
void wdt_relax();                              // lengthen it (3 s) around a flash write, then wdt_restore()
void wdt_restore();

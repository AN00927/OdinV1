// safety.h - start-up, self-test, battery, temperature, power-down, faults (Document 3, section 5.10).
// The watchdog itself is in main.cpp (wdt_start, wdt_feed).
#pragma once
#include "types.h"

void pins_safe();                              // FIRST in setup: every motor pin LOW, vibration gate LOW, OFF pin LOW, LED off
void startup_sequence();                       // called once from setup()
bool self_test();
void check_limits_against_gears();             // once T2 has measured torque_per_amp (the starting figure is the listing's)
void safety_update();                          // every control pass, in every state
void shutdown(bool park);
void emergency_power_off(Fault code);

bool raise_fault(Fault code);                  // a hand-level fault; always returns false
void raise_digit_fault(Fault code, int d);     // only this digit is disabled; the hand carries on
void try_clear_fault();                        // a HOLD of the mode switch while in FAULT

// haptics.h - buzz patterns, grip-force pulses and the mode LED (Document 3, section 5.9).
#pragma once
#include "types.h"

// Buzz names (Document 3: CLICK, READY, ...). The BZ_ prefix keeps them apart from the fault and state names.
enum BuzzName : uint8_t {
  BZ_CLICK, BZ_READY, BZ_MODE_FINE, BZ_MODE_GENERAL, BZ_PENDING, BZ_CANCELLED, BZ_PATTERN_N, BZ_THUMB_HINT,
  BZ_SLIP, BZ_LOW_BATT, BZ_FAULT, BZ_REJECTED, BZ_POWER_OFF, BZ_CAL_RELAX, BZ_CAL_SITE, BZ_COUNT
};
enum LedColour  : uint8_t { LED_OFF, LED_RED, LED_GREEN, LED_AMBER };          // AMBER = red and green together
enum LedPattern : uint8_t { LP_STEADY, LP_SLOW, LP_FAST, LP_FLASH };           // FLASH = 50 ms every LED_HEARTBEAT_MS

void haptics_init();
void buzz(BuzzName name, int n = 1);           // queue it; never blocks
void haptics_update();                         // every control pass
bool haptics_blanking();                       // a buzz (or force pulse) is playing or just ended: muscle signals frozen
bool buzz_busy();                              // something is playing or queued
void haptic_click(int d);                      // contact click, at most every VIB_MIN_GAP_MS
void led_update();                             // every pass; first line that matches wins
void led(LedColour c, LedPattern p);           // sets the wanted LED state (led_update calls it)
void led_force(LedColour c, LedPattern p, uint32_t ms);   // hold an LED state for ms (calibration prompts); ms = 0 hands the LED back to led_update
bool buzz_by_name(const char* text, int n);    // for the `buzz` command
bool led_by_name(const char* text);            // for the `led` command (a manual override for 10 s)

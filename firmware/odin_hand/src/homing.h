// homing.h - finds where each digit is fully closed and open every time the hand starts (Document 3, section 5.5).
// Each digit can only be pulled closed, so the program cannot feel "open". It can feel "closed" (the stop).
// So: close slowly to the stop, call that closed, and set open = closed - travel. The program never unwinds a
// digit past its open count, so a tendon never goes slack.
#pragma once
#include "types.h"

bool home_all();                               // false = a hand fault was raised (or the bench `stop` aborted it)
bool home_digit(int d);
void new_tendon(int d);                        // command `newtendon`, after a tendon was renewed at the open mark
bool move_to_count(int d, int32_t target, float volts, float* mean_abs_I = nullptr);   // slow, bounded move used by homing

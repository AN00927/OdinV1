// force.h - force, holding and release (Document 3, section 5.7): one routine runs each digit.
#pragma once
#include "types.h"

// The command a digit follows: a number -1 (open) .. +1 (close), or POSE (hold a fixed place).
struct Cmd {
  float v;
  bool pose;
};
inline Cmd cmd_value(float v) { return Cmd{v, false}; }
inline Cmd cmd_pose() { return Cmd{0.0f, true}; }

void  digit_control(int d, Cmd cmd);
bool  move_step(int d, float frac);            // one pass of a bounded move to a fraction of travel; true = arrived
void  enter_hold(int d);
float free_duty(int d, float effort, float fraction_left);   // speed follows the effort; slows near either end
float hold_limit(int d);                       // A: HOLD_I_GENERAL_A or HOLD_I_FINE_A (and the gearbox cap)
float force_limit();                           // N
float slip_counts(int d);
bool  motor_area_hot();

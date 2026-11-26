// motors.h - motors and encoders (Document 3, section 5.4): PWM, brake and coast, counts, speeds, the stall
// rule, the INA226 (total current, battery voltage).
#pragma once
#include "types.h"

void  motor_pins_safe();                       // FIRST thing in setup: every motor pin LOW (coast)
void  motor_init();                            // encoders, PWM (LEDC), vibration channel
void  ina_init();
bool  ina_present();
void  digit_params_refresh();                  // per-digit gear ratio, spool, motor model, travel, from saved + constants

float battery_V();                             // INA226 bus voltage; if missing, the mux reading (may be 0 if neither works)
float battery_V_safe();                        // same, but never below 3 V: safe as a divisor
float volt_cap(int d);                         // the highest average voltage this digit may get
void  motor_apply(int d, float duty);          // duty -1..+1, + = close
void  motor_brake(int d);                      // both pins HIGH: motor shorted, resists turning
void  motor_coast(int d);                      // both pins LOW: motor free
void  motor_brake_all();
void  motor_coast_all();

void  read_encoders();                         // every control pass
void  update_speeds();                         // speed over a 20 ms window, lightly smoothed
float position_fraction(int d);                // 0 = open count, 1 = closed count
int32_t count_at(int d, float frac);
float mm_per_count(int d);

bool  stall_rule(int d);                       // true = the digit was stopped (coasted) by the rule
void  ina_update();                            // every pass: shunt and bus registers, total-current rule

void  pwm_vib(float duty);                     // vibration gate, 0..1 (limited to VIB_DUTY_MAX by the caller)

extern bool  ina_ok;
extern float total_current_A, ina_bus_V, current_scale;
extern uint32_t ina_us_max;                    // longest INA226 read, for B3

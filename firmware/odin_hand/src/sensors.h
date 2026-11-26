// sensors.h - sensing (Document 3, section 5.1): the fast task on core 0, the mux, the mode switch.
#pragma once
#include "types.h"

void  sensors_init();                          // ADC settings, mux select pins, switch pin
void  sensors_start_task();                    // starts sense_task on core 0
bool  sensors_latest(Sensors& out);            // copy of the newest snapshot (false if none yet)
float sensors_emg_mean(int site, uint32_t window_ms);   // moving average of the last window_ms of 5 ms samples
void  sensors_emg_freeze(bool freeze);         // stop feeding the averages (a buzz shakes the sensors)
void  sensors_request_mux_scan();              // the mux command: scan all 16 channels once
bool  sensors_mux_scan_ready(float out[16]);

SwitchEvent take_switch_event();               // called by the control loop; reads and clears in one step
bool  switch_held_at_power_up();               // used once, in startup_sequence

float temp_C(float mV, float rail_mV);         // 10 k NTC to ground, THERM_PULLUP_OHM up to 3V3_SENSE
float battery_mux_V();
float temp_batt_C();
float temp_motor_C();
float rail_5v();                               // volts (the monitor is a 1:2 divider)
float rail_3v3();                              // volts (1:2 divider)

extern uint32_t sense_us_max, mux_scan_us, sense_overruns;   // for bring-up B3

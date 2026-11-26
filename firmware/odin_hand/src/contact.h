// contact.h - contact detection (Document 3, section 5.6): fingertip pad, current rise, encoder slow-down.
#pragma once
#include "types.h"

bool  pad_calibrated(int d);                   // has a calibration table (two or more points)
float pad_force_N(int d);                      // newtons from the table; NAN if the pad is not calibrated (NOT_CALIBRATED)
bool  pad_touching_now(int d);                 // pad level counts as touching (raw threshold if not calibrated)
bool  fsr_add_point(int d, float newtons);     // `fsrcal`: records (current pad mV, newtons)
void  fsr_clear(int d);
void  contact_update(int d);
bool  in_contact(int d);
void  check_motor_model(int d);                // homing opening move: one motor runs alone, so the INA226 total is its current

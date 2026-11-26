// emg.h - muscle signals (Document 3, section 5.2): averaging, calibration, thresholds, effort and command.
#pragma once
#include "types.h"

void  emg_update(Mode m);                      // every control pass
float emg_command(Mode m);                     // one number, -1 (open) .. +1 (close)
bool  emg_calibrate();                         // true when both sites pass; saves the calibration to flash
void  emg_load_saved();                        // use the calibration kept in flash
void  emg_latency_track();                     // bring-up B12: effort rising above EMG_ON to the first encoder count, logged as an event

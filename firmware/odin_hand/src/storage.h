// storage.h - what is kept in flash (NVS) across power cycles: the Saved record (calibration, creep record,
// parked flags, pad tables, measured drive numbers) and the tuned constants.
#pragma once
#include "types.h"

void storage_init();            // open the flash store
bool storage_load();            // load `saved`; false (and a clean zeroed record) if nothing valid was found
void storage_save();            // write `saved` (the control loop is paused for the write: see wdt_relax)
void storage_load_tuned();      // apply the tuned constants kept by `save`
bool storage_save_tuned();      // the `save` command
void storage_clear_tuned();     // the `defaults` command

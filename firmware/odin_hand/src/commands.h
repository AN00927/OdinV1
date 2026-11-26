// commands.h - one text command parser for USB serial and Bluetooth (Document 3, section 5.12).
#pragma once
#include "types.h"

void handle_commands();                        // reads both inputs, runs whole lines
bool bench_abort();                            // `stop` was typed while a blocking command (t2, t3, t5, home, emg ...) runs
bool motion_inhibited();                       // `stop` or `coast` was typed: the control loop does not drive until `resume` or `arm`
void bench_drive(int d);                       // called each pass for a digit under bench control (`d`, `goto`)

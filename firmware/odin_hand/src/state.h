// state.h - the program's shared state (the globals Document 3 names: hand_state, mode, digit[], roles[] ...).
// The control loop (core 1) owns all of it. The sensing task (core 0) only fills the Sensors snapshot.
#pragma once
#include "types.h"

extern HandState hand_state;
extern Fault     fault_code;
extern Mode      mode;
extern Pattern   pattern;
extern ThumbPos  thumb_pos;
extern DigitData digit[N_DIGITS];
extern Role      roles[N_DIGITS];
extern Saved     saved;
extern EmgSite   emg_site[2];
extern Sensors   snap;               // newest sensor snapshot, refreshed at the start of every pass
extern bool      warn_low;           // low-battery warning level reached
extern bool      power_down_pending; // battery cut-off reached at rest: let go, then power off
extern bool      cocontracting;
extern float     last_cmd;           // last muscle command, -1 (open) .. +1 (close)
extern uint32_t  idle_since;         // last time anything happened (idle power-off timer)
extern uint32_t  loop_max_us, loop_overruns;
extern uint8_t   reset_reason;       // esp_reset_reason() at boot

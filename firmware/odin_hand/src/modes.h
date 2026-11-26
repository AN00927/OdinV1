// modes.h - modes, patterns and the mode switch (Document 3, section 5.3), and the thumb position (5.8).
#pragma once
#include "types.h"
#include "force.h"

void modes_init();                             // mode = GENERAL, pattern = first that fits, roles
void handle_switch_event(SwitchEvent ev);
bool hand_is_open();                           // looks only at digits the muscles steer; posed digits do not count
bool hand_is_holding();
void enter_fine();
void enter_general();
bool pattern_fits(Pattern p, ThumbPos tp);
Pattern next_fitting_pattern(Pattern p, ThumbPos tp);
void step_pattern();
void apply_pattern();
void apply_deferred();                         // called every control pass
void digit_roles(Mode m, Pattern p, ThumbPos tp);   // fills roles[]
Cmd  role_command(int d, float cmd);           // the command this digit follows, or POSE
void cocontraction_step();                     // optional, off unless COCON_STEP_ENABLED
bool mode_change_pending();                    // pending_mode != NONE (the LED shows it)
void request_mode(Mode m);                     // the `mode` command: same as a tap, without the press
void request_pattern(int index1to4);           // the `pattern` command
void rehome_disabled_digits();                 // a HOLD in General mode, or the command `home`
const char* pattern_name(Pattern p);

// ---- the thumb (Document 3, section 5.8) ----
ThumbPos hall_state();                         // with hysteresis
void thumb_pos_update();                       // every control pass
void thumb_commit();
extern bool thumb_change_pending;
extern bool thumb_go;

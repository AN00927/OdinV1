// config.cpp - the values behind config.h, and reading/changing them by name.
#include "config.h"
#include <string.h>
#include <stdlib.h>
#include <strings.h>

// ---- definitions ----
#define CFG_DEF_FIXD(T, N, V, H)      const T N = V;
#define CFG_DEF_TUNE(T, N, V, H)      T N = V;
#define CFG_DEF_CAPD(T, N, V, L, H)   T N = V;
#define CFG_DEF_FLOR(T, N, V, L, H)   T N = V;
CONFIG_ROWS(CFG_DEF_FIXD, CFG_DEF_TUNE, CFG_DEF_CAPD, CFG_DEF_FLOR)

HoldMode HOLD_MODE = HOLD_DUTY;   // undecided until T3 (bring-up B9)

// ---- the table ----
template <typename T> struct TypeCode;
template <> struct TypeCode<float>    { static constexpr char c = 'f'; };
template <> struct TypeCode<uint32_t> { static constexpr char c = 'u'; };
template <> struct TypeCode<bool>     { static constexpr char c = 'b'; };

#define CFG_ROW_FIXD(T, N, V, H)    { #N, TypeCode<T>::c, (void*)&N, K_FIXED, 0.0f, (float)(V), H },
#define CFG_ROW_TUNE(T, N, V, H)    { #N, TypeCode<T>::c, (void*)&N, K_TUNE, 0.0f, (float)(V), H },
#define CFG_ROW_CAPD(T, N, V, L, H) { #N, TypeCode<T>::c, (void*)&N, K_MAX, (float)(L), (float)(V), H },
#define CFG_ROW_FLOR(T, N, V, L, H) { #N, TypeCode<T>::c, (void*)&N, K_MIN, (float)(L), (float)(V), H },

static const uint32_t v_FSR_CAL_POINTS = FSR_CAL_POINTS;
static const uint32_t v_LOG_RING_LINES = LOG_RING_LINES;
static const uint32_t v_COUNTS_PER_MOTOR_TURN = COUNTS_PER_MOTOR_TURN;

const Tunable TUNABLES[] = {
  CONFIG_ROWS(CFG_ROW_FIXD, CFG_ROW_TUNE, CFG_ROW_CAPD, CFG_ROW_FLOR)
  { "HOLD_MODE", 'h', (void*)&HOLD_MODE, K_TUNE, 0.0f, 0.0f, "Undecided; settled in T3 (bring-up B9)" },
  { "FSR_CAL_POINTS", 'u', (void*)&v_FSR_CAL_POINTS, K_FIXED, 0.0f, (float)FSR_CAL_POINTS, "Fixed by design (study 05)" },
  { "LOG_RING_LINES", 'u', (void*)&v_LOG_RING_LINES, K_FIXED, 0.0f, (float)LOG_RING_LINES, "First guess; tuned in bring-up B6 (compile-time size)" },
  { "COUNTS_PER_MOTOR_TURN", 'u', (void*)&v_COUNTS_PER_MOTOR_TURN, K_FIXED, 0.0f, (float)COUNTS_PER_MOTOR_TURN, "Fixed by design (study 07)" },
};
const int N_TUNABLES = sizeof(TUNABLES) / sizeof(TUNABLES[0]);

const Tunable* tunable_find(const char* name) {
  for (int i = 0; i < N_TUNABLES; i++)
    if (strcasecmp(TUNABLES[i].name, name) == 0) return &TUNABLES[i];
  return nullptr;
}

float tunable_value(const Tunable* t) {
  switch (t->type) {
    case 'f': return *(const float*)t->ptr;
    case 'u': return (float)*(const uint32_t*)t->ptr;
    case 'b': return *(const bool*)t->ptr ? 1.0f : 0.0f;
    case 'h': return (float)*(const uint8_t*)t->ptr;
  }
  return 0.0f;
}

static void store(const Tunable* t, float v) {
  switch (t->type) {
    case 'f': *(float*)t->ptr = v; break;
    case 'u': *(uint32_t*)t->ptr = (uint32_t)(v < 0 ? 0 : v + 0.5f); break;
    case 'b': *(bool*)t->ptr = v != 0.0f; break;
    case 'h': *(uint8_t*)t->ptr = v != 0.0f ? HOLD_BRAKE : HOLD_DUTY; break;
  }
}

const char* tunable_set(const Tunable* t, const char* value) {
  if (t->kind == K_FIXED) return "fixed by design (change it in config.h and rebuild)";
  float v;
  if (t->type == 'b') {
    if (!strcasecmp(value, "true") || !strcasecmp(value, "on") || !strcmp(value, "1")) v = 1;
    else if (!strcasecmp(value, "false") || !strcasecmp(value, "off") || !strcmp(value, "0")) v = 0;
    else return "expected true/false";
  } else if (t->type == 'h') {
    if (!strcasecmp(value, "DUTY")) v = 0;
    else if (!strcasecmp(value, "BRAKE")) v = 1;
    else return "expected DUTY or BRAKE";
  } else {
    char* end = nullptr;
    v = strtof(value, &end);
    if (end == value || *end != '\0' || isnan(v)) return "not a number";
    if (t->type == 'u' && v < 0) return "must not be negative";
  }
  if (t->kind == K_MAX && v > t->limit) return "refused: above the ceiling";
  if (t->kind == K_MIN && v < t->limit) return "refused: below the floor";
  store(t, v);
  return nullptr;
}

void tunable_defaults() {
  for (int i = 0; i < N_TUNABLES; i++)
    if (TUNABLES[i].kind != K_FIXED) store(&TUNABLES[i], TUNABLES[i].defv);
}

size_t tunable_describe(const Tunable* t, char* out, size_t n) {
  char val[24], def[24];
  if (t->type == 'h') {
    snprintf(val, sizeof val, "%s", *(const uint8_t*)t->ptr ? "BRAKE" : "DUTY");
    snprintf(def, sizeof def, "DUTY");
  } else if (t->type == 'b') {
    snprintf(val, sizeof val, "%s", tunable_value(t) != 0 ? "true" : "false");
    snprintf(def, sizeof def, "%s", t->defv != 0 ? "true" : "false");
  } else {
    snprintf(val, sizeof val, "%g", (double)tunable_value(t));
    snprintf(def, sizeof def, "%g", (double)t->defv);
  }
  const char* lim = "";
  char limbuf[40] = "";
  if (t->kind == K_MAX) { snprintf(limbuf, sizeof limbuf, "; ceiling %g", (double)t->limit); lim = limbuf; }
  if (t->kind == K_MIN) { snprintf(limbuf, sizeof limbuf, "; floor %g", (double)t->limit); lim = limbuf; }
  return (size_t)snprintf(out, n, "%s = %s (start %s%s%s) [%s]", t->name, val, def, lim,
                          t->kind == K_FIXED ? "; fixed" : "", t->how);
}

// storage.cpp - the creep record and calibrations kept across power cycles (Document 3: "Saved ... kept in
// flash (NVS)"), using the Arduino Preferences library. Two records: `saved` and the tuned constants.
#include "storage.h"
#include "state.h"
#include "config.h"
#include "main.h"
#include "logging.h"
#include <Preferences.h>
#include <string.h>

static Preferences prefs;
static bool open_ok = false;
constexpr uint32_t SAVED_MAGIC = 0x4F44494E;   // "ODIN"
constexpr uint32_t SAVED_VERSION = 1;

static uint32_t fnv1a(const uint8_t* p, size_t n) {
  uint32_t h = 2166136261u;
  for (size_t i = 0; i < n; i++) { h ^= p[i]; h *= 16777619u; }
  return h;
}

void storage_init() { open_ok = prefs.begin("odin", false); if (!open_ok) log_event("flash store would not open"); }

bool storage_load() {
  memset(&saved, 0, sizeof saved);
  if (!open_ok) return false;
  Saved s;
  if (prefs.getBytesLength("saved") != sizeof s) return false;
  prefs.getBytes("saved", &s, sizeof s);
  if (s.magic != SAVED_MAGIC || s.version != SAVED_VERSION) return false;
  if (s.check != fnv1a((const uint8_t*)&s, offsetof(Saved, check))) return false;      // a half-written record is ignored
  saved = s;
  return true;
}

void storage_save() {
  if (!open_ok) return;
  saved.magic = SAVED_MAGIC; saved.version = SAVED_VERSION;
  saved.check = fnv1a((const uint8_t*)&saved, offsetof(Saved, check));
  wdt_relax();                                       // a flash page erase can take longer than the 100 ms watchdog
  prefs.putBytes("saved", &saved, sizeof saved);
  wdt_restore();
}

// ---- tuned constants: (hash of the name, value) pairs for every constant `set` can change ----
struct TunedEntry { uint32_t hash; float value; };

static uint32_t name_hash(const char* n) { return fnv1a((const uint8_t*)n, strlen(n)); }

void storage_load_tuned() {
  if (!open_ok) return;
  size_t len = prefs.getBytesLength("tuned");
  if (len < 8 || len > 4000) return;
  uint8_t* buf = (uint8_t*)malloc(len);
  if (!buf) return;
  prefs.getBytes("tuned", buf, len);
  uint32_t count; memcpy(&count, buf, 4);
  uint32_t chk; memcpy(&chk, buf + 4, 4);
  if (len == 8 + count * sizeof(TunedEntry) && chk == fnv1a(buf + 8, len - 8)) {
    const TunedEntry* e = (const TunedEntry*)(buf + 8);
    int applied = 0;
    for (uint32_t i = 0; i < count; i++)
      for (int j = 0; j < N_TUNABLES; j++)
        if (TUNABLES[j].kind != K_FIXED && name_hash(TUNABLES[j].name) == e[i].hash) {
          char v[24]; snprintf(v, sizeof v, "%.9g", (double)e[i].value);
          if (TUNABLES[j].type == 'h') snprintf(v, sizeof v, "%s", e[i].value != 0 ? "BRAKE" : "DUTY");
          if (TUNABLES[j].type == 'b') snprintf(v, sizeof v, "%d", e[i].value != 0);
          if (!tunable_set(&TUNABLES[j], v)) applied++;     // goes through the same ceiling check as `set`
          break;
        }
    log_eventf("tuned constants loaded: %d", applied);
  } else log_event("tuned constants record ignored (bad check)");
  free(buf);
}

bool storage_save_tuned() {
  if (!open_ok) return false;
  int count = 0;
  for (int j = 0; j < N_TUNABLES; j++) if (TUNABLES[j].kind != K_FIXED) count++;
  size_t len = 8 + count * sizeof(TunedEntry);
  uint8_t* buf = (uint8_t*)malloc(len);
  if (!buf) return false;
  TunedEntry* e = (TunedEntry*)(buf + 8);
  int i = 0;
  for (int j = 0; j < N_TUNABLES; j++)
    if (TUNABLES[j].kind != K_FIXED) { e[i].hash = name_hash(TUNABLES[j].name); e[i].value = tunable_value(&TUNABLES[j]); i++; }
  uint32_t c = (uint32_t)count, chk = fnv1a(buf + 8, len - 8);
  memcpy(buf, &c, 4); memcpy(buf + 4, &chk, 4);
  wdt_relax();
  size_t w = prefs.putBytes("tuned", buf, len);
  wdt_restore();
  free(buf);
  return w == len;
}

void storage_clear_tuned() {
  if (!open_ok) return;
  wdt_relax();
  prefs.remove("tuned");
  wdt_restore();
}

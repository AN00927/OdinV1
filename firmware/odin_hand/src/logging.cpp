// logging.cpp - Document 3, section 5.11 (Logging): fast line, slow line, event lines, a ring that never blocks
// the control loop, USB serial and a UART-style Bluetooth LE service (the Arduino-ESP32 BLE library, which is
// NimBLE underneath on this core).
#include "logging.h"
#include "state.h"
#include "config.h"
#include "motors.h"
#include "sensors.h"
#include "main.h"
#include <stdarg.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include "esp_system.h"

constexpr int LOG_LINE_MAX = 400;
enum Dest : uint8_t { DEST_LOG = 0, DEST_USB = 1, DEST_BLE = 2 };     // log line | reply to USB | reply to BLE

static char     ring[LOG_RING_LINES][LOG_LINE_MAX];
static uint8_t  ring_dest[LOG_RING_LINES];
static volatile uint32_t r_head = 0, r_tail = 0;
static portMUX_TYPE ringLock = portMUX_INITIALIZER_UNLOCKED;
bool     usb_log_on = true;
uint32_t dropped_lines = 0;

static void ring_push(const char* s, Dest dest, bool wait) {
  if (wait) {                                          // replies are worth a short wait; log lines are not
    for (int i = 0; i < 30 && (r_head - r_tail) >= (uint32_t)LOG_RING_LINES; i++) { wdt_feed(); delay(1); }
  }
  portENTER_CRITICAL(&ringLock);
  if (r_head - r_tail >= (uint32_t)LOG_RING_LINES) { r_tail = r_tail + 1; dropped_lines++; }    // full: drop the oldest, count it
  uint32_t i = r_head % LOG_RING_LINES;
  strncpy(ring[i], s, LOG_LINE_MAX - 1); ring[i][LOG_LINE_MAX - 1] = 0;
  ring_dest[i] = dest;
  r_head = r_head + 1;
  portEXIT_CRITICAL(&ringLock);
}

static bool ring_pop(char* out, Dest* dest) {
  bool ok = false;
  portENTER_CRITICAL(&ringLock);
  if (r_head != r_tail) {
    uint32_t i = r_tail % LOG_RING_LINES;
    memcpy(out, ring[i], LOG_LINE_MAX);
    *dest = (Dest)ring_dest[i];
    r_tail = r_tail + 1;
    ok = true;
  }
  portEXIT_CRITICAL(&ringLock);
  return ok;
}

// =====================================================================================================
// Bluetooth LE: one characteristic the hand notifies on (log lines), one the laptop writes to (commands)
// =====================================================================================================
#define SERVICE_UUID "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"      // Nordic UART service
#define RX_UUID      "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"      // laptop writes commands here
#define TX_UUID      "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"      // hand notifies log lines here

static BLEServer* bleServer = nullptr;
static BLECharacteristic* bleTx = nullptr;
static volatile bool bleConnected = false;
static volatile bool bleRestartAdv = false;
static char rxbuf[512];
static volatile uint32_t rx_head = 0, rx_tail = 0;
static portMUX_TYPE rxLock = portMUX_INITIALIZER_UNLOCKED;

class ServerCb : public BLEServerCallbacks {
  void onConnect(BLEServer*) override { bleConnected = true; }
  void onDisconnect(BLEServer*) override { bleConnected = false; bleRestartAdv = true; }
};
class RxCb : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* c) override {        // runs in the Bluetooth task: only queue the bytes
    String v = c->getValue();
    portENTER_CRITICAL(&rxLock);
    for (size_t i = 0; i < v.length(); i++) {
      if (rx_head - rx_tail >= sizeof rxbuf) break;    // full: drop the rest
      rxbuf[rx_head % sizeof rxbuf] = v[i];
      rx_head = rx_head + 1;
    }
    portEXIT_CRITICAL(&rxLock);
  }
};

static void ble_begin() {
  BLEDevice::init(BLE_NAME);
  BLEDevice::setMTU(247);                              // ask for the largest MTU the laptop allows
  bleServer = BLEDevice::createServer();
  bleServer->setCallbacks(new ServerCb());
  BLEService* svc = bleServer->createService(SERVICE_UUID);
  bleTx = svc->createCharacteristic(TX_UUID, BLECharacteristic::PROPERTY_NOTIFY);
  BLECharacteristic* rx = svc->createCharacteristic(RX_UUID, BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  rx->setCallbacks(new RxCb());
  svc->start();
  BLEAdvertising* adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  adv->start();
}

bool ble_connected() { return bleConnected; }

size_t ble_rx_read(char* buf, size_t max) {
  size_t n = 0;
  portENTER_CRITICAL(&rxLock);
  while (rx_tail != rx_head && n < max) { buf[n++] = rxbuf[rx_tail % sizeof rxbuf]; rx_tail = rx_tail + 1; }
  portEXIT_CRITICAL(&rxLock);
  return n;
}

static void ble_send(const char* line) {
  if (!bleConnected || !bleTx) return;
  char msg[LOG_LINE_MAX + 2];
  int len = snprintf(msg, sizeof msg, "%s\n", line);
  // Pieces of (MTU - 3) bytes. Until the laptop's MTU is known, 20 bytes always fits.
  int chunk = 20;
  uint16_t mtu = bleServer ? bleServer->getPeerMTU(bleServer->getConnId()) : 23;
  if (mtu > 23) chunk = mtu - 3;
  for (int off = 0; off < len; off += chunk) {
    int n = len - off < chunk ? len - off : chunk;
    bleTx->setValue((uint8_t*)(msg + off), n);
    bleTx->notify();
    vTaskDelay(1);                                     // let the Bluetooth stack drain (it has few buffers)
  }
}

// =====================================================================================================
// The log task: low priority, core 1, never blocks the control loop
// =====================================================================================================
static void log_task(void*) {
  static char line[LOG_LINE_MAX];
  for (;;) {
    Dest dest;
    if (!ring_pop(line, &dest)) {
      if (bleRestartAdv) { bleRestartAdv = false; vTaskDelay(pdMS_TO_TICKS(300)); BLEDevice::startAdvertising(); }
      vTaskDelay(1);
      continue;
    }
    size_t len = strlen(line);
    bool to_usb = (dest == DEST_USB) || (dest == DEST_LOG && usb_log_on);
    bool to_ble = (dest == DEST_BLE) || (dest == DEST_LOG);
    if (to_usb && Serial && (size_t)Serial.availableForWrite() >= len + 1) {   // a USB host is connected and there is room
      Serial.write((const uint8_t*)line, len);
      Serial.write('\n');
    }
    if (to_ble) ble_send(line);
  }
}

void logging_init() {
  Serial.setTxTimeoutMs(0);                            // never wait for a USB host
  ble_begin();
  xTaskCreatePinnedToCore(log_task, "log", 6144, nullptr, 0, nullptr, 1);
}

// =====================================================================================================
// Lines
// =====================================================================================================
void reply(LogSrc to, const char* fmt, ...) {
  char buf[1800];                                      // the longest command output (help) is a few lines of about 100 characters
  va_list ap; va_start(ap, fmt); vsnprintf(buf, sizeof buf, fmt, ap); va_end(ap);
  char* p = buf;
  while (true) {                                       // one ring line per '\n'
    char* nl = strchr(p, '\n');
    if (nl) *nl = 0;
    if (*p || nl) ring_push(p, to == SRC_BLE ? DEST_BLE : DEST_USB, true);
    if (!nl) break;
    p = nl + 1;
    if (!*p) break;
  }
}

void log_event(const char* text, int d) {
  char b[LOG_LINE_MAX];
  if (d >= 0) snprintf(b, sizeof b, "# EVENT %lu %s %d", (unsigned long)millis(), text, d);
  else        snprintf(b, sizeof b, "# EVENT %lu %s", (unsigned long)millis(), text);
  ring_push(b, DEST_LOG, false);
}

void log_eventf(const char* fmt, ...) {
  char t[LOG_LINE_MAX - 32];
  va_list ap; va_start(ap, fmt); vsnprintf(t, sizeof t, fmt, ap); va_end(ap);
  log_event(t);
}

void log_warn(const char* text, int d, float value) {
  char b[LOG_LINE_MAX];
  int n = snprintf(b, sizeof b, "# WARN %lu %s", (unsigned long)millis(), text);
  if (d >= 0) n += snprintf(b + n, sizeof b - n, " digit %d", d);
  if (!isnan(value)) snprintf(b + n, sizeof b - n, " %.3f", (double)value);
  ring_push(b, DEST_LOG, false);
}

static int fast_line(char* b, size_t n) {
  int k = snprintf(b, n, "F,%lu,%d,%d,%d,%d,%d,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f",
                   (unsigned long)millis(), (int)hand_state, (int)mode, (int)pattern, (int)thumb_pos, (int)fault_code,
                   (double)snap.emg_mV[0], (double)snap.emg_mV[1],
                   (double)(emg_site[0].effort * 1000), (double)(emg_site[1].effort * 1000),
                   (double)(battery_V() * 1000), (double)(total_current_A * 1000));
  for (int d = 0; d < N_DIGITS && k < (int)n; d++) {
    const DigitData& s = digit[d];
    k += snprintf(b + k, n - k, ",%ld,%.0f,%.0f,%d,%d", (long)s.count, (double)(s.duty_applied * 1000),
                  (double)snap.pad_mV[d], (s.contact.pad ? 1 : 0) | (s.contact.stopped ? 2 : 0), (int)s.state);
  }
  return k;
}

void log_fast_header(LogSrc to) {
  char b[LOG_LINE_MAX * 2];
  int k = snprintf(b, sizeof b, "F,ms,state,mode,pattern,thumb,fault,emg0_mV,emg1_mV,close_x1000,open_x1000,batt_mV,total_mA");
  for (int d = 0; d < N_DIGITS; d++)
    k += snprintf(b + k, sizeof b - k, ",d%d_count,d%d_duty_x1000,d%d_pad_mV,d%d_contact,d%d_state", d, d, d, d, d);
  reply(to, "%s", b);
}

void log_fast_now(LogSrc to) { char b[LOG_LINE_MAX]; fast_line(b, sizeof b); reply(to, "%s", b); }

void log_fast() {
  static uint32_t last = 0;
  if (LOG_HZ == 0) return;
  uint32_t now = millis(), period = 1000 / LOG_HZ;
  if (now - last < period) return;
  last = now;
  char b[LOG_LINE_MAX];
  fast_line(b, sizeof b);
  ring_push(b, DEST_LOG, false);
}

void log_slow() {
  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last < LOG_SLOW_PERIOD_S * 1000UL) return;
  last = now;
  char b[LOG_LINE_MAX];
  int k = snprintf(b, sizeof b, "S,%lu,%.1f,%.1f,%.2f,%.2f,%lu,%lu,%lu",
                   (unsigned long)now, (double)temp_batt_C(), (double)temp_motor_C(), (double)rail_5v(), (double)rail_3v3(),
                   (unsigned long)loop_max_us, (unsigned long)loop_overruns, (unsigned long)dropped_lines);
  for (int d = 0; d < N_DIGITS; d++) k += snprintf(b + k, sizeof b - k, ",%.2f", (double)digit[d].creep_mm);
  snprintf(b + k, sizeof b - k, ",%d,%lu,%lu,%lu", (int)reset_reason,        // extra fields for B3 at the end
           (unsigned long)sense_us_max, (unsigned long)mux_scan_us, (unsigned long)ina_us_max);
  loop_max_us = 0;                                     // the longest pass is per slow line
  ring_push(b, DEST_LOG, false);
}

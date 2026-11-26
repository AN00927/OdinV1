// logging.h - logging over USB serial and Bluetooth LE (Document 3, section 5.11).
// The control loop only puts lines in a ring; the log task (core 1, lowest priority) sends them out.
#pragma once
#include "types.h"

enum LogSrc : uint8_t { SRC_SERIAL = 0, SRC_BLE = 1 };

void logging_init();                                   // Bluetooth service, the ring, the log task
void log_fast();                                       // every 1000 / LOG_HZ ms (checks its own clock)
void log_slow();                                       // every LOG_SLOW_PERIOD_S (checks its own clock)
void log_fast_header(LogSrc to);                       // the column names of the fast line
void log_fast_now(LogSrc to);                          // one fast line, for the `?` command
void log_event(const char* text, int d = -1);          // "# EVENT ms text [digit]" (printed at once)
void log_eventf(const char* fmt, ...) __attribute__((format(printf, 1, 2)));
void log_warn(const char* text, int d = -1, float value = NAN);
void reply(LogSrc to, const char* fmt, ...) __attribute__((format(printf, 2, 3)));   // command output; one ring line per '\n'

bool   ble_connected();
size_t ble_rx_read(char* buf, size_t max);             // bytes the laptop has written, if any

extern bool     usb_log_on;
extern uint32_t dropped_lines;

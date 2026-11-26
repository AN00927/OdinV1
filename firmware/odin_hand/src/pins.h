// pins.h - the pin map (Document 3, section 3) and the multiplexer channels (section 3.1).
// ONE place for pin numbers. All 36 GPIO pins of the ESP32-S3-DevKitC-1 (34 usable plus the two USB pins) are used: nothing is spare.
// Bench vs hand: the bench firmware used 47 for the vibration gate, 0 for a stop button and 6 for a pad read
// directly. The hand uses 43, 0 as a mux select, and 6 as the mux signal. A board wired for the bench is
// NOT wired for the hand.
#pragma once
#include <Arduino.h>

// Digit numbers used everywhere: 0 thumb, 1 index, 2 middle, 3 ring, 4 little.
constexpr int N_DIGITS = 5;

// ---- muscle sensor envelopes (ADC1) ----
constexpr int PIN_EMG_FLEX = 1;     // site 0, flexor (closes)
constexpr int PIN_EMG_EXT  = 2;     // site 1, extensor (opens)

// ---- multiplexer CD74HC4067 (fingertip pads, battery, thermistors, rails, Hall switch) ----
constexpr int PIN_MUX_SIG = 6;      // ADC1 CH5, common pin
constexpr int PIN_MUX_S0  = 7;
constexpr int PIN_MUX_S1  = 10;
constexpr int PIN_MUX_S2  = 3;      // strapping pin (note 2): wired to a harmless logic input
constexpr int PIN_MUX_S3  = 0;      // strapping pin / BOOT button (note 2)

// ---- I2C: INA226 (total motor current, battery voltage) ----
constexpr int PIN_SDA = 8;
constexpr int PIN_SCL = 9;

// ---- encoders: PCNT units 0..3 for digits 0..3, pin interrupts for digit 4 ----
constexpr int PIN_ENC_A[N_DIGITS] = {11, 13, 15, 17, 21};
constexpr int PIN_ENC_B[N_DIGITS] = {12, 14, 16, 18, 47};   // 47 = bench vibration gate (differs)

// ---- motors, DRV8833 inputs (LEDC PWM) ----
constexpr int MOTOR_IN1[N_DIGITS] = {39, 41, 35, 37, 45};   // 45 is a strapping pin; 38 may carry the board RGB LED
constexpr int MOTOR_IN2[N_DIGITS] = {40, 42, 36, 38, 46};   // 46 is a strapping pin

// ---- haptics, switch, LED, power ----
constexpr int PIN_VIB         = 43;   // logic-level MOSFET gate, coin ERM on the 5 V rail (UART0 TX: boot messages)
constexpr int PIN_MODE_SWITCH = 44;   // tactile switch to ground, input with pull-up (UART0 RX)
constexpr int PIN_LED_RED     = 5;    // bicolour LED on the bay lid's board
constexpr int PIN_LED_GREEN   = 48;   // note 3: the board's own RGB LED also sits here (v1.0)
constexpr int PIN_POWER_OFF   = 4;    // OFF input of the soft-power module, 10 k pull-down

// ---- multiplexer channels (section 3.1) ----
enum MuxChannel : uint8_t {
  MUX_PAD0 = 0, MUX_PAD1, MUX_PAD2, MUX_PAD3, MUX_PAD4,   // fingertip pads: thumb .. little
  MUX_EMG_THUMB_A = 5, MUX_EMG_THUMB_B = 6,               // optional thumb muscle channels (note 4)
  MUX_BATT = 10, MUX_TEMP_BATT = 11, MUX_RAIL_3V3 = 12, MUX_RAIL_5V = 13, MUX_TEMP_MOTOR = 14, MUX_HALL = 15
};

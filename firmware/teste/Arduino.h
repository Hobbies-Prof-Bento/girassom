// Arduino falso para compilar e simular o firmware no computador (sem ESP32).
#pragma once
#include <cstdint>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <map>
#include <string>
using std::min; using std::max;
#define IRAM_ATTR
#define INPUT 0
#define INPUT_PULLDOWN 1
#define CHANGE 3
#define ADC_11db 3
#define constrain(x, a, b) ((x) < (a) ? (a) : ((x) > (b) ? (b) : (x)))
typedef int gpio_num_t;
namespace sim {
  extern uint64_t us; extern int nivel[40]; extern uint32_t duty[16]; extern uint32_t tom_f; extern long tons; extern float vbat;
  extern void (*isr[40])(); void passo();
}
inline uint32_t millis() { return (uint32_t)(sim::us / 1000); }
inline uint32_t micros() { return (uint32_t)sim::us; }
inline void delay(uint32_t ms) { for (uint32_t i = 0; i < ms; i++) { sim::us += 1000; sim::passo(); } }
inline int digitalRead(int p) { return sim::nivel[p]; }
inline void pinMode(int, int) {}
inline void noInterrupts() {} inline void interrupts() {}
inline int digitalPinToInterrupt(int p) { return p; }
inline void attachInterrupt(int p, void (*f)(), int) { sim::isr[p] = f; }
inline void analogSetPinAttenuation(int, int) {}
inline uint32_t analogReadMilliVolts(int) { return (uint32_t)(sim::vbat * 22.0f / 122.0f * 1000); }
inline void ledcSetup(int, uint32_t, int) {}
inline void ledcAttachPin(int, int) {}
inline void ledcWrite(int c, uint32_t v) { sim::duty[c] = v; }
inline void ledcWriteTone(int, uint32_t f) { sim::tom_f = f; sim::tons++; }
inline uint32_t esp_random() { return 12345; }

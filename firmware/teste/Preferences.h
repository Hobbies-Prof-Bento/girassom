#pragma once
#include "Arduino.h"
struct Preferences {
  static std::map<std::string, int>& m() { static std::map<std::string, int> x; return x; }
  void begin(const char*, bool) {}
  uint8_t getUChar(const char* k, uint8_t d) { return m().count(k) ? m()[k] : d; }
  bool getBool(const char* k, bool d) { return m().count(k) ? m()[k] : d; }
  void putUChar(const char* k, uint8_t v) { m()[k] = v; }
  void putBool(const char* k, bool v) { m()[k] = v; }
};

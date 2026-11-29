#pragma once
#include <cstdint>
#define ESP_PD_DOMAIN_RTC_PERIPH 0
#define ESP_PD_OPTION_ON 1
#define ESP_EXT1_WAKEUP_ANY_HIGH 1
struct Dormiu {};
inline void esp_sleep_pd_config(int, int) {}
inline void esp_sleep_enable_ext1_wakeup(uint64_t, int) {}
[[noreturn]] inline void esp_deep_sleep_start() { throw Dormiu(); }

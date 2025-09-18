#ifndef T_PROFILE_H
#define T_PROFILE_H

#include <Arduino.h>

struct TStep {
  uint16_t setPx1;
  uint16_t setPx2;
  uint16_t setPx3;
  uint16_t setPx4;
};

inline constexpr size_t maxTProfileSize = 80;

const TStep& getTProfileStep(size_t index);

#endif // T_PROFILE_H
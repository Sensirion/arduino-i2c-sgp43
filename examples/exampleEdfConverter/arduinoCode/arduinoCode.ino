#include <Arduino.h>
#include <SensirionI2cSgp43.h>
#include <Wire.h>
#include "t_profile.h"

// macro definitions
// make sure that we use the proper definition of NO_ERROR
#ifdef NO_ERROR
#undef NO_ERROR
#endif
#define NO_ERROR 0

SensirionI2cSgp43 sensor;

static char errorMessage[64];
static int16_t error;
static uint8_t tStepID = 1;

void setup() {
    Serial.begin(115200);
    while (!Serial) {
        delay(100);
    }
    Wire.begin();
    sensor.begin(Wire, SGP43_I2C_ADDR_59);
}

void loop() {
    if (tStepID > maxTProfileSize) tStepID = 1;

    static uint64_t last_millis = 0;
    uint16_t srawPx1 = 0;
    uint16_t srawPx2 = 0;
    uint16_t srawPx3 = 0;
    uint16_t srawPx4 = 0;
    const TStep& TProfile = getTProfileStep(tStepID - 1);

    error = sensor.measureAndSetTemperatures(TProfile.setPx1, TProfile.setPx2, TProfile.setPx3, 
                                             TProfile.setPx4, srawPx1, srawPx2, srawPx3, srawPx4);
    if (error != NO_ERROR) {
        Serial.print("Error trying to execute measureAndSetTemperatures(): ");
        errorToString(error, errorMessage, sizeof errorMessage);
        Serial.println(errorMessage);
        return;
    }
    Serial.print(millis());
    Serial.print(",");
    Serial.print(srawPx1);
    Serial.print(",");
    Serial.print(srawPx2);
    Serial.print(",");
    Serial.print(srawPx3);
    Serial.print(",");
    Serial.print(srawPx4);
    Serial.print(",");
    Serial.print(TProfile.setPx1);
    Serial.print(",");
    Serial.print(TProfile.setPx2);
    Serial.print(",");
    Serial.print(TProfile.setPx3);
    Serial.print(",");
    Serial.print(TProfile.setPx4);
    Serial.print(",");
    Serial.println(tStepID++);
    while ((millis() - last_millis) < 250);
    last_millis = millis();
}
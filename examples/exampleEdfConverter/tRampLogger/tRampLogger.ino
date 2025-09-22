#include "default_tprofile.h"
#include <Arduino.h>
#include <SensirionI2cSgp43.h>
#include <Wire.h>

// macro definitions
// make sure that we use the proper definition of NO_ERROR
#ifdef NO_ERROR
#undef NO_ERROR
#endif
#define NO_ERROR 0

#define ARRAY_SIZE(arr) (sizeof(arr) / sizeof(arr[0]))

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
    if (tStepID > ARRAY_SIZE(TProfile))
        tStepID = 1;

    static uint64_t last_millis = millis();
    uint16_t srawPx1 = 0;
    uint16_t srawPx2 = 0;
    uint16_t srawPx3 = 0;
    uint16_t srawPx4 = 0;
    uint16_t setPx1 = TProfile[tStepID - 1].setPx1;
    uint16_t setPx2 = TProfile[tStepID - 1].setPx2;
    uint16_t setPx3 = TProfile[tStepID - 1].setPx3;
    uint16_t setPx4 = TProfile[tStepID - 1].setPx4;

    error = sensor.measureAndSetTemperatures(
        setPx1, setPx2, setPx3, setPx4, srawPx1, srawPx2, srawPx3, srawPx4);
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
    Serial.print(setPx1);
    Serial.print(",");
    Serial.print(setPx2);
    Serial.print(",");
    Serial.print(setPx3);
    Serial.print(",");
    Serial.print(setPx4);
    Serial.print(",");
    Serial.println(tStepID++);
    while ((millis() - last_millis) < 250);
    last_millis = millis();
}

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
static uint16_t tStepCount = ARRAY_SIZE(TProfile);
static uint16_t tStepIdx;

static uint16_t srawPx1, srawPx2, srawPx3, srawPx4;
static uint16_t setPx1, setPx2, setPx3, setPx4;

uint64_t serialNumber;

void printSerialNumber() {
    unsigned char tmp;
    uint64_t n = serialNumber;
    String result = "";
    if (n == 0) {
        Serial.println(0);
        return;
    }

    while (n > 0) {
        tmp = n % 10;
        result = String(tmp) + result;
        n = (n - tmp) / 10;
    }
    Serial.println(result);
}

void printStep() {
    // Step Number
    uint16_t tStepNumber = tStepIdx;
    if (tStepNumber == 0) {
        tStepNumber = tStepCount;
    }

    // Get temperature step belonging to the current step number.
    struct TStep step = TProfile[tStepNumber - 1];

    if (tStepNumber == 1) {
        Serial.print("SerialNumber=");
        printSerialNumber();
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
    Serial.print(step.setPx1);
    Serial.print(",");
    Serial.print(step.setPx2);
    Serial.print(",");
    Serial.print(step.setPx3);
    Serial.print(",");
    Serial.print(step.setPx4);
    Serial.print(",");
    Serial.println(tStepNumber);
}

bool measureAndSetTemperatures() {
    error = sensor.measureAndSetTemperatures(
        setPx1, setPx2, setPx3, setPx4, srawPx1, srawPx2, srawPx3, srawPx4);
    if (error != NO_ERROR) {
        Serial.print("Error trying to execute measureAndSetTemperatures(): ");
        errorToString(error, errorMessage, sizeof errorMessage);
        Serial.println(errorMessage);
        return false;
    }
    return true;
}

void setup() {
    Serial.begin(115200);
    while (!Serial) {
        delay(100);
    }

    Wire.begin();
    sensor.begin(Wire, SGP43_I2C_ADDR_59);

    error = sensor.getSerialNumber(serialNumber);
    if (error != NO_ERROR) {
        Serial.print("Error trying to execute getSerialNumber(): ");
        errorToString(error, errorMessage, sizeof errorMessage);
        Serial.println(errorMessage);
    }

    tStepIdx = tStepCount - 1;
    // Set initial temperature to last step and measure.
    setPx2 = TProfile[tStepIdx].setPx2;
    setPx3 = TProfile[tStepIdx].setPx3;
    setPx4 = TProfile[tStepIdx].setPx4;
    setPx1 = TProfile[tStepIdx].setPx1;
    if (!measureAndSetTemperatures())
        return;
    delay(250);
}

void loop() {
    // Update step index
    // Reset step index if we reached the end of the temperature profile.
    tStepIdx = (tStepIdx + 1) % tStepCount;

    static uint64_t last_millis = millis();

    setPx1 = TProfile[tStepIdx].setPx1;
    setPx2 = TProfile[tStepIdx].setPx2;
    setPx3 = TProfile[tStepIdx].setPx3;
    setPx4 = TProfile[tStepIdx].setPx4;
    // Update measurement values. Skip step if measurement failed
    if (!measureAndSetTemperatures())
        return;

    printStep();

    while ((millis() - last_millis) < 250)
        continue;
    last_millis = millis();
}

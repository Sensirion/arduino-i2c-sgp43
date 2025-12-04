# Sensirion I²C SGP43 Arduino Library

This is the Sensirion SGP43 library for Arduino allowing you to
communicate with a SGP43 sensor
over I²C.

<img src="images/sensor_sgp43.png" width="226" alt="Image of a SGP43">

Click [here](https://sensirion.com/products/catalog/SGP41/) to learn more about the Sensirion SGP43 sensor.

Air Quality Sensor for VOC and NOx Measurements.

The default I²C address of [SGP43](https://sensirion.com/products/catalog/SGP41/) is **0x59**.

## Installation of the library

This library can be installed using the Arduino Library manager:
Start the [Arduino IDE](http://www.arduino.cc/en/main/software) and open
the Library Manager via

`Sketch` ➔ `Include Library` ➔ `Manage Libraries...`

Search for the `Sensirion I2C SGP43` library in the `Filter
your search...` field and install it by clicking the `install` button.

If you cannot find it in the library manager, download the latest release as .zip file
and add it to your [Arduino IDE](http://www.arduino.cc/en/main/software) via

`Sketch` ➔ `Include Library` ➔ `Add .ZIP Library...`

Don't forget to **install the dependencies** listed below the same way via library
manager or `Add .ZIP Library`

#### Dependencies

* [Sensirion Core](https://github.com/Sensirion/arduino-core)

## Connect the sensor

Use the following pin description to connect your SGP43 to the standard I²C bus of your Arduino board:

<img src="images/sgp41_pinout.jpg" width="223" alt="The pinout of the SGP43 sensor.">

| *Pin* | *Cable Color* | *Name* | *Description*                   | *Comments*                                                 |
|-------|---------------|:------:|---------------------------------|------------------------------------------------------------|
| 1     | red           |  VDD   | Supply Voltage                  | 1.7V to 3.6V                                               |
| 2     | black         |  GND   | Ground                          |                                                            |
| 3     | green         |  SDA   | I2C: Serial data input / output |                                                            |
| 4     | blue          |   NC   | Do not connect                  |                                                            |
| 5     |               |  VDDH  |                                 | Supply voltage hotplate; see data sheet on how to connect. |
| 6     | yellow        |  SCL   | I2C: Serial clock input         |                                                            |

The recommended voltage is 3.3V.

### Board specific wiring

You will find pinout schematics for recommended board models below:



<details><summary>Arduino Uno</summary>
<p>

| *SGP43* | *SGP43 Pin* | *Cable Color* | *Board Pin* |
|:-------:|-------------|---------------|-------------|
|   VDD   | 1           | red           | 3.3V        |
|   GND   | 2           | black         | GND         |
|   SDA   | 3           | green         | D18/SDA     |
|  VDDH   | 5           |               |             |
|   SCL   | 6           | yellow        | D19/SCL     |

<img src="images/Arduino-Uno-Rev3-i2c-pinout-3.3V.png" width="600px" alt="Arduino UNO pinout image">
</p>
</details>




<details><summary>Arduino Nano</summary>
<p>

| *SGP43* | *SGP43 Pin* | *Cable Color* | *Board Pin* |
|:-------:|-------------|---------------|-------------|
|   VDD   | 1           | red           | 3.3V        |
|   GND   | 2           | black         | GND         |
|   SDA   | 3           | green         | A4          |
|  VDDH   | 5           |               |             |
|   SCL   | 6           | yellow        | A5          |

<img src="images/Arduino-Nano-i2c-pinout-3.3V.png" width="600px" alt="Arduino Nano pinout image">
</p>
</details>




<details><summary>Arduino Micro</summary>
<p>

| *SGP43* | *SGP43 Pin* | *Cable Color* | *Board Pin* |
|:-------:|-------------|---------------|-------------|
|   VDD   | 1           | red           | 3.3V        |
|   GND   | 2           | black         | GND         |
|   SDA   | 3           | green         | D2/SDA      |
|  VDDH   | 5           |               |             |
|   SCL   | 6           | yellow        | ~D3/SCL     |

<img src="images/Arduino-Micro-i2c-pinout-3.3V.png" width="600px" alt="Arduino Micro pinout image">
</p>
</details>




<details><summary>Arduino Mega 2560</summary>
<p>

| *SGP43* | *SGP43 Pin* | *Cable Color* | *Board Pin* |
|:-------:|-------------|---------------|-------------|
|   VDD   | 1           | red           | 3.3V        |
|   GND   | 2           | black         | GND         |
|   SDA   | 3           | green         | D20/SDA     |
|  VDDH   | 5           |               |             |
|   SCL   | 6           | yellow        | D21/SCL     |

<img src="images/Arduino-Mega-2560-Rev3-i2c-pinout-3.3V.png" width="600px" alt="Arduino Mega 2560 pinout image">
</p>
</details>




<details><summary>ESP32 DevKitC</summary>
<p>

| *SGP43* | *SGP43 Pin* | *Cable Color* | *Board Pin* |
|:-------:|-------------|---------------|-------------|
|   VDD   | 1           | red           | 3V3         |
|   GND   | 2           | black         | GND         |
|   SDA   | 3           | green         | GPIO 21     |
|  VDDH   | 5           |               |             |
|   SCL   | 6           | yellow        | GPIO 22     |

<img src="images/esp32-devkitc-i2c-pinout-3.3V.png" width="600px" alt="ESP32 DevKitC pinout image">
</p>
</details>

## Quick Start

1. Install the libraries and dependencies according to [Installation of the library](#installation-of-the-library)

2. Connect the SGP43 sensor to your Arduino as explained in [Connect the sensor](#connect-the-sensor)

3. Open the `exampleUsage` sample project within the Arduino IDE:

   `File` ➔ `Examples` ➔ `Sensirion I2C SGP43` ➔ `exampleUsage`

4. When the upload process has finished, open the `Serial Monitor` or `Serial
   Plotter` via the `Tools` menu to observe the measurement values. Note that
   the `Baud Rate` in the used tool has to be set to `115200 baud`.

5. Click the `Upload` button in the Arduino IDE or `Sketch` ➔ `Upload`

## Contributing

**Contributions are welcome!**

This Sensirion library uses
[`clang-format`](https://releases.llvm.org/download.html) to standardize the
formatting of all our `.cpp` and `.h` files. Make sure your contributions are
formatted accordingly:

The `-i` flag will apply the format changes to the files listed.

```bash
clang-format -i src/*.cpp src/*.h
```

Note that differences from this formatting will result in a failed build until
they are fixed.
:

## License

See [LICENSE](LICENSE).

# SGP43 Classifier Example

This example converts a log output from the Arduino measurement into an EDF file which can be read by Sensirion's
DataViewer. DataViewer is integrated
into [ControlCenter](https://sensirion.com/products/sensor-evaluation/control-center).

## Usage

1. Compile the Arduino script and upload it to the microcontroller.
2. Check on which port the Arduino is connected to.
3. Follow the instructions in the following  [README](./python_sgp43_classifier/README.md) on how to collect
   measurements and run the classification script.

## Add New Temperature Profile

1. Copy the `default_tprofile.h` and rename it.
2. Edit the array.
3. In exampleSGP43Classifer.ino, change `#include "default_tprofile.h"` to include your newly created profile.

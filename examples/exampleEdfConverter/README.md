# EDF Writer

This example converts a log output from the Arduino measurement into an EDF file which can be read by Sensirion's
DataViewer. DataViewer is integrated
into [ControlCenter](https://sensirion.com/products/sensor-evaluation/control-center).

## Usage:

1. Compile the Arduino script and upload it to the microcontroller.
2. Check on which port the Arduino is connected to.
3. Run the [Python script](./py_scripts/edfWriter/README.md)

## Add New Temperature Profile

1. Go to [tRampLogger](./tRampLogger/).
2. Copy the default_tprofile.h and rename it.
3. Edit the array.
4. In tRampLogger.ino, change `#include "default_tprofile.h"` to include your newly created profile.

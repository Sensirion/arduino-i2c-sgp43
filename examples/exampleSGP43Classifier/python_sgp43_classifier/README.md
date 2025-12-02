# SGP43 Classifier

This script converts the log output from the Arduino into an EDF file and predicts if air, banana or
coffee beans were measured.

## Requirements
To run the python scripts, you need Python 3.11 or higher.

## Install dependencies

### Using uv
`uv sync`

### Using pip
Install the dependencies with this command:
`pip install -r requirements.txt`


## Measurement and Prediction script

The measurement and prediction script can be used to measure a substance and output the predicted category live.

Measurement and prediction can also be performed separately by using the respective script described in the sections
below.

Plug in the microcontroller before running the script.
You need to provide the port where the microcontroller is attached.

Start the script with this command:

`python main.py measure-and-predict --port <port>`

Arguments:

- `--port`:                 Port where the microcontroller is attached. [**required**, e.g. USB1 or COM1]
- `--log-path`:             Path to the folder where the output file will be generated. [**optional**, default: current folder]
- `--baud`:                 VCP transmission speed (baud-rate). [**optional**, default: 115200]
- `--classifier-path PATH`: Path to the pickled classifier. [**optional**, default: air_banana_coffee.clf]

A new EDF file will be created when it first detects a new loop. Each time a new loop is started, the previous loop is
added directly to the EDF file.

The predicted category will be output in the console, along with the predictor values of all three predictors. If a decision
for a category is uncertain, ??? is output. This is typically the case right after powering up the sensor or when changing
from one category to another (e.g. when moving the sensor from air into a jar with coffee beans).

## Measurement script

The measurement script can be used to log measured data to a file for later processing.

Plug in the microcontroller before running the measurement script.
You need to provide the port where the microcontroller is attached.

Start the script with this command:

`python main.py measure --port <port>`

Arguments:

- `--port`:     Port where the microcontroller is attached. [**required**, e.g. USB1 or COM1]
- `--log-path`: Path to the folder where the output file will be generated. [**optional**, default: current folder]
- `--baud`:     VCP transmission speed (baud-rate). [**optional**, default: 115200]

A new EDF file will be created when it first detects a new loop. Each time a new loop is started, the previous loop is
added directly to the EDF file.

## Prediction script

The prediction script can be used to predict the measured substance based on the EDF file created by the measurement
script.

The script needs a classifier model which is located in the `sgp43_classifier` folder and names `air_banana_coffee.clf`.

Start the script with this command:

`python main.py predict --p <path>`

Arguments:
-  `-p, --measurement-path PATH`:  Path to the measurement EDF file.  [**required**]
-  `-o, --output-path PATH`:       Path to write the predicted output EDF file. [**optional**, default: current path]
-  `-c, --classifier-path PATH`:   Path to the pickled classifier. [**optional**, default: air_banana_coffee.clf]

A new EDF file with the predicted category will be created. 
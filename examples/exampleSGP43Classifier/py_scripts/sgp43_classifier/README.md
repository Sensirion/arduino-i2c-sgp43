# SGP43 Classifier

This script converts the log output from the Arduino into an EDF file and predicts if air, banana or coffee was
measured.

## Requirements
To run the python scripts, you need Python 3.11 or higher.

## Install dependencies

### Using uv
`uv sync`

### Using pip
Install the dependencies with this command:
`pip install -r requirements.txt`


## Start Script
[README.md](../../../../README.md)
## Measurement script
Plug in the microcontroller before running the measurement script.
You need to provide the port where the microcontroller is attached.

Start the script with this command:

`python main.py measure --port <port>`

Arguments:

- `--port`: Port where the microcontroller is attached. [**required**, e.g. USB1]
- `--path`: Path to the folder where the output file will be generated. [**optional**, default: current folder]
- `--baud`: VCP transmission speed (baud-rate). [**optional**, default: 115200]
- `--tz`:   Your local timezone. [**optional**, default: Europe/Zurich]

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
-  `--tz TEXT`:                    Your local timezone. [**optional**, default: Europe/Zurich]
-  `-o, --output-path PATH`:       Path to write the predicted output EDF file. [**optional**, default: current path]
-  `-c, --classifier-path PATH`:   Path to the pickled classifier. [**optional**, default: air_banana_coffee.clf]

A new EDF file with the predicted category will be created. 
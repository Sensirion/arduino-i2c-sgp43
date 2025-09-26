# SGP43 EDF Writer

This script converts the log output from the Arduino into an EDF file.

## Start Script

Start the script with this command:

`python main.py`

Arguments:

- `--port`: Port where the microcontroller is attached. [**required**]
- `--path`: Path to the folder where the output file will be generated. [**optional**, default: current folder]
- `--baud`: VCP transmission speed (baud-rate). [**optional**, default: 115200]
- `--tz`: Your local timezone. [**optional**, default: Europe/Zurich]

A new EDF file will be created when it first detects a new loop. Each time a new loop is started, the previous loop is
added directly to the EDF file.

# SGP43 EDF Writer
This script converts the log output form the Arduino into an EDF file.

## Custom data processing

Use these functions to parse the log output and convert it to an EDF file. In between, you can process the data as needed:
* `get_loops()`: Parse Arduino log output.
* `write_edf()`: Generate an EDF file.
* `get_epoch_UTC().total_seconds()`: Returns the Epoch UTC in seconds. This is used by DataViewer as the absolute timestamp for a data point.

## Direct convertion to an EDF file

Use this command to convert the log output as it is directly into an EDF file:

`python edf_converter.py <Path to log output .txt file> <Path to output .edf file>`

The output EDF file will be created if it does not already exist.

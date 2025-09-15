## SGP43 EDF Writer
This script converts the log output form the arduino into an EDF file.

#### Command to parse Arduino log output:
`get_loops()`

#### Command to convert loop structure to EDF structure
`loops_to_edf()`

#### Command to generate EDF file from EDF structure
`write_edf()`

#### Convert log output to EDF file
`python edf_converter.py <Path to log output .txt file> <output folder>`
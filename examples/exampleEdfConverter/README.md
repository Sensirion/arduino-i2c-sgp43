# EdfConverter

This example converts a logoutput from the Arduino measurement into an edf file which can be read by Sensirion's DataViewer. DataViewer is integrated into [ControlCenter](https://sensirion.com/products/sensor-evaluation/control-center).

> **Note:** The Arduino SerialMonitor does not have inifnite size and copying log output is not easy. It is recomendend to use an other serial plotter like [this](https://marketplace.visualstudio.com/items?itemName=ms-vscode.vscode-serial-monitor) VSCode extension

## Usage:

1. Run the Arduino script and record data as long as you want.
2. Copy the Arduino log output into a new .txt file
3. Use the [Python script](./py_scripts/edfWriter/README.md)
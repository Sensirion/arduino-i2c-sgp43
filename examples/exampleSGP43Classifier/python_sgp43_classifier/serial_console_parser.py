from __future__ import annotations

import csv
from datetime import datetime
from enum import Enum
from pathlib import Path
from time import sleep
from typing import Generator

import click
import pandas as pd
import serial

from classifier import Classifier, classify_measurement
from data_processing import df_to_measurement
from edf_helper import EdfColumn, create_edf_file
from temperature_profile import TemperatureStep, TemperatureProfileLoop

MEASUREMENT_EDF_COLUMNS = ["Epoch_UTC",
                           "SRAW_Px1", "SRAW_Px2", "SRAW_Px3", "SRAW_Px4",
                           "T_Px1", "T_Px2", "T_Px3", "T_Px4",
                           "StepNo"]


class LoopState(Enum):
    SKIPPED = 1
    NEW_LOOP = 2
    NEW_STEP = 3


class SerialConsoleParser:
    def __init__(self,
                 serial_port: serial.Serial,
                 file_path: Path):
        self._serial = serial_port
        self._file_path = file_path
        self._loop_id: int = 0
        # The epoch UTC offset of the measurement.
        # By adding the relative timestamp of the step, you get the actual epoch UTC timestamp.
        self._epoch_utc_offset: float = 0.0
        self._tmp_steps: list[TemperatureStep] = []
        self._loops: list[TemperatureProfileLoop] = []

    def run(self):
        """
        Parse the serial data and create loops
        """
        while True:
            for state in self._process_data_from_serial_port():
                if state == LoopState.NEW_LOOP:
                    self._write_loops_to_file(file_path=self._file_path)
            sleep(0.01)  # Avoid busy waiting

    def run_and_predict(self, classifier: Classifier):
        while True:
            for state in self._process_data_from_serial_port():
                if state == LoopState.NEW_LOOP:
                    if self._loops:
                        data = self._loops_to_df()
                        self._predict_loop(data=data, classifier=classifier)
                        self._write_loops_to_file(file_path=self._file_path)
            sleep(0.01)  # Avoid busy waiting

    def _check_serial(self) -> int:
        return self._serial.in_waiting

    def _process_data_from_serial_port(self) -> Generator[LoopState]:
        for step in self._process_temperature_step():
            if step is None:
                click.echo("Failed to parse step.", err=True)
                yield LoopState.SKIPPED
            elif step.step_id == 1 and self._loop_id == 0:
                click.echo("Found start. Initializing new measurement.")
                self._init_measurement(step)
                yield LoopState.NEW_LOOP
            elif step.step_id == 1:
                click.echo(f"Loop {self._loop_id} completed.")
                self._next_loop(step)
                yield LoopState.NEW_LOOP
            elif self._loop_id == 0:
                yield LoopState.SKIPPED
            else:
                self._tmp_steps.append(step)
                yield LoopState.NEW_STEP

    def _init_measurement(self, first_step: TemperatureStep):
        """Initialize the measurement once the first step is received."""
        # Create the measurement EDF file
        create_measurement_edf_file(file_path=self._file_path)
        epoch_utc_now = datetime.now().timestamp()
        self._epoch_utc_offset = epoch_utc_now - first_step.epoch_utc
        self._init_new_loop(
            TemperatureStep(data=first_step.data, epoch_utc=epoch_utc_now, step_id=first_step.step_id)
        )

    def _write_loops_to_file(self, file_path: Path) -> None:
        """
        Consume loops and append the data to the provided file_path
        :param file_path: the file to append the data to
        """
        for loop in self._loops:
            write_loop_to_file(file_path=file_path, loop=loop)
        self._loops = []

    def _loops_to_df(self) -> pd.DataFrame:
        data = [step.as_list() for loop in self._loops for step in loop.steps]
        df = pd.DataFrame(data, columns=MEASUREMENT_EDF_COLUMNS)
        df.set_index("Epoch_UTC", inplace=True)
        return df

    def _process_temperature_step(self) -> Generator[TemperatureStep | None]:
        """
        Wait for data on the serial port and process a temperature step
        :raise InvalidStepException: if the data line is not valid
        :return:
        """
        while self._check_serial() > 0:
            line = self._serial.readline().decode('utf-8').rstrip().split(",")
            if len(line) != 10:
                yield None
            else:
                values = [float(val) for val in line]
                data = values[1:-1]
                epoch_utc = self._epoch_utc_offset + (values[0] / 1000.0)
                step = int(values[-1])
                yield TemperatureStep(data=data, epoch_utc=epoch_utc, step_id=step)

    def _init_new_loop(self, first_step: TemperatureStep):
        """
        Initialize a new loop with the provided first step
        :param first_step: The first step of the loop
        """
        self._loop_id += 1
        self._tmp_steps.append(first_step)

    def _next_loop(self, first_step: TemperatureStep):
        """
        Process the current loop and switch to the next one
        :param first_step: The first step of the next loop
        """
        self._loops.append(TemperatureProfileLoop(self._tmp_steps[:], self._tmp_steps[0].epoch_utc, self._loop_id))
        self._tmp_steps = []
        self._init_new_loop(first_step)

    @staticmethod
    def _predict_loop(data: pd.DataFrame, classifier: Classifier):
        measurement = df_to_measurement(data)
        y_predicted, _ = classify_measurement(classifier, measurement)
        category_id = int(y_predicted.iloc[0, 0])
        category = classifier.categories[category_id]
        click.echo(f"Predicted category: {category} [{category_id}]")


def write_loop_to_file(file_path: Path, loop: TemperatureProfileLoop):
    with file_path.open("a", encoding="utf-8", newline="") as f:
        csvwriter = csv.writer(f, delimiter="\t")
        for step in loop.steps:
            csvwriter.writerow(step.as_list())


def create_measurement_edf_file(file_path: Path, sensor_serial_number: str = "1"):
    columns = [
        EdfColumn(name='Epoch_UTC', type='float64', format='.3f', unit='s')
    ]
    pixel_metadata = [f"Sensor_Serial_Number={sensor_serial_number}", "SensorName=SGP43", "Product=SGP43"]
    for ix in range(1, 5):
        columns.append(EdfColumn(name=f'SRAW_Px{ix}', type='float', format='.0f', metadata=pixel_metadata))
    for ix in range(1, 5):
        columns.append(EdfColumn(name=f'T_Px{ix}', type='float', format='.0f', unit="°C", metadata=pixel_metadata))
    columns.append(EdfColumn(name='StepNo', type='float', format='.0f', metadata=pixel_metadata))

    create_edf_file(file_path=file_path, application_name='SGP43 Temperature Profile Measurement', columns=columns)

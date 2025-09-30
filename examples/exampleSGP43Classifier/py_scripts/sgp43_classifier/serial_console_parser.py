from __future__ import annotations

import csv
from datetime import datetime
from enum import Enum
from pathlib import Path
from time import sleep
from typing import Generator

import click
import serial
from pytz import tzinfo

from temperature_profile import TemperatureStep, TemperatureProfileLoop


class LoopState(Enum):
    SKIPPED = 1
    NEW_LOOP = 2
    NEW_STEP = 3


class SerialConsoleParser:
    def __init__(self,
                 serial_port: serial.Serial,
                 time_zone: tzinfo.DstTzInfo):
        self._serial = serial_port
        self._loop_id: int = 0
        # The epoch UTC offset of the measurement.
        # By adding the relative timestamp of the step, you get the actual epoch UTC timestamp.
        self._epoch_utc_offset: float = 0.0
        self._tmp_steps: list[TemperatureStep] = []
        self._loops: list[TemperatureProfileLoop] = []
        self._time_zone = time_zone

    def run(self, file_path: Path):
        """
        :param file_path: the file to append the data to
        Parse the serial data and create loops
        """
        while True:
            for state in self._process_data_from_serial_port():
                if state == LoopState.NEW_LOOP:
                    self._write_loops_to_file(file_path=file_path)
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

        epoch_utc_now = datetime.now().astimezone(self._time_zone).timestamp()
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


def write_loop_to_file(file_path: Path, loop: TemperatureProfileLoop):
    with file_path.open("a", encoding="utf-8", newline="") as f:
        csvwriter = csv.writer(f, delimiter="\t")
        for step in loop.steps:
            csvwriter.writerow(step.as_list())

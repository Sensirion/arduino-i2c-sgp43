from __future__ import annotations

import csv
from datetime import datetime
from enum import Enum
from pathlib import Path
from time import sleep

import click
import serial
from pytz import tzinfo

from temperature_profile import TemperatureStep, TemperatureProfileLoop, InvalidStepException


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
        self._loop_start_time: datetime
        self._loop_initial_timestamp_s: float
        self._tmp_steps: list[TemperatureStep] = []
        self._loops: list[TemperatureProfileLoop] = []
        self._time_zone = time_zone

        self._find_loop_start()

    def run(self, file_path: Path):
        """
        :param file_path: the file to append the data to
        Parse the serial data and create loops
        """
        while True:
            while self._check_serial() <= 0:
                sleep(0.25)

            if self._process_data_from_serial_port() == LoopState.NEW_LOOP:
                self._write_loops_to_file(file_path=file_path)

    def _check_serial(self) -> int:
        return self._serial.in_waiting

    def _process_data_from_serial_port(self) -> LoopState:
        try:
            step = self._process_temperature_step()
        except InvalidStepException:
            return LoopState.SKIPPED
        if step.step_id == 1:
            self._next_loop(step)
            return LoopState.NEW_LOOP
        self._tmp_steps.append(step)
        return LoopState.NEW_STEP

    def _write_loops_to_file(self, file_path: Path) -> None:
        """
        Consume loops and append the data to the provided file_path
        :param file_path: the file to append the data to
        """
        for loop in self._loops:
            write_loop_to_file(file_path=file_path, loop=loop)
        self._loops = []

    def _process_temperature_step(self) -> TemperatureStep:
        """
        Wait for data on the serial port and process a temperature step
        :raise InvalidStepException: if the data line is not valid
        :return:
        """
        while self._check_serial() <= 0:
            sleep(0.01)  # Avoid busy waiting

        line = self._serial.readline().decode('utf-8').rstrip().split(",")

        if len(line) != 10:
            raise InvalidStepException('Expected 10 data values, got {}'.format(len(line)))
        data = [float(val) for val in line]
        return TemperatureStep(data[1:-1], data[0], int(data[-1]))

    def _find_loop_start(self):
        while True:
            try:
                step = self._process_temperature_step()
                if step.step_id == 1:
                    self._init_new_loop(step)
                    return
            except InvalidStepException:
                continue

    def _init_new_loop(self, first_step: TemperatureStep):
        """
        Initialize a new loop with the provided first step
        :param first_step: The first step of the loop
        """
        self._loop_start_time = datetime.now().astimezone(self._time_zone)
        self._loop_id += 1
        self._loop_initial_timestamp_s = first_step.rel_timestamp_s
        self._tmp_steps.append(first_step)

    def _next_loop(self, first_step: TemperatureStep):
        """
        Process the current loop and switch to the next one
        :param first_step: The first step of the next loop
        """
        for step in self._tmp_steps:
            step.rel_timestamp_s -= self._loop_initial_timestamp_s
        self._loops.append(TemperatureProfileLoop(self._tmp_steps[:], self._loop_start_time, self._loop_id))
        self._tmp_steps = []
        click.echo(f"Loop num: {self._loop_id}")
        self._init_new_loop(first_step)


def write_loop_to_file(file_path: Path, loop: TemperatureProfileLoop):
    edf_data_elements = loop_to_edf_format(loop)
    with file_path.open("a", encoding="utf-8", newline="") as f:
        csvwriter = csv.writer(f, delimiter="\t")
        for data_element in edf_data_elements:
            csvwriter.writerow(data_element)


def loop_to_edf_format(loop: TemperatureProfileLoop) -> list:
    edf_data_elements: list = []
    loop_epoch = loop.start_time.timestamp()
    for step in loop.steps:
        edf_data_elements.append([(loop_epoch + step.rel_timestamp_s)] + step.data + [step.step_id])

    return edf_data_elements

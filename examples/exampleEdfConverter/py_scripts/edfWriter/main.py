#!/usr/bin/env python3

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from pytz import timezone
from pathlib import Path
import csv
import serial
import click

@dataclass
class TStep:
    data: list[int]
    rel_timestamp_ms: int
    step_id: int

@dataclass
class TLoop:
    steps: list[TStep]
    start_time: datetime
    loop_id: int

class SerialReader:
    def __init__(self, serial: serial):
        self.serial = serial
        self.loop_id: int
        self.loop_start_time: datetime
        self.loop_initial_timestamp_ms: int
        self.tmp_steps: list[TStep] = []
        self.loops: list[TLoop] = []
        self._find_loop_start()

    def check_serial(self) -> int:
        return self.serial.in_waiting

    def read_serial(self) -> str:
        line = self.serial.readline().decode('utf-8').rstrip().split(",")
        if len(line) != 10:
            return "skipped"
        int_list = [int(x) for x in line]
        step = TStep(int_list[1:-1], int_list[0], int_list[-1])
        self.tmp_steps.append(step)
        if step.step_id == 1:
            self._new_loop(datetime.now().astimezone(TZ))
            return "new_loop"
        return "new_step"

    def _find_loop_start(self):
        while 1:
            if self.serial.in_waiting > 0:
                line = self.serial.readline().decode('utf-8').rstrip().split(",")
                if len(line) == 10 and line[-1] == "1":
                    self.loop_start_time = datetime.now().astimezone(TZ)
                    int_list = [int(x) for x in line]
                    step = TStep(int_list[1:-1], int_list[0], int_list[-1])
                    self.tmp_steps.append(step)
                    self.loop_id = 1
                    self.loop_initial_timestamp_ms = step.rel_timestamp_ms
                    return

    def _new_loop(self, start_time: datetime):
        steps = self.tmp_steps
        first_step = steps.pop(-1)
        self.tmp_steps = [first_step]
        for step in steps:
            step.rel_timestamp_ms -= self.loop_initial_timestamp_ms
        self.loops.append(TLoop(steps, self.loop_start_time, self.loop_id))
        click.echo(f"Loop num: {self.loop_id}")
        self.loop_id += 1
        self.loop_start_time = start_time
        self.loop_initial_timestamp_ms = first_step.rel_timestamp_ms

def get_epoch(input_time: datetime) -> timedelta:
    return input_time - datetime(1970,1,1,0, 0, 0, 0, timezone("Etc/UTC"))

def create_edf_file(file_path: Path):
    header = ("# EdfVersion=5.0\n" +
              f"# Date={datetime.now().astimezone(TZ).isoformat()}\n" +
              "# SensorName=SGP43\n" +
              "# ApplicationName=SGP43 Temperature Ramp\n" +
              "# ApplicationVersion=1.0.0\n" +
              "# ")
    column_metadata = ["Type=float64,Format=.3f,unit=s",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43"]
    fields = ["Epoch_UTC", "SRAW_Px1", "SRAW_Px2", "SRAW_Px3", "SRAW_Px4", "T_Px1", "T_Px2", "T_Px3", "T_Px4", "StepNo"]
    with open(file_path, "a", encoding="utf-8", newline="") as f:
        f.write(header)
        csvwriter = csv.writer(f, delimiter="\t")
        csvwriter.writerow(column_metadata)
        csvwriter.writerow(fields)

def write_loop_to_file(file_path: Path, loop: TLoop):
    edf_data_elements = loop_to_edf_format(loop)
    with open(file_path, "a", encoding="utf-8", newline="") as f:
        csvwriter = csv.writer(f, delimiter="\t")
        for data_element in edf_data_elements:
            csvwriter.writerow(data_element)

def loop_to_edf_format(loop: TLoop) -> list:
    edf_data_elements: list = []
    loop_epoch = get_epoch(loop.start_time).total_seconds()
    for step in loop.steps:
        rel_timestamp_s = step.rel_timestamp_ms / 1000.0
        edf_data_elements.append([(loop_epoch + rel_timestamp_s)] + step.data + [step.step_id])

    return edf_data_elements

@click.command()
@click.option('--port', help='Port where the microcontroller is attached.')
@click.option('--baud', default=115200, help='VCP transmission speed (baudrate).')
@click.option('--tz', default='Europe/Zurich', help='Your local timezone.')
@click.option('--path', default='/', help='Path to the folder where the output file will be generated.')
def main(port, baud, tz, path):
    global TZ
    TZ = timezone(tz)
    with serial.Serial(port, baud, timeout=0) as ser:
        console_parser = SerialReader(ser)
        click.echo('found start')
        file_path = Path(path) / f'{datetime.now().strftime("%Y%m%d-%H%M%S")}-sgp43_tprofile_measurement.edf'
        create_edf_file(file_path)
        while 1:
            if console_parser.check_serial() > 0:
                if console_parser.read_serial() == "new_loop":
                    write_loop_to_file(file_path, console_parser.loops[-1])

if __name__ == "__main__":
    main()
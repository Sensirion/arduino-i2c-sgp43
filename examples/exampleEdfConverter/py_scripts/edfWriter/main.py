#!/usr/bin/env python3

from __future__ import annotations
import  argparse
from dataclasses import dataclass
from datetime import datetime, timedelta
from pytz import timezone
from log_parser import TLoop, get_loops
import csv

@dataclass
class EdfData:
    column_metadata: list[str]
    fields: list[str]
    data: list[list]

def get_epoch(input_time: datetime) -> timedelta:
    return input_time - datetime(1970,1,1,0, 0, 0, 0, timezone("Etc/UTC"))

def write_edf(file_path: str, edf_data: EdfData):
    header = ("# EdfVersion=5.0\n" +
              f"# Date={datetime.now().astimezone(timezone('Europe/Zurich')).isoformat()}\n" +
              "# SensorName=SGP43\n" +
              "# ")
    open(file_path, "w").close()
    with open(file_path, "a", encoding="utf-8", newline="") as f:
        f.write(header)
        csvwriter = csv.writer(f, delimiter="\t")
        csvwriter.writerow(edf_data.column_metadata)
        csvwriter.writerow(edf_data.fields)
        for data_element in edf_data.data:
            csvwriter.writerow(data_element)

def loops_to_edf(loops: list[TLoop]) -> EdfData:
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
    data: list = []
    for loop in loops:
        loop_epoch = get_epoch(loop.start_time).total_seconds()
        for step in loop.steps:
            rel_timestamp_s = step.rel_timestamp_ms / 1000.0
            data.append([(loop_epoch + rel_timestamp_s)] + step.data + [step.step_id])

    return EdfData(column_metadata, fields, data)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="Path to the log input file")
    ap.add_argument("output", help="Path to the edf output file.")
    args = ap.parse_args()

    loops = get_loops(args.input)
    write_edf(args.output, loops_to_edf(loops))

if __name__ == "__main__":
    main()
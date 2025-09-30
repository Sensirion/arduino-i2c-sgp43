#!/usr/bin/env python3

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

import click
import serial
from pytz import timezone, tzinfo

# noinspection PyUnusedImports
from classifier import Classifier  # Classifier needs to be imported for pickle
from classifier import load_classifier, classify_measurement
from data_processing import load_measurement
from serial_console_parser import SerialConsoleParser


def create_edf_header(time_zone: tzinfo.DstTzInfo,
                      application_name: str,
                      application_version: str = '1.0.0',
                      sensor_name: str = 'SGP43') -> str:
    return ("# EdfVersion=5.0\n"
            f"# Date={datetime.now().astimezone(time_zone).isoformat()}\n"
            f"# SensorName={sensor_name}\n"
            f"# ApplicationName={application_name}\n"
            f"# ApplicationVersion={application_version}\n")


def create_measurement_edf_file(file_path: Path, time_zone: tzinfo.DstTzInfo):
    header = create_edf_header(time_zone=time_zone, application_name='SGP43 Temperature Ramp')
    column_metadata = ["Type=float64,Format=.3f,unit=s"]
    column_metadata.extend(["Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43"] * 9)
    column_metadata_str = "# {}\n".format("\t".join(column_metadata))
    fields = ["Epoch_UTC", "SRAW_Px1", "SRAW_Px2", "SRAW_Px3", "SRAW_Px4", "T_Px1", "T_Px2", "T_Px3", "T_Px4", "StepNo"]
    with file_path.open("a", encoding="utf-8", newline="") as f:
        f.write(header)
        f.write(column_metadata_str)
        csvwriter = csv.writer(f, delimiter="\t")
        csvwriter.writerow(fields)


def create_prediction_edf_file(file_path: Path, time_zone: tzinfo.DstTzInfo):
    header = create_edf_header(time_zone=time_zone, application_name='SGP43 Temperature Profile Prediction')
    column_metadata = ["Type=float64,Format=.3f,unit=s",
                       "Type=float,Format=.0f,Sensor_Serial_Number=1,SensorName=SGP43,Product=SGP43"]
    column_metadata_str = "# {}\n".format("\t".join(column_metadata))
    fields = ["Epoch_UTC", 'Predicted_Category']
    with file_path.open("a", encoding="utf-8", newline="") as f:
        f.write(header)
        f.write(column_metadata_str)
        csvwriter = csv.writer(f, delimiter="\t")
        csvwriter.writerow(fields)


@click.group('cli')
def cli():
    pass


@cli.command('measure')
@click.option('--port', "-s", required=True, help='Port where the microcontroller is attached.')
@click.option('--baud', default=115200, help='Virtual com port transmission speed (baud rate).')
@click.option('--tz', default='Europe/Zurich', help='Your local timezone.')
@click.option('--log_path', default='.', help='Path to the folder where the output file will be generated.')
def run_serial_parser(port: str, baud: int, tz: str, log_path: str):
    time_zone = timezone(tz)
    with serial.Serial(port, baud, timeout=0) as ser:
        console_parser = SerialConsoleParser(serial_port=ser, time_zone=time_zone)
        click.echo('found start')
        file_path = Path(log_path) / f'{datetime.now().strftime("%Y%m%d-%H%M%S")}-sgp43_tprofile_measurement.edf'
        create_measurement_edf_file(file_path, time_zone)
        console_parser.run(file_path)


@click.option('--measurement-path', '-p', required=True, type=click.Path(exists=True, readable=True),
              help='Path to the measurement EDF file.')
@click.option('--classifier-path', '-c', type=click.Path(exists=True, readable=True),
              default=Path('air_banana_coffee.clf'),
              help='Path to the pickled classifier.')
@click.option('--output-path', '-o', type=click.Path(writable=True),
              default=Path('.'),
              help='Path to write the predicted output EDF file. Defaults to current path.')
@click.option('--tz', default='Europe/Zurich', help='Your local timezone.')
@cli.command('predict')
def predict_measurement(measurement_path: Path, classifier_path: Path, output_path: Path, tz: str):
    time_zone = timezone(tz)
    classifier = load_classifier(classifier_path)
    measurement = load_measurement(measurement_path)
    y_predicted, predictors_output = classify_measurement(classifier, measurement)
    output_file = output_path
    if output_path.is_dir():
        output_file = output_path / f'{datetime.now().strftime("%Y%m%d-%H%M%S")}-sgp43-prediction.edf'

    create_prediction_edf_file(output_file, time_zone)
    y_predicted.to_csv(output_file, mode='a', header=False, sep='\t', index=True, index_label='Epoch_UTC')


if __name__ == '__main__':
    cli()

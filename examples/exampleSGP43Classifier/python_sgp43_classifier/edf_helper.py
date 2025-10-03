from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


def create_edf_header(application_name: str,
                      application_version: str = '1.0.0',
                      sensor_name: str = 'SGP43') -> str:
    return ("# EdfVersion=5.0\n"
            f"# Date={datetime.now().astimezone().isoformat()}\n"
            f"# SensorName={sensor_name}\n"
            f"# ApplicationName={application_name}\n"
            f"# ApplicationVersion={application_version}\n")


@dataclass
class EdfColumn:
    name: str
    type: str
    format: str
    unit: str | None = None
    metadata: list[str] = field(default_factory=list)

    def to_string(self) -> str:
        formatted_string = f"Type={self.type},Format={self.format}"
        if self.unit:
            formatted_string += f",Unit={self.unit}"
        if self.metadata:
            formatted_string += f",{','.join(self.metadata)}"
        return formatted_string


def create_edf_file(file_path: Path, application_name: str, columns: list[EdfColumn]):
    header = create_edf_header(application_name=application_name)
    column_names = [column.name for column in columns]
    column_metadata = [column.to_string() for column in columns]
    column_metadata_str = "# {}\n".format("\t".join(column_metadata))
    with file_path.open("a", encoding="utf-8", newline="") as f:
        f.write(header)
        f.write(column_metadata_str)
        csvwriter = csv.writer(f, delimiter="\t")
        csvwriter.writerow(column_names)

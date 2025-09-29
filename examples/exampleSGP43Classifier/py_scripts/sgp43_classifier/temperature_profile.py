from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pandas as pd


class InvalidStepException(Exception):
    """Raised when an invalid step is encountered."""


@dataclass
class TemperatureStep:
    data: list[float]
    rel_timestamp_s: float
    step_id: int


@dataclass(frozen=True)
class TemperatureProfileLoop:
    steps: list[TemperatureStep]
    start_time: datetime
    loop_id: int


@dataclass(frozen=True)
class TemperatureProfile:
    """
    The temperature profile for a single pixel.
    Each entry in the profile corresponds to the temperature of that step.
    """
    step_interval_s: float
    profile: list[float]

    @property
    def step_count(self) -> int:
        return len(self.profile)

    @property
    def duration_s(self) -> float:
        return self.step_count * self.step_interval_s


@dataclass
class Measurement:
    """
    The continuous measurement for a single pixel, using the provided temperature profile.
    The pixel_scaling is the scaling used in the pre-processing of the data to be used
    with a classifier.
    """
    data: pd.DataFrame
    temperature_profile: TemperatureProfile

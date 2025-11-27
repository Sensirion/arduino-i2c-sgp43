import pathlib
import warnings

from typing import List

import numpy as np
import pandas as pd

from temperature_profile import Measurement, TemperatureProfile


def read_from_edf(edf_path: pathlib.Path, pixel_number_list: List[int]) -> pd.DataFrame:
    epoch_utc_row_name = 'Epoch_UTC'
    pixel_row_names = [f'SRAW_Px{pixel_number}' for pixel_number in pixel_number_list]
    temperature_row_name = f'T_Px{pixel_number_list[0]}'
    step_no_row_name = 'StepNo'
    dtype = {p: 'float64' for p in pixel_row_names}
    dtype.update({temperature_row_name: 'float64'})

    # load relevant data from EDF file
    df = pd.read_csv(edf_path,
                     sep='\t',
                     comment='#',
                     index_col=epoch_utc_row_name,
                     usecols=[epoch_utc_row_name] +
                              pixel_row_names +
                              [temperature_row_name,
                              step_no_row_name],
                     dtype=dtype,
                     )

    return df


def align_df_to_temperature_steps(data: pd.DataFrame) -> pd.DataFrame:
    data_size = data.shape[0]
    num_steps = int(data.StepNo.max())
    first_step = int(data.iloc[0].StepNo)
    if first_step != 1:
        # got to the beginning of the next step.
        # Step Number is starting at 1, so we have to adjust for it
        data = data[num_steps - first_step + 1:]
        data_size = data.shape[0]

    if data_size % num_steps != 0:
        # Ensure temperature steps are aligned at the end of the profile
        data = data.iloc[:-(data_size % num_steps)]

    return data


def reshape_data(data: pd.DataFrame, temperature_profile: TemperatureProfile) -> pd.DataFrame:
    step_count = temperature_profile.step_count
    pixel_count = data.shape[1]

    # ramp_count x step_count x pixel_count
    tmp = data.to_numpy().reshape((-1, step_count, pixel_count))
    # ramp_count x (step_count x pixel_count)
    tmp = tmp.transpose((0, 2, 1)).reshape((-1, step_count * pixel_count))
    cols = pd.MultiIndex.from_product([data.columns, np.arange(step_count)],
                                      names=["Pixel", "Step"])
    return pd.DataFrame(tmp, index=data.index[::step_count], columns=cols)


def preprocess_data(data: pd.DataFrame, pixel_number_list: List[int]) -> pd.DataFrame:
    """
    Pre-process data to prepare for analysis
        - Interpolate missing values (e.g., due to issues during measurement)
        - Remove average level per ramp
        - Apply scaling per pixel
    """
    SCALING_FACTOR_PER_PIXEL = [4500.0, 4500.0, 9000.0, 9000.0]

    pixel_scaling = [SCALING_FACTOR_PER_PIXEL[pixel_number - 1] for pixel_number in pixel_number_list]

    # Interpolate missing values (NaN)
    data.interpolate(axis=0, inplace=True)

    # Subtract the average level from each ramp
    with warnings.catch_warnings():
        warnings.simplefilter(action='ignore', category=FutureWarning)
        # noinspection PyArgumentList
        data = data - data.groupby(axis=1, level=0).mean()

    # Apply pixel scaling
    num_steps = data.shape[1] / len(pixel_scaling)
    data = data / np.repeat(pixel_scaling, num_steps)

    return data


def load_measurement(edf_path: pathlib.Path,
                     pixel_number_list: List[int] = None) -> Measurement:
    if pixel_number_list is None:
        pixel_number_list = [1, 2, 3]
    df = read_from_edf(edf_path, pixel_number_list)
    return df_to_measurement(df, pixel_number_list)


def df_to_measurement(data: pd.DataFrame, pixel_number_list: List[int] = None) -> Measurement:
    if pixel_number_list is None:
        pixel_number_list = [1, 2, 3]
    pixel_row_names = [f'SRAW_Px{pixel_number}' for pixel_number in pixel_number_list]
    temperature_row_name = f'T_Px{pixel_number_list[0]}'

    # Make sure EDF is aligned with the temperature profile
    data = align_df_to_temperature_steps(data)

    # extract temperature profile
    num_steps = int(data.StepNo.max())
    step_interval_s = float(pd.Series(data.index[:num_steps]).diff().median())
    temperature_profile = TemperatureProfile(
        step_interval_s=step_interval_s,
        profile=list(data[temperature_row_name].iloc[:num_steps])
    )
    data = data[pixel_row_names]

    data = reshape_data(data, temperature_profile)
    data = preprocess_data(data, pixel_number_list)

    return Measurement(
        data=data,
        temperature_profile=temperature_profile
    )

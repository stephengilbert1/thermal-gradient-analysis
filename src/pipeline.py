#pipeline.py
import pandas as pd

def resample_and_merge(
    df: pd.DataFrame,
    ambient_df: pd.DataFrame,
    serial: str,
    value_cols: list,
    freq: str = "15min",
) -> pd.DataFrame:
    """Resample one transformer's thermistor, ambient, and thermowell readings
    to a common frequency and merge into a single DataFrame.
    """
    group = df[df["deviceSerial"] == serial]
    resampled = group.set_index("timestamp")[value_cols].resample(freq).mean()

    ambient_group = ambient_df[ambient_df["deviceSerial"] == serial]

    if ambient_group.empty:
        raise ValueError(f"No ambient data found for serial {serial}")
    
    ambient_resampled = ambient_group.set_index("Start Time")["Ambient Average (Deg C)"].resample(freq).mean()
    thermowell_resampled = ambient_group.set_index("Start Time")["Thermowell_Average"].resample(freq).mean()

    return resampled.join([
        ambient_resampled.rename("ambient"),
        thermowell_resampled.rename("thermowell"),
    ])
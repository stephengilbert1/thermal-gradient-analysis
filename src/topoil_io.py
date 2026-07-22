import pandas as pd
from pathlib import Path
from src.corrections import coalesce_duplicate_columns
from src.file_index import build_file_index

def load_signalport_csv(csv_path: Path) -> pd.DataFrame:
    """Load a temppatrol-d-data.csv and return a tidy DataFrame.

    Parameters
    ----------
    csv_path : Path
        Path to one transformer's temppatrol-d-data.csv file.

    Returns
    -------
    pd.DataFrame
        One row per reading, sorted by timestamp. Columns are 'Measurement Frame ID',
        'Start Time', 'End Time', 'Has Mains Power', 'Ambient Average (Deg C)', 'Ambient Min (Deg C)',
        'Ambient Max (Deg C)', 'Thermowell_Average', 'Thermowell_Min', 'Thermowell_Max',
        'Thermowell_Orientation'.
    """
    df = pd.read_csv(csv_path)
    df["Start Time"] = (df["Start Time"].str.replace(" NST", "", regex=False)
        .str.replace(" NDT", "", regex=False)
    )
    df["Start Time"] = pd.to_datetime(df["Start Time"], format="%b %d %H:%M:%S %z %Y", utc=True)
    df["End Time"] = (df["End Time"].str.replace(" NST", "", regex=False)
        .str.replace(" NDT", "", regex=False)
    )
    df["End Time"] = pd.to_datetime(df["End Time"], format="%b %d %H:%M:%S %z %Y", utc=True)
    
    known_cols = [
        "Measurement Frame ID", "Start Time", "End Time", "Has Mains Power",
        "Ambient Average (Deg C)", "Ambient Min (Deg C)", "Ambient Max (Deg C)"
    ]

    reference_cols = df.columns.difference(known_cols)
    categories = reference_cols.str.extract(r"(Average|Min|Max|Orientation)", expand=False)
    rename_map = {old: f"Thermowell_{cat}" for old, cat in zip(reference_cols, categories)}
    
    df = df.rename(columns=rename_map)
    df = coalesce_duplicate_columns(df)
    df = df.sort_values("Start Time").reset_index(drop=True)

    return df

def load_all_signalports(data_root: Path, file_name) -> pd.DataFrame:
    frames = []
    for csv_file in data_root.rglob(file_name):
        df = load_signalport_csv(csv_file)
        df["path"] = csv_file.relative_to(data_root)
        df["transformer_folder"] = csv_file.parent.name
        df["month_folder"] = csv_file.parent.parent.name
        df["deviceSerial"] = df["transformer_folder"].str[:4].str.zfill(7)
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.sort_values("Start Time").reset_index(drop=True)
    return combined


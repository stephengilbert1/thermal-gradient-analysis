import json
import pandas as pd
from pathlib import Path
from src.file_index import build_file_index

# Number of thermistors per reading
N_THERMISTORS = 16
TX_COLS = [f"TX_{i:02d}" for i in range(N_THERMISTORS)]  # TX_00 (bottom) → TX_15 (top)

#Thermistors are 0.25 inches apart
TX_SPACING = 0.25  # inches

def load_transformer_json(json_path: Path) -> pd.DataFrame:
    """Load a single oil_level_data.json and return a tidy DataFrame.

    Parameters
    ----------
    json_path : Path
        Path to one transformer's oil_level_data.json file.

    Returns
    -------
    pd.DataFrame
        One row per reading, sorted by timestamp. Columns are
        deviceSerial, deviceID, peripheralID, timestamp, reportTimestamp,
        plus TX_00..TX_15 (bottom to top thermistor). Handles both
        raw-list and dict-wrapped JSON, and pads/truncates temperature
        arrays to N_THERMISTORS so a dropped sensor doesn't shift columns.
    """
    with open(json_path, 'r') as f:
        raw = json.load(f)

    # Handle both a bare list and a dict with a records key
    records = raw if isinstance(raw, list) else raw.get("data", raw.get("records", []))

    rows = []
    for rec in records:
        temps = rec.get("temperatures", [])
        # Pad or truncate to exactly N_THERMISTORS values
        temps = (temps + [float('nan')] * N_THERMISTORS)[:N_THERMISTORS]

        row = {
            "deviceSerial":      rec.get("deviceSerial"),
            "deviceID":          rec.get("deviceID"),
            "peripheralID":      rec.get("peripheralID"),
            "timestamp":         pd.to_datetime(rec["timestamp"],       unit='s', utc=True),
            "reportTimestamp":   pd.to_datetime(rec["reportTimestamp"], unit='s', utc=True),
        }
        row.update(dict(zip(TX_COLS, temps)))
        rows.append(row)

    df = pd.DataFrame(rows)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df

def load_all_transformers(data_root: Path, file_name: str) -> pd.DataFrame:
    """Load and concatenate every file_name found under data_root.

    Re-sorts by timestamp after concat, since file discovery order
    isn't chronological.
    """
    index = build_file_index(data_root, file_name)

    if index.empty:
        raise ValueError(f"No files matching '{file_name}' found under {data_root}")

    frames = []
    for row in index.itertuples():
        json_file = data_root / row.path
        df = load_transformer_json(json_file)
        df["path"] = row.path
        df["transformer_folder"] = row.transformer_folder
        df["month_folder"] = row.month_folder
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    return combined.sort_values("timestamp").reset_index(drop=True)


# corrections.py
import pandas as pd

def reverse_inverted_sensor_string(df: pd.DataFrame, serial: str, tx_cols: list, verbose: bool = False) -> pd.DataFrame:
    """Reverse thermistor column order for a transformer with an inverted sensor string.

    For example, Transformer 0002181 was physically installed with the sensor string
    inverted (TX_00 read from the top instead of the bottom). Reversing
    the column order corrects this so TX_00..TX_15 consistently means
    bottom-to-top across all transformers.
    """
    df = df.copy()
    mask = df["deviceSerial"] == serial
    df.loc[mask, tx_cols] = df.loc[mask, tx_cols].values[:, ::-1]
    if verbose:
        print(f"Reversed thermistor order for {mask.sum():,} records from transformer {serial}")
    return df

def coalesce_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Coalesce columns sharing a name via combine_first.

    Some transformers had their reference thermowell physically replaced
    mid-dataset (old + new device both present in the same file). Upstream
    renaming can collapse both devices onto the same column name — this
    merges them into one logical column, safe because the old and new
    device's readings never overlap in time.
    """
    duplicated_names = df.columns[df.columns.duplicated()].unique()
    for name in duplicated_names:
        cols = df.loc[:, name]
        coalesced = cols.iloc[:, 0]
        for i in range(1, cols.shape[1]):
            coalesced = coalesced.combine_first(cols.iloc[:, i])
        df = df.drop(columns=name)
        df[name] = coalesced
    return df
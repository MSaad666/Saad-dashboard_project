"""Loading, cleaning and filtering."""
import pandas as pd


def load_data(path):
    return pd.read_csv(path)


def clean_data(df):
    df = df.drop_duplicates().copy()
    if "track_id" in df:  # same song appears in several playlists; keep the first
        df = df.drop_duplicates("track_id")
    for col in df.select_dtypes(exclude="number"):
        df[col] = df[col].str.strip()
        if col.endswith("date"):
            # raw dates are YYYY, YYYY-MM or YYYY-MM-DD
            df[col] = pd.to_datetime(df[col], format="ISO8601", errors="coerce")
        else:
            df[col] = df[col].fillna("Unknown")
    for col in df.select_dtypes("number"):
        df[col] = df[col].fillna(df[col].median())
    if "duration_ms" in df:
        df["duration_min"] = (df.pop("duration_ms") / 60000).round(2)
    return df.reset_index(drop=True)


def column_types(df):
    num = df.select_dtypes("number").columns.tolist()
    date = df.select_dtypes("datetime").columns.tolist()
    cat = [c for c in df if c not in num + date and 1 < df[c].nunique() <= 100]
    return num, cat, date


def apply_filters(df, date_col=None, dates=None, selections=None, ranges=None, search=""):
    mask = pd.Series(True, index=df.index)
    if date_col and dates and len(dates) == 2:
        mask &= df[date_col].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
    for col, values in (selections or []):
        if values:
            mask &= df[col].isin(values)
    for col, (low, high) in (ranges or {}).items():
        mask &= df[col].between(low, high)
    if search:
        text = df.select_dtypes(exclude=["number", "datetime"])
        hit = pd.Series(False, index=df.index)
        for col in text:
            hit |= text[col].str.contains(search, case=False, regex=False, na=False)
        mask &= hit
    return df[mask]

"""Data loading, cleaning and filtering. Works with any CSV; Airbnb fixes apply if columns exist."""
import re
from pathlib import Path

import numpy as np
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "Airbnb_Open_Data.csv"


def load_data(path=DATA_PATH):
    return clean_data(pd.read_csv(path, low_memory=False))


def clean_data(df):
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df = df.drop_duplicates()

    # money columns are text such as "$1,056"
    for col in ("price", "service_fee"):
        if col in df:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(r"[$,\s]", "", regex=True), errors="coerce")

    for col in df.select_dtypes(exclude="number"):
        df[col] = df[col].map(lambda v: str(v).strip(), na_action="ignore")

    if "neighbourhood_group" in df:
        df["neighbourhood_group"] = df["neighbourhood_group"].replace(
            {"brookln": "Brooklyn", "manhatan": "Manhattan"})

    # impossible values become missing
    if "minimum_nights" in df:
        df.loc[~df["minimum_nights"].between(1, 365), "minimum_nights"] = np.nan
    if "availability_365" in df:
        df.loc[~df["availability_365"].between(0, 365), "availability_365"] = np.nan
    if "last_review" in df:
        dates = pd.to_datetime(df["last_review"], errors="coerce")
        df["last_review"] = dates.where(dates <= "2022-12-31")  # no future dates

    # drop mostly empty and constant columns
    df = df.loc[:, df.isna().mean() <= 0.5]
    df = df.loc[:, df.nunique() > 1]

    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna("Unknown")
    return df.reset_index(drop=True)


def column_types(df):
    """Detect date, numeric and category columns so new datasets also work."""
    dates = list(df.select_dtypes(include="datetime").columns)
    skip = re.compile(r"(^|_)id$|^lat$|^long$")
    nums = [c for c in df.select_dtypes(include="number") if not skip.search(c)]
    cats = [c for c in df.columns
            if c not in dates and not pd.api.types.is_numeric_dtype(df[c])
            and 2 <= df[c].nunique() <= 300]
    # preferred columns first
    nums.sort(key=lambda c: c != "price")
    order = ["neighbourhood_group", "room_type"]
    cats.sort(key=lambda c: order.index(c) if c in order else len(order))
    return dates, nums, cats


def apply_filters(df, date_col=None, date_range=None, selections=None,
                  num_col=None, num_range=None, text=""):
    mask = pd.Series(True, index=df.index)
    if date_col and date_range:
        start, end = date_range
        mask &= df[date_col].between(pd.Timestamp(start), pd.Timestamp(end))
    for col, values in (selections or {}).items():
        if values:
            mask &= df[col].isin(values)
    if num_col and num_range:
        mask &= df[num_col].between(*num_range)
    if text:
        words = df.select_dtypes(exclude=["number", "datetime"])
        found = pd.Series(False, index=df.index)
        for col in words:
            found |= words[col].astype(str).str.contains(text, case=False, regex=False)
        mask &= found
    return df[mask]

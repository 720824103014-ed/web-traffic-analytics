"""Cleaning, type conversion, outlier handling, feature engineering."""
import pandas as pd
import numpy as np
from pathlib import Path


def load(path="data/raw/web_traffic.csv") -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["session_start", "session_end", "timestamp"])


def clean(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates().copy()
    df["country"] = df["country"].fillna("Unknown")
    df["browser"] = df["browser"].fillna(df["browser"].mode()[0])
    # Outlier cap
    cap = df["time_spent_sec"].quantile(0.99)
    df["time_spent_sec"] = df["time_spent_sec"].clip(upper=cap)
    # Invalid traffic — sessions where end < start
    df = df[df["session_end"] >= df["session_start"]]
    print(f"Cleaned: {before:,} -> {len(df):,} rows")
    return df


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["hour"] = df["session_start"].dt.hour
    df["day_of_week"] = df["session_start"].dt.day_name()
    df["date"] = df["session_start"].dt.date
    df["session_duration_min"] = (
        (df["session_end"] - df["session_start"]).dt.total_seconds() / 60
    ).round(2)
    df["avg_time_per_page"] = (df["time_spent_sec"] / df["pages_visited"]).round(2)
    # Engagement score (0–100)
    raw = (
        df["pages_visited"] * 4
        + df["click_count"] * 1.2
        + df["session_duration_min"] * 0.5
        - df["bounce"] * 20
    )
    df["engagement_score"] = ((raw - raw.min()) / (raw.max() - raw.min()) * 100).round(1)
    df["engagement_band"] = pd.cut(
        df["engagement_score"], bins=[-1, 25, 60, 101],
        labels=["Low", "Medium", "High"]
    )
    return df


def run(raw="data/raw/web_traffic.csv", out="data/processed/cleaned.csv"):
    df = load(raw)
    print(f"Raw: {df.shape} | nulls: {df.isna().sum().sum()}")
    df = clean(df)
    df = engineer(df)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Saved -> {out}")
    return df


if __name__ == "__main__":
    run()

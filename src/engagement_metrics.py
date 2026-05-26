"""Engagement scoring and segmentation."""
import pandas as pd
from pathlib import Path


def session_summary(df: pd.DataFrame) -> pd.DataFrame:
    s = df.groupby("session_id").agg(
        user_id=("user_id", "first"),
        user_type=("user_type", "first"),
        device_type=("device_type", "first"),
        traffic_source=("traffic_source", "first"),
        pages_visited=("pages_visited", "first"),
        bounce=("bounce", "first"),
        click_count=("click_count", "first"),
        session_duration_min=("session_duration_min", "first"),
        engagement_score=("engagement_score", "first"),
        engagement_band=("engagement_band", "first"),
        conversion=("conversion", "first"),
    ).reset_index()
    return s


def device_engagement(s: pd.DataFrame) -> pd.DataFrame:
    return s.groupby("device_type").agg(
        sessions=("session_id", "count"),
        avg_pages=("pages_visited", "mean"),
        avg_duration_min=("session_duration_min", "mean"),
        bounce_rate_pct=("bounce", lambda x: x.mean() * 100),
        conversion_rate_pct=("conversion", lambda x: x.mean() * 100),
    ).round(2).reset_index()


def returning_vs_new(s: pd.DataFrame) -> pd.DataFrame:
    return s.groupby("user_type").agg(
        sessions=("session_id", "count"),
        avg_pages=("pages_visited", "mean"),
        avg_engagement=("engagement_score", "mean"),
        conversion_rate_pct=("conversion", lambda x: x.mean() * 100),
    ).round(2).reset_index()


def run(df: pd.DataFrame, out_dir="outputs/reports"):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    s = session_summary(df)
    s.to_csv(f"{out_dir}/session_summary.csv", index=False)
    device_engagement(s).to_csv(f"{out_dir}/engagement_by_device.csv", index=False)
    returning_vs_new(s).to_csv(f"{out_dir}/returning_vs_new.csv", index=False)
    print(f"Engagement reports -> {out_dir}/")
    return s


if __name__ == "__main__":
    df = pd.read_csv("data/processed/cleaned.csv")
    run(df)

"""Core web-analytics KPIs."""
import json
import pandas as pd
from pathlib import Path


def kpis(df: pd.DataFrame) -> dict:
    sessions = df.groupby("session_id").first()
    total_page_views = len(df)
    unique_visitors  = df["user_id"].nunique()
    total_sessions   = df["session_id"].nunique()
    bounce_rate      = sessions["bounce"].mean()
    avg_session_dur  = sessions["session_duration_min"].mean()
    conversion_rate  = sessions["conversion"].mean()
    returning_share  = (sessions["user_type"] == "Returning").mean()

    return {
        "total_page_views":            int(total_page_views),
        "unique_visitors":             int(unique_visitors),
        "total_sessions":              int(total_sessions),
        "bounce_rate_pct":             round(bounce_rate * 100, 2),
        "avg_session_duration_min":    round(avg_session_dur, 2),
        "conversion_rate_pct":         round(conversion_rate * 100, 2),
        "returning_visitor_share_pct": round(returning_share * 100, 2),
        "top_pages":                   df["page_url"].value_counts().head(5).to_dict(),
        "top_exit_pages":              df.loc[df.is_exit == 1, "page_url"].value_counts().head(5).to_dict(),
        "traffic_source_share":        (sessions["traffic_source"].value_counts(normalize=True) * 100).round(2).to_dict(),
        "device_share":                (sessions["device_type"].value_counts(normalize=True) * 100).round(2).to_dict(),
        "top_countries":               sessions["country"].value_counts().head(5).to_dict(),
        "peak_hour":                   int(sessions["hour"].value_counts().idxmax()),
    }


def save(k: dict, path="outputs/reports/kpis.json"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(k, indent=2, default=str))
    print(f"KPIs -> {path}")


if __name__ == "__main__":
    df = pd.read_csv("data/processed/cleaned.csv")
    k = kpis(df)
    save(k)
    print(json.dumps(k, indent=2, default=str))

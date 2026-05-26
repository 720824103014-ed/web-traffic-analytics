"""EDA visualisations using Matplotlib + Seaborn + Plotly."""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import plotly.express as px
from pathlib import Path

sns.set_theme(style="whitegrid", palette="Set2")
OUT = Path("outputs/charts")
DASH = Path("outputs/dashboards")


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(OUT / name, dpi=120, bbox_inches="tight"); plt.close(fig)


def run(df: pd.DataFrame):
    sessions = df.groupby("session_id").first().reset_index()

    # 1. Traffic trend over time
    daily = df.groupby("date").size().reset_index(name="page_views")
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(pd.to_datetime(daily["date"]), daily["page_views"], color="#2980b9")
    ax.set_title("Daily Page Views"); ax.set_ylabel("Page Views"); ax.set_xlabel("")
    save(fig, "01_traffic_trend.png")

    # 2. Session duration distribution
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(sessions["session_duration_min"], bins=40, kde=True, ax=ax, color="#16a085")
    ax.set_title("Session Duration (minutes)"); save(fig, "02_session_duration.png")

    # 3. Device-wise traffic
    fig, ax = plt.subplots(figsize=(6, 4))
    sessions["device_type"].value_counts().plot.bar(ax=ax, color="#8e44ad")
    ax.set_title("Sessions by Device"); save(fig, "03_device_traffic.png")

    # 4. Browser usage
    fig, ax = plt.subplots(figsize=(6, 4))
    sessions["browser"].value_counts().plot.bar(ax=ax, color="#d35400")
    ax.set_title("Sessions by Browser"); save(fig, "04_browser_usage.png")

    # 5. Top landing (entry) pages
    fig, ax = plt.subplots(figsize=(8, 4))
    df.loc[df.is_entry == 1, "page_url"].value_counts().head(8).plot.barh(ax=ax, color="#27ae60")
    ax.invert_yaxis(); ax.set_title("Top Landing Pages"); save(fig, "05_top_landing.png")

    # 6. Bounce rate by source
    br = sessions.groupby("traffic_source")["bounce"].mean().mul(100).sort_values()
    fig, ax = plt.subplots(figsize=(7, 4))
    br.plot.barh(ax=ax, color="#c0392b")
    ax.set_title("Bounce Rate (%) by Traffic Source"); save(fig, "06_bounce_by_source.png")

    # 7. Hour × Day heatmap
    sessions["dow"] = pd.to_datetime(sessions["session_start"]).dt.day_name()
    heat = sessions.pivot_table(index="dow", columns="hour",
                                values="session_id", aggfunc="count").fillna(0)
    order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    heat = heat.reindex([d for d in order if d in heat.index])
    fig, ax = plt.subplots(figsize=(12, 4))
    sns.heatmap(heat, cmap="YlGnBu", ax=ax)
    ax.set_title("Traffic Heatmap (Day × Hour)"); save(fig, "07_traffic_heatmap.png")

    # 8. Traffic source share (pie)
    fig, ax = plt.subplots(figsize=(6, 6))
    sessions["traffic_source"].value_counts().plot.pie(autopct="%.1f%%", ax=ax)
    ax.set_ylabel(""); ax.set_title("Traffic Source Share"); save(fig, "08_source_pie.png")

    # 9. Conversion funnel
    funnel = pd.DataFrame({
        "Stage": ["Sessions", "Engaged (>2 pages)", "Reached Checkout", "Converted"],
        "Count": [
            sessions["session_id"].nunique(),
            (sessions["pages_visited"] > 2).sum(),
            df[df["page_url"] == "/checkout"]["session_id"].nunique(),
            sessions["conversion"].sum(),
        ],
    })
    fig = px.funnel(funnel, x="Count", y="Stage", title="Conversion Funnel",
                    color_discrete_sequence=["#2c3e50"])
    DASH.mkdir(parents=True, exist_ok=True)
    fig.write_html(DASH / "conversion_funnel.html")
    fig.write_image(OUT / "09_funnel.png") if False else None  # skip kaleido dep

    # 10. Engagement band
    fig, ax = plt.subplots(figsize=(6, 4))
    sessions["engagement_band"].value_counts().reindex(["Low","Medium","High"]).plot.bar(
        ax=ax, color=["#e74c3c","#f39c12","#27ae60"])
    ax.set_title("Sessions by Engagement Band"); save(fig, "10_engagement_band.png")

    # 11. Conversion by source (plotly)
    conv = sessions.groupby("traffic_source")["conversion"].mean().mul(100).reset_index()
    fig = px.bar(conv, x="traffic_source", y="conversion",
                 title="Conversion Rate (%) by Source", color="conversion",
                 color_continuous_scale="Teal")
    fig.write_html(DASH / "conversion_by_source.html")

    # 12. Geo
    geo = sessions["country"].value_counts().reset_index()
    geo.columns = ["country", "sessions"]
    fig = px.choropleth(geo, locations="country", locationmode="country names",
                        color="sessions", title="Sessions by Country",
                        color_continuous_scale="Blues")
    fig.write_html(DASH / "geo_map.html")

    print(f"EDA charts -> {OUT}/   |   interactive -> {DASH}/")


if __name__ == "__main__":
    df = pd.read_csv("data/processed/cleaned.csv",
                     parse_dates=["session_start","session_end","timestamp"])
    run(df)

"""Streamlit dashboard — Web Traffic Analytics.

Run:  streamlit run app/streamlit_app.py
"""
import json
from pathlib import Path
import joblib
import pandas as pd
import streamlit as st
import plotly.express as px
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))

st.set_page_config(page_title="Web Traffic Analytics", layout="wide", page_icon="📈")

DATA = Path("data/processed/cleaned.csv")
KPI  = Path("outputs/reports/kpis.json")
RECS = Path("outputs/reports/recommendations.json")
MODEL = Path("outputs/models/best_model.pkl")

if not DATA.exists():
    st.error("Run `python main.py` first to generate data + reports.")
    st.stop()

@st.cache_data
def load():
    return pd.read_csv(DATA, parse_dates=["session_start", "session_end", "timestamp"])

df = load()
sessions = df.groupby("session_id").first().reset_index()

st.sidebar.title("📈 Web Traffic Analytics")
page = st.sidebar.radio("Navigate", [
    "Overview", "Traffic Trends", "User Journey", "Engagement",
    "Conversion", "Recommendations", "Bulk Upload"])

# Global filters
min_d, max_d = df["session_start"].min().date(), df["session_start"].max().date()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_d, max_d)
src_filter = st.sidebar.multiselect("Traffic source", sorted(df["traffic_source"].unique()),
                                    default=sorted(df["traffic_source"].unique()))
dev_filter = st.sidebar.multiselect("Device", sorted(df["device_type"].unique()),
                                    default=sorted(df["device_type"].unique()))

mask = (
    (df["session_start"].dt.date >= date_range[0]) &
    (df["session_start"].dt.date <= date_range[1]) &
    (df["traffic_source"].isin(src_filter)) &
    (df["device_type"].isin(dev_filter))
)
fdf = df[mask]
fs = fdf.groupby("session_id").first().reset_index()

if page == "Overview":
    st.title("Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Page Views", f"{len(fdf):,}")
    c2.metric("Unique Visitors", f"{fdf['user_id'].nunique():,}")
    c3.metric("Sessions", f"{fs['session_id'].nunique():,}")
    c4.metric("Bounce Rate", f"{fs['bounce'].mean()*100:.1f}%")
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Avg Session (min)", f"{fs['session_duration_min'].mean():.2f}")
    c6.metric("Conversion Rate", f"{fs['conversion'].mean()*100:.2f}%")
    c7.metric("Returning %", f"{(fs['user_type']=='Returning').mean()*100:.1f}%")
    c8.metric("Avg Engagement", f"{fs['engagement_score'].mean():.1f}")
    if KPI.exists():
        with st.expander("Saved KPI snapshot"):
            st.json(json.loads(KPI.read_text()))

elif page == "Traffic Trends":
    st.title("Traffic Trends")
    daily = fdf.groupby(fdf["session_start"].dt.date).size().reset_index(name="page_views")
    fig = px.line(daily, x="session_start", y="page_views", title="Daily Page Views")
    st.plotly_chart(fig, use_container_width=True)
    fig2 = px.bar(fs["traffic_source"].value_counts().reset_index(),
                  x="traffic_source", y="count", title="Sessions by Source")
    st.plotly_chart(fig2, use_container_width=True)
    fig3 = px.pie(fs, names="device_type", title="Device Share")
    st.plotly_chart(fig3, use_container_width=True)
    geo = fs["country"].value_counts().reset_index()
    geo.columns = ["country", "sessions"]
    fig4 = px.choropleth(geo, locations="country", locationmode="country names",
                         color="sessions", title="Sessions by Country",
                         color_continuous_scale="Blues")
    st.plotly_chart(fig4, use_container_width=True)

elif page == "User Journey":
    st.title("User Journey")
    paths = (fdf.sort_values(["session_id","page_order"])
                 .groupby("session_id")["page_url"]
                 .apply(lambda s: " > ".join(s))
                 .value_counts().head(10).reset_index())
    paths.columns = ["path", "sessions"]
    st.subheader("Top 10 navigation paths")
    st.dataframe(paths, use_container_width=True)
    # exit/drop-off
    exits = fdf.loc[fdf.is_exit == 1, "page_url"].value_counts()
    views = fdf["page_url"].value_counts()
    drop = pd.DataFrame({"page_views": views, "exits": exits.reindex(views.index).fillna(0).astype(int)})
    drop["exit_rate_%"] = (drop["exits"] / drop["page_views"] * 100).round(2)
    st.subheader("Drop-off (exit rate by page)")
    st.dataframe(drop.sort_values("exit_rate_%", ascending=False), use_container_width=True)

elif page == "Engagement":
    st.title("Engagement Analysis")
    fig = px.histogram(fs, x="engagement_score", color="engagement_band", nbins=30,
                       title="Engagement Score Distribution")
    st.plotly_chart(fig, use_container_width=True)
    dev = fs.groupby("device_type").agg(
        sessions=("session_id","count"),
        avg_pages=("pages_visited","mean"),
        bounce=("bounce", lambda x: x.mean()*100),
        conv=("conversion", lambda x: x.mean()*100),
    ).round(2).reset_index()
    st.subheader("Engagement by device")
    st.dataframe(dev, use_container_width=True)

elif page == "Conversion":
    st.title("Conversion Funnel")
    funnel = pd.DataFrame({
        "Stage": ["Sessions", "Engaged (>2 pages)", "Reached Checkout", "Converted"],
        "Count": [
            fs.session_id.nunique(),
            (fs.pages_visited > 2).sum(),
            fdf[fdf.page_url == "/checkout"].session_id.nunique(),
            int(fs.conversion.sum()),
        ],
    })
    st.plotly_chart(px.funnel(funnel, x="Count", y="Stage"), use_container_width=True)
    conv = fs.groupby("traffic_source")["conversion"].mean().mul(100).reset_index()
    st.plotly_chart(px.bar(conv, x="traffic_source", y="conversion",
                           title="Conversion % by Source"), use_container_width=True)

elif page == "Recommendations":
    st.title("AI Recommendations")
    if RECS.exists():
        recs = json.loads(RECS.read_text())
        for category, items in recs.items():
            st.subheader(category.title())
            for it in items:
                st.write("•", it)
    else:
        st.info("Run main.py to generate recommendations.")

elif page == "Bulk Upload":
    st.title("Bulk session scoring")
    if not MODEL.exists():
        st.warning("No model file. Run main.py first.")
    else:
        up = st.file_uploader("Upload CSV of sessions", type="csv")
        if up:
            d = pd.read_csv(up)
            model = joblib.load(MODEL)
            d_enc = pd.get_dummies(d).reindex(columns=model.feature_names_in_, fill_value=0)
            d["conversion_probability"] = model.predict_proba(d_enc)[:, 1]
            st.dataframe(d.head(20))
            st.download_button("Download scored CSV", d.to_csv(index=False),
                               "scored_sessions.csv", "text/csv")

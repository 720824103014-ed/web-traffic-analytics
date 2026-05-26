# 📈 Web Traffic Analytics

End-to-end analytics project that ingests website-traffic data, computes KPIs, maps user journeys, predicts conversions, and surfaces actionable recommendations through an interactive **Streamlit** dashboard.

---

## 🎯 Project Overview
- 14,000+ page-view events across 4,000 sessions of synthetic but realistic traffic.
- KPIs: page views, unique visitors, bounce rate, session duration, conversion rate, returning-visitor share, traffic-source split, geography, peak hours.
- EDA with Matplotlib / Seaborn / Plotly (12+ charts saved).
- User-journey analysis: top paths, transitions, drop-off, conversion funnel.
- Engagement scoring + segmentation (Low / Medium / High).
- ML conversion prediction (Logistic Regression, Decision Tree, Random Forest) with ROC-AUC ≈ 0.81.
- AI-style rule-based recommendations across engagement, conversion, SEO, UX, acquisition.
- Streamlit dashboard with date/source/device filters, KPI cards, plots, geo map, bulk CSV scoring.

---

## 🗂️ Folder Structure
```
web-traffic-analytics/
├── data/
│   ├── raw/                       # generated raw dataset
│   └── processed/                 # cleaned + engineered
├── notebooks/
├── src/
│   ├── generate_dataset.py
│   ├── data_cleaning.py
│   ├── traffic_analysis.py
│   ├── eda.py
│   ├── user_journey.py
│   ├── engagement_metrics.py
│   ├── model_training.py
│   └── report_generator.py
├── outputs/
│   ├── charts/                    # PNG visualisations
│   ├── reports/                   # JSON / CSV / TXT reports
│   ├── dashboards/                # interactive Plotly HTML
│   └── models/                    # joblib model + scaler
├── app/streamlit_app.py           # interactive dashboard
├── main.py                        # one-command pipeline
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation
```bash
git clone https://github.com/<your-user>/web-traffic-analytics.git
cd web-traffic-analytics
python -m venv venv
source venv/bin/activate           # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 🚀 Usage
```bash
python main.py                                # full pipeline
streamlit run app/streamlit_app.py            # dashboard
```

---

## 🧬 Dataset Schema
| Column | Description | Why it matters |
|---|---|---|
| user_id, session_id | identifiers | join sessions to users |
| page_url, page_title | page viewed | per-page analytics |
| page_order, is_entry, is_exit | path position | journey & funnel |
| traffic_source | Organic / Direct / Social / … | acquisition mix |
| device_type, browser | client | UX segmentation |
| country | geo | localisation strategy |
| session_start / end | session window | duration, recency |
| time_spent_sec | total active time | engagement signal |
| pages_visited | depth | engagement |
| bounce | 1 if single-page session | quality |
| click_count | interactions | engagement |
| conversion | reached /thank-you | business outcome |
| referral_source | inbound channel | attribution |
| user_type | New / Returning | loyalty |
| timestamp | event time | time-series |

---

## 📊 Sample Results
- Bounce rate ≈ 18–25%
- Avg session ≈ 4–6 minutes
- Conversion rate ≈ 4–6% (heavily lifted by Email and Paid Ads channels)
- Best ML model: **Random Forest**, ROC-AUC ≈ 0.81

---

## 🧰 Tech Stack
Python · Pandas · NumPy · Matplotlib · Seaborn · Plotly · scikit-learn · Streamlit · Joblib · Jupyter

## 🔮 Future Scope
- Real cookie/event-stream ingestion (GA4 / Segment)
- Real-time streaming dashboard (Kafka + Streamlit)
- Cohort & retention analysis
- SHAP per-session explanations
- Anomaly detection for bot/spike traffic

## 🌍 Deployment
**Streamlit Cloud** — Push to GitHub → streamlit.io/cloud → New app → entry: `app/streamlit_app.py`.
**Render** — Create web service, build: `pip install -r requirements.txt`, start: `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0`.

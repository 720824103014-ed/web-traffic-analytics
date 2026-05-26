# Resume · Interview · LinkedIn Pack — Web Traffic Analytics

## 📌 Project Abstract
> Built an end-to-end Web Traffic Analytics platform on a 14,000-event synthetic dataset. Computed 12+ KPIs, mapped user journeys and drop-off points, engineered an engagement score, and trained ML models to predict per-session conversion (ROC-AUC ≈ 0.81). Surfaced AI-style recommendations across engagement, conversion, SEO, UX, and acquisition. Delivered an interactive Streamlit dashboard with filters, geo map, funnel, and bulk CSV scoring.

---

## 🧾 10 Resume Bullet Points
1. Architected an end-to-end web analytics pipeline (raw → KPIs → ML → dashboard) in Python.
2. Generated and processed a 14k-event, 4k-session traffic dataset with realistic noise patterns.
3. Engineered hour-of-day, session-duration, engagement-score, and engagement-band features.
4. Computed 12+ industry KPIs (page views, bounce, conversion, returning share, geo, peak hour).
5. Built 10+ visualisations with Matplotlib/Seaborn and interactive Plotly funnels/maps.
6. Mapped user journeys: top paths, page transitions, exit rates, and drop-off pages.
7. Trained and tuned 3 ML models with GridSearchCV; best ROC-AUC 0.81 (Random Forest).
8. Implemented a rule-based recommendation engine across 5 business categories.
9. Shipped a multipage Streamlit dashboard with date/source/device filters and bulk scoring.
10. Packaged the project reproducibly with `main.py`, requirements, README, and report.

---

## 🎤 10 Interview Q&A
1. **What is bounce rate?** Sessions with only one page view divided by total sessions.
2. **Difference between page views and sessions?** A session can contain many page views; sessions group views by user activity window.
3. **How did you handle invalid traffic?** Removed sessions where `session_end < session_start` and capped extreme `time_spent` at the 99th percentile.
4. **Why use ROC-AUC for conversion prediction?** Conversions are rare; AUC is threshold-independent and robust to class imbalance.
5. **How did you build the engagement score?** Weighted combination of pages, clicks, duration, penalised by bounce, scaled 0–100.
6. **What does drop-off analysis tell you?** Which pages have disproportionately high exit rates relative to their traffic — they're prime UX-improvement targets.
7. **Why Plotly + Streamlit instead of just Matplotlib?** Plotly gives interactivity (zoom, hover, geo maps) and Streamlit makes filters trivial for stakeholders.
8. **How would you productionise this?** Replace synthetic data with GA4/Segment ingestion, schedule the pipeline (Airflow), serve predictions via FastAPI, and write outputs to a warehouse.
9. **How did you tune models?** GridSearchCV with 3-fold CV scoring ROC-AUC; selected the best estimator per family then compared across families.
10. **Which insight had the highest business value?** Email had the lowest share of sessions but the highest conversion rate — recommend reallocating budget to that channel.

---

## 💼 LinkedIn Post
> 🚀 New project shipped: Web Traffic Analytics 📈
>
> Built an end-to-end analytics platform that turns raw page-view logs into KPIs, journey maps, conversion predictions, and prioritised recommendations.
>
> 🔍 Highlights:
> • 14,000 events / 4,000 sessions analysed
> • 12+ KPIs (bounce, conversion, geo, source, device…)
> • Drop-off & funnel analysis to find UX leaks
> • Engagement scoring + Low/Medium/High segmentation
> • ML conversion prediction — ROC-AUC ≈ 0.81 (Random Forest)
> • AI-style recommendations across engagement, conversion, SEO, UX, acquisition
> • Interactive Streamlit dashboard w/ filters, geo map, funnel, bulk CSV scoring
>
> Tech: Python · Pandas · scikit-learn · Plotly · Seaborn · Streamlit
>
> Repo → github.com/<your-user>/web-traffic-analytics
>
> #DataScience #WebAnalytics #Python #MachineLearning #Internship

---

## 🎓 Viva Q&A (short)
- **What is conversion rate?** % of sessions that complete the goal (reached `/thank-you`).
- **Why median imputation for nulls?** Robust to outliers; preserves distribution.
- **Why one-hot encoding?** Tree/linear models need numerical inputs; one-hot avoids ordinal bias.
- **What's stratified split?** Preserves class ratio in train/test — important for imbalanced targets.
- **What's a funnel?** Sequential stages from arrival to conversion; drop between stages shows leak.

---

## 🤖 ATS-friendly Project Description
> Web Traffic Analytics — End-to-end Python project. Cleaned and analysed 14,000 page-view records, computed key web analytics KPIs (page views, sessions, bounce rate, session duration, conversion rate, traffic source, device, geography), engineered features (engagement score, session duration), mapped user journeys, identified drop-off pages, trained Logistic Regression / Decision Tree / Random Forest models to predict per-session conversion with ROC-AUC 0.81, generated business recommendations, and deployed an interactive Streamlit dashboard with date / source / device filters and bulk CSV scoring. Tools: Python, Pandas, NumPy, scikit-learn, Matplotlib, Seaborn, Plotly, Streamlit, Joblib.

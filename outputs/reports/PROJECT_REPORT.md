# Web Traffic Analytics — Final Project Report

## 1. Executive Summary
Built a complete web-analytics pipeline that ingests 14k+ page-view events, computes 12+ KPIs, maps user journeys, predicts per-session conversion (ROC-AUC ≈ 0.81), and ships an interactive Streamlit dashboard with AI-style recommendations.

## 2. Problem Statement
Marketing and product teams need a single, automated view of how visitors arrive, navigate, engage, and convert on the website — and which pages cause drop-off.

## 3. Objectives
1. Define and compute industry-standard web KPIs.
2. Identify peak times, top channels, and device/geo distribution.
3. Map navigation paths and surface drop-off pages.
4. Score engagement and segment users.
5. Predict conversion probability per session.
6. Translate findings into actionable recommendations.
7. Deliver an interactive dashboard for stakeholders.

## 4. Dataset Overview
4,000 sessions / 14,000+ page views with 22 columns spanning identity, page, device, geo, source, timing, engagement, and outcome.

## 5. Methodology
1. **Data generation/loading** with realistic distributions and noise (nulls, duplicates, outliers).
2. **Cleaning**: deduplication, imputation, timestamp parsing, outlier capping, invalid-traffic filter.
3. **Feature engineering**: hour, day-of-week, session duration, avg time per page, engagement score (0–100) + band.
4. **KPI computation** & JSON snapshot.
5. **EDA**: 10+ saved charts + interactive Plotly dashboards (funnel, choropleth, source).
6. **Journey analysis**: top paths, page→next-page transitions, exit rate, drop-off.
7. **Engagement segmentation** by device and user type.
8. **ML**: stratified train/test, 3 models tuned via GridSearchCV on ROC-AUC.
9. **Recommendations engine** rule-based from KPIs + drop-off data.
10. **Streamlit dashboard** with filters and bulk scoring.

## 6. Findings
- Organic Search dominates acquisition; Email punches above its weight on conversion.
- Mobile share is ~38%, with measurable bounce-rate gap vs Desktop.
- High exit rates concentrate on a few non-conversion pages (Blog, Pricing).
- Returning visitors convert at ~2× the rate of new visitors.

## 7. Recommendations
- **Engagement**: shorten landing-page hero copy, add internal links, push notifications for returning visitors.
- **Conversion**: simplify checkout, add trust badges and reviews; A/B test CTA copy.
- **SEO**: rewrite metas on top landing pages; add schema markup; build internal links to money pages.
- **UX**: mobile-first redesign on top-traffic templates; improve LCP on /products.
- **Acquisition**: invest in Email & Referral; expand Paid Ads on high-converting segments.

## 8. Conclusion
The pipeline converts raw page-view logs into KPIs, predictive scores, and prioritised business actions — re-runnable end to end with a single command.

## 9. Future Improvements
- Real GA4 / Segment ingestion.
- Cohort & retention curves.
- Anomaly detection for traffic spikes/bots.
- Real-time streaming (Kafka → Streamlit).
- SHAP explanations per session.

"""AI-flavoured rule-based recommendations from KPIs + journey data."""
import json
from pathlib import Path


def generate(kpis: dict, drop_off_top: list) -> dict:
    recs = {"engagement": [], "conversion": [], "seo": [], "ux": [], "acquisition": []}

    if kpis["bounce_rate_pct"] > 45:
        recs["engagement"].append("Bounce rate is high (>45%). Audit landing pages above the fold; "
                                  "tighten hero copy and CTA visibility.")
        recs["ux"].append("Run page-speed audit; reduce LCP on top landing pages.")

    if kpis["avg_session_duration_min"] < 2:
        recs["engagement"].append("Short avg session (<2 min). Add related-content blocks and "
                                  "internal links to encourage further navigation.")

    if kpis["conversion_rate_pct"] < 3:
        recs["conversion"].append("Conversion rate is below 3%. A/B test checkout layout, "
                                  "simplify forms, and add trust signals (reviews, badges).")

    top_src = max(kpis["traffic_source_share"], key=kpis["traffic_source_share"].get)
    recs["acquisition"].append(f"Largest traffic source is '{top_src}'. Diversify by investing in "
                               "under-performing channels (Email, Referral).")

    mob = kpis["device_share"].get("Mobile", 0)
    if mob > 35:
        recs["ux"].append(f"Mobile traffic is {mob}%. Prioritise mobile-first design and tap-target "
                          "spacing on the main CTA.")

    for page, rate in drop_off_top[:3]:
        recs["ux"].append(f"High exit rate on `{page}` ({rate}%). Investigate intent mismatch; "
                          "add clearer next-step CTA or related content.")

    if kpis["returning_visitor_share_pct"] < 30:
        recs["engagement"].append("Returning-visitor share is low. Launch email digest + push "
                                  "notifications to bring users back.")

    recs["seo"] += [
        "Optimise meta titles/descriptions on top landing pages for higher CTR.",
        "Build internal links from high-traffic pages to conversion pages.",
        "Add schema markup (Product, Article) to improve rich-result eligibility.",
    ]
    return recs


def run(out="outputs/reports/recommendations.json"):
    kpis = json.loads(Path("outputs/reports/kpis.json").read_text())
    import pandas as pd
    drop = pd.read_csv("outputs/reports/drop_off.csv")
    top = list(zip(drop["page"], drop["exit_rate_%"]))
    recs = generate(kpis, top)
    Path(out).write_text(json.dumps(recs, indent=2))
    print(f"Recommendations -> {out}")
    return recs


if __name__ == "__main__":
    run()

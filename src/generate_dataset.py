"""Generate a realistic synthetic web-traffic dataset (~12,000 session-rows)."""
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

PAGES = [
    ("/",               "Home"),
    ("/products",       "Products"),
    ("/products/laptop","Laptop Detail"),
    ("/products/phone", "Phone Detail"),
    ("/blog",           "Blog"),
    ("/blog/seo-tips",  "SEO Tips"),
    ("/pricing",        "Pricing"),
    ("/about",          "About"),
    ("/contact",        "Contact"),
    ("/checkout",       "Checkout"),
    ("/thank-you",      "Thank You"),
]

SOURCES   = ["Organic Search", "Direct", "Referral", "Social", "Email", "Paid Ads"]
DEVICES   = ["Desktop", "Mobile", "Tablet"]
BROWSERS  = ["Chrome", "Safari", "Firefox", "Edge", "Opera"]
COUNTRIES = ["United States", "India", "United Kingdom", "Germany",
             "Canada", "Australia", "France", "Brazil", "Japan", "Netherlands"]
USER_TYPE = ["New", "Returning"]


def generate(n_sessions=4000, out="data/raw/web_traffic.csv", seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    base = datetime(2024, 10, 1)
    for i in range(n_sessions):
        uid = f"U{rng.integers(1, n_sessions // 2):06d}"  # repeats -> returning
        sid = f"S{i:07d}"
        src = rng.choice(SOURCES, p=[0.42, 0.18, 0.10, 0.14, 0.06, 0.10])
        dev = rng.choice(DEVICES, p=[0.55, 0.38, 0.07])
        br  = rng.choice(BROWSERS, p=[0.62, 0.15, 0.10, 0.10, 0.03])
        ctry = rng.choice(COUNTRIES, p=[0.30, 0.25, 0.10, 0.08, 0.06, 0.05, 0.05, 0.05, 0.04, 0.02])
        utype = rng.choice(USER_TYPE, p=[0.65, 0.35])

        # session timing — biased to working hours
        day_off = rng.integers(0, 60)
        hour = int(np.clip(rng.normal(14, 5), 0, 23))
        minute = rng.integers(0, 60)
        start = base + timedelta(days=int(day_off), hours=hour, minutes=int(minute))

        # path: 1–7 pages, bounce if 1 page
        n_pages = int(np.clip(rng.poisson(2.6) + 1, 1, 7))
        path_idx = [0]  # everyone lands somewhere; bias to home
        for _ in range(n_pages - 1):
            path_idx.append(int(rng.integers(0, len(PAGES) - 1)))
        # Conversion if path reaches /thank-you
        conv_prob = (
            0.02
            + (src == "Email") * 0.15
            + (src == "Paid Ads") * 0.08
            + (utype == "Returning") * 0.05
            + (dev == "Desktop") * 0.04
        )
        if rng.uniform() < conv_prob and n_pages >= 4:
            path_idx[-2] = 9   # /checkout
            path_idx[-1] = 10  # /thank-you

        conversion = int(path_idx[-1] == 10)
        bounce = int(n_pages == 1)
        time_per_page = np.clip(rng.normal(40, 25), 5, 600)
        time_spent = int(time_per_page * n_pages)
        end = start + timedelta(seconds=time_spent)
        clicks = int(rng.poisson(n_pages * 1.8))

        # One row per page-view in the session
        for j, p in enumerate(path_idx):
            url, title = PAGES[p]
            rows.append({
                "user_id": uid, "session_id": sid,
                "page_url": url, "page_title": title,
                "page_order": j + 1, "is_entry": int(j == 0),
                "is_exit":  int(j == len(path_idx) - 1),
                "traffic_source": src, "device_type": dev, "browser": br,
                "country": ctry, "user_type": utype,
                "session_start": start, "session_end": end,
                "time_spent_sec": time_spent, "pages_visited": n_pages,
                "bounce": bounce, "click_count": clicks,
                "conversion": conversion, "referral_source": src,
                "exit_page": PAGES[path_idx[-1]][0],
                "timestamp": start + timedelta(seconds=j * int(time_per_page)),
            })

    df = pd.DataFrame(rows)
    # Inject realistic noise
    miss = rng.choice(len(df), 80, replace=False)
    df.loc[miss[:40], "country"] = np.nan
    df.loc[miss[40:], "browser"] = np.nan
    df = pd.concat([df, df.sample(25, random_state=seed)], ignore_index=True)

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Saved {len(df):,} page-view rows across {df.session_id.nunique():,} sessions -> {out}")
    return df


if __name__ == "__main__":
    generate()

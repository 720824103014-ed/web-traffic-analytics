"""User-journey, navigation paths, drop-off, funnel analysis."""
import pandas as pd
from collections import Counter
from pathlib import Path


def session_paths(df: pd.DataFrame) -> pd.DataFrame:
    paths = (df.sort_values(["session_id", "page_order"])
               .groupby("session_id")["page_url"]
               .apply(lambda s: " > ".join(s)))
    return paths.reset_index(name="path")


def top_paths(df: pd.DataFrame, n=10) -> pd.DataFrame:
    return (session_paths(df).path.value_counts().head(n)
            .reset_index().rename(columns={"index": "path", "path": "count"}))


def transitions(df: pd.DataFrame, n=15) -> pd.DataFrame:
    """Most common page → next-page transitions."""
    df = df.sort_values(["session_id", "page_order"])
    df["next_page"] = df.groupby("session_id")["page_url"].shift(-1)
    trans = df.dropna(subset=["next_page"])
    counts = Counter(zip(trans["page_url"], trans["next_page"]))
    out = pd.DataFrame(
        [(a, b, c) for (a, b), c in counts.most_common(n)],
        columns=["from_page", "to_page", "count"],
    )
    return out


def drop_off(df: pd.DataFrame) -> pd.DataFrame:
    exits = df.loc[df.is_exit == 1, "page_url"].value_counts()
    views = df["page_url"].value_counts()
    out = pd.DataFrame({"page": views.index,
                        "page_views": views.values,
                        "exits": exits.reindex(views.index).fillna(0).astype(int).values})
    out["exit_rate_%"] = (out["exits"] / out["page_views"] * 100).round(2)
    return out.sort_values("exit_rate_%", ascending=False)


def run(df: pd.DataFrame, out_dir="outputs/reports"):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    top_paths(df).to_csv(f"{out_dir}/top_user_paths.csv", index=False)
    transitions(df).to_csv(f"{out_dir}/page_transitions.csv", index=False)
    drop_off(df).to_csv(f"{out_dir}/drop_off.csv", index=False)
    print(f"Journey reports -> {out_dir}/")


if __name__ == "__main__":
    df = pd.read_csv("data/processed/cleaned.csv")
    run(df)

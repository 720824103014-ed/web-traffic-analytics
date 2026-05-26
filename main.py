"""End-to-end Web Traffic Analytics pipeline."""
from pathlib import Path
from src.generate_dataset import generate
from src import data_cleaning as dc
from src import traffic_analysis as ta
from src import eda
from src import user_journey as uj
from src import engagement_metrics as em
from src.model_training import train
from src.report_generator import run as recs_run


def main():
    Path("outputs/reports").mkdir(parents=True, exist_ok=True)

    if not Path("data/raw/web_traffic.csv").exists():
        generate()

    df = dc.run()
    k = ta.kpis(df); ta.save(k)
    eda.run(df)
    uj.run(df)
    em.run(df)
    train(df)
    recs_run()
    print("\nPipeline complete. See outputs/ for charts, reports, models, dashboards.")


if __name__ == "__main__":
    main()

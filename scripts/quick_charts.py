#!/usr/bin/env python3
"""Quick charts for the Zillow Metro ZHVI CSV.

Usage:
  pip install -r requirements.txt
  python3 scripts/quick_charts.py
"""
from pathlib import Path
import re
import sys

try:
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
except Exception as e:
    print("Missing dependencies. Run: pip install -r requirements.txt")
    raise


DATA_PATH = Path("data") / "Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"
OUTPUT_DIR = Path("outputs")


def find_date_columns(columns):
    pattern = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
    return [c for c in columns if pattern.match(c)]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_PATH.exists():
        print(f"Data file not found: {DATA_PATH.resolve()}")
        sys.exit(1)

    df = pd.read_csv(DATA_PATH, low_memory=False)
    print(f"Loaded CSV: {DATA_PATH} — shape: {df.shape}")

    date_cols = find_date_columns(df.columns)
    if not date_cols:
        print("No date-like columns found in CSV. Exiting.")
        sys.exit(1)

    # Prepare long-form data for plotting
    long = df.melt(
        id_vars=[c for c in ["RegionName", "StateName"] if c in df.columns],
        value_vars=date_cols,
        var_name="date",
        value_name="zhvi",
    )
    long = long.dropna(subset=["zhvi"]).copy()
    long["date"] = pd.to_datetime(long["date"], format="%Y-%m-%d")
    long["zhvi"] = pd.to_numeric(long["zhvi"], errors="coerce")

    latest_col = date_cols[-1]
    df[latest_col] = pd.to_numeric(df[latest_col], errors="coerce")

    # Top 5 metros by latest value
    top5 = df.nlargest(5, latest_col)
    top5_names = top5["RegionName"].tolist()
    timeseries = long[long["RegionName"].isin(top5_names)]

    sns.set(style="whitegrid", palette="tab10")

    # Time series for top 5 metros
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=timeseries, x="date", y="zhvi", hue="RegionName")
    plt.title("Top 5 metros — ZHVI over time (SFR/Condo)")
    plt.xlabel("")
    plt.ylabel("ZHVI")
    plt.tight_layout()
    ts_path = OUTPUT_DIR / "top5_timeseries.png"
    plt.savefig(ts_path, dpi=150)
    plt.close()
    print(f"Saved timeseries plot: {ts_path}")

    # Histogram of latest values
    latest_vals = df[["RegionName", latest_col]].dropna()
    plt.figure(figsize=(8, 5))
    sns.histplot(latest_vals[latest_col].astype(float), bins=40, kde=True)
    plt.title(f"Distribution of latest ZHVI ({latest_col}) — all metros")
    plt.xlabel("ZHVI")
    plt.tight_layout()
    hist_path = OUTPUT_DIR / "latest_hist.png"
    plt.savefig(hist_path, dpi=150)
    plt.close()
    print(f"Saved histogram: {hist_path}")

    # Boxplot of latest values for top 10 metros
    top10 = df.nlargest(10, latest_col)[["RegionName", latest_col]].dropna()
    plt.figure(figsize=(10, 6))
    sns.boxplot(x=latest_col, y="RegionName", data=top10.assign(**{latest_col: top10[latest_col].astype(float)}))
    plt.title("Boxplot of latest ZHVI for top 10 metros")
    plt.xlabel("ZHVI")
    plt.tight_layout()
    box_path = OUTPUT_DIR / "latest_boxplot.png"
    plt.savefig(box_path, dpi=150)
    plt.close()
    print(f"Saved boxplot: {box_path}")


if __name__ == "__main__":
    main()

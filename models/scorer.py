"""
Vendor Performance Scorer for Portico Maintenance Recommender.

Scoring formula (all components normalized 0-1, higher = better):
  - satisfaction_score : 35% weight  (resident experience)
  - resolution_speed   : 30% weight  (1 / avg_resolution_days, normalized)
  - callback_quality   : 20% weight  (1 - callback_rate)
  - cost_efficiency    : 15% weight  (lower cost = higher score, normalized within category)

Final composite_score = weighted sum, range [0, 1].
"""

import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

WEIGHTS = {
    "satisfaction": 0.35,
    "speed":        0.30,
    "callback":     0.20,
    "cost":         0.15,
}

MIN_JOBS = 2  # vendor must have at least this many jobs to be scored


def load_data():
    jobs      = pd.read_csv(os.path.join(DATA_DIR, "jobs.csv"))
    vendors   = pd.read_csv(os.path.join(DATA_DIR, "vendors.csv"))
    communities = pd.read_csv(os.path.join(DATA_DIR, "communities.csv"))
    return jobs, vendors, communities


def compute_vendor_stats(jobs: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per-vendor stats from job history."""
    stats = (
        jobs.groupby(["vendor_id", "job_type_id", "market"])
        .agg(
            job_count=("job_id", "count"),
            avg_resolution_days=("resolution_days", "mean"),
            avg_cost=("cost_usd", "mean"),
            avg_satisfaction=("satisfaction_score", "mean"),
            callback_rate=("callback_flag", "mean"),
        )
        .reset_index()
    )
    return stats[stats["job_count"] >= MIN_JOBS]


def normalize_scores(stats: pd.DataFrame) -> pd.DataFrame:
    """Compute normalized component scores and composite score."""
    df = stats.copy()

    # Speed: inverse of resolution days (faster = better), normalize per category
    df["speed_raw"] = 1.0 / df["avg_resolution_days"]

    # Per job_type_id normalization keeps categories comparable
    scaler = MinMaxScaler()

    for col_in, col_out in [
        ("avg_satisfaction", "score_satisfaction"),
        ("speed_raw",        "score_speed"),
        ("avg_cost",         "score_cost_raw"),
    ]:
        # Fit scaler across all vendors in this frame
        vals = df[[col_in]].values
        if vals.max() == vals.min():
            df[col_out] = 0.5
        else:
            df[col_out] = scaler.fit_transform(vals).flatten()

    # Cost: lower cost → higher score, so invert
    df["score_cost"] = 1.0 - df["score_cost_raw"]

    # Callback: lower callback rate → higher score
    df["score_callback"] = 1.0 - df["callback_rate"]

    # Composite
    df["composite_score"] = (
        WEIGHTS["satisfaction"] * df["score_satisfaction"]
        + WEIGHTS["speed"]     * df["score_speed"]
        + WEIGHTS["callback"]  * df["score_callback"]
        + WEIGHTS["cost"]      * df["score_cost"]
    )

    df["composite_score"] = df["composite_score"].round(4)
    return df


def build_scores() -> pd.DataFrame:
    jobs, vendors, _ = load_data()
    stats = compute_vendor_stats(jobs)
    scored = normalize_scores(stats)

    # Merge in vendor display info
    vendor_info = vendors[["vendor_id", "vendor_name", "contact_email", "phone"]].drop_duplicates("vendor_id")
    result = scored.merge(vendor_info, on="vendor_id", how="left")

    # Round display columns
    result["avg_resolution_days"] = result["avg_resolution_days"].round(1)
    result["avg_cost"] = result["avg_cost"].round(2)
    result["avg_satisfaction"] = result["avg_satisfaction"].round(2)
    result["callback_rate"] = (result["callback_rate"] * 100).round(1)  # as %

    return result


def recommend(job_type_id: str, community_id: str, top_n: int = 3) -> pd.DataFrame:
    """
    Return top_n vendors for a given job type and community (matched by market).
    """
    _, _, communities = load_data()
    comm_row = communities[communities["community_id"] == community_id]
    if comm_row.empty:
        raise ValueError(f"Unknown community_id: {community_id}")
    market = comm_row.iloc[0]["market"]

    scores = build_scores()
    filtered = scores[
        (scores["job_type_id"] == job_type_id) &
        (scores["market"] == market)
    ].sort_values("composite_score", ascending=False).head(top_n)

    return filtered[[
        "vendor_id", "vendor_name", "market", "composite_score",
        "avg_satisfaction", "avg_resolution_days", "avg_cost",
        "callback_rate", "job_count", "contact_email", "phone"
    ]].reset_index(drop=True)


if __name__ == "__main__":
    print("=== Vendor Score Table Sample ===")
    scores = build_scores()
    print(scores[["vendor_id", "vendor_name", "job_type_id", "market", "composite_score"]].head(10).to_string())

    print("\n=== Recommendation: HVAC in Austin (C01) ===")
    rec = recommend("JT01", "C01")
    print(rec.to_string())

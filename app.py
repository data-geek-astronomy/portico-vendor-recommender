"""
Portico Vendor Performance Recommender — Flask Web App
Azure App Service entry point.
"""

import os
import json
import pandas as pd
from flask import Flask, render_template, request, jsonify

# Support both local CSV mode and Azure SQL mode
USE_SQL = os.environ.get("USE_AZURE_SQL", "false").lower() == "true"

if USE_SQL:
    import pyodbc

app = Flask(__name__)

# ── Data helpers ───────────────────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def get_communities():
    df = pd.read_csv(os.path.join(DATA_DIR, "communities.csv"))
    return df.to_dict("records")

def get_job_types():
    df = pd.read_csv(os.path.join(DATA_DIR, "job_types.csv"))
    return df.to_dict("records")

def get_recommendations(job_type_id: str, community_id: str):
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from models.scorer import recommend
    try:
        recs = recommend(job_type_id, community_id, top_n=3)
        return recs.to_dict("records")
    except Exception as e:
        return {"error": str(e)}

def get_vendor_stats():
    """Full leaderboard for the dashboard page."""
    from models.scorer import build_scores
    scores = build_scores()
    scores = scores.sort_values("composite_score", ascending=False)
    return scores.to_dict("records")

# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    communities = get_communities()
    job_types   = get_job_types()
    return render_template("index.html",
                           communities=communities,
                           job_types=job_types)

@app.route("/recommend", methods=["POST"])
def recommend_route():
    data = request.get_json()
    job_type_id  = data.get("job_type_id", "")
    community_id = data.get("community_id", "")

    if not job_type_id or not community_id:
        return jsonify({"error": "Missing job_type_id or community_id"}), 400

    result = get_recommendations(job_type_id, community_id)
    if isinstance(result, dict) and "error" in result:
        return jsonify(result), 404

    # Serialize NaN-safe
    clean = []
    for r in result:
        clean.append({k: (None if (isinstance(v, float) and pd.isna(v)) else v)
                      for k, v in r.items()})
    return jsonify(clean)

@app.route("/dashboard")
def dashboard():
    stats = get_vendor_stats()
    communities = get_communities()
    job_types   = get_job_types()
    return render_template("dashboard.html",
                           stats=stats,
                           communities=communities,
                           job_types=job_types)

@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": "1.0.0"})

# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=False)

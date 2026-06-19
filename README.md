# 🏢 Portico Vendor Performance Recommender

> A data-driven recommendation engine that helps property management teams select the best maintenance vendors — ranked by performance, not gut feeling.

---

## 🎯 The Problem

Portico manages 50+ multifamily residential communities across 5 markets (Austin, Dallas, Phoenix, Denver, Atlanta). Each community works with dozens of vendors for HVAC, plumbing, electrical, appliance repair, landscaping, and general maintenance.

**Before this tool existed:**
- Community managers picked vendors based on habit or personal preference
- There was no portfolio-wide record of vendor performance
- Residents experienced inconsistent quality and slow resolution times
- Repeat callbacks (same issue breaking again) went untracked
- Cost per job varied wildly with no visibility across the portfolio

---

## 💡 The Solution

A recommendation engine that scores every vendor by what actually matters to residents and operators — then surfaces the top 3 for any incoming maintenance request in seconds.

When a manager receives a request, they select:
- The **community** where the issue occurred
- The **type of job** (e.g., HVAC, Plumbing, Electrical)

The system returns the **top 3 vendors** for that market and category, ranked by a composite performance score, with full context on cost, speed, and quality.

---

## 🔢 How the Scoring Model Works

Each vendor is scored across 4 dimensions using historical job data:

| Dimension | Weight | What It Measures |
|---|---|---|
| ⭐ Resident Satisfaction | 35% | Average post-job survey score (1–5 stars) |
| ⚡ Resolution Speed | 30% | How fast the job was completed (lower days = better) |
| 🔁 Callback Rate | 20% | How often the same issue recurs after their fix |
| 💰 Cost Efficiency | 15% | Average cost per job relative to other vendors in the same category |

All four dimensions are normalized to a 0–1 scale using **scikit-learn's MinMaxScaler**, so vendors are compared fairly within their category and market. The weighted sum produces a **composite score out of 100**.

This means a vendor who is cheap but causes frequent callbacks will rank lower than a slightly more expensive vendor who fixes things right the first time.

---

## 🖥️ Features

### Recommend Page
- Select a community and job type
- Instantly see the **top 3 vendors** ranked by performance score
- Each card shows: satisfaction rating, avg resolution time, avg cost, callback rate, job count, and contact info
- Color-coded indicators (🟢 good / 🟡 okay / 🔴 poor) for at-a-glance assessment

### Performance Dashboard
- Full **portfolio-wide leaderboard** of all vendor-market combinations
- Filter by market or job type to drill down
- Visual score bars, color-coded satisfaction and callback badges
- KPI summary: total vendors, total jobs scored, portfolio avg score, avg satisfaction

---

## 🗂️ Dataset

The dataset was generated to mirror real Portico operational data:

| File | Description | Size |
|---|---|---|
| `communities.csv` | 10 communities across 5 markets | 10 rows |
| `vendors.csv` | 73 vendor-market combinations across 6 job types | 73 rows |
| `job_types.csv` | 6 maintenance categories | 6 rows |
| `jobs.csv` | Historical maintenance job records | 882 rows |

Each job record includes: vendor, community, market, resolution time (days), cost (USD), resident satisfaction score (1–5), and a callback flag (did the issue recur?).

> **Production note:** In a live deployment, these CSV files would be replaced by a live query against Yardi (the property management system Portico uses). The scoring model and UI require zero code changes — just swap the data source.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Scoring Model | scikit-learn (MinMaxScaler + weighted aggregation) |
| Data Processing | pandas, numpy |
| Web UI | Streamlit |
| Data Storage | CSV files (Azure SQL-ready schema included) |
| Deployment | Streamlit Community Cloud |
| Cloud-Ready | Azure App Service + Azure SQL (schema + deploy guide included) |

---

## 📁 Project Structure

```
vendor_recommender/
│
├── streamlit_app.py          # Main Streamlit app (UI + routing)
├── app.py                    # Flask version (for Azure App Service)
├── requirements.txt          # Python dependencies
│
├── models/
│   └── scorer.py             # Scoring engine — aggregation, normalization, ranking
│
├── data/
│   ├── communities.csv       # Community + market mapping
│   ├── vendors.csv           # Vendor registry
│   ├── job_types.csv         # Maintenance categories
│   └── jobs.csv              # Historical job performance records
│
├── scripts/
│   ├── generate_data.py      # Dummy data generator
│   └── schema.sql            # Azure SQL schema (production-ready)
│
├── templates/                # Flask HTML templates (index + dashboard)
├── .streamlit/config.toml    # Streamlit theme config
└── DEPLOY_AZURE.md           # Step-by-step Azure deployment guide
```

---

## 🚀 Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/data-geek-astronomy/portico-vendor-recommender.git
cd portico-vendor-recommender

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate the dataset
python scripts/generate_data.py

# 5. Launch the app
streamlit run streamlit_app.py
```

Open **http://localhost:8501** in your browser.

---

## 🏗️ Why This Matters

Maintenance is one of the biggest drivers of **resident satisfaction and retention** in multifamily real estate. A resident who waits 6 days for an HVAC fix in August doesn't renew their lease.

This tool does three things simultaneously:

1. **Makes vendor selection smarter** — decisions are based on data, not relationships
2. **Improves resident experience** — faster resolution times, fewer callbacks
3. **Creates a strategic asset** — for the first time, Portico has a portfolio-wide vendor performance record that compounds in value over time as more job data flows in

---

## 👤 Built By

**Aravind Kumar** — [GitHub](https://github.com/data-geek-astronomy)

Built as part of Portico's internal data engineering initiative to bring performance analytics to property operations.

"""
Portico Vendor Performance Recommender — Streamlit App
"""

import streamlit as st
import pandas as pd
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from models.scorer import recommend, build_scores, load_data

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Portico Vendor Recommender",
    page_icon="🏢",
    layout="wide",
)

# ── Styling ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header { font-size: 2rem; font-weight: 700; color: #1a56db; }
    .sub-header  { color: #6b7280; margin-top: -0.5rem; margin-bottom: 1.5rem; }
    .metric-card {
        background: #1e2530; border: 1px solid #374151;
        border-radius: 10px; padding: 1rem 1.25rem; margin-bottom: .75rem;
        color: #f3f4f6 !important;
    }
    .metric-card strong { color: #ffffff !important; }
    .metric-card span   { color: #d1d5db !important; }
    .rank-1 { border-left: 5px solid #f59e0b; }
    .rank-2 { border-left: 5px solid #9ca3af; }
    .rank-3 { border-left: 5px solid #b45309; }
    .score-big { font-size: 2rem; font-weight: 800; color: #60a5fa; }
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────────────────
@st.cache_data
def get_communities():
    _, _, communities = load_data()
    return communities

@st.cache_data
def get_job_types():
    df = pd.read_csv(os.path.join(os.path.dirname(__file__), "data", "job_types.csv"))
    return df

@st.cache_data
def get_all_scores():
    return build_scores()

communities_df = get_communities()
job_types_df   = get_job_types()

# ── Sidebar nav ────────────────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/000000/apartment.png", width=60)
st.sidebar.title("Portico")
page = st.sidebar.radio("Navigate", ["🔍 Recommend Vendor", "📊 Performance Dashboard"])

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — Recommend
# ══════════════════════════════════════════════════════════════════════════════
if page == "🔍 Recommend Vendor":
    st.markdown('<div class="main-header">🏢 Vendor Recommender</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Ranked by satisfaction, resolution speed, cost, and callback rate.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        community_options = {f"{r.community_name} ({r.market})": r.community_id
                             for _, r in communities_df.iterrows()}
        community_label = st.selectbox("Community", list(community_options.keys()))
        community_id = community_options[community_label]

    with col2:
        jt_options = {r.job_type_name: r.job_type_id for _, r in job_types_df.iterrows()}
        jt_label   = st.selectbox("Job Type", list(jt_options.keys()))
        job_type_id = jt_options[jt_label]

    if st.button("🔍 Find Top Vendors", use_container_width=True, type="primary"):
        try:
            recs = recommend(job_type_id, community_id, top_n=3)
            if recs.empty:
                st.warning("No vendors found for this combination. Try a different market or job type.")
            else:
                st.markdown(f"### Top vendors for **{jt_label}** at **{community_label}**")
                rank_colors = ["🥇", "🥈", "🥉"]
                rank_classes = ["rank-1", "rank-2", "rank-3"]

                for i, (_, v) in enumerate(recs.iterrows()):
                    score_pct = round(v.composite_score * 100, 1)
                    sat_color  = "🟢" if v.avg_satisfaction >= 4.0 else "🟡" if v.avg_satisfaction >= 3.0 else "🔴"
                    cb_color   = "🟢" if v.callback_rate <= 10 else "🟡" if v.callback_rate <= 25 else "🔴"
                    spd_color  = "🟢" if v.avg_resolution_days <= 2 else "🟡" if v.avg_resolution_days <= 4 else "🔴"

                    with st.container():
                        st.markdown(f"""
                        <div class="metric-card {rank_classes[i]}">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <div>
                                    <span style="font-size:1.3rem;">{rank_colors[i]}</span>
                                    <strong style="font-size:1.1rem; margin-left:.5rem; color:#ffffff;">{v.vendor_name}</strong>
                                    <span style="color:#9ca3af; font-size:.85rem; margin-left:.75rem;">📍 {v.market}</span>
                                </div>
                                <div class="score-big">{score_pct}</div>
                            </div>
                            <div style="margin-top:.75rem; display:flex; gap:1.5rem; flex-wrap:wrap; font-size:.9rem; color:#d1d5db;">
                                <span>{sat_color} Satisfaction: <strong style="color:#fff;">{v.avg_satisfaction}/5</strong></span>
                                <span>{spd_color} Avg Resolution: <strong style="color:#fff;">{v.avg_resolution_days}d</strong></span>
                                <span>💰 Avg Cost: <strong style="color:#fff;">${v.avg_cost}</strong></span>
                                <span>{cb_color} Callback Rate: <strong style="color:#fff;">{v.callback_rate}%</strong></span>
                                <span>📋 Jobs: <strong style="color:#fff;">{v.job_count}</strong></span>
                            </div>
                            <div style="margin-top:.5rem; font-size:.82rem; color:#9ca3af;">
                                📞 {v.phone} &nbsp;|&nbsp; ✉️ {v.contact_email}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — Dashboard
# ══════════════════════════════════════════════════════════════════════════════
else:
    st.markdown('<div class="main-header">📊 Vendor Performance Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Portfolio-wide leaderboard across all markets and job types.</div>', unsafe_allow_html=True)

    scores = get_all_scores()

    # KPI row
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Active Vendors",    len(scores))
    k2.metric("Total Jobs",        int(scores.job_count.sum()))
    k3.metric("Avg Score",         f"{scores.composite_score.mean()*100:.1f}")
    k4.metric("Avg Satisfaction",  f"{scores.avg_satisfaction.mean():.2f}/5")

    st.divider()

    # Filters
    f1, f2 = st.columns(2)
    with f1:
        markets = ["All"] + sorted(scores.market.unique().tolist())
        sel_market = st.selectbox("Filter by Market", markets)
    with f2:
        jt_map = dict(zip(job_types_df.job_type_id, job_types_df.job_type_name))
        jt_opts = ["All"] + sorted(jt_map.values())
        sel_jt  = st.selectbox("Filter by Job Type", jt_opts)

    filtered = scores.copy()
    if sel_market != "All":
        filtered = filtered[filtered.market == sel_market]
    if sel_jt != "All":
        jt_id = [k for k, v in jt_map.items() if v == sel_jt][0]
        filtered = filtered[filtered.job_type_id == jt_id]

    filtered = filtered.sort_values("composite_score", ascending=False).reset_index(drop=True)
    filtered.index += 1

    # Map job_type_id to name
    filtered["Job Type"] = filtered.job_type_id.map(jt_map)

    display = filtered[[
        "vendor_name", "market", "Job Type", "composite_score",
        "avg_satisfaction", "avg_resolution_days", "avg_cost", "callback_rate", "job_count"
    ]].rename(columns={
        "vendor_name": "Vendor",
        "market": "Market",
        "composite_score": "Score",
        "avg_satisfaction": "Satisfaction",
        "avg_resolution_days": "Avg Days",
        "avg_cost": "Avg Cost ($)",
        "callback_rate": "Callback %",
        "job_count": "Jobs",
    })
    display["Score"] = (display["Score"] * 100).round(1)

    st.dataframe(
        display,
        use_container_width=True,
        height=500,
        column_config={
            "Score":         st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%.1f"),
            "Satisfaction":  st.column_config.NumberColumn("Satisfaction", format="%.2f ⭐"),
            "Avg Cost ($)":  st.column_config.NumberColumn("Avg Cost ($)", format="$%.0f"),
            "Callback %":    st.column_config.NumberColumn("Callback %", format="%.1f%%"),
        }
    )

    st.caption(f"Showing {len(display)} vendor-market combinations")

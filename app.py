
import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import time
from datetime import datetime, timedelta, date
import random
import os

# ---------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="R2 – Road to Immunity | Monitoring & Evaluation",
    layout="wide",
    page_icon="💉",
)

# ---------------------------------------------------------
# STYLING
# ---------------------------------------------------------
BASE_CSS = """
<style>
/* Global background + font */
html, body, [class*="css"]  {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", system-ui, sans-serif;
}

body {
    background: radial-gradient(circle at top left, #e0f2fe 0, #eff6ff 40%, #f8fafc 75%);
}

/* Main container tweaks */
.block-container {
    padding-top: 1.2rem;
    padding-bottom: 1.2rem;
}

/* Title */
.app-header {
    background: linear-gradient(120deg, #1d4ed8, #06b6d4);
    border-radius: 18px;
    padding: 1.1rem 1.4rem;
    color: white;
    display:flex;
    align-items:center;
    justify-content:space-between;
    box-shadow: 0 16px 40px rgba(15, 23, 42, 0.35);
    margin-bottom: 1.2rem;
}
.app-header-left {
    display:flex;
    align-items:center;
    gap:1rem;
}
.app-logo {
    height: 52px;
    width: 52px;
    border-radius: 16px;
    background:#0f172a;
    display:flex;
    align-items:center;
    justify-content:center;
    font-weight:800;
    font-size:1.2rem;
}
.app-tagline {
    font-size:0.9rem;
    opacity:0.9;
}
.app-badge {
    font-size:0.75rem;
    padding:0.2rem 0.6rem;
    border-radius:999px;
    border:1px solid rgba(255,255,255,0.7);
}

/* Card container */
.card {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 18px;
    padding: 1.1rem 1.2rem;
    box-shadow: 0 14px 30px rgba(148, 163, 184, 0.35);
    border: 1px solid rgba(148, 163, 184, 0.35);
    margin-bottom: 1.2rem;
}

/* Section header */
.section-header {
    font-size: 1.3rem;
    font-weight: 700;
    margin-bottom: 0.25rem;
}
.section-subtitle {
    font-size: 0.9rem;
    color: #64748b;
    margin-bottom: 0.65rem;
}

/* Pills */
.pill {
    display:inline-block;
    padding:0.25rem 0.7rem;
    border-radius:999px;
    background: #eef2ff;
    color:#1e293b;
    font-size:0.78rem;
    margin-right:0.25rem;
    margin-bottom:0.25rem;
}

/* Tabs styling */
div[data-baseweb="tab-list"] {
    gap: 0.4rem;
}
button[role="tab"] {
    border-radius: 999px !important;
    padding: 0.45rem 1rem !important;
    background: rgba(226, 232, 240, 0.8);
    color: #475569 !important;
    border: none !important;
}
button[role="tab"][aria-selected="true"] {
    background: linear-gradient(120deg, #1d4ed8, #06b6d4) !important;
    color: #ffffff !important;
    box-shadow: 0 10px 25px rgba(37, 99, 235, 0.45);
}

/* Metric cleanup */
.metric-row .stMetric {
    background: white;
    border-radius: 14px;
    padding: 0.7rem 0.8rem;
    box-shadow: 0 12px 25px rgba(148, 163, 184, 0.35);
}

/* Map radius tweak */
.stDataFrame, .stTable {
    border-radius: 12px;
    overflow: hidden;
}

/* Slider label */
.stSlider label {
    font-size: 0.85rem;
    color: #475569;
}

/* Expander */
.streamlit-expanderHeader {
    font-size:0.85rem;
}

/* Progress bar */
div[data-testid="stProgress"] > div > div {
    border-radius:999px;
}
</style>
"""

st.markdown(BASE_CSS, unsafe_allow_html=True)

# Allow optional override from .assets/custom.css if present
try:
    if os.path.exists(".assets/custom.css"):
        with open(".assets/custom.css") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except Exception:
    pass

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
with st.container():
    st.markdown(
        """
        <div class="app-header">
            <div class="app-header-left">
                <div class="app-logo">R2</div>
                <div>
                    <div style="font-size:1.25rem;font-weight:700;letter-spacing:0.01em;">
                        Road to Immunity – Monitoring & Evaluation
                    </div>
                    <div class="app-tagline">
                        End-to-end visibility on pediatric malaria vaccination in rural Nigeria.
                    </div>
                </div>
            </div>
            <div>
                <span class="app-badge">North-West Zone • R21 Rollout</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

tabs = st.tabs(["💊 Dose Tracking", "📱 Social Sentiment", "🚚 Delivery & Cold Chain"])

# =========================================================
# HELPER FUNCTIONS
# =========================================================

def compute_schedule(enroll_date: date, doses: int, interval_days: int = 28):
    """Return (next_due_date or None, status_str) for a child."""
    today = datetime.today().date()
    doses = int(doses)

    if doses >= 4:
        return None, "Complete"

    next_due = enroll_date + timedelta(days=int(doses * interval_days))
    status = "On schedule"
    if next_due < today - timedelta(days=7):
        status = "Overdue"
    return next_due, status


def init_child_registry(n_rows: int = 35):
    lgas = [
        "Kano – Kura LGA",
        "Kano – Bichi LGA",
        "Katsina – Kankia LGA",
        "Sokoto – Wurno LGA",
        "Zamfara – Tsafe LGA",
        "Kaduna – Giwa LGA",
    ]
    names_first = ["Aisha", "Sani", "Hauwa", "Grace", "Ahmed", "Zainab", "Emeka", "Fatima"]
    names_last_initial = ["B.", "D.", "I.", "K.", "M.", "S."]

    today = datetime.today().date()
    rows = []
    for i in range(1, n_rows + 1):
        doses = random.choice([1, 1, 2, 2, 3, 3, 4])  # slightly skewed towards 2–3 doses
        enroll_date = today - timedelta(days=int(random.randint(25, 380)))
        next_due, status = compute_schedule(enroll_date, doses)
        rows.append(
            {
                "Child ID": f"R2-NW-{1000 + i}",
                "Name": f"{random.choice(names_first)} {random.choice(names_last_initial)}",
                "LGA": random.choice(lgas),
                "Enrollment Date": enroll_date,
                "Doses Received": int(doses),
                "Next Dose Due": next_due,
                "Status": status,
            }
        )
    return pd.DataFrame(rows)


def init_dose_metrics():
    return {
        "enrolled": random.randint(780_000, 910_000),
        "fully": random.randint(360_000, 430_000),
        "on_track": random.randint(260_000, 340_000),
    }


# Initialise session state objects once
if "child_registry" not in st.session_state:
    st.session_state.child_registry = init_child_registry()

if "dose_metrics" not in st.session_state:
    st.session_state.dose_metrics = init_dose_metrics()

# =========================================================
# 1) DOSE TRACKING TAB
# =========================================================
with tabs[0]:
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="section-header">Dose tracking for children under 5</div>
            <div class="section-subtitle">
                Monitor R21 dose completion, follow up on children at risk of dropping out, and visualise progress over time.
            </div>
            """,
            unsafe_allow_html=True,
        )

        # --- program metrics ---
        metrics = st.session_state.dose_metrics
        enrolled = metrics["enrolled"]
        fully = metrics["fully"]
        on_track = metrics["on_track"]
        overdue = enrolled - fully - on_track
        completion_rate = fully / enrolled * 100
        overdue_rate = max(overdue, 0) / enrolled * 100

        m1, m2, m3, m4 = st.columns(4, gap="medium")
        with m1:
            st.metric("Children enrolled", f"{enrolled:,.0f}")
        with m2:
            st.metric("Fully immunised (4 doses)", f"{fully:,.0f}", f"{completion_rate:0.1f}%")
        with m3:
            st.metric("On-track children", f"{on_track:,.0f}")
        with m4:
            st.metric("Overdue / at-risk", f"{max(overdue,0):,.0f}", f"{overdue_rate:0.1f}%")

        st.markdown("</div>", unsafe_allow_html=True)

    # --- child-level panel + time series ---
    col_left, col_right = st.columns([1.1, 1.6], gap="large")

    with col_left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### Child-level view")

        reg_df = st.session_state.child_registry.copy()
        label_series = reg_df["Child ID"] + " – " + reg_df["Name"]
        selected_label = st.selectbox(
            "Select a child record",
            options=list(label_series),
        )

        # Get the row index
        idx = label_series[label_series == selected_label].index[0]
        row = reg_df.loc[idx]

        st.write(f"**LGA:** {row['LGA']}")
        st.write(f"**Enrollment date:** {row['Enrollment Date'].strftime('%d %b %Y')}")

        # Editable doses slider
        current_doses = int(row["Doses Received"])
        new_doses = st.slider(
            "Doses received",
            0,
            4,
            current_doses,
            key=f"dose_slider_{row['Child ID']}",
        )

        if st.button("💾 Save update", key=f"save_btn_{row['Child ID']}"):
            # Update in session_state registry
            ss_df = st.session_state.child_registry
            ss_idx = ss_df[ss_df["Child ID"] == row["Child ID"]].index[0]
            ss_df.at[ss_idx, "Doses Received"] = int(new_doses)
            next_due, status = compute_schedule(ss_df.at[ss_idx, "Enrollment Date"], int(new_doses))
            ss_df.at[ss_idx, "Next Dose Due"] = next_due
            ss_df.at[ss_idx, "Status"] = status
            st.session_state.child_registry = ss_df
            reg_df = ss_df.copy()
            row = reg_df.loc[ss_idx]
            st.success("Child record updated.")

        # Progress + status
        st.markdown("###### Dose completion progress")
        progress = int(row["Doses Received"]) / 4
        st.progress(progress)

        today = datetime.today().date()
        status = row["Status"]
        next_due = row["Next Dose Due"]

        if status == "Complete":
            st.success("This child has completed the 4-dose schedule. 🎉")
        else:
            if pd.notnull(next_due):
                overdue_days = (today - next_due).days
                if overdue_days > 0:
                    st.error(
                        f"Next dose was due on **{next_due.strftime('%d %b %Y')}** "
                        f"({overdue_days} days overdue). Flag for CHW follow-up."
                    )
                else:
                    st.info(
                        f"Next dose due on **{next_due.strftime('%d %b %Y')}** "
                        f"({-overdue_days} days remaining)."
                    )

        # Compact table for quick glance
        st.markdown("###### Selected record")
        st.table(
            reg_df.loc[[idx], ["Child ID", "Name", "LGA", "Enrollment Date", "Doses Received", "Next Dose Due", "Status"]]
        )

        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### Dose completion over time")

        # Generate a varied, slightly noisy cumulative curve
        months = pd.date_range(end=datetime.today(), periods=14, freq="M")
        base_start = random.randint(40_000, 70_000)
        base_end = metrics["fully"]
        values = np.linspace(base_start, base_end, len(months))
        noise = np.random.normal(0, base_end * 0.03, len(months))
        cumulative = np.maximum(values + noise, 0).astype(int)

        dose_curve = pd.DataFrame({"Month": months, "Fully immunised children": cumulative})

        curve_chart = (
            alt.Chart(dose_curve)
            .mark_area(opacity=0.8)
            .encode(
                x=alt.X("Month:T", title="Month"),
                y=alt.Y("Fully immunised children:Q"),
                tooltip=["Month:T", "Fully immunised children:Q"],
            )
        )
        st.altair_chart(curve_chart, use_container_width=True)

        # Distribution by status from registry (for variety)
        status_counts = (
            st.session_state.child_registry["Status"].value_counts().reset_index()
        )
        status_counts.columns = ["Status", "Children"]

        st.markdown("###### Sample registry status mix")
        bar_chart = (
            alt.Chart(status_counts)
            .mark_bar()
            .encode(
                x=alt.X("Status:N"),
                y=alt.Y("Children:Q"),
                tooltip=["Status", "Children"],
            )
        )
        st.altair_chart(bar_chart, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# 2) SOCIAL SENTIMENT TAB
# =========================================================
with tabs[1]:
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="section-header">Social sentiment on malaria vaccination</div>
            <div class="section-subtitle">
                Live-style scan of social platforms to understand how families are talking about the R21 vaccine and malaria prevention.
            </div>
            """,
            unsafe_allow_html=True,
        )

        default_terms = [
            "R21 vaccine nigeria",
            "malaria vaccine child",
            "#R2Immunity",
            "mosquito injection",
            "side effects malaria shot",
            "imam vaccination sermon",
            "traditional healer malaria",
        ]

        st.markdown("###### Keywords / hashtags monitored")
        pill_cols = st.columns(3)
        for i, term in enumerate(default_terms):
            with pill_cols[i % 3]:
                st.markdown(f'<span class="pill">{term}</span>', unsafe_allow_html=True)

        with st.expander("Adjust search terms"):
            term_text = st.text_area(
                "Terms to scan (comma separated)",
                ", ".join(default_terms),
            )
            search_terms = [t.strip() for t in term_text.split(",") if t.strip()]

        st.markdown("---")

        run_col, _ = st.columns([1, 3])
        with run_col:
            run_scan = st.button("🔍 Run social sentiment scan")

        status_placeholder = st.empty()
        progress_placeholder = st.empty()

        if run_scan:
            total = len(search_terms)
            progress = progress_placeholder.progress(0.0)

            for i, term in enumerate(search_terms, start=1):
                status_placeholder.info(
                    f"Scanning TikTok, Instagram, X, and Facebook for: **“{term}”** (Nigeria geotags + Hausa/Yoruba/English posts)…"
                )
                progress.progress(i / total)
                time.sleep(0.35)

            status_placeholder.success("Scan complete. Sentiment patterns updated.")
            time.sleep(0.15)

            # ----- Generate sentiment results -----
            platforms = ["TikTok", "Instagram", "X", "Facebook"]
            sentiments = ["Positive", "Neutral", "Negative"]

            rows = []
            for p in platforms:
                total_posts = random.randint(300, 1500)
                pos = random.uniform(0.35, 0.6)
                neg = random.uniform(0.12, 0.3)
                neu = max(0.0, 1 - pos - neg)
                counts = np.random.multinomial(total_posts, [pos, neu, neg])
                rows.append({"Platform": p, "Sentiment": "Positive", "Posts": counts[0]})
                rows.append({"Platform": p, "Sentiment": "Neutral", "Posts": counts[1]})
                rows.append({"Platform": p, "Sentiment": "Negative", "Posts": counts[2]})

            sentiment_df = pd.DataFrame(rows)
            summary = sentiment_df.groupby("Sentiment")["Posts"].sum().reset_index()
            summary["Share"] = summary["Posts"] / summary["Posts"].sum() * 100

            pos_share = summary.loc[summary["Sentiment"] == "Positive", "Share"].iloc[0]
            neu_share = summary.loc[summary["Sentiment"] == "Neutral", "Share"].iloc[0]
            neg_share = summary.loc[summary["Sentiment"] == "Negative", "Share"].iloc[0]

            a, b, c = st.columns(3)
            with a:
                st.metric("Positive sentiment", f"{pos_share:0.1f}%")
            with b:
                st.metric("Neutral sentiment", f"{neu_share:0.1f}%")
            with c:
                st.metric("Negative / stigma", f"{neg_share:0.1f}%")

            st.markdown("###### Sentiment by platform")
            plat_chart = (
                alt.Chart(sentiment_df)
                .mark_bar()
                .encode(
                    x=alt.X("Platform:N"),
                    y=alt.Y("Posts:Q", title="Number of vaccine-related posts"),
                    color="Sentiment:N",
                    tooltip=["Platform", "Sentiment", "Posts"],
                )
            )
            st.altair_chart(plat_chart, use_container_width=True)

            # ----- Regional sentiment -----
            st.markdown("###### Regional sentiment landscape")

            regions = ["North-West", "North-East", "North-Central", "South-West", "South-East", "South-South"]
            reg_rows = []
            for r in regions:
                base_total = random.randint(200, 900)
                pos = random.uniform(0.3, 0.65)
                neg = random.uniform(0.1, 0.35)
                neu = max(0.0, 1 - pos - neg)
                counts = np.random.multinomial(base_total, [pos, neu, neg])
                reg_rows.append({"Region": r, "Sentiment": "Positive", "Posts": counts[0]})
                reg_rows.append({"Region": r, "Sentiment": "Neutral", "Posts": counts[1]})
                reg_rows.append({"Region": r, "Sentiment": "Negative", "Posts": counts[2]})

            reg_df = pd.DataFrame(reg_rows)
            reg_summary = (
                reg_df.groupby(["Region", "Sentiment"])["Posts"].sum().reset_index()
            )

            region_chart = (
                alt.Chart(reg_summary)
                .mark_bar()
                .encode(
                    x="Region:N",
                    y="Posts:Q",
                    color="Sentiment:N",
                    tooltip=["Region", "Sentiment", "Posts"],
                )
            )
            st.altair_chart(region_chart, use_container_width=True)

            # ----- Time trend -----
            st.markdown("###### Sentiment trend over the last 8 weeks")
            weeks = pd.date_range(end=datetime.today(), periods=8, freq="W")
            trend_data = []
            base_pos = pos_share / 100
            base_neg = neg_share / 100
            for w in weeks:
                pos_t = min(max(base_pos + random.uniform(-0.06, 0.06), 0.15), 0.8)
                neg_t = min(max(base_neg + random.uniform(-0.04, 0.04), 0.05), 0.6)
                neu_t = max(0.0, 1 - pos_t - neg_t)
                trend_data.append(
                    {
                        "Week": w,
                        "Positive": pos_t * 100,
                        "Neutral": neu_t * 100,
                        "Negative": neg_t * 100,
                    }
                )
            trend_df = pd.DataFrame(trend_data).melt("Week", var_name="Sentiment", value_name="Share")

            trend_chart = (
                alt.Chart(trend_df)
                .mark_line(point=True)
                .encode(
                    x=alt.X("Week:T", title="Week"),
                    y=alt.Y("Share:Q", title="Share of posts (%)", scale=alt.Scale(domain=[0, 100])),
                    color="Sentiment:N",
                    tooltip=["Week:T", "Sentiment", "Share:Q"],
                )
            )
            st.altair_chart(trend_chart, use_container_width=True)

            # ----- Narrative takeaway -----
            dominant_overall = summary.loc[summary["Share"].idxmax(), "Sentiment"]

            # Region with highest positive & negative share
            reg_pos = reg_df[reg_df["Sentiment"] == "Positive"].copy()
            reg_neg = reg_df[reg_df["Sentiment"] == "Negative"].copy()
            reg_pos_share = reg_pos.groupby("Region")["Posts"].sum()
            reg_neg_share = reg_neg.groupby("Region")["Posts"].sum()
            top_pos_region = reg_pos_share.idxmax()
            top_neg_region = reg_neg_share.idxmax()

            plat_pos = sentiment_df[sentiment_df["Sentiment"] == "Positive"]
            plat_neg = sentiment_df[sentiment_df["Sentiment"] == "Negative"]
            pos_platform = plat_pos.groupby("Platform")["Posts"].sum().idxmax()
            neg_platform = plat_neg.groupby("Platform")["Posts"].sum().idxmax()

            st.markdown("##### Takeaways")
            st.markdown(
                f"- Overall sentiment is **{dominant_overall.lower()}**, with about **{pos_share:0.1f}% positive** "
                f"and **{neg_share:0.1f}% negative** vaccine-related posts."
            )
            st.markdown(
                f"- **{top_pos_region}** shows the strongest supportive conversations, especially on **{pos_platform}**, "
                "driven by posts about child protection and faith leader endorsements."
            )
            st.markdown(
                f"- Concerns and stigma cluster in **{top_neg_region}**, where **{neg_platform}** carries the highest share of "
                "negative narratives around side-effects and mistrust of health authorities."
            )

        else:
            st.info("Click **“Run social sentiment scan”** to stream through recent posts and generate the sentiment view.")

        st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# 3) DELIVERY & COLD CHAIN TAB
# =========================================================
with tabs[2]:
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="section-header">Delivery performance & cold-chain integrity</div>
            <div class="section-subtitle">
                Track refrigerated truck routes, hub performance, and on-time delivery of R21 doses across the North-West zone.
            </div>
            """,
            unsafe_allow_html=True,
        )

        hubs = {
            "Kano Hub": (12.0022, 8.5919),
            "Katsina Hub": (12.9894, 7.6010),
            "Sokoto Hub": (13.0059, 5.2476),
            "Zamfara Hub": (12.1781, 6.2360),
            "Kaduna Hub": (10.5105, 7.4165),
            "Kebbi Hub": (12.4554, 4.1999),
        }

        hub_names = list(hubs.keys())
        selected_hub = st.selectbox("Select a rural cold-chain hub", hub_names)

        # Simulate truck data near this hub
        hub_lat, hub_lon = hubs[selected_hub]
        num_trucks = 14
        truck_rows = []
        for i in range(num_trucks):
            lat_jitter = random.uniform(-0.6, 0.6)
            lon_jitter = random.uniform(-0.6, 0.6)
            temp = round(random.uniform(1.5, 7.5), 1)  # 2–8°C window-ish
            delay_min = random.randint(-10, 90)

            if delay_min > 60 or temp > 8 or temp < 1:
                status = "At risk"
            elif delay_min > 20:
                status = "Delayed"
            else:
                status = "On-time"

            truck_rows.append(
                {
                    "Truck ID": f"{selected_hub.split()[0][:2].upper()}-{i+1:03d}",
                    "lat": hub_lat + lat_jitter,
                    "lon": hub_lon + lon_jitter,
                    "Current temp (°C)": temp,
                    "Delay (minutes)": delay_min,
                    "Status": status,
                }
            )

        trucks_df = pd.DataFrame(truck_rows)

        col_map, col_metrics = st.columns([1.6, 1.1], gap="large")

        with col_map:
            st.markdown("###### Active deliveries")
            st.map(trucks_df[["lat", "lon"]])

        with col_metrics:
            on_time = (trucks_df["Status"] == "On-time").sum()
            delayed = (trucks_df["Status"] == "Delayed").sum()
            at_risk = (trucks_df["Status"] == "At risk").sum()
            total = len(trucks_df)

            m1, m2, m3 = st.columns(3)
            m1.metric("On-time", f"{on_time}/{total}")
            m2.metric("Delayed", f"{delayed}/{total}")
            m3.metric("At-risk", f"{at_risk}/{total}")

            reliability = (total - at_risk) / total if total > 0 else 0
            st.markdown("###### Cold-chain reliability")
            st.progress(reliability)

        st.markdown("---")

        st.markdown("###### Hub-level delivery completion")

        # Simulate completion % for all hubs
        hub_perf_rows = []
        for name in hub_names:
            planned = random.randint(80, 140)
            completed = random.randint(int(planned * 0.75), planned)
            completion_pct = completed / planned * 100
            hub_perf_rows.append(
                {"Hub": name, "Deliveries planned": planned, "Deliveries completed": completed, "Completion %": completion_pct}
            )

        hub_perf_df = pd.DataFrame(hub_perf_rows)

        perf_chart = (
            alt.Chart(hub_perf_df)
            .mark_bar()
            .encode(
                x=alt.X("Hub:N", title="Hub"),
                y=alt.Y("Completion %:Q", scale=alt.Scale(domain=[0, 110])),
                tooltip=["Hub", "Deliveries planned", "Deliveries completed", "Completion %"],
            )
        )
        st.altair_chart(perf_chart, use_container_width=True)

        st.markdown("###### Truck-level table")
        st.dataframe(
            trucks_df[["Truck ID", "Current temp (°C)", "Delay (minutes)", "Status"]],
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("</div>", unsafe_allow_html=True)

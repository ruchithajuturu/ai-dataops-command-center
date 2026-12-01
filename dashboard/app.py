
import os

import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
default_api = "".join(chr(i) for i in [104,116,116,112,58,47,47,108,111,99,97,108,104,111,115,116,58,56,48,48,48])

try:
    API = st.secrets.get(
        "API_BASE_URL",
        os.getenv("API_BASE_URL", default_api)
    )
except Exception:
    API = os.getenv("API_BASE_URL", default_api)

API = API.rstrip("/")

st.set_page_config(
    page_title="AI DataOps Command Center",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM DASHBOARD THEME
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 10% 0%, #25164b 0%, transparent 35%),
        linear-gradient(135deg, #090817 0%, #100d25 55%, #17102d 100%);
    color: #F4F0FF;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #17112f 0%, #0d0b1c 100%);
    border-right: 1px solid rgba(167, 139, 250, 0.18);
}

[data-testid="stSidebar"] * {
    color: #E9E3FF;
}

h1 {
    color: #FFFFFF !important;
    font-size: 2.1rem !important;
    font-weight: 750 !important;
    letter-spacing: -1px;
}

h2, h3, h4 {
    color: #E9DDFF !important;
    font-weight: 650 !important;
}

p, label, .stCaption {
    color: #AAA2C7 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        rgba(139, 92, 246, 0.20),
        rgba(49, 32, 88, 0.72),
        rgba(20, 15, 39, 0.95)
    );
    border: 1px solid rgba(167, 139, 250, 0.30);
    border-radius: 18px;
    padding: 22px 22px;
    box-shadow:
        0 8px 28px rgba(0, 0, 0, 0.25),
        inset 0 1px 0 rgba(255, 255, 255, 0.06);
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    border-color: rgba(192, 132, 252, 0.65);
    box-shadow:
        0 12px 32px rgba(139, 92, 246, 0.16),
        inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transform: translateY(-3px);
}

[data-testid="stMetricLabel"] {
    color: #C4B5FD !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 2.15rem !important;
    font-weight: 750 !important;
    letter-spacing: -0.8px;
}

[data-testid="stMetricLabel"] {
    color: #B9ADD9 !important;
    font-size: 0.9rem !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 2rem !important;
    font-weight: 750 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(167, 139, 250, 0.20);
    border-radius: 12px;
    overflow: hidden;
}

.stButton button {
    background: linear-gradient(90deg, #7C3AED, #A855F7);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 650;
    padding: 0.55rem 1.1rem;
}

.stButton button:hover {
    border: 1px solid #C4B5FD;
    color: white;
    background: linear-gradient(90deg, #6D28D9, #9333EA);
}

.stSelectbox, .stMultiSelect {
    background: transparent;
}

hr {
    border-color: rgba(167, 139, 250, 0.20);
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

.dashboard-subtitle {
    color: #A99FC6;
    font-size: 0.95rem;
    margin-top: -10px;
    margin-bottom: 25px;
}

.section-label {
    color: #C4B5FD;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.chart-heading {
    color: #F1EAFE;
    font-size: 1.05rem;
    font-weight: 650;
    margin-bottom: 5px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# API CONNECTION
# --------------------------------------------------

def api_get(path, params=None):
    try:
        response = requests.get(
            f"{API}{path}",
            params=params,
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as exc:
        st.error(
            f"Could not reach the API at {API}. "
            f"Start the FastAPI service first. Details: {exc}"
        )
        st.stop()


# --------------------------------------------------
# CHART DESIGN SYSTEM
# --------------------------------------------------

PURPLE = "#A78BFA"
VIOLET = "#8B5CF6"
PINK = "#EC4899"
BLUE = "#38BDF8"
CYAN = "#22D3EE"
GREEN = "#34D399"
ORANGE = "#F59E0B"
RED = "#FB7185"

CHART_COLORS = [
    VIOLET,
    PINK,
    BLUE,
    CYAN,
    GREEN,
    ORANGE,
    RED,
]

STATUS_COLORS = {
    "success": GREEN,
    "completed": GREEN,
    "failed": RED,
    "failure": RED,
    "running": BLUE,
    "pending": ORANGE,
    "warning": ORANGE,
    "critical": RED,
    "high": PINK,
    "medium": ORANGE,
    "low": GREEN,
}


def style_chart(fig, height=370):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", color="#D8D0F0", size=12),
        title=dict(
            font=dict(size=17, color="#F5F0FF"),
            x=0.03,
            xanchor="left"
        ),
        height=height,
        margin=dict(l=25, r=25, t=65, b=35),
        hoverlabel=dict(
            bgcolor="#21183D",
            bordercolor="#A78BFA",
            font=dict(color="#FFFFFF", size=13)
        ),
        legend=dict(
            font=dict(color="#D8D0F0"),
            bgcolor="rgba(0,0,0,0)"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        showline=True,
        linecolor="rgba(167,139,250,0.18)",
        tickfont=dict(color="#BDB2D8")
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(167,139,250,0.13)",
        zeroline=False,
        tickfont=dict(color="#BDB2D8")
    )

    return fig


def make_donut(data, names, values, title):

    if data.empty:
        return None

    color_map = {
        "success": "#A78BFA",
        "completed": "#A78BFA",
        "failed": "#EC4899",
        "failure": "#EC4899",
        "running": "#38BDF8",
        "pending": "#F59E0B",
        "critical": "#FB7185",
        "high": "#EC4899",
        "medium": "#F59E0B",
        "low": "#34D399"
    }

    colors = [
        color_map.get(
            str(value).lower(),
            CHART_COLORS[i % len(CHART_COLORS)]
        )
        for i, value in enumerate(data[names])
    ]

    fig = go.Figure(
        go.Pie(
            labels=data[names].astype(str),
            values=data[values],
            hole=0.72,
            sort=False,
            marker=dict(
                colors=colors,
                line=dict(color="#100D25", width=4)
            ),
            textinfo="percent",
            textposition="inside",
            textfont=dict(color="#FFFFFF", size=12),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Count: %{value}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )
    )

    total = int(data[values].sum())

    fig.update_layout(
        title=title,
        showlegend=True,
        annotations=[
            dict(
                text=(
                    f"<b>{total}</b><br>"
                    "<span style='font-size:11px'>TOTAL</span>"
                ),
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=23, color="#FFFFFF")
            )
        ]
    )

    return style_chart(fig, 370)


def make_bar(data, x, y, title):

    if data.empty:
        return None

    color_map = {
        "success": "#A78BFA",
        "completed": "#A78BFA",
        "failed": "#EC4899",
        "failure": "#EC4899",
        "running": "#38BDF8",
        "pending": "#F59E0B",
        "critical": "#FB7185",
        "high": "#EC4899",
        "medium": "#F59E0B",
        "low": "#34D399"
    }

    colors = [
        color_map.get(
            str(value).lower(),
            CHART_COLORS[i % len(CHART_COLORS)]
        )
        for i, value in enumerate(data[x])
    ]

    fig = go.Figure(
        go.Bar(
            x=data[x],
            y=data[y],
            marker=dict(
                color=colors,
                line=dict(color="rgba(255,255,255,0.15)", width=1),
                cornerradius=8
            ),
            text=data[y],
            textposition="outside",
            textfont=dict(color="#F5F0FF", size=13),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Count: %{y}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        title=title,
        showlegend=False,
        bargap=0.48
    )

    return style_chart(fig, 370)


def show_chart(fig):

    if fig is not None:
        st.plotly_chart(
            fig,
            use_container_width=True,
            theme=None
        )

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="section-label">DATA PLATFORM OBSERVABILITY</div>',
    unsafe_allow_html=True
)

st.title("🛰️ AI DataOps Command Center")

st.markdown(
    '<div class="dashboard-subtitle">'
    'Real-time pipeline monitoring · Operational intelligence · '
    'Incident investigation'
    '</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🛰️ DataOps")

    st.caption("COMMAND CENTER")

    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Overview",
            "Pipeline Monitor",
            "Incident Center",
            "AI Investigation"
        ]
    )

    st.divider()

    st.markdown("### SYSTEM")

    st.caption(f"API endpoint: {API}")

    if st.button("↻ Refresh dashboard", use_container_width=True):
        st.rerun()

    st.divider()

    st.caption("Environment: Synthetic Demo")
    st.caption("Platform: FastAPI + Streamlit")


# ==================================================
# PAGE 1: OVERVIEW
# ==================================================

if page == "Overview":

    metrics = api_get("/api/v1/metrics/overview")

    st.markdown(
        '<div class="section-label">EXECUTIVE OVERVIEW</div>',
        unsafe_allow_html=True
    )

    st.subheader("Platform performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total pipelines",
        metrics["total_pipelines"]
    )

    c2.metric(
        "Total pipeline runs",
        metrics["total_runs"]
    )

    c3.metric(
        "Success rate",
        f'{metrics["success_rate_percent"]}%'
    )

    c4.metric(
        "Active incidents",
        metrics["active_incidents"]
    )

    st.divider()

    pipelines = pd.DataFrame(
        api_get("/api/v1/pipelines")
    )

    incidents = pd.DataFrame(
        api_get("/api/v1/incidents")
    )

    left, right = st.columns([1.1, 1])

    with left:

        st.markdown(
            '<div class="chart-heading">Pipeline inventory</div>',
            unsafe_allow_html=True
        )

        st.caption("Registered data pipelines")

        if not pipelines.empty:

            st.dataframe(
                pipelines,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No pipelines available.")

    with right:

        st.markdown(
            '<div class="chart-heading">Incident severity distribution</div>',
            unsafe_allow_html=True
        )

        st.caption("Distribution of recorded incidents")

        if not incidents.empty and "severity" in incidents.columns:

            severity_counts = (
                incidents.groupby("severity")
                .size()
                .reset_index(name="count")
            )

            fig = make_donut(
                severity_counts,
                "severity",
                "count",
                "Incidents by severity"
            )

            show_chart(fig)

        else:
            st.info("No incident severity data available.")

    st.divider()

    st.markdown("### Recent incidents")

    if incidents.empty:

        st.success("No incidents found.")

    else:

        st.dataframe(
            incidents.head(12),
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# PAGE 2: PIPELINE MONITOR
# ==================================================

elif page == "Pipeline Monitor":

    st.markdown(
        '<div class="section-label">PIPELINE OBSERVABILITY</div>',
        unsafe_allow_html=True
    )

    st.subheader("Pipeline monitor")

    pipelines = pd.DataFrame(
        api_get("/api/v1/pipelines")
    )

    if pipelines.empty:

        st.info("No pipelines yet. Run scripts/generate_data.py.")

    else:

        selected = st.selectbox(
            "Select pipeline",
            pipelines["pipeline_id"].tolist(),
            format_func=lambda pid: pipelines.loc[
                pipelines.pipeline_id == pid,
                "name"
            ].iloc[0]
        )

        selected_pipeline = pipelines[
            pipelines["pipeline_id"] == selected
        ]

        st.markdown("### Selected pipeline")

        st.dataframe(
            selected_pipeline,
            use_container_width=True,
            hide_index=True
        )

        runs = pd.DataFrame(
            api_get(f"/api/v1/pipelines/{selected}/runs")
        )

        st.divider()

        st.markdown("### Run history")

        if not runs.empty:

            if "status" in runs.columns:

                counts = (
                    runs.groupby("status")
                    .size()
                    .reset_index(name="runs")
                )

                total = len(runs)
                successful = counts[
                    counts["status"].astype(str).str.lower().isin(
                        ["success", "completed"]
                    )
                ]["runs"].sum()

                failed = counts[
                    counts["status"].astype(str).str.lower().isin(
                        ["failed", "failure"]
                    )
                ]["runs"].sum()

                a, b, c = st.columns(3)

                a.metric("Total runs", total)
                b.metric("Successful runs", int(successful))
                c.metric("Failed runs", int(failed))

                left, right = st.columns(2)

                with left:
                    show_chart(
                        make_bar(
                            counts,
                            "status",
                            "runs",
                            "Runs by status"
                        )
                    )

                with right:
                    show_chart(
                        make_donut(
                            counts,
                            "status",
                            "runs",
                            "Run distribution"
                        )
                    )

            st.markdown("### Run details")

            st.dataframe(
                runs,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No runs for this pipeline.")


# ==================================================
# PAGE 3: INCIDENT CENTER
# ==================================================

elif page == "Incident Center":

    st.markdown(
        '<div class="section-label">OPERATIONAL INCIDENTS</div>',
        unsafe_allow_html=True
    )

    st.subheader("Incident center")

    incidents = pd.DataFrame(
        api_get("/api/v1/incidents")
    )

    if incidents.empty:

        st.success("No incidents found.")

    else:

        if "severity" in incidents.columns:

            severity_options = sorted(
                incidents["severity"].dropna().unique()
            )

            sev = st.multiselect(
                "Filter by severity",
                severity_options,
                default=severity_options
            )

            filtered = incidents[
                incidents["severity"].isin(sev)
            ]

            left, right = st.columns(2)

            with left:

                st.metric(
                    "Total incidents",
                    len(incidents)
                )

            with right:

                st.metric(
                    "Filtered incidents",
                    len(filtered)
                )

            st.divider()

            severity_counts = (
                filtered.groupby("severity")
                .size()
                .reset_index(name="count")
            )

            chart_col, detail_col = st.columns([1, 1.3])

            with chart_col:

                show_chart(
                    make_donut(
                        severity_counts,
                        "severity",
                        "count",
                        "Incident severity"
                    )
                )

            with detail_col:

                st.markdown("### Incident records")

                st.dataframe(
                    filtered,
                    use_container_width=True,
                    hide_index=True
                )

        else:

            filtered = incidents

            st.dataframe(
                filtered,
                use_container_width=True,
                hide_index=True
            )

        if not filtered.empty:

            st.divider()

            st.markdown("### Incident details")

            chosen = st.selectbox(
                "Select an incident",
                filtered["incident_id"].tolist()
            )

            detail = api_get(
                f"/api/v1/incidents/{chosen}"
            )

            st.json(detail)


# ==================================================
# PAGE 4: AI INVESTIGATION
# ==================================================

elif page == "AI Investigation":

    st.markdown(
        '<div class="section-label">INTELLIGENT INCIDENT ANALYSIS</div>',
        unsafe_allow_html=True
    )

    st.subheader("AI-assisted incident investigation")

    st.caption(
        "Run a rule-based investigation to identify likely causes, "
        "review evidence, and suggest next steps."
    )

    incidents = pd.DataFrame(
        api_get("/api/v1/incidents")
    )

    if incidents.empty:

        st.info("Generate demo incidents first.")

    else:

        chosen = st.selectbox(
            "Choose an incident",
            incidents["incident_id"].tolist()
        )

        st.divider()

        if st.button(
            "🔍 Investigate incident",
            type="primary"
        ):

            try:

                result = requests.post(
                    f"{API}/api/v1/incidents/{chosen}/investigate",
                    json={},
                    timeout=15
                )

                result.raise_for_status()

                report = result.json()

                st.markdown("### Investigation report")

                st.success(report["classification"])

                st.markdown("#### Likely cause")

                st.write(report["likely_cause"])

                st.divider()

                col1, col2 = st.columns(2)

                with col1:

                    st.markdown("#### Evidence")

                    for item in report["evidence"]:
                        st.write(f"• {item}")

                with col2:

                    st.markdown("#### Recommended next steps")

                    for item in report["recommendations"]:
                        st.write(f"• {item}")

                st.divider()

                st.markdown("#### Confidence")

                st.warning(report["confidence"])

                st.markdown("#### Automation status")

                st.info(report["automation_status"])

            except requests.RequestException as exc:

                st.error(
                    f"Investigation failed: {exc}"
                )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI DataOps Command Center | Portfolio project | "
    "Synthetic data only | Investigation findings require "
    "engineering review."
)

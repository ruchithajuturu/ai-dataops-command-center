import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

API = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")
st.set_page_config(page_title="AI DataOps Command Center", page_icon="🛰️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem;}
[data-testid="stMetric"] {background: rgba(120,120,120,.08); padding: 14px; border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

def api_get(path, params=None):
    try:
        response = requests.get(f"{API}{path}", params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the API at {API}. Start the FastAPI service first. Details: {exc}")
        st.stop()

st.title("🛰️ AI DataOps Command Center")
st.caption("Synthetic demo environment · Pipeline observability · Incident investigation")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Workspace", ["Overview", "Pipeline Monitor", "Incident Center", "AI Investigation"])
    st.divider()
    st.caption(f"API: {API}")
    if st.button("Refresh data"):
        st.rerun()

if page == "Overview":
    metrics = api_get("/api/v1/metrics/overview")
    st.subheader("Operational overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pipelines", metrics["total_pipelines"])
    c2.metric("Pipeline runs", metrics["total_runs"])
    c3.metric("Success rate", f'{metrics["success_rate_percent"]}%')
    c4.metric("Active incidents", metrics["active_incidents"])

    pipelines = pd.DataFrame(api_get("/api/v1/pipelines"))
    if not pipelines.empty:
        st.subheader("Pipeline inventory")
        st.dataframe(pipelines, use_container_width=True, hide_index=True)
    incidents = pd.DataFrame(api_get("/api/v1/incidents"))
    st.subheader("Recent incidents")
    if incidents.empty:
        st.success("No incidents found.")
    else:
        st.dataframe(incidents.head(12), use_container_width=True, hide_index=True)

elif page == "Pipeline Monitor":
    st.subheader("Pipeline monitor")
    pipelines = pd.DataFrame(api_get("/api/v1/pipelines"))
    if pipelines.empty:
        st.info("No pipelines yet. Run scripts/generate_data.py.")
    else:
        selected = st.selectbox("Select pipeline", pipelines["pipeline_id"].tolist(),
                                format_func=lambda pid: pipelines.loc[pipelines.pipeline_id == pid, "name"].iloc[0])
        st.dataframe(pipelines, use_container_width=True, hide_index=True)
        runs = pd.DataFrame(api_get(f"/api/v1/pipelines/{selected}/runs"))
        st.markdown("#### Run history")
        if not runs.empty:
            st.dataframe(runs, use_container_width=True, hide_index=True)
            counts = runs.groupby("status").size().reset_index(name="runs")
            st.plotly_chart(px.bar(counts, x="status", y="runs", title="Runs by status"), use_container_width=True)
        else:
            st.info("No runs for this pipeline.")

elif page == "Incident Center":
    st.subheader("Incident center")
    incidents = pd.DataFrame(api_get("/api/v1/incidents"))
    if incidents.empty:
        st.success("No incidents found.")
    else:
        sev = st.multiselect("Severity filter", sorted(incidents["severity"].unique()),
                             default=sorted(incidents["severity"].unique()))
        filtered = incidents[incidents["severity"].isin(sev)]
        st.dataframe(filtered, use_container_width=True, hide_index=True)
        if not filtered.empty:
            chosen = st.selectbox("Open incident", filtered["incident_id"].tolist())
            detail = api_get(f"/api/v1/incidents/{chosen}")
            st.json(detail)

elif page == "AI Investigation":
    st.subheader("AI-assisted incident investigation")
    incidents = pd.DataFrame(api_get("/api/v1/incidents"))
    if incidents.empty:
        st.info("Generate demo incidents first.")
    else:
        chosen = st.selectbox("Choose incident", incidents["incident_id"].tolist())
        if st.button("Investigate incident", type="primary"):
            try:
                result = requests.post(f"{API}/api/v1/incidents/{chosen}/investigate", json={}, timeout=15)
                result.raise_for_status()
                report = result.json()
                st.markdown(f"### {report['classification']}")
                st.write(report["likely_cause"])
                st.markdown("**Evidence**")
                for item in report["evidence"]:
                    st.write(f"- {item}")
                st.markdown("**Recommended next steps**")
                for item in report["recommendations"]:
                    st.write(f"- {item}")
                st.warning(report["confidence"])
                st.info(report["automation_status"])
            except requests.RequestException as exc:
                st.error(f"Investigation failed: {exc}")

st.divider()
st.caption("Portfolio starter · Synthetic data only · AI output must be reviewed by an engineer.")

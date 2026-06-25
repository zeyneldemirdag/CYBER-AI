from pathlib import Path

import pandas as pd
import streamlit as st

from dashboard_data import SOC_SOURCE_NAMES, build_dashboard_summary, discover_soc_sources, load_soc_source


st.set_page_config(page_title="Cyber TGNN AI SOC Dashboard", layout="wide")

st.title("Cyber TGNN AI - SOC Analyst Dashboard")
st.caption("Read-only demo dashboard for risk-scored, MITRE-enriched cybersecurity alerts")
st.warning(
    "This dashboard does not confirm attacks and does not execute response actions. "
    "Outputs are model-assisted triage signals for analyst review."
)

sources = discover_soc_sources()
source_names = [source["source_name"] for source in sources] or SOC_SOURCE_NAMES

with st.sidebar:
    selected_source = st.selectbox("SOC source", source_names)
    risk_filter = st.selectbox("Risk level", ["all", "low", "medium", "high", "critical"])
    min_risk = st.slider("Minimum risk score", 0, 100, 0)
    show_normal = st.checkbox("Show normal alerts", value=True)

summary = build_dashboard_summary()
source = load_soc_source(selected_source)
alerts = source["mitre_enriched_alerts"] or source["prediction_output"]
alerts_df = pd.DataFrame(alerts)
prediction_summary = source["prediction_summary"]
mitre_summary = source["mitre_summary"]
quality_report = source["quality_report"]

filtered_df = alerts_df.copy()
if not filtered_df.empty:
    if risk_filter != "all" and "risk_level" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["risk_level"] == risk_filter]
    if "risk_score" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["risk_score"] >= min_risk]
    if not show_normal and "predicted_label" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["predicted_label"] != "normal"]

metric_cols = st.columns(5)
metric_cols[0].metric("Total alerts", int(prediction_summary.get("total_predictions", len(alerts_df))))
metric_cols[1].metric("Predicted attacks", int(prediction_summary.get("predicted_attack_count", 0)))
metric_cols[2].metric("Average risk", prediction_summary.get("average_risk_score", 0))
metric_cols[3].metric("Mapped MITRE alerts", int(mitre_summary.get("mapped_alerts", 0)))
metric_cols[4].metric("Quality score", quality_report.get("quality_score_0_100", 0))

st.subheader("Risk Distribution")
risk_counts = prediction_summary.get("risk_level_counts", {})
st.bar_chart(pd.DataFrame({"risk_level": list(risk_counts), "count": list(risk_counts.values())}).set_index("risk_level"))

st.subheader("Alerts")
table_columns = [
    "alert_id",
    "source_log_id",
    "predicted_label",
    "risk_score",
    "risk_level",
    "confidence_score",
    "attack_type",
    "mitre_technique_id",
    "mitre_technique_name",
]
available_columns = [column for column in table_columns if column in filtered_df.columns]
st.dataframe(filtered_df[available_columns] if available_columns else filtered_df, use_container_width=True)

if not filtered_df.empty and "alert_id" in filtered_df.columns:
    st.subheader("Selected Alert Details")
    selected_alert_id = st.selectbox("Alert", filtered_df["alert_id"].tolist())
    selected_alert = filtered_df[filtered_df["alert_id"] == selected_alert_id].iloc[0].to_dict()
    st.write("Explanation:", selected_alert.get("explanation", ""))
    st.json(
        {
            "top_reason_features": selected_alert.get("top_reason_features", []),
            "mitre": {
                "tactic": selected_alert.get("mitre_tactic"),
                "technique_id": selected_alert.get("mitre_technique_id"),
                "technique_name": selected_alert.get("mitre_technique_name"),
                "mapping_confidence": selected_alert.get("mitre_mapping_confidence"),
            },
            "recommended_actions": selected_alert.get("recommended_actions", []),
            "investigation_steps": selected_alert.get("investigation_steps", []),
            "containment_suggestions": selected_alert.get("containment_suggestions", []),
            "evidence_to_collect": selected_alert.get("evidence_to_collect", []),
            "analyst_note": selected_alert.get("analyst_note", ""),
        }
    )

st.subheader("MITRE Summary")
st.write("Technique counts", mitre_summary.get("technique_counts", {}))
st.write("Tactic counts", mitre_summary.get("tactic_counts", {}))
st.write("Average mapping confidence", mitre_summary.get("average_mitre_mapping_confidence", 0))

st.subheader("SOC Quality Report")
st.json(
    {
        "quality_score_0_100": quality_report.get("quality_score_0_100", 0),
        "attack_type_available_count": quality_report.get("attack_type_available_count", 0),
        "event_type_available_count": quality_report.get("event_type_available_count", 0),
        "signal_keywords_available_count": quality_report.get("signal_keywords_available_count", 0),
        "explanation_available_count": quality_report.get("explanation_available_count", 0),
        "mitre_mapped_count": quality_report.get("mitre_mapped_count", 0),
    }
)

st.subheader("Graph Visualization")
graph_image = Path("reports/cicids_entity_expanded_graph.png") if "cicids" in selected_source else Path("reports/sample_entity_expanded_graph.png")
if graph_image.exists():
    st.image(str(graph_image), caption=graph_image.name, use_container_width=True)
else:
    st.info("Graph visualization image is not available for this source.")

with st.expander("Global Dashboard Summary"):
    st.json(summary)

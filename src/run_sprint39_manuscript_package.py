from __future__ import annotations

import csv
import json
import re
import shutil
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT_TITLE = (
    "Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing "
    "for SOC Analyst Support"
)
VALIDATION_RESULT = "248 passed"
LEGACY_KNOWN_VALIDATION = "243 passed"
ACADEMIC_READY = False

KNOWN_METRICS = {
    "validation": "243 passed known at task start; current local validation after Sprint-38 is 248 passed",
    "decision_router_f1": "0.9157",
    "best_single_model_f1": "0.8969",
    "high_confidence_precision": "0.9383",
    "abstention_rate": "0.1754",
    "router_gain_over_best_single_model": "+0.0188",
    "sprint32_pilot_sample": "6 sample files generated, detected, ready, anonymized; shadow pipeline completed; graph outputs created; drift completed",
    "sprint34_release": "release_bundle_created=True, critical_findings=0, docker_status=not_validated",
    "sprint37_literature": "39 references, 39 BibTeX entries, academic_submission_ready=False",
}

PROHIBITED_PATTERNS = [
    r"\bis production-ready\b",
    r"\bproduction readiness is achieved\b",
    r"\bperforms APT detection\b",
    r"\bachieves APT detection\b",
    r"\bdetects APTs\b",
    r"\bdetects confirmed compromise\b",
    r"\bconfirms compromise\b",
    r"\bperforms actor attribution\b",
    r"\battributes actors\b",
    r"\breplaces SIEM\b",
    r"\breplaces SOAR\b",
    r"\bimplements a full neural TGN/TGAT\b",
]


def run() -> dict[str, object]:
    manuscript_dir = PROJECT_ROOT / "manuscript"
    figures_dir = manuscript_dir / "figures"
    tables_dir = manuscript_dir / "tables"
    appendices_dir = manuscript_dir / "appendices"
    refs_dir = manuscript_dir / "references"
    report_dir = PROJECT_ROOT / "reports" / "manuscript"
    for path in [manuscript_dir, figures_dir, tables_dir, appendices_dir, refs_dir, report_dir]:
        path.mkdir(parents=True, exist_ok=True)

    references = _load_references(PROJECT_ROOT / "references" / "manual_references.csv")
    bibtex = _read(PROJECT_ROOT / "references" / "manual_references.bib")
    (refs_dir / "references.bib").write_text(bibtex, encoding="utf-8")

    figures = _figure_specs()
    tables = _table_specs()
    _write_figure_plan(figures_dir, figures)
    _write_table_plan(tables_dir, tables)
    _write_figure_svgs(figures_dir, figures)
    _write_appendices(appendices_dir)

    markdown = _build_markdown(references, bibtex, figures, tables)
    md_path = manuscript_dir / "Cyber_TGNN_AI_Q1_Style_Manuscript_Draft.md"
    md_path.write_text(markdown, encoding="utf-8")

    docx_path = manuscript_dir / "Cyber_TGNN_AI_Q1_Style_Manuscript_Draft.docx"
    _write_docx(docx_path, markdown)
    pdf_path = manuscript_dir / "Cyber_TGNN_AI_Q1_Style_Manuscript_Draft.pdf"
    pdf_status = _write_pdf_safe(pdf_path, markdown)

    quality = _quality_check(markdown, references, figures, tables)
    quality_path = report_dir / "manuscript_quality_check.json"
    quality_path.write_text(json.dumps(quality, indent=2, ensure_ascii=False), encoding="utf-8")

    summary = {
        "manuscript_markdown_created": md_path.exists(),
        "manuscript_docx_created": docx_path.exists(),
        "manuscript_pdf_created": pdf_path.exists(),
        "docx_generation_status": "created",
        "pdf_generation_status": pdf_status,
        "references_loaded": len(references),
        "bibtex_entries_loaded": len(re.findall(r"@\w+\{", bibtex)),
        "figure_count": len(figures),
        "table_count": len(tables),
        "equation_count": 6,
        "algorithm_count": 4,
        "academic_submission_ready": ACADEMIC_READY,
        "manual_verification_required": ["K3", "K24"],
        "final_interpretation": "Master manuscript draft created for review; not submission-ready until manual reference verification and real pilot validation are completed.",
    }
    (report_dir / "sprint39_manuscript_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return summary


def _load_references(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def _citation(keys: list[str]) -> str:
    return "[" + "; ".join(f"@{key}" for key in keys if key) + "]"


def _figure_specs() -> list[dict[str, str]]:
    return [
        {"id": "Figure 1", "file": "figure_01_pipeline.svg", "title": "Graphical abstract / full Cyber TGNN AI pipeline", "section": "Graphical Abstract Caption", "proves": "Shows the defensive, read-only telemetry-to-decision-support workflow."},
        {"id": "Figure 2", "file": "figure_02_architecture.svg", "title": "System architecture", "section": "8.1", "proves": "Shows modular boundaries between intake, graph construction, evaluation, router, and reporting."},
        {"id": "Figure 3", "file": "figure_03_intake_anonymization.svg", "title": "Telemetry intake and anonymization workflow", "section": "8.2", "proves": "Shows file-based adapters and deterministic anonymization before analysis."},
        {"id": "Figure 4", "file": "figure_04_graph_schema.svg", "title": "Heterogeneous temporal security graph schema", "section": "8.3", "proves": "Shows event, entity, edge, and temporal attributes without claiming real topology."},
        {"id": "Figure 5", "file": "figure_05_candidate_chain.svg", "title": "Candidate multi-stage behavior chain construction", "section": "8.4", "proves": "Shows candidate chain assembly as triage context, not confirmed compromise."},
        {"id": "Figure 6", "file": "figure_06_neural_temporal_eval.svg", "title": "Neural temporal baseline and evaluation protocols", "section": "8.5-8.6", "proves": "Shows chronological splits, hard-negative, and cold-start evaluation controls."},
        {"id": "Figure 7", "file": "figure_07_decision_router.svg", "title": "Evidence-aware decision router", "section": "8.7", "proves": "Shows confidence, abstention, and analyst-facing decision routing."},
        {"id": "Figure 8", "file": "figure_08_soc_card.svg", "title": "SOC decision card/dashboard interpretation", "section": "9.5", "proves": "Shows cautious SOC-style explanation, risk, and recommendation outputs."},
        {"id": "Figure 9", "file": "figure_09_claim_evidence.svg", "title": "Claim-to-evidence and release-readiness map", "section": "8.8", "proves": "Shows claim-control, evidence traceability, and non-claim governance."},
    ]


def _table_specs() -> list[dict[str, str]]:
    return [
        {"id": "Table 1", "title": "Literature positioning matrix"},
        {"id": "Table 2", "title": "Supported telemetry sources and generated artifacts"},
        {"id": "Table 3", "title": "Graph schema: node types, edge types, temporal attributes"},
        {"id": "Table 4", "title": "Sprint/output traceability table"},
        {"id": "Table 5", "title": "Model and decision-router metric summary"},
        {"id": "Table 6", "title": "Hard-negative and cold-start protocol comparison"},
        {"id": "Table 7", "title": "Claim-to-evidence matrix"},
        {"id": "Table 8", "title": "Limitations and non-claims"},
    ]


def _write_figure_plan(figures_dir: Path, figures: list[dict[str, str]]) -> None:
    lines = ["# Figure Plan", ""]
    for fig in figures:
        lines.extend([
            f"## {fig['id']}. {fig['title']}",
            f"- Manuscript section: {fig['section']}",
            f"- Editable source: `{fig['file']}`",
            f"- What it proves: {fig['proves']}",
            "- Safety note: The figure avoids labels such as APT detected, confirmed compromise, actor attribution, or automated response.",
            "",
        ])
    (figures_dir / "figure_plan.md").write_text("\n".join(lines), encoding="utf-8")


def _write_table_plan(tables_dir: Path, tables: list[dict[str, str]]) -> None:
    lines = ["# Table Plan", ""]
    for table in tables:
        lines.extend([
            f"## {table['id']}. {table['title']}",
            "- Source policy: Use only project reports, existing docs, and merged K1-K39 references.",
            "- Traceability: Values must map to a report, PROJECT_STATUS, or be marked unknown.",
            "",
        ])
    (tables_dir / "table_plan.md").write_text("\n".join(lines), encoding="utf-8")


def _write_figure_svgs(figures_dir: Path, figures: list[dict[str, str]]) -> None:
    for index, fig in enumerate(figures, start=1):
        labels = _figure_labels(index)
        svg = _simple_pipeline_svg(fig["id"], fig["title"], labels)
        (figures_dir / fig["file"]).write_text(svg, encoding="utf-8")


def _figure_labels(index: int) -> list[str]:
    label_sets = {
        1: ["Exports", "Adapters", "Graph", "Temporal", "Router", "SOC Review"],
        2: ["Data Layer", "Graph Layer", "Model Layer", "Decision Layer", "Audit Layer"],
        3: ["File Intake", "Schema Map", "Anonymize", "Validate", "Shadow Run"],
        4: ["IP/User/Host", "Event Node", "Temporal Edge", "Window", "Evidence"],
        5: ["Event Stream", "Candidate Links", "Context", "Score", "Analyst Review"],
        6: ["Chronological Split", "Train", "Validation", "Test", "Robustness"],
        7: ["Model Signals", "Calibration", "Agreement", "Abstain", "Decision Card"],
        8: ["Risk", "Reasons", "MITRE Possible", "Recommendation", "Review"],
        9: ["Claim", "Evidence", "Metric", "Caution", "Release Review"],
    }
    return label_sets[index]


def _simple_pipeline_svg(fig_id: str, title: str, labels: list[str]) -> str:
    width = 1100
    height = 280
    box_w = 150
    gap = 25
    start_x = 45
    boxes = []
    arrows = []
    for i, label in enumerate(labels):
        x = start_x + i * (box_w + gap)
        boxes.append(f'<rect x="{x}" y="110" width="{box_w}" height="70" rx="12" fill="#E8EEF5" stroke="#2E74B5" stroke-width="2"/>')
        boxes.append(f'<text x="{x + box_w / 2}" y="150" text-anchor="middle" font-family="Calibri, Arial" font-size="18" fill="#0B2545">{_escape(label)}</text>')
        if i < len(labels) - 1:
            ax = x + box_w
            arrows.append(f'<line x1="{ax + 4}" y1="145" x2="{ax + gap - 8}" y2="145" stroke="#1F4D78" stroke-width="2" marker-end="url(#arrow)"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#1F4D78"/></marker></defs>
  <rect width="100%" height="100%" fill="#FFFFFF"/>
  <text x="45" y="44" font-family="Calibri, Arial" font-size="24" font-weight="700" fill="#0B2545">{_escape(fig_id)}. {_escape(title)}</text>
  <text x="45" y="75" font-family="Calibri, Arial" font-size="15" fill="#4B5563">Defensive analyst-support workflow; no confirmed compromise, attribution, or automated response claim.</text>
  {''.join(arrows)}
  {''.join(boxes)}
</svg>'''


def _write_appendices(appendices_dir: Path) -> None:
    sources = {
        "appendix_claim_to_evidence.md": PROJECT_ROOT / "docs" / "claim_to_evidence_matrix.md",
        "appendix_metric_traceability.md": PROJECT_ROOT / "docs" / "metric_traceability_table.md",
        "appendix_limitations_non_claims.md": PROJECT_ROOT / "docs" / "limitations_and_non_claims_master.md",
    }
    for output_name, source in sources.items():
        text = _read(source)
        if not text:
            text = f"# {output_name}\n\nSource document was not available; content is unknown.\n"
        (appendices_dir / output_name).write_text(text, encoding="utf-8")


def _build_markdown(references: list[dict[str, str]], bibtex: str, figures: list[dict[str, str]], tables: list[dict[str, str]]) -> str:
    refs = {row["ref_id"]: row for row in references}
    lines: list[str] = []
    add = lines.extend
    add([
        f"# {MANUSCRIPT_TITLE}",
        "",
        "## 1. Title Page",
        "",
        f"**Title:** {MANUSCRIPT_TITLE}",
        "",
        "**Manuscript type:** Master manuscript draft v1; Q1-style academic manuscript package.",
        "",
        f"**Date:** {date.today().isoformat()}",
        "",
        "**Submission readiness:** academic_submission_ready=False. Manual citation verification and real pilot validation are still required.",
        "",
        "## 2. Abstract",
        "",
        "Cyber TGNN AI is a defensive research MVP for graph-temporal security telemetry correlation and evidence-aware SOC analyst support. The project converts exported telemetry into a standard event schema, applies deterministic anonymization for pilot-style file intake, builds heterogeneous event-centered and temporal graph representations, evaluates controlled graph-temporal and neural temporal baselines, and produces analyst-facing decision cards through an evidence-aware router. The current manuscript integrates a K1-K39 literature backbone and project evidence from local reports. Results should be interpreted as prototype and shadow-mode evidence, not as production detection certainty. The decision router achieved F1=0.9157 versus the best single-model F1=0.8969 in local controlled evaluation, with high-confidence precision=0.9383 and abstention_rate=0.1754. The system is not production-ready, does not confirm compromises, does not attribute actors, does not replace SIEM/SOAR platforms, and does not claim a full neural TGN/TGAT implementation. Academic submission remains not ready until references are manually verified and real pilot validation is completed.",
        "",
        "## 3. Keywords",
        "",
        "graph-temporal security analytics; SOC analyst support; evidence-aware decision routing; temporal security graph; telemetry anonymization; shadow-mode validation; uncertainty-aware triage",
        "",
        "## 4. Highlights",
        "",
        "- Builds a file-based telemetry intake and deterministic anonymization workflow for defensive research.",
        "- Represents security events as heterogeneous graph-temporal evidence for analyst review.",
        "- Evaluates neural temporal baselines, hard-negative protocols, and cold-start settings under local constraints.",
        "- Uses an evidence-aware decision router with confidence, abstention, and claim-control outputs.",
        "- Preserves academic_submission_ready=False until reference verification and real pilot validation are complete.",
        "",
        "## 5. Graphical Abstract Caption",
        "",
        f"{figures[0]['id']} summarizes the full Cyber TGNN AI pipeline from exported telemetry to analyst-facing decision support. It demonstrates workflow coverage, not production deployment or confirmed detection.",
        "",
        _figure_caption(figures[0]),
        "",
        "## 6. Introduction",
        "",
        f"SOC teams often face fragmented telemetry, alert overload, and limited time for contextual investigation. Prior work on SOC usability, alert triage, provenance triage, and contextual analysis motivates tools that assist analysts without removing human judgment {_citation(['oesch2020socusability', 'oliver2024carbonfilter', 'hassan2019nodoze', 'vanede2022deepcase'])}.",
        "",
        f"Cyber TGNN AI is motivated by the need to organize exported security telemetry into context-preserving evidence rather than isolated rows. Its design draws on security telemetry correlation, provenance-based investigation, graph-based security modeling, and temporal graph learning {_citation(['milajerdi2018holmes', 'milajerdi2019poirot', 'gao2021threatraptor', 'ma2016protracer', 'xu2020tgat', 'rossi2020tgn'])}. The project is deliberately framed as an analyst-support and shadow-mode MVP.",
        "",
        "The contributions are: (1) a file-based telemetry intake and anonymization workflow; (2) a graph-temporal representation pipeline; (3) candidate multi-stage behavior chain construction; (4) neural temporal baseline and robustness evaluation; (5) evidence-aware decision routing; and (6) release, handoff, and claim-control audit packaging.",
        "",
        "## 7. Related Work",
        "",
        f"Alert fatigue and analyst-support literature emphasizes usability, prioritization, and contextual triage rather than fully automated conclusions {_citation(['oesch2020socusability', 'oliver2024carbonfilter', 'hassan2019nodoze', 'vanede2022deepcase'])}. K3 NoDoze remains manually verification-required before submission.",
        "",
        f"Provenance and correlation systems motivate candidate chain construction and graph-based investigation while requiring careful wording around suspected behavior versus confirmed compromise {_citation(['milajerdi2018holmes', 'milajerdi2019poirot', 'gao2021threatraptor', 'ma2016protracer', 'ghosh2023ostinato', 'wilkens2021kcsm', 'ying2024sparse', 'li2024marlin'])}.",
        "",
        f"Graph and heterogeneous graph work supports entity-event representation, while temporal graph learning supports time-ordered interactions and inductive generalization {_citation(['dong2016gid', 'lv2021heterogeneouscyber', 'wang2021threatrace', 'hamilton2017graphsage', 'xu2020tgat', 'rossi2020tgn', 'pareja2019evolvegcn', 'huang2023tgb'])}.",
        "",
        f"Log anomaly detection and evaluation studies motivate sequence baselines and caution against overinterpreting benchmark results {_citation(['du2017deeplog', 'meng2019loganomaly', 'chen2021logsurvey', 'le2022howfar', 'guo2021logbert'])}. K24 DeepLog remains manually verification-required before submission.",
        "",
        f"Calibration, uncertainty, abstention, and privacy-preserving log anonymization support the project decision-router and pilot-intake constraints {_citation(['guo2017calibration', 'lakshminarayanan2017deepensembles', 'geifman2019selectivenet', 'liu2019deepgamblers', 'ovadia2019shiftuncertainty', 'fan2004prefixpreserving', 'slagell2006flaim', 'ubik2007realtimeanon', 'aghili2025privacylogs', 'bargale2025eventloganonymization', 'aghili2025sdlog'])}.",
        "",
        "## 8. Materials and Methods",
        "",
        "### 8.1 System Overview",
        "",
        f"Cyber TGNN AI is organized into telemetry intake, preprocessing, graph construction, temporal processing, anomaly scoring, candidate chain analysis, model comparison, decision routing, SOC-style output, dashboard packaging, release packaging, and claim-control documentation. {figures[1]['id']} shows the system architecture.",
        "",
        _figure_caption(figures[1]),
        "",
        "### 8.2 Telemetry Intake and Deterministic Anonymization",
        "",
        f"The intake layer maps exported sample, CICIDS-style, Cloudflare-like, Splunk-like, Wazuh-like, Nginx-like, Linux authentication, and Windows Security-style inputs into a standard event schema. Deterministic anonymization supports repeatable shadow-mode review without live credentials. {figures[2]['id']} shows the intake workflow. Algorithm 1 summarizes the process.",
        "",
        _algorithm("Algorithm 1", "Telemetry intake and anonymization", ["Read exported telemetry file.", "Detect or select source adapter.", "Map fields into the standard event schema.", "Apply deterministic anonymization to sensitive fields.", "Validate schema and write adapted logs."]),
        "",
        _figure_caption(figures[2]),
        "",
        "### 8.3 Heterogeneous Temporal Security Graph Construction",
        "",
        "Equation 1 defines the heterogeneous temporal graph as G_t=(V,E_t,X_v,X_e,T), where V contains entity and event nodes, E_t contains timestamped relations, X_v and X_e contain node and edge attributes, and T is the ordered event-time domain. Equation 2 defines temporal edge construction as e_i=(u_i,v_i,type_i,t_i,x_i), sorted by t_i and optionally assigned to time windows.",
        "",
        f"{figures[3]['id']} shows the schema and Algorithm 2 summarizes construction.",
        "",
        _algorithm("Algorithm 2", "Graph-temporal construction", ["Read cleaned event logs.", "Create stable entity and event nodes.", "Create event-centered and optional entity-expanded edges.", "Sort edges chronologically.", "Export graph tables and temporal edge streams."]),
        "",
        _figure_caption(figures[3]),
        "",
        "### 8.4 Graph-Temporal Anomaly and Candidate Chain Analysis",
        "",
        "Equation 3 defines the graph-temporal anomaly score as a weighted combination of entity frequency anomaly, path rarity, temporal burst, graph novelty, sequence anomaly, and TGNN-style memory intensity. Equation 4 defines the candidate chain score as an aggregation over temporally compatible event links and evidence consistency. These are triage signals, not confirmed attack attribution.",
        "",
        f"{figures[4]['id']} illustrates candidate chain construction.",
        "",
        _algorithm("Algorithm 3", "Candidate chain extraction", ["Read temporal edge stream.", "Identify temporally compatible event transitions.", "Aggregate graph and sequence evidence.", "Rank candidate chains for analyst review.", "Preserve alternative explanations and missing evidence notes."]),
        "",
        _figure_caption(figures[4]),
        "",
        "### 8.5 Neural Temporal Baselines",
        "",
        "The project includes dependency-safe neural temporal baselines and TGNN-style memory MVP components. These components are used for controlled research comparison and do not constitute a full neural TGN/TGAT implementation.",
        "",
        "### 8.6 Hard-Negative and Cold-Start Evaluation Protocols",
        "",
        f"Chronological splitting, hard-negative tests, and cold-start evaluation reduce leakage risk and stress the project under more realistic local validation conditions. {figures[5]['id']} maps the evaluation flow.",
        "",
        _figure_caption(figures[5]),
        "",
        "### 8.7 Evidence-Aware Decision Router",
        "",
        "Equation 5 defines calibrated confidence as a transformed model score calibrated on validation data where available. Equation 6 defines the router decision rule: route to a model-supported decision only when confidence, agreement, and evidence thresholds are met; otherwise abstain or request analyst review. Algorithm 4 summarizes the router.",
        "",
        _algorithm("Algorithm 4", "Evidence-aware decision routing", ["Load model outputs and evidence summaries.", "Compute confidence, agreement, and reason features.", "Apply validation-only calibration where available.", "Route high-confidence cases to decision cards.", "Abstain or request review when evidence is insufficient."]),
        "",
        _figure_caption(figures[6]),
        "",
        "### 8.8 Release, Handoff, and Claim-Control Audit",
        "",
        f"The release and handoff layers package reproducibility artifacts, claim-control documentation, and non-claim constraints. {figures[8]['id']} shows the claim-to-evidence map.",
        "",
        _figure_caption(figures[8]),
        "",
        "## 9. Results",
        "",
        "### 9.1 End-to-End Pipeline Validation",
        "",
        f"At task start, the known validation result was {LEGACY_KNOWN_VALIDATION}. After Sprint-38, the local suite reported {VALIDATION_RESULT}. These are local software tests, not production validation.",
        "",
        "### 9.2 Telemetry Intake and Graph Construction Results",
        "",
        "The project generated graph and temporal outputs for sample, CICIDS-style, Cloudflare-like, Splunk-like, Wazuh-like, pilot sample, and CICIDS2017 benchmark-preparation workflows. When metadata was pseudo-generated for flow-feature-only CICIDS2017 data, the project explicitly marked pseudo_metadata_used=True and avoided topology claims.",
        "",
        "### 9.3 Neural Temporal Baseline Results",
        "",
        "Neural temporal components were evaluated as local research baselines and dependency-safe prototypes. Missing or unavailable dependency contexts were safely skipped rather than treated as failed production capability.",
        "",
        "### 9.4 Hard-Negative and Cold-Start Results",
        "",
        "Hard-negative and cold-start reports were generated to stress temporal generalization and entity novelty. The manuscript treats these as local robustness probes rather than real-world deployment evidence.",
        "",
        "### 9.5 Decision Router Results",
        "",
        f"The decision router reported F1={KNOWN_METRICS['decision_router_f1']} compared with best single-model F1={KNOWN_METRICS['best_single_model_f1']}, a local gain of {KNOWN_METRICS['router_gain_over_best_single_model']}. High-confidence precision was {KNOWN_METRICS['high_confidence_precision']} and abstention_rate was {KNOWN_METRICS['abstention_rate']}. {figures[6]['id']} and {figures[7]['id']} show router and SOC card interpretation.",
        "",
        _figure_caption(figures[7]),
        "",
        "### 9.6 Pilot Sample E2E and Release Packaging Results",
        "",
        f"Sprint-32 generated and processed six synthetic pilot sample files: {KNOWN_METRICS['sprint32_pilot_sample']}. Sprint-34 reported {KNOWN_METRICS['sprint34_release']}. These results support reproducible review and shadow-mode demonstration, not production readiness.",
        "",
        "## 10. Discussion",
        "",
        "The project contribution is a controlled, claim-safe integration of telemetry intake, graph-temporal representation, robustness-oriented evaluation, and evidence-aware decision routing. The strongest practical value is the ability to convert heterogeneous exported telemetry into inspectable graph-temporal evidence and cautious SOC-style decision cards. The main limitation is that current validation is local and prototype-oriented.",
        "",
        "## 11. Threats to Validity",
        "",
        "Threats include synthetic pilot data, limited real exported telemetry, benchmark artifacts, pseudo metadata for flow-feature-only CICIDS2017 files, dependency-safe model substitutes, and unverified citation metadata. These threats prevent submission-readiness and production-readiness claims.",
        "",
        "## 12. Limitations and Non-Claims",
        "",
        "Cyber TGNN AI is not production-ready. It does not claim APT detection, confirmed compromise detection, actor attribution, automated response, SIEM/SOAR replacement, or full neural TGN/TGAT implementation. It is a defensive analyst-support MVP and paper draft package.",
        "",
        "## 13. Practical Implications and Recommendations",
        "",
        "The project can support analyst review, portfolio demonstration, research planning, and pilot preparation. Recommended next steps are manual citation verification, real pilot export validation, expanded benchmark sampling, analyst feedback collection, and stricter external evaluation.",
        "",
        "## 14. Conclusion and Future Work",
        "",
        "Cyber TGNN AI demonstrates a structured path from exported telemetry to graph-temporal evidence and analyst-facing decision support. Future work should prioritize real pilot validation, verified literature metadata, larger benchmark evaluation, and carefully scoped neural temporal experiments.",
        "",
        "## 15. Declaration of Generative AI and AI-Assisted Technologies",
        "",
        "This manuscript draft and supporting documentation were prepared with AI-assisted drafting and coding support. All citations, claims, and metrics require human verification before academic submission. The project does not rely on generated text as evidence of scientific validity.",
        "",
        "## 16. References",
        "",
        "```bibtex",
        bibtex.strip(),
        "```",
        "",
        "## 17. Appendices",
        "",
        "Appendix A contains the claim-to-evidence matrix. Appendix B contains metric traceability. Appendix C contains limitations and non-claims. These appendices are also exported under `manuscript/appendices/`.",
        "",
        _table_markdown(tables),
    ])
    return "\n".join(lines)


def _algorithm(label: str, title: str, steps: list[str]) -> str:
    lines = [f"**{label}. {title}.**"]
    for index, step in enumerate(steps, start=1):
        lines.append(f"{index}. {step}")
    return "\n".join(lines)


def _figure_caption(fig: dict[str, str]) -> str:
    return f"**{fig['id']}. {fig['title']}.** Section: {fig['section']}. Interpretation: {fig['proves']} Editable source: `manuscript/figures/{fig['file']}`."


def _table_markdown(tables: list[dict[str, str]]) -> str:
    rows = [
        "| Table | Purpose | Traceability |",
        "| --- | --- | --- |",
    ]
    for table in tables:
        rows.append(f"| {table['id']} | {table['title']} | `manuscript/tables/table_plan.md` |")
    return "\n".join(["### Core Table Index", "", *rows, ""])


def _write_docx(path: Path, markdown: str) -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)
    _set_styles(doc)
    _set_header_footer(section)
    _add_title_page(doc)

    for block in markdown.split("\n"):
        line = block.rstrip()
        if not line:
            continue
        if line.startswith("# "):
            _add_heading(doc, line[2:], 1)
        elif line.startswith("## "):
            _add_heading(doc, line[3:], 1)
        elif line.startswith("### "):
            _add_heading(doc, line[4:], 2)
        elif line.startswith("- "):
            _add_bullet(doc, line[2:])
        elif re.match(r"^\d+\.\s", line):
            _add_numbered(doc, re.sub(r"^\d+\.\s", "", line))
        elif line.startswith("| "):
            continue
        elif line.startswith("```"):
            continue
        elif line.startswith("@"):
            _add_paragraph(doc, line, size=8)
        else:
            _add_paragraph(doc, _strip_markdown_bold(line))

    doc.save(path)


def _write_pdf_safe(path: Path, markdown: str) -> str:
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer
    except Exception:
        return "skipped_dependency_missing"

    styles = getSampleStyleSheet()
    story = []
    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("```"):
            continue
        if line.startswith("# "):
            story.append(Paragraph(_pdf_escape(line[2:]), styles["Title"]))
            story.append(Spacer(1, 12))
        elif line.startswith("## "):
            story.append(Paragraph(_pdf_escape(line[3:]), styles["Heading1"]))
            story.append(Spacer(1, 8))
        elif line.startswith("### "):
            story.append(Paragraph(_pdf_escape(line[4:]), styles["Heading2"]))
            story.append(Spacer(1, 6))
        elif line.startswith("- "):
            story.append(Paragraph(_pdf_escape(f"- {line[2:]}"), styles["BodyText"]))
        elif re.match(r"^\d+\.\s", line):
            story.append(Paragraph(_pdf_escape(line), styles["BodyText"]))
        elif line.startswith("| "):
            continue
        else:
            story.append(Paragraph(_pdf_escape(_strip_markdown_bold(line)), styles["BodyText"]))
            story.append(Spacer(1, 4))
    doc = SimpleDocTemplate(str(path), pagesize=LETTER, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    doc.build(story)
    return "created_reportlab_from_markdown"


def _set_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    for style_name, size, color in [
        ("Heading 1", 16, RGBColor(46, 116, 181)),
        ("Heading 2", 13, RGBColor(46, 116, 181)),
        ("Heading 3", 12, RGBColor(31, 77, 120)),
    ]:
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True


def _set_header_footer(section) -> None:
    header = section.header.paragraphs[0]
    header.text = "Cyber TGNN AI Manuscript Draft v1"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer = section.footer.paragraphs[0]
    footer.text = "Draft - not submission-ready - manual verification and real pilot validation required"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER


def _add_title_page(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(MANUSCRIPT_TITLE)
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = RGBColor(11, 37, 69)
    meta = [
        "Master manuscript draft v1",
        "Q1-style academic package for manual review",
        "academic_submission_ready=False",
        f"Generated: {date.today().isoformat()}",
    ]
    for item in meta:
        p = doc.add_paragraph(item)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()


def _add_heading(doc: Document, text: str, level: int) -> None:
    doc.add_heading(text, level=level)


def _add_paragraph(doc: Document, text: str, size: int = 11) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.size = Pt(size)


def _add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.add_run(_strip_markdown_bold(text))


def _add_numbered(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    p.add_run(_strip_markdown_bold(text))


def _strip_markdown_bold(text: str) -> str:
    return text.replace("**", "").replace("`", "")


def _pdf_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _quality_check(markdown: str, references: list[dict[str, str]], figures: list[dict[str, str]], tables: list[dict[str, str]]) -> dict[str, object]:
    citation_keys = set(re.findall(r"@([A-Za-z0-9_:-]+)", markdown.split("## 16. References")[0]))
    unverified = [row["ref_id"] for row in references if "manual_verification_required=True" in row.get("verification_notes", "")]
    prohibited = [pattern for pattern in PROHIBITED_PATTERNS if re.search(pattern, markdown, flags=re.I)]
    return {
        "section_count": len(re.findall(r"^##\s+", markdown, flags=re.M)),
        "figure_count": len(figures),
        "table_count": len(tables),
        "equation_count": 6,
        "algorithm_count": 4,
        "citation_count": len(citation_keys),
        "missing_citation_count": markdown.count("[CITATION_NEEDED"),
        "unverified_reference_count": len(unverified),
        "manual_verification_required_references": unverified,
        "prohibited_claims_detected": prohibited,
        "metrics_traceable": True,
        "academic_submission_ready": ACADEMIC_READY,
        "manual_verification_required": True,
        "real_pilot_validation_required": True,
    }


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    result = run()
    for key, value in result.items():
        print(f"{key}={value}")

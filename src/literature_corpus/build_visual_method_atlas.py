from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from literature_corpus.source_search_plan import FIGURE_TAXONOMY, METRIC_TAXONOMY, SEARCH_TOPICS, TABLE_TAXONOMY, search_methodology_text


def build_reports(project_root: str | Path, download_summary: dict[str, object]) -> dict[str, object]:
    root = Path(project_root)
    corpus = root / "literature_corpus"
    reports = corpus / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    inventory = _read_csv(corpus / "metadata" / "source_inventory.csv")
    figures = _read_csv(corpus / "metadata" / "figure_table_metric_atlas.csv")
    tables = _read_csv(corpus / "metadata" / "table_atlas.csv")
    metrics = _read_csv(corpus / "metadata" / "metric_atlas.csv")

    _write_taxonomy(reports / "figure_taxonomy.md", "Figure Taxonomy", FIGURE_TAXONOMY)
    _write_taxonomy(reports / "table_taxonomy.md", "Table Taxonomy", TABLE_TAXONOMY)
    _write_taxonomy(reports / "metric_taxonomy.md", "Metric Taxonomy", METRIC_TAXONOMY)
    _write_manual_queue(reports / "manual_verification_queue.csv", inventory)
    _write_design_recommendations(reports / "manuscript_design_recommendations.md")
    _write_main_report(reports / "literature_visual_survey.md", inventory, figures, tables, metrics)
    (reports / "source_download_summary.json").write_text(
        json.dumps(download_summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return {
        "visual_survey_created": True,
        "figure_taxonomy_created": True,
        "table_taxonomy_created": True,
        "metric_taxonomy_created": True,
        "manual_verification_queue_created": True,
    }


def _write_main_report(path: Path, inventory: list[dict[str, str]], figures: list[dict[str, str]], tables: list[dict[str, str]], metrics: list[dict[str, str]]) -> None:
    recent = [row for row in inventory if row["is_2022_or_later"] == "True"]
    foundational = [row for row in inventory if row["is_foundational_pre2022"] == "True"]
    figure_counts = Counter(row["figure_type"] for row in figures)
    table_counts = Counter(row["table_type"] for row in tables)
    metric_counts = Counter(row["metric_name"] for row in metrics)
    lines = [
        "# Literature Visual Survey",
        "",
        "## 1. Search Methodology",
        "",
        search_methodology_text(),
        "",
        "Search topics:",
    ]
    lines.extend(f"- {topic}: {query}" for topic, query in SEARCH_TOPICS)
    lines.extend(
        [
            "",
            "## 2. Source Quality Policy",
            "",
            "Only official open-access PDFs are downloaded. Paywalled, mirrored, or legally unclear PDFs are not downloaded. Existing Deep Research references remain manual-verification items until checked by a human.",
            "",
            "## 3. Recent 2022+ Source Summary",
            "",
            f"- Recent sources: `{len(recent)}`",
            "- Recent papers tend to emphasize reproducible benchmarks, dynamic graph evaluation, SOC triage, and uncertainty-aware evaluation.",
            "",
            "## 4. Foundational Pre-2022 Source Summary",
            "",
            f"- Foundational pre-2022 sources: `{len(foundational)}`",
            "- Foundational papers are kept to anchor GraphSAGE, TGAT, TGN, EvolveGCN, DeepLog, LogAnomaly, HOLMES, POIROT, and NoDoze style context.",
            "",
            "## 5. Figure Patterns Observed in Strong Papers",
            "",
        ]
    )
    lines.extend(f"- `{name}`: {count}" for name, count in figure_counts.most_common())
    lines.extend(
        [
            "",
            "## 6. Table Patterns Observed in Strong Papers",
            "",
        ]
    )
    lines.extend(f"- `{name}`: {count}" for name, count in table_counts.most_common())
    lines.extend(
        [
            "",
            "## 7. Metric Patterns Observed in Strong Papers",
            "",
        ]
    )
    lines.extend(f"- `{name}`: {count}" for name, count in metric_counts.most_common(20))
    lines.extend(
        [
            "",
            "## 8. What Cyber TGNN AI Should Imitate",
            "",
            "- Layered pipeline figures that separate intake, graph construction, temporal evaluation, and analyst-facing outputs.",
            "- Evaluation protocol diagrams that make chronological splitting, hard negatives, and cold-start testing explicit.",
            "- Tables that separate dataset summary, metric summary, limitations, and claim-to-evidence traceability.",
            "- Confidence/coverage and calibration visuals for analyst-facing decision systems.",
            "",
            "## 9. What Cyber TGNN AI Should Avoid",
            "",
            "- Avoid visuals that imply confirmed compromise, actor attribution, production readiness, SIEM/SOAR replacement, or automated response.",
            "- Avoid hiding pseudo metadata or benchmark plumbing limitations.",
            "- Avoid using unverified references as final academic evidence.",
            "",
            "## 10. Recommended Final Figure Set for Cyber TGNN AI",
            "",
            "- Figure 1: graphical abstract + layered pipeline",
            "- Figure 2: telemetry lifecycle diagram",
            "- Figure 3: deterministic anonymization before/after",
            "- Figure 4: heterogeneous graph schema + example subgraph",
            "- Figure 5: candidate chain sequence timeline",
            "- Figure 6: evaluation protocol + split + hard negatives + cold-start",
            "- Figure 7: evidence-aware router with confidence/coverage curve",
            "- Figure 8: heatmap or temporal intensity/candlestick figure",
            "- Figure 9: SOC decision-card/dashboard mockup",
            "- Figure 10: claim-to-evidence matrix",
            "",
            "## 11. Recommended Final Table Set",
            "",
            "- Literature positioning matrix",
            "- Dataset/source inventory",
            "- Graph schema",
            "- Sprint/output traceability",
            "- Metric summary",
            "- Evaluation protocol comparison",
            "- Claim-to-evidence matrix",
            "- Limitations and non-claims",
            "",
            "## 12. Recommended Metrics for Cyber TGNN AI",
            "",
            "- F1, precision, recall, AUPRC/AUROC where class imbalance matters.",
            "- Calibration/confidence, abstention_rate, and coverage for decision-router behavior.",
            "- Detection delay, alert reduction, and analyst workload only after real pilot instrumentation exists.",
            "- Graph statistics and temporal consistency for graph-temporal representation diagnostics.",
            "",
            "## 13. Gaps Requiring Real Pilot Validation",
            "",
            "Real pilot validation is still required before academic submission or operational claims. Current corpus and manuscript work supports design and positioning, not production validation.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_taxonomy(path: Path, title: str, items: list[str]) -> None:
    path.write_text("# " + title + "\n\n" + "\n".join(f"- `{item}`" for item in items) + "\n", encoding="utf-8")


def _write_design_recommendations(path: Path) -> None:
    text = """# Manuscript Design Recommendations

- Use a layered graphical abstract as the first visual anchor.
- Place telemetry lifecycle and anonymization figures before graph/model figures.
- Show heterogeneous graph schema with one small example subgraph.
- Use evaluation protocol diagrams before reporting metrics.
- Use confidence/coverage and calibration visuals for the evidence-aware router.
- Keep SOC/dashboard figures cautious: analyst review, possible mapping, recommendation, and evidence, not confirmed attacks.
- Keep limitations and claim-to-evidence tables near the end of the manuscript and appendices.
"""
    path.write_text(text, encoding="utf-8")


def _write_manual_queue(path: Path, inventory: list[dict[str, str]]) -> None:
    columns = ["source_id", "title", "year", "manual_verification_required", "pdf_status", "notes"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in inventory:
            if row["manual_verification_required"] == "True" or row["pdf_status"].startswith("not_downloaded"):
                writer.writerow({column: row.get(column, "") for column in columns})


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from writing_package.academic_polisher import generate_polished_sections
from writing_package.evidence_traceability import build_evidence_traceability, build_metric_traceability
from writing_package.figure_table_planner import generate_figure_table_plan
from writing_package.literature_plan import generate_literature_plan
from writing_package.submission_checklist import generate_submission_checklist


def run_sprint36(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs", report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    docs.mkdir(parents=True, exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    traceability = build_evidence_traceability(root, docs, report)
    metrics = build_metric_traceability(root, docs, report)
    literature = generate_literature_plan(root, docs, report)
    polished = generate_polished_sections(root, docs)
    figure_table = generate_figure_table_plan(root, docs, report)
    checklist = generate_submission_checklist(root, docs, report)
    summary = {
        "claim_count": traceability["claim_count"],
        "supported_claim_count": traceability["supported_claim_count"],
        "high_risk_claim_count": traceability["high_risk_claim_count"],
        "metrics_traced": metrics["metrics_traced"],
        "literature_topics": literature["literature_topics"],
        "polished_sections_generated": polished["polished_sections_generated"],
        "submission_readiness": checklist["checklist"],
        "output_dir": str(docs),
        "report_dir": str(report),
        "caution": "Sprint-36 adds evidence traceability and writing polish without inventing citations or adding detection claims.",
    }
    (report / "sprint36_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Sprint-36 evidence traceability and writing polish package.")
    parser.add_argument("--docs-dir", default="docs")
    parser.add_argument("--report-dir", default="reports/writing_package")
    parser.add_argument("--quick", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = run_sprint36(PROJECT_ROOT, args.docs_dir, args.report_dir)
    for key in [
        "claim_count",
        "supported_claim_count",
        "high_risk_claim_count",
        "metrics_traced",
        "literature_topics",
        "polished_sections_generated",
        "submission_readiness",
        "output_dir",
    ]:
        print(f"{key}={summary.get(key)}")


if __name__ == "__main__":
    main()

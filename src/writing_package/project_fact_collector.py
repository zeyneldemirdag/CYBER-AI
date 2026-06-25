from __future__ import annotations

import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def collect_project_facts(project_root: str | Path = PROJECT_ROOT, report_dir: str | Path = "reports/writing_package") -> dict[str, object]:
    root = Path(project_root)
    report = root / report_dir if not Path(report_dir).is_absolute() else Path(report_dir)
    report.mkdir(parents=True, exist_ok=True)
    status_text = _read(root / "PROJECT_STATUS.md")
    facts = {
        "validation_count": _last_passed_count(status_text),
        "completed_sprints": _completed_sprints(status_text),
        "core_modules": _existing_dirs(root, ["src/dataset_adapters", "src/gnn", "src/soc", "src/anomaly", "src/decision_layer", "src/pilot_intake", "src/handoff", "src/release_audit"]),
        "datasets_supported": ["sample_logs", "CICIDS-style", "CICIDS2017 prepared/stratified", "Cloudflare firewall export", "Splunk CSV export", "Wazuh JSON alerts", "Nginx access", "Linux auth", "Windows Security"],
        "graph_outputs": _path_status(root, ["data/graph", "data/graph/cicids", "data/graph/cicids2017_stratified", "data/pilot/graph/sample_pack"]),
        "anomaly_outputs": _path_status(root, ["reports/anomaly_cloudflare", "reports/anomaly_sample", "reports/anomaly_cicids"]),
        "correlation_outputs": _path_status(root, ["reports/lab_correlation"]),
        "candidate_chain_outputs": _path_status(root, ["reports/apt_like_correlation"]),
        "neural_baseline_outputs": _path_status(root, ["reports/neural_temporal_baseline", "reports/neural_temporal_ablation"]),
        "decision_router_metrics": _load_json(root / "reports/decision_router/router_summary.json"),
        "dashboard_outputs": _path_status(root, ["web_demo/decision_router.html", "reports/dashboard_bundle", "web_demo/demo_data/decision_router"]),
        "pilot_intake_outputs": _load_json(root / "reports/pilot_sample_e2e/sample_pilot_e2e_summary.json"),
        "release_packaging_outputs": _load_json(root / "reports/release_packaging/sprint34_summary.json"),
        "release_candidate_outputs": _load_json(root / "reports/release_candidate/release_candidate_audit_summary.json"),
        "caution_statements": _caution_samples(status_text),
        "limitations": _limitations(root),
    }
    missing = _missing_facts(facts)
    payload = {"facts": facts, "missing_facts": missing, "caution": "Facts are collected from local project artifacts. Unknown values are not fabricated."}
    (report / "project_facts.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    (report / "missing_facts.json").write_text(json.dumps({"missing_facts": missing}, indent=2), encoding="utf-8")
    (report / "project_facts_summary.md").write_text(_summary_md(facts, missing), encoding="utf-8")
    return payload


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def _last_passed_count(text: str) -> int | str:
    matches = re.findall(r"(\d+)\s+passed", text)
    return int(matches[-1]) if matches else "unknown"


def _completed_sprints(text: str) -> list[str] | str:
    sprints = sorted(set(re.findall(r"Sprint-(\d+[A-Z]?)", text)), key=lambda item: (int(re.match(r"\d+", item).group()), item))
    return [f"Sprint-{item}" for item in sprints] if sprints else "unknown"


def _existing_dirs(root: Path, paths: list[str]) -> list[str]:
    return [path for path in paths if (root / path).exists()]


def _path_status(root: Path, paths: list[str]) -> dict[str, bool]:
    return {path: (root / path).exists() for path in paths}


def _load_json(path: Path) -> dict[str, object] | str:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return "unknown"


def _caution_samples(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if "does not claim" in line.lower() or "not production" in line.lower() or "not claim" in line.lower()]
    return lines[-10:] if lines else ["unknown"]


def _limitations(root: Path) -> dict[str, bool]:
    return _path_status(
        root,
        [
            "docs/limitations_and_future_work.md",
            "docs/limitations_and_non_claims_master.md",
            "reports/release_candidate/limitations.json",
            "reports/release_packaging/limitations.json",
        ],
    )


def _missing_facts(facts: dict[str, object]) -> list[str]:
    missing = []
    for key, value in facts.items():
        if value == "unknown":
            missing.append(key)
        if isinstance(value, dict) and any(item == "unknown" for item in value.values()):
            missing.append(key)
    return sorted(set(missing))


def _summary_md(facts: dict[str, object], missing: list[str]) -> str:
    return f"""# Project Facts Summary

- validation_count: `{facts.get('validation_count')}`
- completed_sprints_count: `{len(facts.get('completed_sprints', [])) if isinstance(facts.get('completed_sprints'), list) else 'unknown'}`
- core_modules: `{len(facts.get('core_modules', []))}`
- datasets_supported: `{len(facts.get('datasets_supported', []))}`
- missing_facts: `{missing}`

Facts are collected from existing project outputs. Unknown values are marked as unknown instead of being fabricated.
"""


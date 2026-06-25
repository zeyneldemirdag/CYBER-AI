from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_polished_sections(project_root: str | Path = PROJECT_ROOT, docs_dir: str | Path = "docs") -> dict[str, object]:
    root = Path(project_root)
    docs = root / docs_dir if not Path(docs_dir).is_absolute() else Path(docs_dir)
    docs.mkdir(parents=True, exist_ok=True)
    sections = {
        "polished_methodology_section_en.md": _methodology(),
        "polished_results_section_en.md": _results(),
        "polished_discussion_section_en.md": _discussion(),
    }
    for name, text in sections.items():
        (docs / name).write_text(text, encoding="utf-8")
    return {"polished_sections_generated": len(sections), "files": list(sections)}


def _methodology() -> str:
    return """# Polished Methodology Section

Cyber TGNN AI follows a staged defensive telemetry workflow. First, exported telemetry files are ingested through source-specific adapters. Supported formats include sample CSV logs, CICIDS-style flow exports, Cloudflare-like firewall events, Splunk-style CSV exports, Wazuh-like alert JSON, Nginx access logs, Linux authentication logs, and Windows Security-style events. The adapter layer maps each source into a standard event schema while preserving explicit source and limitation notes.

The intake workflow includes deterministic anonymization for sensitive fields before pilot review. This step is designed for shadow-mode validation and does not require live credentials or API access. After anonymization, preprocessing normalizes timestamps, event types, actions, users, hosts, and duplicate rows.

The graph construction stage converts events into entity and event nodes and creates edge tables. Temporal edge construction adds time windows so event order and local timing can be analyzed. Additional Sprint modules add entity-expanded graph variants, graph summaries, GNN-ready exports, static graph feature datasets, TGNN-style memory features, and graph-temporal anomaly triage.

The project also includes multi-source correlation and APT-like candidate behavior sequence analysis. These components produce candidate chains only; they do not confirm attacks, compromise, campaigns, or actor identity. Neural temporal baselines and ablation experiments are included as controlled prototype studies, not as a complete TGN/TGAT claim.

Finally, evidence-aware decision routing compares available model signals, uncertainty, and abstention behavior, then produces SOC decision cards. Dashboard, handoff, release audit, claim-control, and writing-package modules make the MVP reviewable and traceable.

[CITATION_NEEDED: telemetry graph construction and temporal graph learning methods]
"""


def _results() -> str:
    return """# Polished Results Section

The project has grown into a tested MVP with local validation reaching 233 passed tests after Sprint-35. This validation count reflects implementation and regression tests across preprocessing, adapters, graph construction, temporal processing, machine-learning baselines, neural readiness, anomaly triage, decision routing, dashboard packaging, pilot intake, release packaging, and writing-package generation. It should not be interpreted as production validation.

The evidence-aware decision router improved over the best single model in local controlled reports. Sprint-28 reports router_f1=0.9157, best_single_model_f1=0.8969, router_gain_over_best_single_f1=0.0188, high_confidence_precision=0.9383, and abstention_rate=0.1754. These results support the value of routing and uncertainty exposure within the tested environment.

Temporal memory results were mixed and conditional across the project. Static embeddings remained strong in several controlled settings, while temporal memory and cold-start experiments helped reveal when identity memorization, unseen entities, or evaluation protocol design influence results. This is useful for research diagnosis rather than a claim of temporal model superiority.

Pilot sample E2E validation completed with six synthetic source files generated, detected, and anonymized. Shadow-mode processing completed and graph outputs were created. Release packaging also completed with a portable release bundle and repository hygiene status of pass_with_warnings, where the warning relates to a local archive excluded from release by policy.

[CITATION_NEEDED: benchmark limitations in intrusion detection and SOC decision support evaluation]
"""


def _discussion() -> str:
    return """# Polished Discussion Section

The results suggest that evidence-aware routing can be useful when model families behave differently across evaluation protocols. Static embedding methods can remain strong when identity and structural patterns are stable, while temporal memory may provide conditional value when event order, cold-start behavior, or time-local patterns matter. This is why the project emphasizes protocol comparison and decision routing rather than a single winning model narrative.

Synthetic and lab benchmarks were useful for controlled engineering progress, but they limit external validity. CICIDS-derived outputs may include pseudo metadata, and the pilot sample pack is synthetic. Real pilot export validation, analyst feedback, false-positive review, and broader dataset coverage are necessary before stronger claims can be made.

The decision router is useful because it exposes agreement, disagreement, confidence, and abstention instead of forcing every event into a single confident label. This aligns with analyst-support framing and helps keep uncertainty visible.

The project does not claim production readiness, APT detection, confirmed compromise, actor attribution, complete TGN/TGAT implementation, SIEM/SOAR replacement, or automated response. These non-claims are part of the project design and release audit process.

[CITATION_NEEDED: human-in-the-loop security analytics and uncertainty calibration]
"""


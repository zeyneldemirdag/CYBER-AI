from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from ad_traffic import build_click_chains, prepare_click_events, score_click_events, summarize_click_quality


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def build_lab_sample() -> pd.DataFrame:
    base = pd.Timestamp("2026-06-21T08:00:00Z")
    rows: list[dict[str, object]] = []

    def add(
        offset_seconds: int,
        click_id: str,
        source_ip: str,
        session_id: str,
        device_id: str,
        conversion: bool,
        challenge: str,
        scenario: str,
        user_agent: str = "Mozilla/5.0",
        path: str = "/",
    ) -> None:
        rows.append(
            {
                "timestamp": base + pd.Timedelta(seconds=offset_seconds),
                "click_id": click_id,
                "campaign_id": "taxi-search-elazig",
                "source_ip": source_ip,
                "session_id": session_id,
                "device_id": device_id,
                "request_path": path,
                "conversion": conversion,
                "challenge_outcome": challenge,
                "country": "TR",
                "asn": "as-lab",
                "user_agent": user_agent,
                "referrer": "https://www.google.com/",
                "lab_scenario": scenario,
            }
        )

    for index in range(18):
        add(
            offset_seconds=index * 180,
            click_id=f"gclid-legit-{index:02d}",
            source_ip=f"198.51.100.{index + 1}",
            session_id=f"session-legit-{index:02d}",
            device_id=f"device-legit-{index:02d}",
            conversion=index % 3 == 0,
            challenge="passed" if index % 4 == 0 else "not_requested",
            scenario="routine_customer",
            path="/iletisim/" if index % 3 == 0 else "/",
        )

    for index in range(12):
        add(
            offset_seconds=4000 + index * 12,
            click_id=f"gclid-burst-{index:02d}",
            source_ip="203.0.113.40",
            session_id="session-burst",
            device_id="device-burst",
            conversion=False,
            challenge="failed" if index >= 7 else "not_requested",
            scenario="repeated_source_burst",
            user_agent="Mozilla/5.0 HeadlessChrome",
        )

    for index in range(10):
        add(
            offset_seconds=5000 + index * 15,
            click_id=f"gclid-rotate-{index:02d}",
            source_ip=f"192.0.2.{index + 10}",
            session_id=f"session-rotate-{index % 2}",
            device_id="device-rotating-ip",
            conversion=False,
            challenge="failed" if index >= 6 else "not_requested",
            scenario="rotating_ip_device",
        )

    for index in range(6):
        add(
            offset_seconds=6000 + index * 20,
            click_id="gclid-reused-token",
            source_ip=f"198.18.0.{index + 1}",
            session_id=f"session-reuse-{index}",
            device_id=f"device-reuse-{index}",
            conversion=False,
            challenge="not_requested",
            scenario="reused_click_identifier",
        )
    return pd.DataFrame(rows).sort_values("timestamp", kind="stable").reset_index(drop=True)


def assess_cloudflare_attribution_readiness(path: Path | None) -> dict[str, object]:
    expected = ["click_id", "campaign_id", "session_id", "device_id", "conversion", "challenge_outcome"]
    if path is None or not path.exists():
        return {
            "status": "source_not_available",
            "source_path": str(path) if path else "not_provided",
            "missing_fields": expected,
            "ready_for_ad_attribution": False,
        }
    frame = pd.read_csv(path)
    availability = {
        "click_id": "click_id" in frame.columns or (
            "ad_click_id_hash" in frame.columns and frame["ad_click_id_hash"].fillna("unknown").ne("unknown").any()
        ),
        "campaign_id": "campaign_id" in frame.columns or (
            "ad_campaign_id" in frame.columns and frame["ad_campaign_id"].fillna("unknown").ne("unknown").any()
        ),
        "session_id": "session_id" in frame.columns,
        "device_id": "device_id" in frame.columns,
        "conversion": "conversion" in frame.columns,
        "challenge_outcome": "challenge_outcome" in frame.columns,
    }
    missing = [column for column in expected if not availability[column]]
    available = [column for column in expected if availability[column]]
    return {
        "status": "ready" if not missing else ("partial_ad_context" if available else "insufficient_ad_attribution_context"),
        "source_path": str(path),
        "observed_columns": sorted(frame.columns.tolist()),
        "missing_fields": missing,
        "available_fields": available,
        "ad_click_marker_event_count": int(frame.get("ad_click_marker_present", pd.Series(False, index=frame.index)).astype(str).str.lower().eq("true").sum()),
        "ready_for_ad_attribution": not missing,
        "note": "Firewall telemetry alone cannot establish whether an advertising click was invalid or billed.",
    }


def _write_report(report_path: Path, summary: dict[str, object], readiness: dict[str, object]) -> None:
    lines = [
        "# Advertising Traffic Quality Shadow-Mode Report",
        "",
        "This report demonstrates post-click graph-temporal traffic quality analysis.",
        "It does not confirm click fraud, reverse advertising charges, or automatically block visitors.",
        "",
        "## Laboratory Summary",
        "",
        f"- Events: {summary['total_events']}",
        f"- High/critical review signals: {summary['high_or_critical_events']}",
        f"- Temporal click links: {summary['temporal_click_links']}",
        f"- Candidate click chains: {summary['candidate_click_chains']}",
        f"- Observed conversions: {summary['observed_conversions']}",
        "",
        "## Live Cloudflare Readiness",
        "",
        f"- Status: {readiness['status']}",
        f"- Missing advertising context: {readiness.get('missing_fields', [])}",
        "",
        f"The current taxi-site firewall export contains partial advertising context but still lacks: {readiness.get('missing_fields', [])}.",
        "",
        "## Safety",
        "",
        "- Shadow mode only; no automatic blocking or advertising account change.",
        "- Scores are explainable review signals, not confirmed invalid-click labels.",
        "- Real effectiveness requires a privacy-reviewed pilot with advertising click identifiers and verified conversions.",
    ]
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(
    input_path: str | Path | None = None,
    output_dir: str | Path = PROJECT_ROOT / "reports" / "ad_traffic_quality_lab",
    project_root: str | Path = PROJECT_ROOT,
) -> dict[str, object]:
    root = Path(project_root)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    sample_path = root / "data" / "raw" / "ad_traffic_lab_sample.csv"
    sample_path.parent.mkdir(parents=True, exist_ok=True)

    if input_path is None:
        raw = build_lab_sample()
        raw.to_csv(sample_path, index=False)
        source_path = sample_path
        synthetic_lab_data = True
    else:
        source_path = Path(input_path)
        raw = pd.read_csv(source_path)
        synthetic_lab_data = False

    prepared = prepare_click_events(raw)
    scored = score_click_events(prepared)
    links, chains = build_click_chains(scored)
    summary = summarize_click_quality(scored, links, chains)
    summary.update(
        {
            "source_path": str(source_path),
            "synthetic_lab_data": synthetic_lab_data,
            "features_use_labels": False,
            "model_training_performed": False,
        }
    )

    cloudflare_path = root / "data" / "processed" / "cloudflare_taxi_20260620_21_clean_logs.csv"
    readiness = assess_cloudflare_attribution_readiness(cloudflare_path)
    scored.to_csv(output / "click_quality_events.csv", index=False)
    links.to_csv(output / "temporal_click_links.csv", index=False)
    chains.to_csv(output / "candidate_click_chains.csv", index=False)
    (output / "click_quality_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (output / "cloudflare_ad_attribution_readiness.json").write_text(json.dumps(readiness, indent=2), encoding="utf-8")
    _write_report(output / "analyst_report.md", summary, readiness)
    print(json.dumps({"summary": summary, "cloudflare_readiness": readiness}, indent=2))
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run advertising traffic quality analysis in read-only shadow mode.")
    parser.add_argument("--input", help="Optional advertising click/session CSV. A synthetic lab sample is used when omitted.")
    parser.add_argument("--output-dir", default=str(PROJECT_ROOT / "reports" / "ad_traffic_quality_lab"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(args.input, args.output_dir)

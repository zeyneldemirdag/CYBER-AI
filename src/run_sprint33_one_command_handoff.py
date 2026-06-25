from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from handoff.one_command_demo import run_one_command_demo


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Sprint-33 one-command demo and handoff packaging.")
    parser.add_argument("--mode", choices=["quick", "full_validation"], default="quick")
    parser.add_argument("--run-pytest", action="store_true")
    parser.add_argument("--regenerate-pilot-sample", action="store_true")
    parser.add_argument("--regenerate-dashboard", action="store_true")
    parser.add_argument("--output-dir", default="reports/handoff")
    parser.add_argument("--handoff-dir", default="handoff_package")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = run_one_command_demo(
        {
            "project_root": PROJECT_ROOT,
            "mode": args.mode,
            "run_pytest": args.run_pytest,
            "regenerate_pilot_sample": args.regenerate_pilot_sample,
            "regenerate_dashboard": args.regenerate_dashboard,
            "output_dir": args.output_dir,
            "handoff_dir": args.handoff_dir,
        }
    )
    keys = [
        "environment_status",
        "demo_health_status",
        "handoff_package_created",
        "dashboard_ready",
        "pilot_sample_ready",
        "release_candidate_ready",
        "pytest_status",
    ]
    for key in keys:
        print(f"{key}={summary.get(key)}")
    print(f"output_dir={args.output_dir}")
    print(f"handoff_dir={args.handoff_dir}")
    print(f"summary={json.dumps(summary, ensure_ascii=False)}")


if __name__ == "__main__":
    main()

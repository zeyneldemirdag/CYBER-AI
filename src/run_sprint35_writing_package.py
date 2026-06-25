from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from writing_package.report_assembler import assemble_writing_package


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Sprint-35 claim-safe writing package.")
    parser.add_argument("--output-dir", default="docs")
    parser.add_argument("--report-dir", default="reports/writing_package")
    parser.add_argument("--language", choices=["tr", "en", "both"], default="both")
    parser.add_argument("--quick", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = assemble_writing_package(PROJECT_ROOT, args.output_dir, args.report_dir, args.language)
    for key in ["documents_generated", "facts_collected", "missing_facts", "claim_safe_status", "output_dir"]:
        print(f"{key}={summary.get(key)}")


if __name__ == "__main__":
    main()

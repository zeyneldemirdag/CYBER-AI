from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


DEFAULT_ARCHIVE = Path("archive.zip")
DEFAULT_OUTPUT_DIR = Path("data/raw/cicids2017")


def _safe_csv_name(member_name: str) -> str | None:
    name = Path(member_name).name
    if not name or name.endswith("/") or not name.lower().endswith(".csv"):
        return None
    return name


def extract_cicids2017_archive(
    archive_path: str | Path = DEFAULT_ARCHIVE,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> dict[str, object]:
    archive_path = Path(archive_path)
    output_dir = Path(output_dir)

    if not archive_path.exists():
        payload = {
            "archive_found": False,
            "archive_path": str(archive_path),
            "output_dir": str(output_dir),
            "csv_files_extracted": [],
            "total_extracted": 0,
            "message": "archive.zip not found. Place the original archive in the project root or pass --archive.",
        }
        print(payload["message"])
        return payload

    output_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    used_names: set[str] = set()

    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            safe_name = _safe_csv_name(member.filename)
            if safe_name is None:
                continue

            target_name = safe_name
            if target_name in used_names:
                stem = Path(safe_name).stem
                suffix = Path(safe_name).suffix
                target_name = f"{stem}_{len(used_names) + 1}{suffix}"
            used_names.add(target_name)

            target_path = output_dir / target_name
            with archive.open(member) as source, target_path.open("wb") as target:
                target.write(source.read())
            extracted.append(str(target_path))

    payload = {
        "archive_found": True,
        "archive_path": str(archive_path),
        "output_dir": str(output_dir),
        "csv_files_extracted": extracted,
        "total_extracted": len(extracted),
    }
    print(f"archive_path={payload['archive_path']}")
    print(f"output_dir={payload['output_dir']}")
    print(f"csv_files_extracted={payload['csv_files_extracted']}")
    print(f"total_extracted={payload['total_extracted']}")
    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract CICIDS2017 CSV files from a local archive.")
    parser.add_argument("--archive", default=str(DEFAULT_ARCHIVE), help="Path to local CICIDS2017 archive zip.")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR), help="Directory for extracted CSV files.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    extract_cicids2017_archive(args.archive, args.output_dir)


if __name__ == "__main__":
    main()

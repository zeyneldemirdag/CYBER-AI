from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", re.IGNORECASE),
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]
TEXT_SUFFIXES = {".py", ".md", ".json", ".csv", ".txt", ".yml", ".yaml", ".html", ".js", ".css", ".ps1", ".sh", ".toml"}
SKIP_DIRS = {".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".git"}


def run_repository_hygiene_audit(project_root: str | Path = PROJECT_ROOT, output_dir: str | Path = "reports/release_packaging") -> dict[str, object]:
    root = Path(project_root)
    output = root / output_dir if not Path(output_dir).is_absolute() else Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    findings = []
    required_paths = [
        "README.md",
        "PROJECT_STATUS.md",
        "requirements.txt",
        ".gitignore",
        "handoff_package",
        "web_demo",
        "docs",
        "tests",
        "scripts",
    ]
    for rel in required_paths:
        if not (root / rel).exists():
            findings.append(_finding("critical", rel, "required_path_missing", "Create the required release/review artifact."))
    findings.extend(_gitignore_findings(root))
    findings.extend(_risky_file_findings(root))
    frame = pd.DataFrame(findings, columns=["severity", "path", "issue", "suggested_remediation"])
    frame.to_csv(output / "repository_hygiene_findings.csv", index=False)
    critical = int((frame["severity"] == "critical").sum()) if not frame.empty else 0
    warning = int((frame["severity"] == "warning").sum()) if not frame.empty else 0
    status = "pass" if critical == 0 and warning == 0 else "pass_with_warnings"
    if critical:
        status = "fail"
    payload = {
        "status": status,
        "critical_findings": critical,
        "warning_findings": warning,
        "finding_count": int(len(frame)),
        "findings": frame.to_dict("records"),
        "caution": "Repository hygiene checks reduce release risk but do not prove production readiness or detection performance.",
    }
    (output / "repository_hygiene.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def validate_artifact_policy(project_root: str | Path = PROJECT_ROOT) -> dict[str, object]:
    root = Path(project_root)
    gitignore = (root / ".gitignore").read_text(encoding="utf-8", errors="ignore") if (root / ".gitignore").exists() else ""
    required_ignores = [".env", "private_mapping", "data/pilot/private_mappings", "*.pem", "*.key", "archive.zip"]
    required_keeps = ["!web_demo/", "!demo_package/", "!handoff_package/", "!docs/", "!reports/handoff/"]
    return {
        "gitignore_exists": (root / ".gitignore").exists(),
        "missing_required_ignores": [item for item in required_ignores if item not in gitignore],
        "missing_required_keeps": [item for item in required_keeps if item not in gitignore],
    }


def _gitignore_findings(root: Path) -> list[dict[str, str]]:
    policy = validate_artifact_policy(root)
    findings = []
    for item in policy["missing_required_ignores"]:
        findings.append(_finding("critical", ".gitignore", f"missing_ignore:{item}", "Add the release safety ignore pattern."))
    for item in policy["missing_required_keeps"]:
        findings.append(_finding("warning", ".gitignore", f"missing_keep:{item}", "Ensure required demo/review artifacts are not accidentally ignored."))
    return findings


def _risky_file_findings(root: Path) -> list[dict[str, str]]:
    findings = []
    for path in _text_files(root):
        rel = str(path.relative_to(root)).replace("\\", "/")
        if rel.startswith("data/pilot/anonymized/") and "private_mapping" in rel.lower():
            findings.append(_finding("critical", rel, "private_mapping_exposed", "Move private mappings outside repository release paths."))
        try:
            sample = path.read_text(encoding="utf-8", errors="ignore")[:20000]
        except Exception:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(sample):
                findings.append(_finding("critical", rel, "possible_secret_or_private_key", "Remove secrets and rotate exposed credentials if real."))
                break
    for rel in ["archive.zip"]:
        if (root / rel).exists():
            findings.append(_finding("warning", rel, "large_local_archive_present", "Keep local archives out of Git/release bundles."))
    for path in root.rglob(".env"):
        if _skip(path):
            continue
        findings.append(_finding("critical", str(path.relative_to(root)).replace("\\", "/"), "env_file_present", "Remove local environment files from release paths."))
    return findings


def _text_files(root: Path) -> list[Path]:
    files = []
    for path in root.rglob("*"):
        if _skip(path) or not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.stat().st_size > 2_000_000:
            continue
        files.append(path)
    return files


def _skip(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & SKIP_DIRS)


def _finding(severity: str, path: str, issue: str, remediation: str) -> dict[str, str]:
    return {"severity": severity, "path": path, "issue": issue, "suggested_remediation": remediation}


from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from release_audit.release_bundle import generate_release_bundle
from release_audit.repository_hygiene import run_repository_hygiene_audit, validate_artifact_policy
from run_sprint34_release_packaging import run_sprint34


def test_repository_hygiene_audit_returns_structured_status(tmp_path: Path) -> None:
    root = _minimal_release_root(tmp_path)

    result = run_repository_hygiene_audit(root, tmp_path / "reports")

    assert result["status"] in {"pass", "pass_with_warnings", "fail"}
    assert "critical_findings" in result
    assert (tmp_path / "reports" / "repository_hygiene.json").exists()
    assert (tmp_path / "reports" / "repository_hygiene_findings.csv").exists()


def test_gitignore_exists_and_excludes_private_artifacts(tmp_path: Path) -> None:
    root = _minimal_release_root(tmp_path)

    policy = validate_artifact_policy(root)

    assert policy["gitignore_exists"] is True
    assert ".env" not in policy["missing_required_ignores"]
    assert "private_mapping" not in policy["missing_required_ignores"]


def test_release_bundle_is_created_with_caution_language(tmp_path: Path) -> None:
    root = _minimal_release_root(tmp_path)

    result = generate_release_bundle(root, tmp_path / "release_bundle", tmp_path / "reports")

    assert result["release_bundle_created"] is True
    assert (tmp_path / "release_bundle" / "RELEASE_README.md").exists()
    limitations = (tmp_path / "release_bundle" / "LIMITATIONS_AND_NON_CLAIMS.md").read_text(encoding="utf-8").lower()
    assert "not production ready" in limitations
    assert "does not confirm compromise" in limitations


def test_sprint34_runner_creates_docs_and_summary(tmp_path: Path) -> None:
    root = _minimal_release_root(tmp_path)

    summary = run_sprint34(root, tmp_path / "reports" / "release_packaging", tmp_path / "release_bundle")

    assert summary["release_bundle_created"] is True
    assert (tmp_path / "reports" / "release_packaging" / "sprint34_summary.json").exists()
    assert (root / "docs" / "portfolio_project_page.md").exists()
    assert (root / "docs" / "demo_video_script.md").exists()
    assert (root / "docs" / "reviewer_checklist.md").exists()


def test_release_docs_do_not_introduce_positive_prohibited_claims(tmp_path: Path) -> None:
    root = _minimal_release_root(tmp_path)
    run_sprint34(root, tmp_path / "reports" / "release_packaging", tmp_path / "release_bundle")

    texts = []
    for base in [root / "docs", tmp_path / "release_bundle"]:
        texts.extend(path.read_text(encoding="utf-8").lower() for path in base.glob("*.md"))
    combined = "\n".join(texts)

    assert "guaranteed detection" not in combined
    assert "automatic blocking" not in combined
    assert "replaces siem" not in combined


def test_real_project_sprint34_docs_exist() -> None:
    for rel in [
        "docs/github_release_guide.md",
        "docs/portfolio_project_page.md",
        "docs/demo_video_script.md",
        "docs/reviewer_checklist.md",
        "docs/artifact_policy.md",
    ]:
        assert (PROJECT_ROOT / rel).exists()


def _minimal_release_root(root: Path) -> Path:
    for rel in ["src", "docs", "tests", "scripts", "web_demo", "demo_package", "handoff_package"]:
        (root / rel).mkdir(parents=True, exist_ok=True)
    (root / "reports" / "handoff").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "release_candidate").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "pilot_sample_e2e").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("README", encoding="utf-8")
    (root / "PROJECT_STATUS.md").write_text("221 passed", encoding="utf-8")
    (root / "requirements.txt").write_text("pandas\nnumpy\npytest\n", encoding="utf-8")
    (root / ".gitignore").write_text(
        "\n".join(
            [
                ".env",
                "*.pem",
                "*.key",
                "private_mapping",
                "data/pilot/private_mappings",
                "archive.zip",
                "!web_demo/",
                "!demo_package/",
                "!handoff_package/",
                "!docs/",
                "!reports/handoff/",
            ]
        ),
        encoding="utf-8",
    )
    (root / "reports" / "release_candidate" / "claim_audit.json").write_text(json.dumps({"critical_count": 0}), encoding="utf-8")
    return root

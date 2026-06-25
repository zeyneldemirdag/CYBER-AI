import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from run_sprint18_portfolio_package import main as run_portfolio_package


def test_portfolio_package_files_are_generated():
    run_portfolio_package()
    package_dir = PROJECT_ROOT / "portfolio_package"
    required_files = [
        "README_PORTFOLIO.md",
        "project_card.json",
        "project_page_content.md",
        "project_highlights.md",
        "tech_stack_tags.json",
        "demo_disclaimer.md",
        "asset_manifest.json",
        "embed_instructions.md",
        "portfolio_snippet.html",
        "portfolio_snippet.css",
    ]

    for file_name in required_files:
        assert (package_dir / file_name).exists()


def test_project_card_contains_positioning_and_project_name():
    run_portfolio_package()
    project_card = json.loads((PROJECT_ROOT / "portfolio_package" / "project_card.json").read_text(encoding="utf-8"))

    assert project_card["project_name"] == "Cyber TGNN AI"
    assert "not a SIEM/SOAR replacement" in project_card["positioning"]


def test_demo_disclaimer_contains_cautious_wording():
    run_portfolio_package()
    disclaimer = (PROJECT_ROOT / "portfolio_package" / "demo_disclaimer.md").read_text(encoding="utf-8").lower()

    assert "does not confirm attacks" in disclaimer
    assert "does not claim apt detection" in disclaimer


def test_asset_manifest_lists_web_demo_index():
    run_portfolio_package()
    manifest = json.loads((PROJECT_ROOT / "portfolio_package" / "asset_manifest.json").read_text(encoding="utf-8"))

    paths = [asset["path"] for asset in manifest["assets"]]
    assert "web_demo/index.html" in paths


def test_portfolio_snippet_has_demo_button():
    run_portfolio_package()
    snippet = (PROJECT_ROOT / "portfolio_package" / "portfolio_snippet.html").read_text(encoding="utf-8")

    assert "View Demo" in snippet


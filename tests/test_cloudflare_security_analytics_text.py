from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from run_cloudflare_security_analytics_text import parse_security_analytics_text


def test_parser_preserves_visible_and_unknown_mitigation_values():
    text = """
2026-06-19 19:31:01
GMT+3
84.17.60.236
example.com
/wp-includes/wlwmanifest.xml
Edge response
Mitigation
Block by Custom rules
Method
GET
2026-06-19 19:31:00
GMT+3
84.17.60.236
example.com
/abbreviated-row
"""

    records = parse_security_analytics_text(text)

    assert len(records) == 2
    assert records[0]["action"] == "block"
    assert records[0]["attack_type"] == "wordpress_scan"
    assert records[1]["action"] == "unknown"
    assert records[1]["label"] == "unknown"


def test_parser_keeps_not_mitigated_requests_as_allowed():
    text = """
2026-06-19 19:43:51
GMT+3
104.210.140.130
example.com
/robots.txt
Edge response
Mitigation
Not mitigated
Method
GET
"""

    records = parse_security_analytics_text(text)

    assert records[0]["action"] == "allowed"
    assert records[0]["label"] == "normal"
    assert records[0]["attack_type"] == "none"

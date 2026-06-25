from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


SAMPLE_FILES = [
    "cloudflare_firewall_sample.json",
    "wazuh_alerts_sample.json",
    "splunk_export_sample.csv",
    "nginx_access_sample.csv",
    "linux_auth_sample.csv",
    "windows_security_sample.csv",
]


def generate_sample_pilot_pack(raw_dir: str | Path, regenerate: bool = False, rows_per_file: int = 36) -> dict[str, object]:
    raw = Path(raw_dir)
    raw.mkdir(parents=True, exist_ok=True)
    if regenerate:
        for file_name in SAMPLE_FILES:
            path = raw / file_name
            if path.exists():
                path.unlink()
    base = datetime.fromisoformat("2026-06-14T09:00:00")
    outputs = {
        "cloudflare_firewall_sample.json": _cloudflare(base, rows_per_file),
        "wazuh_alerts_sample.json": _wazuh(base, rows_per_file),
        "splunk_export_sample.csv": _splunk(base, rows_per_file),
        "nginx_access_sample.csv": _nginx(base, rows_per_file),
        "linux_auth_sample.csv": _linux(base, rows_per_file),
        "windows_security_sample.csv": _windows(base, rows_per_file),
    }
    written = []
    for file_name, payload in outputs.items():
        path = raw / file_name
        if path.exists() and not regenerate:
            written.append(str(path))
            continue
        if file_name.endswith(".json"):
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        else:
            pd.DataFrame(payload).to_csv(path, index=False)
        written.append(str(path))
    manifest = {
        "sample_pack": "pilot_sample_pack",
        "files": [{"file_name": Path(path).name, "path": path, "synthetic": True, "contains_real_secrets": False} for path in written],
        "rows_per_file": rows_per_file,
        "caution": "Synthetic sample files validate workflow only and do not prove production detection.",
    }
    (raw / "sample_pack_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"sample_files_generated": len(written), "files": written, "manifest": manifest}


def _ts(value: datetime) -> str:
    return value.isoformat() + "Z"


def _cloudflare(base: datetime, n: int) -> list[dict[str, object]]:
    rows = []
    paths = ["/", "/wp-login.php", "/.env", "/admin", "/products", "/xmlrpc.php"]
    actions = ["allow", "block", "challenge", "allow", "managed_challenge", "block"]
    for i in range(n):
        rows.append(
            {
                "datetime": _ts(base + timedelta(seconds=i * 45)),
                "clientIP": f"203.0.113.{10 + i % 8}",
                "clientRequestHTTPHost": "pilot.example.test",
                "clientRequestPath": paths[i % len(paths)],
                "action": actions[i % len(actions)],
                "source": "waf",
                "ruleId": f"rule-{i % 5}",
                "userAgent": "synthetic-browser" if i % 3 else "synthetic-scanner",
                "description": "synthetic firewall event",
            }
        )
    return rows


def _wazuh(base: datetime, n: int) -> list[dict[str, object]]:
    rows = []
    descriptions = ["sshd authentication failed", "sudo session opened", "file integrity changed", "malware-like alert", "normal agent heartbeat"]
    for i in range(n):
        rows.append(
            {
                "timestamp": _ts(base + timedelta(seconds=i * 55)),
                "rule": {"level": [3, 5, 8, 10, 2][i % 5], "description": descriptions[i % 5]},
                "agent": {"name": f"pilot-host-{i % 4}", "ip": f"10.10.0.{20 + i % 4}"},
                "decoder": {"name": "sshd" if i % 5 == 0 else "syscheck"},
                "data": {"srcip": f"198.51.100.{20 + i % 8}", "dstip": f"10.10.0.{20 + i % 4}", "user": f"pilot_user_{i % 5}", "action": "denied" if i % 5 in {0, 3} else "allowed"},
                "location": "synthetic",
            }
        )
    return rows


def _splunk(base: datetime, n: int) -> list[dict[str, object]]:
    rows = []
    for i in range(n):
        src = f"198.51.100.{20 + i % 8}"
        dst = f"10.10.0.{20 + i % 4}"
        action = ["allowed", "blocked", "denied", "success", "failed"][i % 5]
        rows.append(
            {
                "_time": _ts(base + timedelta(seconds=i * 50)),
                "index": "pilot_security",
                "sourcetype": "firewall" if i % 2 else "linux_auth",
                "host": f"pilot-host-{i % 4}",
                "source": "synthetic_export",
                "event_type": "login" if i % 5 == 4 else "connect",
                "src": src,
                "dest": dst,
                "src_ip": src,
                "dst_ip": dst,
                "user": f"pilot_user_{i % 5}",
                "action": action,
                "message": "synthetic suspicious scan" if action in {"blocked", "denied", "failed"} else "synthetic normal activity",
            }
        )
    return rows


def _nginx(base: datetime, n: int) -> list[dict[str, object]]:
    rows = []
    paths = ["/", "/login", "/wp-login.php", "/.env", "/api/status", "/xmlrpc.php"]
    for i in range(n):
        path = paths[i % len(paths)]
        rows.append(
            {
                "timestamp": _ts(base + timedelta(seconds=i * 35)),
                "remote_addr": f"203.0.113.{10 + i % 8}",
                "src_ip": f"203.0.113.{10 + i % 8}",
                "path": path,
                "request": f"GET {path} HTTP/1.1",
                "status": 403 if path in {"/wp-login.php", "/.env", "/xmlrpc.php"} else 200,
                "http_user_agent": "synthetic-scanner" if "wp" in path or "env" in path else "synthetic-browser",
            }
        )
    return rows


def _linux(base: datetime, n: int) -> list[dict[str, object]]:
    rows = []
    for i in range(n):
        failed = i % 6 in {0, 1, 2}
        rows.append(
            {
                "timestamp": _ts(base + timedelta(seconds=i * 40)),
                "host": f"pilot-host-{i % 4}",
                "message": "Authentication failure for invalid user" if failed else "Authentication success for user",
                "src_ip": f"198.51.100.{20 + i % 8}",
                "user": f"pilot_user_{i % 5}",
                "event_type": "failed_login" if failed else "login",
                "action": "failed" if failed else "success",
                "auth_result": "failed" if failed else "accepted",
                "label": "attack" if failed else "normal",
                "attack_type": "ssh_bruteforce_attempt" if failed else "none",
            }
        )
    return rows


def _windows(base: datetime, n: int) -> list[dict[str, object]]:
    rows = []
    event_ids = ["4624", "4625", "4672", "4688"]
    for i in range(n):
        event_id = event_ids[i % len(event_ids)]
        rows.append(
            {
                "timestamp": _ts(base + timedelta(seconds=i * 65)),
                "host": f"pilot-win-{i % 3}",
                "event_id": event_id,
                "EventID": event_id,
                "Computer": f"pilot-win-{i % 3}",
                "TargetUserName": f"pilot_user_{i % 5}",
                "IpAddress": f"198.51.100.{20 + i % 8}",
                "user": f"pilot_user_{i % 5}",
                "src_ip": f"198.51.100.{20 + i % 8}",
                "status": "failed" if event_id == "4625" else "success",
            }
        )
    return rows

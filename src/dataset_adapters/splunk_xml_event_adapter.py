from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path, PureWindowsPath

import pandas as pd

from .base_adapter import BaseDatasetAdapter


SYSMON_EVENT_TYPES = {
    1: "process_create",
    3: "network_connection",
    5: "process_terminate",
    6: "driver_load",
    7: "image_load",
    10: "process_access",
    11: "file_create",
    12: "registry_create_delete",
    13: "registry_value_set",
    14: "registry_key_rename",
    15: "file_stream_create",
    16: "sysmon_config_changed",
    22: "dns_query",
}

SECURITY_EVENT_TYPES = {
    4624: "login",
    4625: "failed_login",
    4672: "privileged_login",
    4688: "process_create",
}


def _find_text(root: ET.Element, path: str, default: str = "unknown") -> str:
    node = root.find(path)
    value = node.text.strip() if node is not None and node.text else ""
    return value or default


def _basename(value: object) -> str:
    text = str(value or "").strip()
    return PureWindowsPath(text).name.lower() if text and text != "-" else "unknown_process"


class SplunkXmlEventAdapter(BaseDatasetAdapter):
    def __init__(self, scenario_id: str, mitre_technique: str, source_type: str):
        self.scenario_id = scenario_id
        self.mitre_technique = mitre_technique
        self.source_type = source_type
        self.parse_warning_count = 0

    @property
    def required_columns(self) -> list[str]:
        return ["timestamp", "event_id", "computer", "event_data"]

    def load(self, input_path: str | Path) -> pd.DataFrame:
        records = []
        self.parse_warning_count = 0

        def parse_event(xml_text: str, line_number: int) -> None:
            try:
                root = ET.fromstring(xml_text)
            except ET.ParseError:
                self.parse_warning_count += 1
                return
            event_data = {
                node.attrib.get("Name", f"unnamed_{index}"): (node.text or "").strip()
                for index, node in enumerate(root.findall("./{*}EventData/{*}Data"))
            }
            provider = root.find("./{*}System/{*}Provider")
            time_node = root.find("./{*}System/{*}TimeCreated")
            records.append(
                {
                    "raw_line_number": line_number,
                    "timestamp": time_node.attrib.get("SystemTime", "unknown") if time_node is not None else "unknown",
                    "event_id": int(_find_text(root, "./{*}System/{*}EventID", "0")),
                    "record_id": _find_text(root, "./{*}System/{*}EventRecordID"),
                    "computer": _find_text(root, "./{*}System/{*}Computer"),
                    "channel": _find_text(root, "./{*}System/{*}Channel"),
                    "provider": provider.attrib.get("Name", "unknown") if provider is not None else "unknown",
                    "event_data": event_data,
                }
            )

        event_lines: list[str] = []
        event_start_line = 0
        with Path(input_path).open("r", encoding="utf-8", errors="replace") as source:
            for line_number, line in enumerate(source, start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                if stripped.startswith("<Event"):
                    if event_lines:
                        self.parse_warning_count += 1
                    event_lines = [stripped]
                    event_start_line = line_number
                elif event_lines:
                    event_lines.append(line.rstrip())
                else:
                    self.parse_warning_count += 1
                    continue
                if stripped.endswith("</Event>"):
                    parse_event("\n".join(event_lines), event_start_line)
                    event_lines = []
        if event_lines:
            self.parse_warning_count += 1
        return pd.DataFrame(records)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validate_raw_columns(df)
        rows = []
        for _, raw in df.iterrows():
            data = raw["event_data"] if isinstance(raw["event_data"], dict) else {}
            event_id = int(raw["event_id"])
            event_type = SYSMON_EVENT_TYPES.get(event_id) if "sysmon" in str(raw.get("provider", "")).lower() else SECURITY_EVENT_TYPES.get(event_id)
            event_type = event_type or "windows_event"
            user = data.get("User") or data.get("SubjectUserName") or data.get("TargetUserName") or "unknown_user"
            action = "failed" if event_id == 4625 else ("success" if event_id in {4624, 4672} else "observed")
            rows.append(
                {
                    "raw_event_index": raw["raw_line_number"],
                    "timestamp": data.get("UtcTime") or raw["timestamp"],
                    "src_ip": data.get("SourceIp") or data.get("IpAddress") or "unknown_ip",
                    "dst_ip": data.get("DestinationIp") or "unknown_ip",
                    "user": user,
                    "host": raw["computer"],
                    "event_type": event_type,
                    "action": action,
                    "label": "unknown",
                    "attack_type": "unknown",
                    "event_id": event_id,
                    "record_id": raw["record_id"],
                    "provider": raw["provider"],
                    "channel": raw["channel"],
                    "scenario_id": self.scenario_id,
                    "scenario_mitre_technique": self.mitre_technique,
                    "scenario_label_scope": "scenario_level_only",
                    "process_guid": data.get("ProcessGuid") or data.get("SourceProcessGuid") or "unknown_process_guid",
                    "target_process_guid": data.get("TargetProcessGuid") or "unknown_process_guid",
                    "parent_process_guid": data.get("ParentProcessGuid") or "unknown_process_guid",
                    "process_name": _basename(data.get("Image") or data.get("SourceImage") or data.get("NewProcessName")),
                    "target_process_name": _basename(data.get("TargetImage")),
                    "parent_process_name": _basename(data.get("ParentImage") or data.get("ParentProcessName")),
                    "command_line": data.get("CommandLine") or "unknown_command",
                    "destination_port": data.get("DestinationPort") or "unknown_port",
                    "protocol": data.get("Protocol") or "unknown_protocol",
                    "target_filename": data.get("TargetFilename") or "unknown_file",
                    "query_name": data.get("QueryName") or "unknown_query",
                }
            )
        return pd.DataFrame(rows)

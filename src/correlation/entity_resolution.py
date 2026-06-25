from __future__ import annotations

import re
from pathlib import PureWindowsPath
from urllib.parse import urlsplit

import pandas as pd


def _clean(value: object, default: str) -> str:
    if value is None or pd.isna(value):
        return default
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return default
    return text.lower()


def normalize_ip(value: object) -> str:
    text = _clean(value, "unknown_ip")
    return text if text else "unknown_ip"


def normalize_user(value: object) -> str:
    text = _clean(value, "unknown_user")
    if text == "unknown_user":
        return text
    text = text.replace("\\", "/")
    if "@" in text:
        text = text.split("@", 1)[0]
    if "/" in text:
        text = text.rsplit("/", 1)[-1]
    return text or "unknown_user"


def normalize_host(value: object) -> str:
    text = _clean(value, "unknown_host")
    if text in {"localhost", "127.0.0.1", "::1"}:
        return "localhost"
    return text


def normalize_path(value: object) -> str:
    text = _clean(value, "unknown_path")
    if text == "unknown_path":
        return text
    parsed = urlsplit(text)
    path = parsed.path or text.split("?", 1)[0]
    path = re.sub(r"/+", "/", path.strip().lower())
    if not path.startswith("/"):
        path = f"/{path}"
    return path or "unknown_path"


def normalize_process(value: object) -> str:
    text = _clean(value, "unknown_process")
    if text == "unknown_process":
        return text
    text = text.replace("\\", "/")
    return PureWindowsPath(text).name.lower() or "unknown_process"


def normalize_event_type(value: object) -> str:
    text = _clean(value, "unknown_event")
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_") or "unknown_event"


def build_entity_key(entity_type: str, value: object) -> str:
    normalizers = {
        "ip": normalize_ip,
        "user": normalize_user,
        "host": normalize_host,
        "path": normalize_path,
        "process": normalize_process,
        "event_type": normalize_event_type,
    }
    normalized = normalizers.get(entity_type, lambda item: _clean(item, "unknown"))(value)
    return f"{entity_type}:{normalized}"


def _list_without_unknown(values: list[str], unknown: str) -> list[str]:
    seen = []
    for value in values:
        if value == unknown:
            continue
        if value not in seen:
            seen.append(value)
    return seen


def resolve_event_entities(row: pd.Series | dict) -> dict[str, list[str]]:
    data = row.to_dict() if isinstance(row, pd.Series) else dict(row)
    src_ip = normalize_ip(data.get("src_ip"))
    dst_ip = normalize_ip(data.get("dst_ip"))
    user = normalize_user(data.get("user"))
    host = normalize_host(data.get("host"))
    path = normalize_path(data.get("request_path") or data.get("path"))
    process = normalize_process(data.get("process") or data.get("process_name"))

    ip_entities = _list_without_unknown([src_ip, dst_ip], "unknown_ip")
    user_entities = _list_without_unknown([user], "unknown_user")
    host_entities = _list_without_unknown([host], "unknown_host")
    path_entities = _list_without_unknown([path], "unknown_path")
    process_entities = _list_without_unknown([process], "unknown_process")

    entity_keys = []
    entity_keys.extend(build_entity_key("ip", item) for item in ip_entities)
    entity_keys.extend(build_entity_key("user", item) for item in user_entities)
    entity_keys.extend(build_entity_key("host", item) for item in host_entities)
    entity_keys.extend(build_entity_key("path", item) for item in path_entities)
    entity_keys.extend(build_entity_key("process", item) for item in process_entities)

    return {
        "ip_entities": ip_entities,
        "user_entities": user_entities,
        "host_entities": host_entities,
        "path_entities": path_entities,
        "process_entities": process_entities,
        "entity_keys": sorted(set(entity_keys)),
    }

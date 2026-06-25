from pathlib import Path


KNOWN_EDGE_TYPES = {
    "failed_login",
    "login",
    "connect",
    "lateral_connection",
    "unknown_event",
}

EVENT_TYPE_MAP = {
    "failed_login": "failed_login",
    "login": "login",
    "successful_login": "login",
    "connect": "connect",
    "connection": "connect",
    "lateral_connection": "lateral_connection",
}


def ensure_parent_dir(path: str | Path) -> None:
    """Create a file's parent directory if it does not already exist."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def ensure_dir(path: str | Path) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def normalize_text(value: object, default: str | None = None) -> str:
    if value is None:
        return default or ""

    text = str(value).strip()
    if not text or text.lower() == "nan":
        return default or ""

    return text.lower()


def edge_type_from_event(event_type: object) -> str:
    normalized = normalize_text(event_type)
    return EVENT_TYPE_MAP.get(normalized, "unknown_event")


def prefixed_node_id(prefix: str, value: object, default: str) -> str:
    normalized = normalize_text(value, default=default)
    return f"{prefix}:{normalized}"

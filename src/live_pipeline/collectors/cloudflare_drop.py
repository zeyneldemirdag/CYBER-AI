from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.parse import parse_qs

import pandas as pd

from dataset_adapters.cloudflare_adapter import CloudflareFirewallAdapter

from ..store import LiveEventStore


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _text(row: pd.Series, field: str, fallback: str = "unknown") -> str:
    value = row.get(field, fallback)
    return str(value).strip() if value is not None and str(value).strip() else fallback


def collect_cloudflare_drop_folder(
    folder: str | Path,
    store: LiveEventStore,
    collector_name: str = "cloudflare_drop_folder",
    environment_id: str = "taxi_site",
    source_id: str = "cloudflare_firewall",
) -> dict[str, object]:
    source = Path(folder).resolve()
    source.mkdir(parents=True, exist_ok=True)
    adapter = CloudflareFirewallAdapter()
    files = sorted(source.glob("*.json"))
    enqueued = duplicates = errors = new_files = duplicate_files = 0

    for path in files:
        file_hash = _sha256(path)
        checkpoint_key = f"cloudflare-sha256:{file_hash}"
        if store.checkpoint(checkpoint_key):
            duplicate_files += 1
            continue
        try:
            raw = adapter.load(path)
            adapted = adapter.transform(raw)
            for index, adapted_row in adapted.iterrows():
                raw_row = raw.iloc[index]
                query = parse_qs(_text(raw_row, "clientRequestQuery", "").lstrip("?"), keep_blank_values=False)
                click_token = next((query[key][0] for key in ("gclid", "gbraid", "wbraid") if query.get(key)), "")
                campaign = next((query[key][0] for key in ("gad_campaignid", "utm_campaign") if query.get(key)), "unknown")
                ray_id = _text(raw_row, "rayName", "unknown")
                payload = {column: adapted_row[column] for column in adapted.columns}
                payload.update(
                    {
                        "environment_id": environment_id,
                        "source_id": source_id,
                        "source_log_id": ray_id if ray_id != "unknown" else f"cloudflare:{file_hash[:16]}:{index + 1}",
                        "request_path": _text(raw_row, "clientRequestPath", "unknown_path"),
                        "referrer_host": _text(raw_row, "clientRefererHost", "unknown"),
                        "ray_id": ray_id,
                        "ad_click_id_hash": hashlib.sha256(click_token.encode()).hexdigest()[:20] if click_token else "unknown",
                        "campaign_id": campaign,
                        "country": _text(raw_row, "clientCountryName", "unknown"),
                        "asn": _text(raw_row, "clientAsn", "unknown"),
                    }
                )
                if store.enqueue(payload, collector_name):
                    enqueued += 1
                else:
                    duplicates += 1
            store.update_checkpoint(checkpoint_key, 1, path.stat().st_size)
            new_files += 1
        except (ValueError, OSError) as exc:
            errors += 1
            store.record_ingestion_error(str(path), 0, str(exc))

    status = "collected" if new_files else "waiting_for_new_files"
    result = {
        "collector": collector_name,
        "source_path": str(source),
        "status": status,
        "files_seen": len(files),
        "new_files": new_files,
        "duplicate_files": duplicate_files,
        "events_enqueued": enqueued,
        "duplicates": duplicates,
        "errors": errors,
    }
    store.update_collector_status(collector_name, str(source), status, enqueued, result, environment_id, source_id)
    return result

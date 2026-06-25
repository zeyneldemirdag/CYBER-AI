# Pilot Data Privacy and Anonymization

## Sensitive Fields

Sensitive fields include IP addresses, users, hosts, domains, emails, URLs, request paths, process command lines, and file paths.

## Deterministic Mapping

The anonymizer preserves consistency within a run. The same raw value maps to the same anonymized token, such as `PRIVATE_IP_0001`, `USER_0001`, or `HOST_0001`.

## Timestamp Shifting

Optional timestamp shifting applies a deterministic offset while preserving relative intervals and ordering.

## Private Mapping

Raw-to-anonymized mappings are not stored in public reports. If explicitly enabled, private mappings are written under `data/pilot/anonymized/private_mapping/` and should be treated as sensitive.

## Safety Rules

Do not upload credentials, secrets, passwords, tokens, API keys, private keys, or live access material. Pilot intake uses exported files only and performs shadow-mode analysis only.

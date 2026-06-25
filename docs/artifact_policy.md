# Artifact Policy

## What Should Be Committed

- Source code
- Tests
- Documentation
- Web demo assets
- Demo package
- Handoff package
- Synthetic sample pilot pack
- Release candidate and handoff reports needed for review

## What Should Not Be Committed

- Real pilot data
- Secrets
- Credentials
- Tokens
- Private keys
- Private anonymization mappings
- Large raw datasets or local archives

## Pilot Data

Real pilot files should be placed only in controlled local folders and reviewed before sharing. Public releases should use synthetic sample data.

## Private Anonymization Mappings

Private mappings must stay outside public release folders.

## Generated Reports

Review-oriented reports may be included when they do not expose secrets or sensitive raw telemetry.

## Synthetic Sample Data

Synthetic sample data under `data/pilot/raw/sample_pack/` is safe for demo workflow validation.

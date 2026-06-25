# Pilot Handoff Guide

## What To Give A Pilot User

- `handoff_package/`
- `README.md`
- `requirements.txt`
- `docs/pilot_sample_pack_guide.md`
- `web_demo/README_WEB_DEMO.md`
- `docs/pilot_data_privacy_and_anonymization.md`

## What The Pilot User Provides

- Exported logs only
- No credentials
- No tokens
- No secrets
- No private keys
- No live API access

## Expected Workflow

1. Place exports in `data/pilot/raw/`
2. Run pilot intake
3. Review anonymization
4. Review schema detection
5. Review shadow-mode report
6. Open dashboard if outputs exist

## How To Interpret Results

Outputs are decision support only. They should be reviewed by a human analyst and should not be treated as confirmed compromise, APT detection, actor attribution, automated blocking, or SIEM/SOAR replacement.


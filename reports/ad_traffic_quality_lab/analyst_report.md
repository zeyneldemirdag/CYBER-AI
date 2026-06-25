# Advertising Traffic Quality Shadow-Mode Report

This report demonstrates post-click graph-temporal traffic quality analysis.
It does not confirm click fraud, reverse advertising charges, or automatically block visitors.

## Laboratory Summary

- Events: 46
- High/critical review signals: 10
- Temporal click links: 126
- Candidate click chains: 3
- Observed conversions: 6

## Live Cloudflare Readiness

- Status: partial_ad_context
- Missing advertising context: ['session_id', 'device_id', 'conversion', 'challenge_outcome']

The current taxi-site firewall export contains partial advertising context but still lacks: ['session_id', 'device_id', 'conversion', 'challenge_outcome'].

## Safety

- Shadow mode only; no automatic blocking or advertising account change.
- Scores are explainable review signals, not confirmed invalid-click labels.
- Real effectiveness requires a privacy-reviewed pilot with advertising click identifiers and verified conversions.

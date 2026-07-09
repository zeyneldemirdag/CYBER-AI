# Sprint-49 Scope Tightening and Evidence Boundaries

Sprint-49 responds to external review feedback by narrowing the project story around its strongest defensible contribution: graph-temporal analyst support for defensive cybersecurity telemetry.

## Core Position

Cyber TGNN AI is a graph-temporal analyst-support MVP. It converts exported telemetry into standardized events, graphs, temporal edges, event-to-event continuity chains, TGNN-style memory features, anomaly scores, and cautious SOC-style review outputs.

The project is not a validated production detector. It does not confirm attacks, confirm compromise, attribute actors, claim APT detection, replace SIEM/SOAR platforms, or execute automated response actions.

## What Changed

- The README now separates core cybersecurity triage from optional side-cases.
- CICIDS2017 flow-feature-only pseudo metadata is documented as benchmark plumbing, not real topology or real chronology.
- Advertising traffic quality is documented as an optional side-case, not the core research claim.
- A data-source evidence matrix now states what each dataset can and cannot support.
- A claim-boundary matrix now records which claims are allowed, limited, or prohibited.

## CICIDS2017 Boundary

The available CICIDS2017 archive is flow-feature-only. When source IP, destination IP, timestamp, or flow identifiers are absent, the adapter creates deterministic pseudo metadata so the graph and temporal pipeline can still be exercised.

This is useful for pipeline scale, adapter compatibility, benchmark plumbing, and regression tests. It is not evidence of real network topology, real chronological behavior, attribution, production readiness, or real-world temporal detection performance.

## Optional Ad Traffic Boundary

The advertising traffic-quality module is a side-case that reuses graph-temporal review logic for post-click telemetry. It remains useful as an application idea, but it should not blur the main identity of the repository.

The module does not prevent an advertising platform from recording a click, guarantee billing prevention, confirm click fraud, reverse charges, or automatically block visitors.

## Next Validation Priority

The next scientifically meaningful step is controlled real validation:

- collect privacy-reviewed real pilot exports,
- preserve real timestamps and stable-but-anonymized entities,
- compare graph-temporal outputs against analyst feedback,
- measure false positives and usefulness,
- keep all results claim-safe until human review is complete.


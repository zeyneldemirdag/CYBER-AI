# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00001

- Candidate score: 63.0
- Events: 5
- Duration: 1502 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 1502 seconds. Analyst validation is required.

- 2023-03-29 20:35:16+00:00: log:000001 [process_create] on mswin-server.attackrange.local
- 2023-03-29 20:41:11+00:00: log:000002 [process_create] on mswin-dc01.attackrange.local
- 2023-03-29 20:41:51+00:00: log:000003 [process_create] on mswin-dc01.attackrange.local
- 2023-03-29 20:51:45+00:00: log:000004 [process_create] on mswin-dc01.attackrange.local
- 2023-03-29 21:00:18+00:00: log:000005 [process_create] on mswin-dc01.attackrange.local


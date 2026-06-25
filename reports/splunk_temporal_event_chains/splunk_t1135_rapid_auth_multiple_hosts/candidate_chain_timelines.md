# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00001

- Candidate score: 72.492
- Events: 5
- Duration: 6 seconds
- Behavior transitions: process_execution_to_network_activity|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 6 seconds. Analyst validation is required.

- 2023-03-23 19:15:20+00:00: log:000703 [process_create] on ar-win-3.attackrange.local
- 2023-03-23 19:15:22+00:00: log:000729 [process_create] on ar-win-3.attackrange.local
- 2023-03-23 19:15:23+00:00: log:000742 [process_create] on ar-win-3.attackrange.local
- 2023-03-23 19:15:26+00:00: log:000796 [network_connection] on ar-win-3.attackrange.local
- 2023-03-23 19:15:26+00:00: log:000797 [network_connection] on ar-win-3.attackrange.local

## candidate_chain:00002

- Candidate score: 49.11
- Events: 11
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Host|IP|User
- Interpretation: 11 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2023-03-23 19:15:27+00:00: log:000838 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000842 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000843 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000844 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000850 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000851 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000852 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000853 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000854 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000855 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:15:27+00:00: log:000925 [windows_event] on ar-win-dc.attackrange.local

## candidate_chain:00005

- Candidate score: 47.172
- Events: 3
- Duration: 28 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: IP|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 28 seconds. Analyst validation is required.

- 2023-03-23 19:21:04+00:00: log:001426 [privileged_login] on ar-win-6.attackrange.local
- 2023-03-23 19:21:14+00:00: log:001476 [privileged_login] on ar-win-10.attackrange.local
- 2023-03-23 19:21:32+00:00: log:001497 [privileged_login] on ar-win-dc.attackrange.local

## candidate_chain:00003

- Candidate score: 46.675
- Events: 2
- Duration: 337 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: IP|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 337 seconds. Analyst validation is required.

- 2023-03-23 19:15:27+00:00: log:000926 [windows_event] on ar-win-3.attackrange.local
- 2023-03-23 19:21:04+00:00: log:001431 [windows_event] on ar-win-dc.attackrange.local

## candidate_chain:00004

- Candidate score: 46.019
- Events: 10
- Duration: 144 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Host|IP|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 144 seconds. Analyst validation is required.

- 2023-03-23 19:19:08+00:00: log:001254 [login] on ar-win-dc.attackrange.local
- 2023-03-23 19:20:19+00:00: log:001370 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:20:29+00:00: log:001390 [windows_event] on ar-win-dc.attackrange.local
- 2023-03-23 19:21:04+00:00: log:001424 [login] on ar-win-6.attackrange.local
- 2023-03-23 19:21:04+00:00: log:001425 [windows_event] on ar-win-6.attackrange.local
- 2023-03-23 19:21:04+00:00: log:001427 [windows_event] on ar-win-6.attackrange.local
- 2023-03-23 19:21:14+00:00: log:001474 [login] on ar-win-10.attackrange.local
- 2023-03-23 19:21:14+00:00: log:001475 [windows_event] on ar-win-10.attackrange.local
- 2023-03-23 19:21:14+00:00: log:001477 [windows_event] on ar-win-10.attackrange.local
- 2023-03-23 19:21:32+00:00: log:001496 [login] on ar-win-dc.attackrange.local

## candidate_chain:00006

- Candidate score: 44.767
- Events: 3
- Duration: 28 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 28 seconds. Analyst validation is required.

- 2023-03-23 19:21:04+00:00: log:001428 [process_create] on ar-win-6.attackrange.local
- 2023-03-23 19:21:14+00:00: log:001478 [process_create] on ar-win-10.attackrange.local
- 2023-03-23 19:21:32+00:00: log:001498 [process_create] on ar-win-dc.attackrange.local


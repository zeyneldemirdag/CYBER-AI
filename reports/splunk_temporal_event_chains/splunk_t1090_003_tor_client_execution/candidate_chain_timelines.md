# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00008

- Candidate score: 77.713
- Events: 160
- Duration: 394 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_name_resolution|process_execution_to_network_activity|process_execution_to_termination|repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 160 events form a possible entity-continuous temporal sequence over 394 seconds. Analyst validation is required.

- 2026-01-20 02:16:35+00:00: log:000113 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:36+00:00: log:000114 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000116 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000117 [windows_event] on DESKTOP-39DIRD1
- 2026-01-20 02:17:10+00:00: log:000314 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:10+00:00: log:000315 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:13+00:00: log:000316 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:14+00:00: log:000317 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:14+00:00: log:000318 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:14+00:00: log:000319 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:14+00:00: log:000320 [process_terminate] on DESKTOP-39DIRD1
- 2026-01-20 02:17:15+00:00: log:000321 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:25+00:00: log:000328 [process_terminate] on DESKTOP-39DIRD1
- 2026-01-20 02:17:27+00:00: log:000329 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:27+00:00: log:000330 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:27+00:00: log:000331 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:27+00:00: log:000332 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:28+00:00: log:000333 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:29+00:00: log:000334 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:29+00:00: log:000335 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:29+00:00: log:000336 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:29+00:00: log:000337 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:29+00:00: log:000338 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:30+00:00: log:000339 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:30+00:00: log:000340 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00002

- Candidate score: 71.68
- Events: 83
- Duration: 438 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_name_resolution|repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 83 events form a possible entity-continuous temporal sequence over 438 seconds. Analyst validation is required.

- 2026-01-20 02:15:09+00:00: log:000002 [dns_query] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000036 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:23+00:00: log:000100 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:24+00:00: log:000101 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:25+00:00: log:000102 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:34+00:00: log:000105 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:38+00:00: log:000106 [dns_query] on DESKTOP-39DIRD1
- 2026-01-20 02:16:23+00:00: log:000110 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:24+00:00: log:000111 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:25+00:00: log:000112 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:23+00:00: log:000325 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:24+00:00: log:000326 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:17:25+00:00: log:000327 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:23+00:00: log:000359 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:24+00:00: log:000360 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:25+00:00: log:000362 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:33+00:00: log:000387 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:34+00:00: log:000388 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000620 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000621 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000622 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000623 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000624 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000625 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000648 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00030

- Candidate score: 64.822
- Events: 3
- Duration: 198 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 198 seconds. Analyst validation is required.

- 2026-01-20 02:18:44+00:00: log:000470 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:20:59+00:00: log:000788 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:22:02+00:00: log:000803 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00029

- Candidate score: 64.818
- Events: 3
- Duration: 198 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 198 seconds. Analyst validation is required.

- 2026-01-20 02:18:44+00:00: log:000469 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:20:58+00:00: log:000787 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:22:02+00:00: log:000802 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00003

- Candidate score: 63.978
- Events: 58
- Duration: 5 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 58 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2026-01-20 02:15:12+00:00: log:000037 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000038 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000039 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000040 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000041 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000042 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:12+00:00: log:000043 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000044 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000045 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000046 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000047 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000048 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000049 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000050 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000051 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000052 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000053 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000054 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000055 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000056 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000057 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000058 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000059 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000060 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:13+00:00: log:000061 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00028

- Candidate score: 61.915
- Events: 18
- Duration: 55 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_termination|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 18 events form a possible entity-continuous temporal sequence over 55 seconds. Analyst validation is required.

- 2026-01-20 02:18:43+00:00: log:000465 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:43+00:00: log:000466 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:43+00:00: log:000467 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:43+00:00: log:000468 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000472 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000473 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000474 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000475 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000542 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000543 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000544 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:46+00:00: log:000545 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000546 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000547 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000548 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:19:38+00:00: log:000710 [process_terminate] on DESKTOP-39DIRD1
- 2026-01-20 02:19:38+00:00: log:000711 [process_terminate] on DESKTOP-39DIRD1
- 2026-01-20 02:19:38+00:00: log:000712 [process_terminate] on DESKTOP-39DIRD1

## candidate_chain:00001

- Candidate score: 60.751
- Events: 34
- Duration: 3 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 34 events form a possible entity-continuous temporal sequence over 3 seconds. Analyst validation is required.

- 2026-01-20 02:15:09+00:00: log:000001 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:09+00:00: log:000003 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000004 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000005 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000006 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000007 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000008 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000009 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000010 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000011 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000012 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000013 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000014 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000015 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:10+00:00: log:000016 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000017 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000018 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000019 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000020 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000021 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000022 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000023 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000024 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000025 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:15:11+00:00: log:000026 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00035

- Candidate score: 60.499
- Events: 16
- Duration: 1 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 16 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2026-01-20 02:23:14+00:00: log:000817 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:14+00:00: log:000818 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:14+00:00: log:000819 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:14+00:00: log:000820 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000821 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000822 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000823 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000824 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000825 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000826 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000827 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000828 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000829 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000830 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000831 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:23:15+00:00: log:000832 [process_create] on DESKTOP-39DIRD1

## candidate_chain:00032

- Candidate score: 57.02
- Events: 4
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:18:48+00:00: log:000634 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000635 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000636 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000637 [registry_value_set] on DESKTOP-39DIRD1

## candidate_chain:00033

- Candidate score: 57.02
- Events: 4
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:18:48+00:00: log:000641 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000642 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000643 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000644 [registry_value_set] on DESKTOP-39DIRD1

## candidate_chain:00031

- Candidate score: 56.215
- Events: 17
- Duration: 1 seconds
- Behavior transitions: file_activity_to_process_execution|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 17 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2026-01-20 02:18:47+00:00: log:000616 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000617 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:47+00:00: log:000619 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000626 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000627 [process_create] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000628 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000629 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000630 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000631 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000632 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000633 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000638 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000639 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000640 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000645 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000646 [registry_value_set] on DESKTOP-39DIRD1
- 2026-01-20 02:18:48+00:00: log:000647 [registry_value_set] on DESKTOP-39DIRD1

## candidate_chain:00009

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:41+00:00: log:000119 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000120 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00010

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:41+00:00: log:000123 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000124 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00011

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:41+00:00: log:000125 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000126 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00012

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:41+00:00: log:000127 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000128 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00013

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:41+00:00: log:000129 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000130 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00014

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:41+00:00: log:000131 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:41+00:00: log:000132 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00016

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:42+00:00: log:000135 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:42+00:00: log:000136 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00017

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:42+00:00: log:000137 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:42+00:00: log:000139 [windows_event] on DESKTOP-39DIRD1

## candidate_chain:00018

- Candidate score: 54.236
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2026-01-20 02:16:42+00:00: log:000138 [file_create] on DESKTOP-39DIRD1
- 2026-01-20 02:16:42+00:00: log:000140 [windows_event] on DESKTOP-39DIRD1


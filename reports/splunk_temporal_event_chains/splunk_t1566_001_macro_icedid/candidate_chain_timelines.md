# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00007

- Candidate score: 66.069
- Events: 4
- Duration: 41 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 41 seconds. Analyst validation is required.

- 2021-04-22 16:42:51+00:00: log:000104 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:51+00:00: log:000105 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:32+00:00: log:003463 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:32+00:00: log:003464 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00003

- Candidate score: 65.016
- Events: 53
- Duration: 74 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 53 events form a possible entity-continuous temporal sequence over 74 seconds. Analyst validation is required.

- 2021-04-22 16:42:42+00:00: log:000049 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:42:47+00:00: log:000080 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:42:52+00:00: log:000112 [process_create] on win-dc-982.attackrange.local
- 2021-04-22 16:42:52+00:00: log:000113 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:52+00:00: log:000114 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:52+00:00: log:000119 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:52+00:00: log:000125 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000153 [process_create] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000154 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000156 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000160 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000170 [process_create] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000171 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000172 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:56+00:00: log:000177 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:57+00:00: log:000188 [process_create] on win-dc-982.attackrange.local
- 2021-04-22 16:42:57+00:00: log:000192 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:42:57+00:00: log:000201 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:42:57+00:00: log:000202 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002106 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002108 [process_create] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002114 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002323 [process_access] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002332 [process_create] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002337 [process_access] on win-dc-982.attackrange.local

## candidate_chain:00008

- Candidate score: 62.473
- Events: 4
- Duration: 60 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 60 seconds. Analyst validation is required.

- 2021-04-22 16:42:52+00:00: log:000111 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:22+00:00: log:003367 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:22+00:00: log:003368 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:43:52+00:00: log:003611 [windows_event] on win-dc-982.attackrange.local

## candidate_chain:00005

- Candidate score: 62.406
- Events: 5
- Duration: 57 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 57 seconds. Analyst validation is required.

- 2021-04-22 16:42:45+00:00: log:000065 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000502 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:14+00:00: log:002936 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:32+00:00: log:003467 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:42+00:00: log:003539 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00033

- Candidate score: 61.538
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-04-22 16:43:32+00:00: log:003435 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:32+00:00: log:003436 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00009

- Candidate score: 60.912
- Events: 10
- Duration: 10 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 10 seconds. Analyst validation is required.

- 2021-04-22 16:42:54+00:00: log:000132 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:54+00:00: log:000135 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001604 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001884 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:59+00:00: log:002095 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002104 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002105 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:02+00:00: log:002347 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:03+00:00: log:002368 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:04+00:00: log:002407 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00025

- Candidate score: 60.511
- Events: 55
- Duration: 1 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 55 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2021-04-22 16:43:08+00:00: log:002698 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002699 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002700 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002701 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002702 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002703 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002705 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002706 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002707 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002708 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002709 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002710 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002711 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002712 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002713 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002714 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002715 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002716 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002717 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002718 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002719 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002720 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002721 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002722 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002723 [windows_event] on win-dc-982.attackrange.local

## candidate_chain:00014

- Candidate score: 59.11
- Events: 19
- Duration: 49 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 19 events form a possible entity-continuous temporal sequence over 49 seconds. Analyst validation is required.

- 2021-04-22 16:42:58+00:00: log:000463 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000484 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000485 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000532 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000578 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000579 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000625 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002117 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:03+00:00: log:002370 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:43:03+00:00: log:002371 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:43:03+00:00: log:002398 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002473 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002498 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002499 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002561 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002579 [process_access] on win-host-5.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002688 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002697 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:43:47+00:00: log:003572 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00002

- Candidate score: 58.932
- Events: 10
- Duration: 68 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_network_activity|repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 68 seconds. Analyst validation is required.

- 2021-04-22 16:42:41+00:00: log:000005 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:41+00:00: log:000006 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:42:45+00:00: log:000068 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:49+00:00: log:000095 [windows_event] on win-dc-982.attackrange.local
- 2021-04-22 16:43:13+00:00: log:002832 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:20+00:00: log:003301 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:40+00:00: log:003528 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:43:41+00:00: log:003530 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:41+00:00: log:003531 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:43:49+00:00: log:003590 [windows_event] on win-dc-982.attackrange.local

## candidate_chain:00001

- Candidate score: 58.376
- Events: 13
- Duration: 66 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 13 events form a possible entity-continuous temporal sequence over 66 seconds. Analyst validation is required.

- 2021-04-22 16:42:39+00:00: log:000001 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:44+00:00: log:000062 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:50+00:00: log:000103 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:42:55+00:00: log:000149 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002328 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:06+00:00: log:002687 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:12+00:00: log:002825 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:17+00:00: log:003099 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:23+00:00: log:003379 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:29+00:00: log:003420 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:34+00:00: log:003488 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:40+00:00: log:003527 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:45+00:00: log:003563 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00031

- Candidate score: 58.354
- Events: 6
- Duration: 22 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 22 seconds. Analyst validation is required.

- 2021-04-22 16:43:25+00:00: log:003388 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:25+00:00: log:003389 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:32+00:00: log:003434 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:32+00:00: log:003437 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:47+00:00: log:003575 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:47+00:00: log:003576 [network_connection] on win-dc-982.attackrange.local

## candidate_chain:00035

- Candidate score: 58.197
- Events: 6
- Duration: 4 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 4 seconds. Analyst validation is required.

- 2021-04-22 16:43:47+00:00: log:003573 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:47+00:00: log:003574 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:47+00:00: log:003577 [network_connection] on win-dc-982.attackrange.local
- 2021-04-22 16:43:51+00:00: log:003606 [registry_value_set] on win-dc-982.attackrange.local
- 2021-04-22 16:43:51+00:00: log:003607 [registry_value_set] on win-dc-982.attackrange.local
- 2021-04-22 16:43:51+00:00: log:003608 [registry_value_set] on win-dc-982.attackrange.local

## candidate_chain:00022

- Candidate score: 57.115
- Events: 3
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-04-22 16:43:03+00:00: log:002400 [registry_value_set] on win-host-5.attackrange.local
- 2021-04-22 16:43:03+00:00: log:002401 [registry_create_delete] on win-host-5.attackrange.local
- 2021-04-22 16:43:03+00:00: log:002402 [registry_create_delete] on win-host-5.attackrange.local

## candidate_chain:00011

- Candidate score: 54.741
- Events: 4
- Duration: 1 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2021-04-22 16:42:57+00:00: log:000200 [process_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:57+00:00: log:000206 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000207 [network_connection] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000208 [process_access] on win-host-5.attackrange.local

## candidate_chain:00026

- Candidate score: 52.514
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-04-22 16:43:08+00:00: log:002757 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002764 [windows_event] on win-host-5.attackrange.local

## candidate_chain:00028

- Candidate score: 52.514
- Events: 2
- Duration: 0 seconds
- Behavior transitions: none
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-04-22 16:43:08+00:00: log:002781 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002782 [windows_event] on win-host-5.attackrange.local

## candidate_chain:00027

- Candidate score: 51.983
- Events: 4
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-04-22 16:43:08+00:00: log:002770 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002773 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002783 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:08+00:00: log:002794 [windows_event] on win-host-5.attackrange.local

## candidate_chain:00019

- Candidate score: 51.512
- Events: 6
- Duration: 1 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2021-04-22 16:42:58+00:00: log:000972 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000991 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:58+00:00: log:000992 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001010 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001012 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001019 [windows_event] on win-host-5.attackrange.local

## candidate_chain:00021

- Candidate score: 48.434
- Events: 23
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 23 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-04-22 16:43:01+00:00: log:002122 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002129 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002134 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002135 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002140 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002142 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002143 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002144 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002145 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002147 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002148 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002150 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002151 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002154 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002160 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002161 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002163 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002164 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002167 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002174 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002179 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002184 [image_load] on win-host-5.attackrange.local
- 2021-04-22 16:43:01+00:00: log:002194 [image_load] on win-host-5.attackrange.local

## candidate_chain:00020

- Candidate score: 47.585
- Events: 8
- Duration: 34 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 8 events form a possible entity-continuous temporal sequence over 34 seconds. Analyst validation is required.

- 2021-04-22 16:42:59+00:00: log:001243 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001246 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001247 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:42:59+00:00: log:001248 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:33+00:00: log:003472 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:33+00:00: log:003473 [windows_event] on win-host-5.attackrange.local
- 2021-04-22 16:43:33+00:00: log:003474 [file_create] on win-host-5.attackrange.local
- 2021-04-22 16:43:33+00:00: log:003476 [windows_event] on win-host-5.attackrange.local


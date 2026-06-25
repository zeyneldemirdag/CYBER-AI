# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00037

- Candidate score: 70.0
- Events: 4
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-11-15 19:39:11+00:00: log:002671 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:39:11+00:00: log:002672 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:39:11+00:00: log:002673 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:39:11+00:00: log:002675 [network_connection] on win-host-987.attackrange.local

## candidate_chain:00014

- Candidate score: 69.6
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-11-15 19:36:14+00:00: log:000683 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:14+00:00: log:000684 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00008

- Candidate score: 63.935
- Events: 10
- Duration: 249 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 249 seconds. Analyst validation is required.

- 2021-11-15 19:35:43+00:00: log:000202 [windows_event] on win-host-987.attackrange.local
- 2021-11-15 19:35:52+00:00: log:000230 [windows_event] on win-dc-128.attackrange.local
- 2021-11-15 19:36:43+00:00: log:000851 [windows_event] on win-host-987.attackrange.local
- 2021-11-15 19:36:52+00:00: log:000903 [windows_event] on win-dc-128.attackrange.local
- 2021-11-15 19:37:43+00:00: log:001542 [windows_event] on win-host-987.attackrange.local
- 2021-11-15 19:37:52+00:00: log:001571 [windows_event] on win-dc-128.attackrange.local
- 2021-11-15 19:38:43+00:00: log:002191 [windows_event] on win-host-987.attackrange.local
- 2021-11-15 19:38:52+00:00: log:002218 [windows_event] on win-dc-128.attackrange.local
- 2021-11-15 19:39:43+00:00: log:002875 [windows_event] on win-host-987.attackrange.local
- 2021-11-15 19:39:52+00:00: log:002899 [windows_event] on win-dc-128.attackrange.local

## candidate_chain:00029

- Candidate score: 63.392
- Events: 6
- Duration: 125 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 125 seconds. Analyst validation is required.

- 2021-11-15 19:38:10+00:00: log:001996 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:39:34+00:00: log:002845 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:39:34+00:00: log:002846 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:40:15+00:00: log:003481 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:40:15+00:00: log:003482 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:40:15+00:00: log:003484 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00012

- Candidate score: 63.392
- Events: 5
- Duration: 240 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 240 seconds. Analyst validation is required.

- 2021-11-15 19:35:58+00:00: log:000618 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:58+00:00: log:001318 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:37:58+00:00: log:001962 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:38:58+00:00: log:002637 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:39:58+00:00: log:003300 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00005

- Candidate score: 60.552
- Events: 67
- Duration: 296 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 67 events form a possible entity-continuous temporal sequence over 296 seconds. Analyst validation is required.

- 2021-11-15 19:35:20+00:00: log:000072 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:25+00:00: log:000115 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:35:25+00:00: log:000117 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:25+00:00: log:000125 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:26+00:00: log:000127 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:26+00:00: log:000130 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:35:26+00:00: log:000131 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:26+00:00: log:000132 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:26+00:00: log:000141 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:26+00:00: log:000144 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:27+00:00: log:000146 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:35:27+00:00: log:000147 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:27+00:00: log:000150 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:27+00:00: log:000151 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:35:32+00:00: log:000174 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:37+00:00: log:000187 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:43+00:00: log:000204 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:46+00:00: log:000211 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:48+00:00: log:000221 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:54+00:00: log:000449 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:35:59+00:00: log:000625 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:05+00:00: log:000643 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:11+00:00: log:000658 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:16+00:00: log:000707 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:21+00:00: log:000734 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00049

- Candidate score: 58.823
- Events: 14
- Duration: 6 seconds
- Behavior transitions: process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 14 events form a possible entity-continuous temporal sequence over 6 seconds. Analyst validation is required.

- 2021-11-15 19:39:55+00:00: log:003175 [process_access] on win-dc-128.attackrange.local
- 2021-11-15 19:39:55+00:00: log:003177 [process_access] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003303 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003305 [image_load] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003306 [image_load] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003307 [image_load] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003309 [image_load] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003315 [image_load] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003316 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:39:59+00:00: log:003317 [process_access] on win-dc-128.attackrange.local
- 2021-11-15 19:40:00+00:00: log:003392 [file_create] on win-dc-128.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003405 [windows_event] on win-dc-128.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003409 [windows_event] on win-dc-128.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003462 [windows_event] on win-dc-128.attackrange.local

## candidate_chain:00028

- Candidate score: 58.068
- Events: 6
- Duration: 13 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 13 seconds. Analyst validation is required.

- 2021-11-15 19:37:57+00:00: log:001955 [registry_value_set] on win-dc-128.attackrange.local
- 2021-11-15 19:37:57+00:00: log:001956 [registry_value_set] on win-dc-128.attackrange.local
- 2021-11-15 19:37:57+00:00: log:001957 [registry_value_set] on win-dc-128.attackrange.local
- 2021-11-15 19:38:10+00:00: log:001997 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:38:10+00:00: log:001999 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:38:10+00:00: log:002001 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00013

- Candidate score: 57.674
- Events: 17
- Duration: 257 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 17 events form a possible entity-continuous temporal sequence over 257 seconds. Analyst validation is required.

- 2021-11-15 19:35:58+00:00: log:000619 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:13+00:00: log:000665 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:36:13+00:00: log:000666 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:13+00:00: log:000667 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:13+00:00: log:000677 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:14+00:00: log:000679 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:14+00:00: log:000680 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:14+00:00: log:000681 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:14+00:00: log:000682 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:36:58+00:00: log:001317 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:37:58+00:00: log:001961 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:38:10+00:00: log:001998 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:38:10+00:00: log:002000 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:38:58+00:00: log:002636 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:39:58+00:00: log:003299 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:40:15+00:00: log:003483 [network_connection] on win-dc-128.attackrange.local
- 2021-11-15 19:40:15+00:00: log:003485 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00001

- Candidate score: 55.306
- Events: 53
- Duration: 293 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 53 events form a possible entity-continuous temporal sequence over 293 seconds. Analyst validation is required.

- 2021-11-15 19:34:39+00:00: log:000001 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:34:45+00:00: log:000002 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:34:51+00:00: log:000004 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:34:56+00:00: log:000005 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:02+00:00: log:000006 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:08+00:00: log:000010 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:13+00:00: log:000023 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:19+00:00: log:000065 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:25+00:00: log:000111 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:30+00:00: log:000166 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:35+00:00: log:000180 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:41+00:00: log:000195 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:47+00:00: log:000216 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:53+00:00: log:000283 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:35:59+00:00: log:000622 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:04+00:00: log:000638 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:10+00:00: log:000653 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:16+00:00: log:000705 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:21+00:00: log:000718 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:27+00:00: log:000790 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:33+00:00: log:000821 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:39+00:00: log:000839 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:44+00:00: log:000854 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:49+00:00: log:000897 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:36:55+00:00: log:001120 [network_connection] on win-host-987.attackrange.local

## candidate_chain:00009

- Candidate score: 53.668
- Events: 3
- Duration: 81 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 81 seconds. Analyst validation is required.

- 2021-11-15 19:35:46+00:00: log:000213 [registry_value_set] on win-dc-128.attackrange.local
- 2021-11-15 19:36:54+00:00: log:001059 [registry_value_set] on win-dc-128.attackrange.local
- 2021-11-15 19:37:07+00:00: log:001348 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00048

- Candidate score: 51.596
- Events: 5
- Duration: 5 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2021-11-15 19:39:55+00:00: log:003121 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:39:55+00:00: log:003178 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:39:56+00:00: log:003243 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:39:56+00:00: log:003246 [process_access] on win-dc-128.attackrange.local
- 2021-11-15 19:40:00+00:00: log:003367 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00019

- Candidate score: 51.593
- Events: 5
- Duration: 5 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2021-11-15 19:36:55+00:00: log:001121 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:36:55+00:00: log:001207 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:36:55+00:00: log:001209 [process_access] on win-dc-128.attackrange.local
- 2021-11-15 19:36:56+00:00: log:001259 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:37:00+00:00: log:001323 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00018

- Candidate score: 50.65
- Events: 13
- Duration: 21 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 13 events form a possible entity-continuous temporal sequence over 21 seconds. Analyst validation is required.

- 2021-11-15 19:36:25+00:00: log:000761 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:36:25+00:00: log:000762 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:25+00:00: log:000763 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:25+00:00: log:000769 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:26+00:00: log:000775 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:36:26+00:00: log:000776 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:26+00:00: log:000777 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:26+00:00: log:000787 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:27+00:00: log:000791 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:36:27+00:00: log:000792 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:27+00:00: log:000793 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:27+00:00: log:000804 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:36:46+00:00: log:000860 [network_connection] on win-host-987.attackrange.local

## candidate_chain:00024

- Candidate score: 50.65
- Events: 13
- Duration: 21 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 13 events form a possible entity-continuous temporal sequence over 21 seconds. Analyst validation is required.

- 2021-11-15 19:37:25+00:00: log:001455 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:37:25+00:00: log:001457 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:25+00:00: log:001459 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:25+00:00: log:001466 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:26+00:00: log:001470 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:37:26+00:00: log:001471 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:26+00:00: log:001472 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:26+00:00: log:001477 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:27+00:00: log:001487 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:37:27+00:00: log:001489 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:27+00:00: log:001490 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:27+00:00: log:001498 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:37:46+00:00: log:001553 [network_connection] on win-host-987.attackrange.local

## candidate_chain:00034

- Candidate score: 50.65
- Events: 13
- Duration: 21 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 13 events form a possible entity-continuous temporal sequence over 21 seconds. Analyst validation is required.

- 2021-11-15 19:38:25+00:00: log:002101 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:38:25+00:00: log:002102 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:25+00:00: log:002109 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:25+00:00: log:002110 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:26+00:00: log:002117 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:38:26+00:00: log:002120 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:26+00:00: log:002121 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:26+00:00: log:002129 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:27+00:00: log:002132 [process_create] on win-host-987.attackrange.local
- 2021-11-15 19:38:27+00:00: log:002133 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:27+00:00: log:002134 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:27+00:00: log:002144 [process_access] on win-host-987.attackrange.local
- 2021-11-15 19:38:46+00:00: log:002198 [network_connection] on win-host-987.attackrange.local

## candidate_chain:00011

- Candidate score: 50.64
- Events: 4
- Duration: 5 seconds
- Behavior transitions: process_execution_to_network_activity
- Shared entity types: Host|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2021-11-15 19:35:55+00:00: log:000451 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:35:56+00:00: log:000505 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:35:56+00:00: log:000561 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:36:00+00:00: log:000627 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00027

- Candidate score: 50.637
- Events: 4
- Duration: 5 seconds
- Behavior transitions: process_execution_to_network_activity
- Shared entity types: Host|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2021-11-15 19:37:55+00:00: log:001788 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:37:55+00:00: log:001847 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:37:56+00:00: log:001902 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:38:00+00:00: log:001967 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00036

- Candidate score: 50.637
- Events: 4
- Duration: 5 seconds
- Behavior transitions: process_execution_to_network_activity
- Shared entity types: Host|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2021-11-15 19:38:55+00:00: log:002442 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:38:55+00:00: log:002494 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:38:56+00:00: log:002549 [process_create] on win-dc-128.attackrange.local
- 2021-11-15 19:39:00+00:00: log:002641 [network_connection] on win-dc-128.attackrange.local

## candidate_chain:00046

- Candidate score: 50.544
- Events: 13
- Duration: 27 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 13 events form a possible entity-continuous temporal sequence over 27 seconds. Analyst validation is required.

- 2021-11-15 19:39:34+00:00: log:002847 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:39:34+00:00: log:002848 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:39:34+00:00: log:002849 [network_connection] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003439 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003440 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003441 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003442 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003443 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003444 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003445 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003446 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003447 [registry_value_set] on win-host-987.attackrange.local
- 2021-11-15 19:40:01+00:00: log:003448 [registry_value_set] on win-host-987.attackrange.local


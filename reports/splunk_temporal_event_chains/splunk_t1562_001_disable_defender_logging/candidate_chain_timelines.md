# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00010

- Candidate score: 68.538
- Events: 52
- Duration: 240 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 52 events form a possible entity-continuous temporal sequence over 240 seconds. Analyst validation is required.

- 2022-06-07 09:02:29+00:00: log:000082 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:02:29+00:00: log:000083 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:29+00:00: log:000084 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:29+00:00: log:000085 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:02:30+00:00: log:000103 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:02:30+00:00: log:000113 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:02:50+00:00: log:000182 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:50+00:00: log:000183 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:50+00:00: log:000184 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:50+00:00: log:000185 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:50+00:00: log:000187 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:50+00:00: log:000188 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:56+00:00: log:000212 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:56+00:00: log:000213 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:56+00:00: log:000221 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:56+00:00: log:000222 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000223 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000238 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000239 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000240 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000243 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000244 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000245 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:57+00:00: log:000249 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:58+00:00: log:000274 [network_connection] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00032

- Candidate score: 67.116
- Events: 3
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2022-06-07 09:04:22+00:00: log:000725 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:22+00:00: log:000726 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:22+00:00: log:000727 [network_connection] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00020

- Candidate score: 64.196
- Events: 10
- Duration: 252 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 252 seconds. Analyst validation is required.

- 2022-06-07 09:03:02+00:00: log:000307 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:14+00:00: log:000333 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:04:02+00:00: log:000658 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:14+00:00: log:000705 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:05:02+00:00: log:001087 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:14+00:00: log:001113 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:06:02+00:00: log:001437 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:14+00:00: log:001471 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:07:02+00:00: log:001879 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:07:14+00:00: log:001904 [windows_event] on win-host-ct-attack-range-726

## candidate_chain:00033

- Candidate score: 62.898
- Events: 74
- Duration: 157 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 74 events form a possible entity-continuous temporal sequence over 157 seconds. Analyst validation is required.

- 2022-06-07 09:04:23+00:00: log:000733 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000739 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000743 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000744 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000746 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000747 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000748 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000750 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000755 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000756 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000757 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000761 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000763 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000765 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000770 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000771 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000772 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000773 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000774 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000776 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000781 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000782 [registry_create_delete] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000783 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000785 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:23+00:00: log:000790 [process_create] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00001

- Candidate score: 59.698
- Events: 57
- Duration: 295 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 57 events form a possible entity-continuous temporal sequence over 295 seconds. Analyst validation is required.

- 2022-06-07 09:02:17+00:00: log:000001 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:23+00:00: log:000015 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:29+00:00: log:000098 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:02:29+00:00: log:000100 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:29+00:00: log:000101 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:02:34+00:00: log:000142 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:39+00:00: log:000153 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:45+00:00: log:000170 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:51+00:00: log:000194 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:57+00:00: log:000241 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:02:59+00:00: log:000276 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:59+00:00: log:000278 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:03+00:00: log:000311 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:09+00:00: log:000324 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:14+00:00: log:000336 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:20+00:00: log:000349 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:26+00:00: log:000377 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:31+00:00: log:000464 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:37+00:00: log:000491 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:43+00:00: log:000505 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:49+00:00: log:000524 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:03:55+00:00: log:000573 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:04:01+00:00: log:000655 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:04:07+00:00: log:000676 [network_connection] on win-host-ct-attack-range-726
- 2022-06-07 09:04:12+00:00: log:000700 [network_connection] on win-host-ct-attack-range-726

## candidate_chain:00002

- Candidate score: 55.48
- Events: 54
- Duration: 292 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 54 events form a possible entity-continuous temporal sequence over 292 seconds. Analyst validation is required.

- 2022-06-07 09:02:19+00:00: log:000005 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:25+00:00: log:000019 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:31+00:00: log:000121 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:37+00:00: log:000148 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:42+00:00: log:000161 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:47+00:00: log:000176 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:53+00:00: log:000198 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:59+00:00: log:000291 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:04+00:00: log:000313 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:09+00:00: log:000323 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:14+00:00: log:000335 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:20+00:00: log:000347 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:26+00:00: log:000375 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:32+00:00: log:000467 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:38+00:00: log:000493 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:44+00:00: log:000508 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:49+00:00: log:000522 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:54+00:00: log:000570 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:59+00:00: log:000642 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:05+00:00: log:000664 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:10+00:00: log:000688 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:15+00:00: log:000708 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:20+00:00: log:000722 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:26+00:00: log:000839 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:32+00:00: log:000929 [network_connection] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00013

- Candidate score: 50.991
- Events: 10
- Duration: 247 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 247 seconds. Analyst validation is required.

- 2022-06-07 09:02:43+00:00: log:000164 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:02:44+00:00: log:000167 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:03:45+00:00: log:000511 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:03:46+00:00: log:000512 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:04:46+00:00: log:000976 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:04:47+00:00: log:000979 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:05:48+00:00: log:001303 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:05:49+00:00: log:001307 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:06:49+00:00: log:001660 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:06:50+00:00: log:001663 [windows_event] on win-host-ct-attack-range-726

## candidate_chain:00014

- Candidate score: 50.97
- Events: 10
- Duration: 247 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 247 seconds. Analyst validation is required.

- 2022-06-07 09:02:46+00:00: log:000172 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:47+00:00: log:000175 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:47+00:00: log:000517 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:48+00:00: log:000520 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:49+00:00: log:000994 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:50+00:00: log:000997 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:50+00:00: log:001310 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:51+00:00: log:001350 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:52+00:00: log:001667 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:53+00:00: log:001670 [windows_event] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00019

- Candidate score: 50.641
- Events: 11
- Duration: 87 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 11 events form a possible entity-continuous temporal sequence over 87 seconds. Analyst validation is required.

- 2022-06-07 09:02:59+00:00: log:000300 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:30+00:00: log:000458 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:03:30+00:00: log:000459 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:03:32+00:00: log:000469 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:03:32+00:00: log:000470 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:03:32+00:00: log:000471 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:03:32+00:00: log:000473 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:03:40+00:00: log:000497 [network_connection] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:56+00:00: log:000585 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:56+00:00: log:000586 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:26+00:00: log:000825 [network_connection] on win-host-ct-attack-range-726

## candidate_chain:00067

- Candidate score: 50.292
- Events: 10
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2022-06-07 09:07:15+00:00: log:001907 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001908 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001909 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001910 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001911 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001912 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001913 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001914 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001915 [registry_value_set] on win-host-ct-attack-range-726
- 2022-06-07 09:07:15+00:00: log:001916 [registry_value_set] on win-host-ct-attack-range-726

## candidate_chain:00051

- Candidate score: 49.91
- Events: 9
- Duration: 56 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 9 events form a possible entity-continuous temporal sequence over 56 seconds. Analyst validation is required.

- 2022-06-07 09:05:30+00:00: log:001236 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:05:30+00:00: log:001237 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:05:32+00:00: log:001257 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:05:32+00:00: log:001258 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:05:58+00:00: log:001401 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:58+00:00: log:001406 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:59+00:00: log:001423 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:59+00:00: log:001424 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:26+00:00: log:001498 [network_connection] on win-host-ct-attack-range-726

## candidate_chain:00011

- Candidate score: 49.872
- Events: 9
- Duration: 56 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 9 events form a possible entity-continuous temporal sequence over 56 seconds. Analyst validation is required.

- 2022-06-07 09:02:30+00:00: log:000115 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:02:30+00:00: log:000116 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:02:32+00:00: log:000136 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:02:56+00:00: log:000214 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:56+00:00: log:000219 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:59+00:00: log:000293 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:59+00:00: log:000294 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:02:59+00:00: log:000299 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:26+00:00: log:000359 [network_connection] on win-host-ct-attack-range-726

## candidate_chain:00038

- Candidate score: 49.872
- Events: 9
- Duration: 56 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 9 events form a possible entity-continuous temporal sequence over 56 seconds. Analyst validation is required.

- 2022-06-07 09:04:30+00:00: log:000920 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:04:30+00:00: log:000923 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:04:32+00:00: log:000942 [process_create] on win-host-ct-attack-range-726
- 2022-06-07 09:04:56+00:00: log:001021 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:56+00:00: log:001024 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:59+00:00: log:001072 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:59+00:00: log:001073 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:59+00:00: log:001074 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:26+00:00: log:001142 [network_connection] on win-host-ct-attack-range-726

## candidate_chain:00046

- Candidate score: 49.379
- Events: 4
- Duration: 41 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 41 seconds. Analyst validation is required.

- 2022-06-07 09:04:59+00:00: log:001079 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:32+00:00: log:001255 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:05:32+00:00: log:001256 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:05:40+00:00: log:001277 [network_connection] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00056

- Candidate score: 49.362
- Events: 5
- Duration: 41 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 41 seconds. Analyst validation is required.

- 2022-06-07 09:05:59+00:00: log:001426 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:59+00:00: log:001429 [process_access] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:32+00:00: log:001603 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:06:32+00:00: log:001606 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:06:40+00:00: log:001638 [network_connection] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00031

- Candidate score: 49.271
- Events: 5
- Duration: 41 seconds
- Behavior transitions: process_execution_to_network_activity|process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 41 seconds. Analyst validation is required.

- 2022-06-07 09:03:59+00:00: log:000641 [process_create] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:32+00:00: log:000931 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:04:32+00:00: log:000932 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:04:32+00:00: log:000940 [process_access] on win-host-ct-attack-range-726
- 2022-06-07 09:04:40+00:00: log:000959 [network_connection] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00009

- Candidate score: 48.962
- Events: 10
- Duration: 270 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 270 seconds. Analyst validation is required.

- 2022-06-07 09:02:28+00:00: log:000069 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:02:57+00:00: log:000242 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:03:28+00:00: log:000408 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:03:58+00:00: log:000613 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:04:27+00:00: log:000871 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:04:58+00:00: log:001050 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:05:28+00:00: log:001189 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:05:58+00:00: log:001400 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:06:27+00:00: log:001532 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:06:58+00:00: log:001752 [windows_event] on win-host-ct-attack-range-726

## candidate_chain:00012

- Candidate score: 48.941
- Events: 10
- Duration: 270 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 270 seconds. Analyst validation is required.

- 2022-06-07 09:02:30+00:00: log:000117 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:00+00:00: log:000302 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:30+00:00: log:000461 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:01+00:00: log:000653 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:30+00:00: log:000922 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:00+00:00: log:001082 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:30+00:00: log:001241 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:01+00:00: log:001433 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:30+00:00: log:001594 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:07:00+00:00: log:001873 [windows_event] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00005

- Candidate score: 48.642
- Events: 10
- Duration: 255 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 255 seconds. Analyst validation is required.

- 2022-06-07 09:02:26+00:00: log:000036 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:02:40+00:00: log:000157 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:03:26+00:00: log:000376 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:03:40+00:00: log:000500 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:26+00:00: log:000840 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:04:41+00:00: log:000962 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:05:26+00:00: log:001158 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:05:41+00:00: log:001279 [windows_event] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:06:26+00:00: log:001514 [windows_event] on win-host-ct-attack-range-726
- 2022-06-07 09:06:41+00:00: log:001640 [windows_event] on win-dc-ct-attack-range-304.attackrange.local

## candidate_chain:00039

- Candidate score: 47.146
- Events: 10
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2022-06-07 09:04:47+00:00: log:000980 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000981 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000982 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000983 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000984 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000985 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000986 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000987 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000988 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local
- 2022-06-07 09:04:47+00:00: log:000989 [registry_value_set] on win-dc-ct-attack-range-304.attackrange.local


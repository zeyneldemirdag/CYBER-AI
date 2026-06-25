# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00085

- Candidate score: 78.324
- Events: 165
- Duration: 521 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_name_resolution|process_execution_to_network_activity|process_execution_to_process_interaction|process_execution_to_termination|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|Domain|File|Host|IP|Process|User
- Interpretation: 165 events form a possible entity-continuous temporal sequence over 521 seconds. Analyst validation is required.

- 2021-01-19 12:13:15+00:00: log:018566 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:13:15+00:00: log:018575 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:15+00:00: log:018576 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:15+00:00: log:018578 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018749 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018750 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018755 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018769 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018770 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018771 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:16+00:00: log:018772 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019898 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019899 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019900 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019910 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019916 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019917 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019918 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:22+00:00: log:019919 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:23+00:00: log:019933 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:13:23+00:00: log:019934 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:13:23+00:00: log:019935 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:23+00:00: log:019936 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:23+00:00: log:019937 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:13:24+00:00: log:019953 [file_create] on win-dc-397.attackrange.local

## candidate_chain:00001

- Candidate score: 73.043
- Events: 185
- Duration: 108 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 185 events form a possible entity-continuous temporal sequence over 108 seconds. Analyst validation is required.

- 2021-01-19 10:24:33+00:00: log:000007 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:33+00:00: log:000008 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:33+00:00: log:000009 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:33+00:00: log:000010 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000056 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000058 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000059 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000060 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000064 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000066 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000068 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000076 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000077 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000079 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000088 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:35+00:00: log:000089 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:36+00:00: log:000094 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:37+00:00: log:000109 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:37+00:00: log:000110 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:37+00:00: log:000111 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:37+00:00: log:000112 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:37+00:00: log:000114 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:24:37+00:00: log:000126 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:39+00:00: log:000133 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:24:39+00:00: log:000134 [file_create] on win-dc-397.attackrange.local

## candidate_chain:00086

- Candidate score: 69.589
- Events: 2
- Duration: 1 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2021-01-19 12:13:16+00:00: log:018677 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:13:17+00:00: log:018938 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00013

- Candidate score: 67.325
- Events: 47
- Duration: 9 seconds
- Behavior transitions: process_execution_to_file_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 47 events form a possible entity-continuous temporal sequence over 9 seconds. Analyst validation is required.

- 2021-01-19 10:25:36+00:00: log:001247 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001332 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001333 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001350 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:40+00:00: log:002098 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002151 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002158 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002161 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002163 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002164 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002165 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002175 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002208 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002209 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002211 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:41+00:00: log:002217 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:42+00:00: log:002323 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002334 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002339 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002340 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002341 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002358 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002359 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002369 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:43+00:00: log:002370 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00009

- Candidate score: 66.959
- Events: 7
- Duration: 14 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_process_interaction|process_execution_to_termination|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 7 events form a possible entity-continuous temporal sequence over 14 seconds. Analyst validation is required.

- 2021-01-19 10:25:22+00:00: log:001115 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:24+00:00: log:001146 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:25+00:00: log:001148 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:25+00:00: log:001149 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:25+00:00: log:001150 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:25+00:00: log:001151 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001224 [process_terminate] on win-dc-397.attackrange.local

## candidate_chain:00055

- Candidate score: 65.504
- Events: 58
- Duration: 5 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 58 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2021-01-19 10:28:04+00:00: log:003349 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003350 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003351 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003364 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003373 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003376 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003377 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003379 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003402 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003403 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:04+00:00: log:003404 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003415 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003418 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003419 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003420 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003436 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003437 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003441 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003442 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003443 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003444 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003456 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003466 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003468 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:05+00:00: log:003469 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00069

- Candidate score: 64.41
- Events: 7
- Duration: 2 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 7 events form a possible entity-continuous temporal sequence over 2 seconds. Analyst validation is required.

- 2021-01-19 10:28:16+00:00: log:004209 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:16+00:00: log:004213 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:16+00:00: log:004219 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:16+00:00: log:004220 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:17+00:00: log:004221 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:28:18+00:00: log:004258 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:18+00:00: log:004273 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00011

- Candidate score: 63.015
- Events: 9
- Duration: 32 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 9 events form a possible entity-continuous temporal sequence over 32 seconds. Analyst validation is required.

- 2021-01-19 10:25:36+00:00: log:001229 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001230 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001231 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001232 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:45+00:00: log:002470 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:25:45+00:00: log:002477 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:25:45+00:00: log:002478 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:26:08+00:00: log:002812 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:26:08+00:00: log:002816 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00057

- Candidate score: 62.923
- Events: 69
- Duration: 3 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 69 events form a possible entity-continuous temporal sequence over 3 seconds. Analyst validation is required.

- 2021-01-19 10:28:09+00:00: log:003682 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003683 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003702 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003703 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003713 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003720 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003721 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003722 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003724 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003725 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003734 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003736 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003737 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003748 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003749 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003761 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003762 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003768 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003769 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003787 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003788 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003797 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003802 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003803 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:09+00:00: log:003804 [process_create] on win-dc-397.attackrange.local

## candidate_chain:00018

- Candidate score: 62.47
- Events: 7
- Duration: 73 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 7 events form a possible entity-continuous temporal sequence over 73 seconds. Analyst validation is required.

- 2021-01-19 10:25:36+00:00: log:001299 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001302 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001303 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001330 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001662 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:25:49+00:00: log:002573 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:26:49+00:00: log:003160 [image_load] on win-dc-397.attackrange.local

## candidate_chain:00162

- Candidate score: 62.094
- Events: 16
- Duration: 550 seconds
- Behavior transitions: name_resolution_to_network_activity|process_execution_to_name_resolution|process_execution_to_network_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 16 events form a possible entity-continuous temporal sequence over 550 seconds. Analyst validation is required.

- 2021-01-19 12:15:46+00:00: log:025844 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:15:46+00:00: log:025845 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:15:46+00:00: log:025848 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:15:46+00:00: log:025849 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:16:04+00:00: log:025892 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:24:13+00:00: log:027386 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:24:13+00:00: log:027401 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:24:13+00:00: log:027424 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:24:13+00:00: log:027425 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:24:16+00:00: log:027465 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:24:16+00:00: log:027466 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:24:16+00:00: log:027467 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:24:56+00:00: log:027623 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:24:56+00:00: log:027624 [network_connection] on win-dc-397.attackrange.local
- 2021-01-19 12:24:56+00:00: log:027625 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 12:24:56+00:00: log:027626 [network_connection] on win-dc-397.attackrange.local

## candidate_chain:00019

- Candidate score: 61.593
- Events: 8
- Duration: 24 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|process_interaction_to_process_execution
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 8 events form a possible entity-continuous temporal sequence over 24 seconds. Analyst validation is required.

- 2021-01-19 10:25:36+00:00: log:001300 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001301 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001304 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:36+00:00: log:001305 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:26:00+00:00: log:002630 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:26:00+00:00: log:002631 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:26:00+00:00: log:002638 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:26:00+00:00: log:002651 [image_load] on win-dc-397.attackrange.local

## candidate_chain:00073

- Candidate score: 61.481
- Events: 6
- Duration: 0 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|process_interaction_to_process_execution
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 10:28:22+00:00: log:004427 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:22+00:00: log:004430 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:28:22+00:00: log:004431 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:22+00:00: log:004432 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:28:22+00:00: log:004434 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 10:28:22+00:00: log:004436 [image_load] on win-dc-397.attackrange.local

## candidate_chain:00004

- Candidate score: 61.119
- Events: 32
- Duration: 12 seconds
- Behavior transitions: process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 32 events form a possible entity-continuous temporal sequence over 12 seconds. Analyst validation is required.

- 2021-01-19 10:25:15+00:00: log:000754 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:15+00:00: log:000755 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000761 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000762 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000763 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000765 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000766 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000769 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000772 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000774 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000775 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000776 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000777 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000778 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000779 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000780 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000781 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000782 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000783 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000784 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:17+00:00: log:000788 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:18+00:00: log:000791 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:19+00:00: log:000818 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:19+00:00: log:000819 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:19+00:00: log:000828 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00023

- Candidate score: 60.68
- Events: 40
- Duration: 3 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 40 events form a possible entity-continuous temporal sequence over 3 seconds. Analyst validation is required.

- 2021-01-19 10:25:38+00:00: log:001912 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001913 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001924 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001926 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001938 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001940 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001962 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001963 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001968 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001981 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001982 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001988 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001997 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:001998 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:002000 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:002009 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:002010 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:002012 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:002023 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:39+00:00: log:002025 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:40+00:00: log:002039 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:40+00:00: log:002043 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:40+00:00: log:002049 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:40+00:00: log:002053 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:40+00:00: log:002055 [process_create] on win-dc-397.attackrange.local

## candidate_chain:00114

- Candidate score: 60.613
- Events: 10
- Duration: 0 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 12:15:23+00:00: log:024761 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024768 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024777 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024786 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024787 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024803 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024844 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024848 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024854 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024875 [file_create] on win-dc-397.attackrange.local

## candidate_chain:00235

- Candidate score: 60.434
- Events: 8
- Duration: 11 seconds
- Behavior transitions: process_execution_to_file_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 8 events form a possible entity-continuous temporal sequence over 11 seconds. Analyst validation is required.

- 2021-01-19 12:29:03+00:00: log:028441 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:29:03+00:00: log:028445 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:29:03+00:00: log:028452 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:29:03+00:00: log:028453 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:29:13+00:00: log:028483 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:29:14+00:00: log:028484 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:29:14+00:00: log:028485 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:29:14+00:00: log:028486 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00022

- Candidate score: 59.981
- Events: 34
- Duration: 2 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 34 events form a possible entity-continuous temporal sequence over 2 seconds. Analyst validation is required.

- 2021-01-19 10:25:37+00:00: log:001693 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001694 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001695 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001696 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001697 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001698 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001699 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001700 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001702 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001707 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:37+00:00: log:001708 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001786 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001795 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001796 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001798 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001809 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001810 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001811 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001822 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001823 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001848 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001849 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001858 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001860 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 10:25:38+00:00: log:001861 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00116

- Candidate score: 59.929
- Events: 8
- Duration: 1 seconds
- Behavior transitions: file_activity_to_process_execution|process_execution_to_file_activity|process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 8 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2021-01-19 12:15:23+00:00: log:024940 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024950 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024961 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024962 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024967 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:15:23+00:00: log:024968 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:15:24+00:00: log:025029 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 12:15:24+00:00: log:025038 [file_create] on win-dc-397.attackrange.local

## candidate_chain:00079

- Candidate score: 59.641
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 10:38:44+00:00: log:006711 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 10:38:44+00:00: log:006712 [file_create] on win-dc-397.attackrange.local


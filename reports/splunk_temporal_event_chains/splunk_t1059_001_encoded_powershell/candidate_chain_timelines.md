# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00042

- Candidate score: 65.599
- Events: 16
- Duration: 95 seconds
- Behavior transitions: process_execution_to_file_activity|process_execution_to_name_resolution|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 16 events form a possible entity-continuous temporal sequence over 95 seconds. Analyst validation is required.

- 2021-01-19 13:25:29+00:00: log:000858 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000859 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000860 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000861 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000881 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000882 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000884 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:31+00:00: log:000890 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:31+00:00: log:000891 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:31+00:00: log:000892 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:31+00:00: log:000893 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:31+00:00: log:000894 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:27:04+00:00: log:001029 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:04+00:00: log:001030 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:04+00:00: log:001031 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:04+00:00: log:001032 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00016

- Candidate score: 60.67
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:21:55+00:00: log:000223 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000224 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00019

- Candidate score: 60.67
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:21:56+00:00: log:000231 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:56+00:00: log:000232 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00041

- Candidate score: 60.67
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:25:29+00:00: log:000844 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000845 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00043

- Candidate score: 60.67
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:25:34+00:00: log:000903 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:34+00:00: log:000904 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00022

- Candidate score: 58.47
- Events: 2
- Duration: 198 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 198 seconds. Analyst validation is required.

- 2021-01-19 13:21:57+00:00: log:000329 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000699 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00008

- Candidate score: 57.799
- Events: 2
- Duration: 373 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|File|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 373 seconds. Analyst validation is required.

- 2021-01-19 13:20:30+00:00: log:000071 [file_create] on win-dc-397.attackrange.local
- 2021-01-19 13:26:43+00:00: log:001009 [file_create] on win-dc-397.attackrange.local

## candidate_chain:00014

- Candidate score: 57.367
- Events: 3
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:21:55+00:00: log:000213 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000214 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000215 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00017

- Candidate score: 57.367
- Events: 3
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:21:55+00:00: log:000225 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000226 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000227 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00018

- Candidate score: 57.367
- Events: 3
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:21:56+00:00: log:000228 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:56+00:00: log:000229 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:56+00:00: log:000230 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00020

- Candidate score: 57.367
- Events: 3
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2021-01-19 13:21:57+00:00: log:000281 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:57+00:00: log:000284 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:57+00:00: log:000285 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00021

- Candidate score: 56.359
- Events: 3
- Duration: 198 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 3 events form a possible entity-continuous temporal sequence over 198 seconds. Analyst validation is required.

- 2021-01-19 13:21:57+00:00: log:000327 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:57+00:00: log:000333 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000705 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00009

- Candidate score: 54.632
- Events: 6
- Duration: 300 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 300 seconds. Analyst validation is required.

- 2021-01-19 13:21:06+00:00: log:000072 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 13:21:06+00:00: log:000073 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 13:21:06+00:00: log:000074 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 13:26:06+00:00: log:000929 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 13:26:06+00:00: log:000930 [registry_value_set] on win-dc-397.attackrange.local
- 2021-01-19 13:26:06+00:00: log:000931 [registry_value_set] on win-dc-397.attackrange.local

## candidate_chain:00023

- Candidate score: 54.47
- Events: 4
- Duration: 198 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 198 seconds. Analyst validation is required.

- 2021-01-19 13:21:57+00:00: log:000331 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:57+00:00: log:000332 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000698 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000700 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00015

- Candidate score: 53.345
- Events: 5
- Duration: 214 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 214 seconds. Analyst validation is required.

- 2021-01-19 13:21:55+00:00: log:000220 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000221 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:55+00:00: log:000222 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000847 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:29+00:00: log:000848 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00013

- Candidate score: 52.588
- Events: 6
- Duration: 213 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 6 events form a possible entity-continuous temporal sequence over 213 seconds. Analyst validation is required.

- 2021-01-19 13:21:42+00:00: log:000181 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:42+00:00: log:000182 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:21:42+00:00: log:000183 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000706 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000707 [dns_query] on win-dc-397.attackrange.local
- 2021-01-19 13:25:15+00:00: log:000708 [dns_query] on win-dc-397.attackrange.local

## candidate_chain:00011

- Candidate score: 50.461
- Events: 24
- Duration: 239 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 24 events form a possible entity-continuous temporal sequence over 239 seconds. Analyst validation is required.

- 2021-01-19 13:21:23+00:00: log:000135 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:21:23+00:00: log:000136 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:21:23+00:00: log:000137 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:21:23+00:00: log:000138 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:21:23+00:00: log:000142 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:22:19+00:00: log:000455 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:22:19+00:00: log:000456 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:22:20+00:00: log:000457 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:22:20+00:00: log:000458 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:23:21+00:00: log:000567 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:23:22+00:00: log:000568 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:23:22+00:00: log:000569 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:23:22+00:00: log:000570 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:23:22+00:00: log:000572 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:24:19+00:00: log:000617 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:24:19+00:00: log:000620 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:24:19+00:00: log:000621 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:24:19+00:00: log:000622 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:24:19+00:00: log:000623 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:22+00:00: log:000784 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:25:22+00:00: log:000785 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:22+00:00: log:000786 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:22+00:00: log:000787 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:22+00:00: log:000791 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00029

- Candidate score: 50.325
- Events: 24
- Duration: 301 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 24 events form a possible entity-continuous temporal sequence over 301 seconds. Analyst validation is required.

- 2021-01-19 13:23:19+00:00: log:000532 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:25:19+00:00: log:000725 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:20+00:00: log:001069 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:21+00:00: log:001070 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:21+00:00: log:001071 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:21+00:00: log:001072 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:21+00:00: log:001073 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:21+00:00: log:001074 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:21+00:00: log:001075 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:18+00:00: log:001103 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:28:18+00:00: log:001104 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:18+00:00: log:001105 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:18+00:00: log:001106 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:19+00:00: log:001110 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:19+00:00: log:001118 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:28:19+00:00: log:001119 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:19+00:00: log:001120 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001121 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001122 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001128 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001129 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001130 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001131 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:20+00:00: log:001135 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00044

- Candidate score: 50.162
- Events: 24
- Duration: 120 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 24 events form a possible entity-continuous temporal sequence over 120 seconds. Analyst validation is required.

- 2021-01-19 13:26:19+00:00: log:000953 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:26:19+00:00: log:000954 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000955 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000956 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000962 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000963 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000964 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000965 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:20+00:00: log:000973 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:26:21+00:00: log:000974 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:21+00:00: log:000975 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:21+00:00: log:000976 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:19+00:00: log:001044 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:19+00:00: log:001045 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:19+00:00: log:001046 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:19+00:00: log:001047 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:19+00:00: log:001051 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:20+00:00: log:001060 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:20+00:00: log:001061 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:20+00:00: log:001062 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:20+00:00: log:001063 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:20+00:00: log:001067 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:19+00:00: log:001111 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:19+00:00: log:001114 [process_access] on win-dc-397.attackrange.local

## candidate_chain:00045

- Candidate score: 49.29
- Events: 18
- Duration: 121 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 18 events form a possible entity-continuous temporal sequence over 121 seconds. Analyst validation is required.

- 2021-01-19 13:26:21+00:00: log:000983 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:26:22+00:00: log:000984 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:26:22+00:00: log:000985 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:22+00:00: log:000986 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:22+00:00: log:000987 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:26:22+00:00: log:000991 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:18+00:00: log:001036 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:18+00:00: log:001037 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:27:18+00:00: log:001038 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:18+00:00: log:001039 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:18+00:00: log:001040 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:27:18+00:00: log:001043 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:22+00:00: log:001151 [process_create] on win-dc-397.attackrange.local
- 2021-01-19 13:28:22+00:00: log:001152 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:22+00:00: log:001153 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:22+00:00: log:001154 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:22+00:00: log:001156 [process_access] on win-dc-397.attackrange.local
- 2021-01-19 13:28:22+00:00: log:001158 [process_access] on win-dc-397.attackrange.local


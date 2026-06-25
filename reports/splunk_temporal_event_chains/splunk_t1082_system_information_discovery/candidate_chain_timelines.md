# Candidate Temporal Event Chains

This link represents temporal and entity continuity for analyst triage. It is not a confirmed attack chain, common-actor attribution, or proof of compromise.

## candidate_chain:00001

- Candidate score: 79.0
- Events: 801
- Duration: 524 seconds
- Behavior transitions: file_activity_to_process_execution|name_resolution_to_network_activity|process_execution_to_file_activity|process_execution_to_name_resolution|process_execution_to_network_activity|process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|Domain|File|Host|IP|Process|User
- Interpretation: 801 events form a possible entity-continuous temporal sequence over 524 seconds. Analyst validation is required.

- 2020-10-12 08:40:22+00:00: log:000007 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:22+00:00: log:000008 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:22+00:00: log:000009 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:22+00:00: log:000010 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000056 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000057 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000058 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000059 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000063 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000065 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000074 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000075 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000079 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000081 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000087 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000088 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000093 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000108 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000109 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000110 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000111 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000127 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:23+00:00: log:000128 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:24+00:00: log:000129 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:40:24+00:00: log:000130 [file_create] on win-dc-3574060.attackrange.local

## candidate_chain:00047

- Candidate score: 63.93
- Events: 10
- Duration: 5 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 10 events form a possible entity-continuous temporal sequence over 5 seconds. Analyst validation is required.

- 2020-10-12 08:43:21+00:00: log:005551 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:22+00:00: log:005552 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:22+00:00: log:005561 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:22+00:00: log:005562 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:24+00:00: log:005564 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:24+00:00: log:005565 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:24+00:00: log:005576 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005582 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005611 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:26+00:00: log:005659 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00037

- Candidate score: 62.821
- Events: 95
- Duration: 3 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 95 events form a possible entity-continuous temporal sequence over 3 seconds. Analyst validation is required.

- 2020-10-12 08:43:17+00:00: log:005041 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005042 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005062 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005064 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005065 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005079 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005080 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005081 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005084 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005085 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005088 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005091 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005092 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005094 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005105 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005113 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005114 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005120 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005121 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005124 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005129 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005130 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005131 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005133 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005154 [process_access] on win-dc-3574060.attackrange.local

## candidate_chain:00008

- Candidate score: 62.356
- Events: 68
- Duration: 110 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 68 events form a possible entity-continuous temporal sequence over 110 seconds. Analyst validation is required.

- 2020-10-12 08:41:23+00:00: log:001763 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001764 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001773 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001777 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001779 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001788 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001789 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001791 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001793 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001800 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001802 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001815 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001818 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001819 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001824 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001825 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001833 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001836 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001838 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001840 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001846 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001849 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001852 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001860 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:24+00:00: log:001863 [process_create] on win-dc-3574060.attackrange.local

## candidate_chain:00007

- Candidate score: 61.022
- Events: 39
- Duration: 2 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 39 events form a possible entity-continuous temporal sequence over 2 seconds. Analyst validation is required.

- 2020-10-12 08:41:22+00:00: log:001579 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001581 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001590 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001600 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001603 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001604 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001605 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001606 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001608 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001617 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001628 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001631 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001634 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001642 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001643 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001647 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001649 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001654 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001669 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001670 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001674 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001675 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001691 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001692 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:23+00:00: log:001703 [process_create] on win-dc-3574060.attackrange.local

## candidate_chain:00054

- Candidate score: 60.988
- Events: 8
- Duration: 1 seconds
- Behavior transitions: process_execution_to_name_resolution|process_execution_to_process_interaction|process_interaction_to_process_execution
- Shared entity types: Binary|Host|IP|Process
- Interpretation: 8 events form a possible entity-continuous temporal sequence over 1 seconds. Analyst validation is required.

- 2020-10-12 08:43:30+00:00: log:005752 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005753 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005762 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005763 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005764 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005765 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005766 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:31+00:00: log:005767 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00003

- Candidate score: 60.363
- Events: 5
- Duration: 49 seconds
- Behavior transitions: process_execution_to_name_resolution|repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 5 events form a possible entity-continuous temporal sequence over 49 seconds. Analyst validation is required.

- 2020-10-12 08:41:05+00:00: log:000802 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:06+00:00: log:000891 [registry_value_set] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:34+00:00: log:002366 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002504 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002505 [registry_value_set] on win-dc-3574060.attackrange.local

## candidate_chain:00005

- Candidate score: 60.322
- Events: 2
- Duration: 2 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 2 seconds. Analyst validation is required.

- 2020-10-12 08:41:07+00:00: log:000995 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:09+00:00: log:001019 [file_create] on win-dc-3574060.attackrange.local

## candidate_chain:00026

- Candidate score: 59.598
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:45+00:00: log:002409 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:45+00:00: log:002420 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00027

- Candidate score: 59.598
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:45+00:00: log:002411 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:45+00:00: log:002416 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00028

- Candidate score: 59.598
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:45+00:00: log:002413 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:45+00:00: log:002419 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00029

- Candidate score: 59.598
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:46+00:00: log:002421 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:46+00:00: log:002425 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00030

- Candidate score: 59.598
- Events: 2
- Duration: 0 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 2 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:46+00:00: log:002423 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:46+00:00: log:002424 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00004

- Candidate score: 56.829
- Events: 17
- Duration: 51 seconds
- Behavior transitions: repeated_behavior
- Shared entity types: Binary|Domain|Host|IP|Process|User
- Interpretation: 17 events form a possible entity-continuous temporal sequence over 51 seconds. Analyst validation is required.

- 2020-10-12 08:41:06+00:00: log:000913 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:06+00:00: log:000948 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:34+00:00: log:002361 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:34+00:00: log:002362 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:45+00:00: log:002410 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:45+00:00: log:002417 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:45+00:00: log:002418 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:46+00:00: log:002426 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:53+00:00: log:002497 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002498 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002503 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002506 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002507 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:54+00:00: log:002508 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:55+00:00: log:002521 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:55+00:00: log:002528 [dns_query] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:57+00:00: log:002555 [dns_query] on win-dc-3574060.attackrange.local

## candidate_chain:00002

- Candidate score: 56.401
- Events: 7
- Duration: 140 seconds
- Behavior transitions: process_execution_to_process_interaction|process_interaction_to_process_execution|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 7 events form a possible entity-continuous temporal sequence over 140 seconds. Analyst validation is required.

- 2020-10-12 08:41:05+00:00: log:000796 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005612 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005624 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005626 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005627 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005628 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:25+00:00: log:005629 [process_access] on win-dc-3574060.attackrange.local

## candidate_chain:00031

- Candidate score: 54.284
- Events: 7
- Duration: 3 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 7 events form a possible entity-continuous temporal sequence over 3 seconds. Analyst validation is required.

- 2020-10-12 08:42:06+00:00: log:002841 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:06+00:00: log:002842 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:06+00:00: log:002845 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:06+00:00: log:002853 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:06+00:00: log:002854 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:09+00:00: log:002907 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:09+00:00: log:002910 [process_access] on win-dc-3574060.attackrange.local

## candidate_chain:00006

- Candidate score: 53.781
- Events: 8
- Duration: 0 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 8 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:22+00:00: log:001537 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001540 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001543 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001548 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001551 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001552 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001562 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:22+00:00: log:001563 [process_access] on win-dc-3574060.attackrange.local

## candidate_chain:00035

- Candidate score: 53.653
- Events: 22
- Duration: 59 seconds
- Behavior transitions: process_execution_to_file_activity|process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 22 events form a possible entity-continuous temporal sequence over 59 seconds. Analyst validation is required.

- 2020-10-12 08:42:32+00:00: log:003726 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:32+00:00: log:003727 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:33+00:00: log:003734 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:33+00:00: log:003735 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:33+00:00: log:003745 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:33+00:00: log:003746 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:34+00:00: log:003759 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:34+00:00: log:003760 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:42:35+00:00: log:003796 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:13+00:00: log:004700 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:13+00:00: log:004701 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:13+00:00: log:004702 [file_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:28+00:00: log:005709 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:28+00:00: log:005710 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:28+00:00: log:005715 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:28+00:00: log:005720 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005745 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:30+00:00: log:005746 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:31+00:00: log:005768 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:31+00:00: log:005770 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:31+00:00: log:005773 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:31+00:00: log:005779 [process_access] on win-dc-3574060.attackrange.local

## candidate_chain:00036

- Candidate score: 53.581
- Events: 7
- Duration: 0 seconds
- Behavior transitions: process_execution_to_process_interaction|repeated_behavior
- Shared entity types: Binary|Host|IP|Process|User
- Interpretation: 7 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:43:17+00:00: log:004999 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005008 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005009 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005013 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005025 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005026 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:43:17+00:00: log:005028 [process_access] on win-dc-3574060.attackrange.local

## candidate_chain:00021

- Candidate score: 47.45
- Events: 4
- Duration: 0 seconds
- Behavior transitions: process_execution_to_process_interaction
- Shared entity types: Binary|Host|IP
- Interpretation: 4 events form a possible entity-continuous temporal sequence over 0 seconds. Analyst validation is required.

- 2020-10-12 08:41:31+00:00: log:002304 [process_create] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:31+00:00: log:002309 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:31+00:00: log:002315 [process_access] on win-dc-3574060.attackrange.local
- 2020-10-12 08:41:31+00:00: log:002316 [process_access] on win-dc-3574060.attackrange.local


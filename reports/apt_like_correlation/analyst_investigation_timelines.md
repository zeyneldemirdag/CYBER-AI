# Analyst Investigation Timelines

## apt_like_chain:0001

- Level: high
- Score: 66.261
- Timeline: Within 25 seconds, events across windows_security telemetry formed a candidate multi-stage behavior sequence: credential_access_like -> initial_access_like -> privilege_escalation_like -> lateral_movement_like. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign.
- Strongest evidence: credential_access_like from windows_security (failed login evidence from windows_security: windows_failed_logon)
- Weakest evidence: lateral_movement_like from windows_security (remote authentication telemetry on host win-client-01)
- Missing evidence: no endpoint execution evidence; no persistence evidence; no second host activity; no outbound C2-like behavior; no data access evidence; no exfiltration evidence; no real attribution evidence
- Alternative explanations: unrelated administrative activity; user typo followed by valid login; automated health check; benign vulnerability scanner; synthetic lab event coincidence; shared NAT/VPN/proxy IP; normal IT maintenance
- Recommended checks: validate source IP ownership and NAT/VPN context; inspect authentication logs around the time window; inspect Windows process parent-child relationships; verify whether the login was expected; inspect endpoint/EDR telemetry; check DNS/proxy/firewall logs; confirm whether lab activity was authorized
- Caution: APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.

## apt_like_chain:0002

- Level: high
- Score: 63.686
- Timeline: Within 253 seconds, events across linux_auth telemetry formed a candidate multi-stage behavior sequence: credential_access_like -> initial_access_like -> lateral_movement_like. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign.
- Strongest evidence: credential_access_like from linux_auth (failed login evidence from linux_auth: ssh_bruteforce_attempt)
- Weakest evidence: lateral_movement_like from linux_auth (remote authentication telemetry on host lab-web)
- Missing evidence: no endpoint execution evidence; no persistence evidence; no second host activity; no outbound C2-like behavior; no data access evidence; no exfiltration evidence; no real attribution evidence
- Alternative explanations: unrelated administrative activity; user typo followed by valid login; automated health check; benign vulnerability scanner; synthetic lab event coincidence; shared NAT/VPN/proxy IP; normal IT maintenance
- Recommended checks: validate source IP ownership and NAT/VPN context; inspect authentication logs around the time window; inspect Windows process parent-child relationships; verify whether the login was expected; inspect endpoint/EDR telemetry; check DNS/proxy/firewall logs; confirm whether lab activity was authorized
- Caution: APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.

## apt_like_chain:0003

- Level: medium
- Score: 59.224
- Timeline: Within 2 seconds, events across nginx telemetry formed a candidate multi-stage behavior sequence: reconnaissance_like -> initial_access_like. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign.
- Strongest evidence: reconnaissance_like from nginx (nginx web probe evidence: wordpress_probe /wp-login-family)
- Weakest evidence: initial_access_like from nginx (suspicious web request evidence: wordpress_probe)
- Missing evidence: no endpoint execution evidence; no persistence evidence; no second host activity; no outbound C2-like behavior; no data access evidence; no exfiltration evidence; no real attribution evidence
- Alternative explanations: unrelated administrative activity; user typo followed by valid login; automated health check; benign vulnerability scanner; synthetic lab event coincidence; shared NAT/VPN/proxy IP; normal IT maintenance
- Recommended checks: validate source IP ownership and NAT/VPN context; inspect authentication logs around the time window; inspect Windows process parent-child relationships; verify whether the login was expected; inspect endpoint/EDR telemetry; check DNS/proxy/firewall logs; confirm whether lab activity was authorized
- Caution: APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.

## apt_like_chain:0004

- Level: medium
- Score: 59.07
- Timeline: Within 126 seconds, events across nginx telemetry formed a candidate multi-stage behavior sequence: reconnaissance_like -> initial_access_like. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign.
- Strongest evidence: reconnaissance_like from nginx (nginx web probe evidence: sensitive_file_probe /sensitive-file-family)
- Weakest evidence: initial_access_like from nginx (suspicious web request evidence: sensitive_file_probe)
- Missing evidence: no endpoint execution evidence; no persistence evidence; no second host activity; no outbound C2-like behavior; no data access evidence; no exfiltration evidence; no real attribution evidence
- Alternative explanations: unrelated administrative activity; user typo followed by valid login; automated health check; benign vulnerability scanner; synthetic lab event coincidence; shared NAT/VPN/proxy IP; normal IT maintenance
- Recommended checks: validate source IP ownership and NAT/VPN context; inspect authentication logs around the time window; inspect Windows process parent-child relationships; verify whether the login was expected; inspect endpoint/EDR telemetry; check DNS/proxy/firewall logs; confirm whether lab activity was authorized
- Caution: APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.

## apt_like_chain:0006

- Level: medium
- Score: 45.467
- Timeline: Within 0 seconds, events across nginx telemetry formed a candidate multi-stage behavior sequence: reconnaissance_like -> initial_access_like. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign.
- Strongest evidence: reconnaissance_like from nginx (nginx web probe evidence: sql_injection_probe /query-injection-family)
- Weakest evidence: initial_access_like from nginx (suspicious web request evidence: sql_injection_probe)
- Missing evidence: no endpoint execution evidence; no persistence evidence; no second host activity; no outbound C2-like behavior; no data access evidence; no exfiltration evidence; no real attribution evidence
- Alternative explanations: unrelated administrative activity; user typo followed by valid login; automated health check; benign vulnerability scanner; synthetic lab event coincidence; shared NAT/VPN/proxy IP; normal IT maintenance
- Recommended checks: validate source IP ownership and NAT/VPN context; inspect authentication logs around the time window; inspect Windows process parent-child relationships; verify whether the login was expected; inspect endpoint/EDR telemetry; check DNS/proxy/firewall logs; confirm whether lab activity was authorized
- Caution: APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.

## apt_like_chain:0005

- Level: medium
- Score: 44.642
- Timeline: Within 50 seconds, events across linux_auth|windows_security telemetry formed a candidate multi-stage behavior sequence: lateral_movement_like -> privilege_escalation_like. The available evidence does not establish a common actor, confirmed intrusion, or APT campaign.
- Strongest evidence: privilege_escalation_like from windows_security (privilege-related user/action context: administrator )
- Weakest evidence: lateral_movement_like from windows_security (remote authentication telemetry on host win-server-01)
- Missing evidence: no endpoint execution evidence; no persistence evidence; no outbound C2-like behavior; no data access evidence; no exfiltration evidence; no real attribution evidence
- Alternative explanations: unrelated administrative activity; user typo followed by valid login; automated health check; benign vulnerability scanner; synthetic lab event coincidence; shared NAT/VPN/proxy IP; normal IT maintenance
- Recommended checks: validate source IP ownership and NAT/VPN context; inspect authentication logs around the time window; inspect Windows process parent-child relationships; verify whether the login was expected; inspect endpoint/EDR telemetry; check DNS/proxy/firewall logs; confirm whether lab activity was authorized
- Caution: APT-like candidate chains are analyst triage constructs. They do not establish APT activity, campaign attribution, common actor identity, or confirmed compromise.

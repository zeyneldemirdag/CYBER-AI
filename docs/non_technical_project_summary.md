# Non-Technical Project Summary

Cyber TGNN AI is a defensive cybersecurity AI research MVP. In simple terms, it reads exported security logs and turns them into structured evidence that a human reviewer can inspect.

The system can:

- Read security log exports from sources such as firewall, Cloudflare-like, Wazuh-like, Splunk-like, Linux, Windows, and web access logs
- Anonymize sensitive entity values before analysis
- Standardize different log formats into a common event schema
- Build a relationship graph between users, hosts, IPs, and events
- Look at event timing and temporal windows
- Detect unusual graph-temporal patterns as triage signals
- Group related events into candidate multi-step behavior chains
- Compare multiple model and rule-based signals
- Route the most suitable signal into analyst-facing decision cards
- Present results in a read-only dashboard

## Who This Helps

This summary is intended for investors, professors, internship interviewers, technical managers, and non-SOC stakeholders who need the idea explained without deep implementation details.

## Important Limitations

Cyber TGNN AI is not production ready. It does not claim APT detection, confirmed compromise, actor attribution, autonomous blocking, detection guarantees, complete neural TGN/TGAT training, or SIEM/SOAR replacement. It is a transparent MVP/demo and decision-support prototype.

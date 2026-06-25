# Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing for SOC Analyst Support

> Draft status warning: This draft is citation-integrated but not submission-ready until flagged references are manually verified and real pilot validation is completed. The system is presented as a defensive analyst-support MVP, not as a production platform or automated response system.

## Abstract

Cyber TGNN AI, güvenlik log exportlarını standartlaştıran, anonimleştiren ve graph-temporal ilişkilere dönüştüren savunma odaklı bir MVP/demo projesidir. Sistem, çok kaynaklı telemetriyi olay şemasına indirger, graph ve temporal edge çıktıları üretir, kontrollü benchmarklar üzerinde model sinyallerini karşılaştırır ve SOC analistleri için karar destek kartları sunar. Mevcut çalışma üretim hazır bir tespit sistemi değildir; APT tespiti, doğrulanmış ihlal veya aktör atfı iddiası taşımaz.
Cyber TGNN AI, parçalı güvenlik telemetrisini daha anlaşılır ve incelenebilir hale getirmek için geliştirilmiş bir savunma odaklı araştırma MVP'sidir. Proje; Cloudflare, Wazuh, Splunk, Nginx, Linux auth, Windows Security ve CICIDS tarzı kaynaklardan gelen export dosyalarını standart bir olay şemasına dönüştürür. Ardından anonimleştirme, preprocessing, graph construction, temporal edge generation, anomaly triage, candidate chain analysis ve evidence-aware decision router katmanlarını çalıştırır. Dashboard ve SOC decision card çıktıları, analistin inceleme yapmasına yardımcı olacak şekilde tasarlanmıştır. Güncel doğrulama sonucu `227 passed` seviyesindedir. Proje üretim hazır değildir; doğrulanmış saldırı, APT tespiti, aktör atfı veya otomatik response iddiası yoktur. Gelecek çalışmada gerçek pilot exportlar, daha büyük benchmarklar ve analist geri bildirimi hedeflenmektedir.
Cyber TGNN AI is a defensive MVP/demo that standardizes exported security logs, anonymizes sensitive values, and converts telemetry into graph-temporal analyst-support outputs. It combines adapters, graph construction, temporal processing, controlled benchmarks, decision routing, and read-only SOC-style cards. It is not production-ready and does not claim APT detection, confirmed compromise, or actor attribution.
Cyber TGNN AI is a defensive research MVP for transforming fragmented security telemetry into graph-temporal evidence for analyst review. The project supports multiple exported telemetry formats, including Cloudflare-like firewall events, Wazuh-like alerts, Splunk-like CSV exports, Nginx-like web access logs, Linux authentication logs, Windows Security events, and CICIDS-style datasets. It standardizes records into a common event schema, anonymizes sensitive entities, builds graph and temporal edge outputs, evaluates controlled baseline and graph-temporal signals, and routes evidence into cautious SOC decision cards. Current validation is `227 passed`, and the pilot sample workflow generated, detected, and anonymized multiple synthetic sources. The system is designed for shadow-mode review and portfolio/research demonstration. It is not a production SOC platform, does not confirm compromise, does not perform actor attribution, and does not replace SIEM/SOAR workflows. Future work should focus on real pilot exports, external literature review, larger benchmark evaluation, analyst feedback, and privacy-preserving telemetry learning.

## 1. Introduction

Security operations teams often work with fragmented telemetry, high alert volume, and limited time for contextual investigation. Prior analyst-support and triage studies motivate systems that organize evidence, preserve human review, and avoid overconfident automation [@oesch2020socusability; @oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase].

Cyber TGNN AI addresses this setting as a defensive research MVP for graph-temporal security telemetry correlation. Instead of treating alerts as isolated rows, the project converts exported telemetry into event-centered graphs, temporal edge streams, candidate behavior chains, and analyst-facing decision cards. This design is motivated by prior work on security-event correlation, provenance-based investigation, and graph-based security modeling [@oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase; @milajerdi2018holmes; @milajerdi2019poirot] [@hassan2019nodoze; @milajerdi2018holmes; @milajerdi2019poirot; @gao2021threatraptor; @ma2016protracer].

The temporal component is motivated by dynamic graph learning and inductive graph learning: security telemetry changes over time, and new entities can appear during evaluation. The current system includes a lightweight TGNN-style MVP and neural temporal baselines, while full canonical TGN/TGAT training remains future work [@xu2020tgat; @rossi2020tgn; @pareja2019evolvegcn; @trivedi2018dyrep; @kumar2019jodie; @sankar2018dysat; @huang2023tgb] [@wang2021threatrace; @hamilton2017graphsage; @xu2020tgat; @pareja2019evolvegcn; @huang2023tgb].

For analyst-facing use, Cyber TGNN AI emphasizes calibrated confidence, uncertainty, abstention, and cautious routing rather than automatic response. This follows work showing that model uncertainty can degrade under shift and that abstention can be preferable to unsupported decisions [@oesch2020socusability; @vanede2022deepcase; @chen2021logsurvey; @le2022howfar; @guo2017calibration; @lakshminarayanan2017deepensembles; @geifman2019selectivenet; @liu2019deepgamblers; @ovadia2019shiftuncertainty].

Finally, the project treats privacy and pilot intake as first-class constraints. File-based intake, deterministic anonymization, and sensitive-field review are motivated by privacy-preserving log anonymization research [@fan2004prefixpreserving; @slagell2006flaim; @ubik2007realtimeanon; @aghili2025privacylogs; @bargale2025eventloganonymization; @aghili2025sdlog].

This paper draft makes the following claim-safe contributions:

1. A file-based telemetry intake and anonymization workflow.
2. A graph-temporal representation pipeline for security events.
3. Candidate multi-stage behavior chain construction.
4. Neural temporal baseline and robustness evaluation.
5. Evidence-aware decision router producing analyst-facing SOC decision cards.
6. Release, handoff, and claim-control audit package.

The system is not claimed to be production-ready, to identify confirmed compromises, to attribute actors, to replace SIEM/SOAR platforms, or to implement a full neural TGN/TGAT system.

## 2. Related Work

## SOC Alert Fatigue and Analyst-Support Systems

Prior work on SOC usability, large-scale alert triage, provenance triage, and contextual security-event analysis shows that analyst-facing systems must reduce overload while keeping human review in the loop. [@oesch2020socusability; @oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase]


> Manual verification note: K3 NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage require final venue, DOI, and open-PDF/source verification before submission.

## Security Telemetry Correlation and Provenance-Based Investigation

Security telemetry correlation and provenance-based investigation systems motivate moving beyond isolated alerts toward connected evidence chains, causal context, and candidate multi-stage behavior summaries. [@milajerdi2018holmes; @milajerdi2019poirot; @gao2021threatraptor; @ma2016protracer; @ghosh2023ostinato; @wilkens2021kcsm; @ying2024sparse; @li2024marlin]

## Graph-Based and Heterogeneous Security Event Modeling

Graph-based intrusion detection and heterogeneous graph learning provide a foundation for representing entities, events, and relationships in security telemetry without treating logs as independent rows. [@li2024marlin; @dong2016gid; @lv2021heterogeneouscyber; @wang2021threatrace; @hamilton2017graphsage]

## Temporal Graph Learning and Inductive Generalization

Temporal graph learning work motivates modeling event streams as time-ordered interactions and highlights the importance of inductive generalization when new entities appear during evaluation. [@xu2020tgat; @rossi2020tgn; @pareja2019evolvegcn; @trivedi2018dyrep; @kumar2019jodie; @sankar2018dysat; @huang2023tgb]

## Log Anomaly Detection and Evaluation Pitfalls

Deep log anomaly detection research provides useful sequence-modeling baselines, while evaluation studies warn that benchmark design, leakage, and log preprocessing choices can materially affect conclusions. [@du2017deeplog; @meng2019loganomaly; @chen2021logsurvey; @le2022howfar; @guo2021logbert]


> Manual verification note: K24 DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning require final venue, DOI, and open-PDF/source verification before submission.

## Calibration, Uncertainty, and Abstention for Analyst-Facing Systems

Calibration, predictive uncertainty, and abstention research supports evidence-aware routing: a defensive system should communicate uncertainty and escalate ambiguous cases instead of forcing overconfident conclusions. [@guo2017calibration; @lakshminarayanan2017deepensembles; @geifman2019selectivenet; @liu2019deepgamblers; @ovadia2019shiftuncertainty]

## Privacy-Preserving Log Anonymization

Privacy-preserving log anonymization work motivates deterministic anonymization, sensitive-field review, and utility-preserving transformations before external pilot analysis or academic sharing. [@fan2004prefixpreserving; @slagell2006flaim; @ubik2007realtimeanon; @aghili2025privacylogs; @bargale2025eventloganonymization; @aghili2025sdlog]

Cyber TGNN AI is therefore positioned as a defensive analyst-support MVP that combines graph-temporal telemetry representation, cautious evidence routing, and documentation for later validation. It is not presented as a production SOC platform, a confirmed-compromise detector, an attribution system, or a replacement for SIEM/SOAR tooling.

## 3. Methodology

# Polished Methodology Section

Cyber TGNN AI follows a staged defensive telemetry workflow. First, exported telemetry files are ingested through source-specific adapters. Supported formats include sample CSV logs, CICIDS-style flow exports, Cloudflare-like firewall events, Splunk-style CSV exports, Wazuh-like alert JSON, Nginx access logs, Linux authentication logs, and Windows Security-style events. The adapter layer maps each source into a standard event schema while preserving explicit source and limitation notes.

The intake workflow includes deterministic anonymization for sensitive fields before pilot review. This step is designed for shadow-mode validation and does not require live credentials or API access. After anonymization, preprocessing normalizes timestamps, event types, actions, users, hosts, and duplicate rows.

The graph construction stage converts events into entity and event nodes and creates edge tables. Temporal edge construction adds time windows so event order and local timing can be analyzed. Additional Sprint modules add entity-expanded graph variants, graph summaries, GNN-ready exports, static graph feature datasets, TGNN-style memory features, and graph-temporal anomaly triage.

The project also includes multi-source correlation and APT-like candidate behavior sequence analysis. These components produce candidate chains only; they do not confirm attacks, compromise, campaigns, or actor identity. Neural temporal baselines and ablation experiments are included as controlled prototype studies, not as a complete TGN/TGAT claim.

Finally, evidence-aware decision routing compares available model signals, uncertainty, and abstention behavior, then produces SOC decision cards. Dashboard, handoff, release audit, claim-control, and writing-package modules make the MVP reviewable and traceable.

[CITATION_NEEDED: telemetry graph construction and temporal graph learning methods]

## 4. System Architecture

Cyber TGNN AI is organized as a read-only research workflow: telemetry adapters normalize exported logs, graph builders construct event-centered and entity-expanded graph views, temporal builders generate ordered edge streams, and downstream evaluation components produce decision-support reports. The architecture preserves a cautious separation between evidence generation, model comparison, analyst-facing explanation, and claim-control documentation.

## 5. Experimental Setup

The current draft summarizes controlled local experiments, synthetic pilot samples, CICIDS-style benchmark plumbing, and real exported telemetry triage outputs already documented in the project reports. These experiments support pipeline validation and local research comparison only. They do not establish production readiness or real-world detection certainty.

## 6. Results

# Polished Results Section

The project has grown into a tested MVP with local validation reaching 233 passed tests after Sprint-35. This validation count reflects implementation and regression tests across preprocessing, adapters, graph construction, temporal processing, machine-learning baselines, neural readiness, anomaly triage, decision routing, dashboard packaging, pilot intake, release packaging, and writing-package generation. It should not be interpreted as production validation.

The evidence-aware decision router improved over the best single model in local controlled reports. Sprint-28 reports router_f1=0.9157, best_single_model_f1=0.8969, router_gain_over_best_single_f1=0.0188, high_confidence_precision=0.9383, and abstention_rate=0.1754. These results support the value of routing and uncertainty exposure within the tested environment.

Temporal memory results were mixed and conditional across the project. Static embeddings remained strong in several controlled settings, while temporal memory and cold-start experiments helped reveal when identity memorization, unseen entities, or evaluation protocol design influence results. This is useful for research diagnosis rather than a claim of temporal model superiority.

Pilot sample E2E validation completed with six synthetic source files generated, detected, and anonymized. Shadow-mode processing completed and graph outputs were created. Release packaging also completed with a portable release bundle and repository hygiene status of pass_with_warnings, where the warning relates to a local archive excluded from release by policy.

[CITATION_NEEDED: benchmark limitations in intrusion detection and SOC decision support evaluation]

## 7. Discussion

# Polished Discussion Section

The results suggest that evidence-aware routing can be useful when model families behave differently across evaluation protocols. Static embedding methods can remain strong when identity and structural patterns are stable, while temporal memory may provide conditional value when event order, cold-start behavior, or time-local patterns matter. This is why the project emphasizes protocol comparison and decision routing rather than a single winning model narrative.

Synthetic and lab benchmarks were useful for controlled engineering progress, but they limit external validity. CICIDS-derived outputs may include pseudo metadata, and the pilot sample pack is synthetic. Real pilot export validation, analyst feedback, false-positive review, and broader dataset coverage are necessary before stronger claims can be made.

The decision router is useful because it exposes agreement, disagreement, confidence, and abstention instead of forcing every event into a single confident label. This aligns with analyst-support framing and helps keep uncertainty visible.

The project does not claim production readiness, APT detection, confirmed compromise, actor attribution, complete TGN/TGAT implementation, SIEM/SOAR replacement, or automated response. These non-claims are part of the project design and release audit process.

[CITATION_NEEDED: human-in-the-loop security analytics and uncertainty calibration]

## 8. Threats to Validity

The main threats to validity are synthetic or limited telemetry scale, dependency-safe prototype choices, possible benchmark artifacts, unverified citation metadata, and the absence of manually validated real pilot outcomes. These threats limit external validity and prevent submission-readiness claims at this stage.

## 9. Limitations and Non-Claims

# Limitations And Non-Claims Master

- The system is not production-ready.
- The system does not claim APT detection.
- The system does not claim confirmed compromise detection.
- The system does not perform actor attribution.
- The system does not replace SIEM/SOAR platforms.
- The system does not execute automated response.
- Synthetic benchmark results are limited and controlled.
- CICIDS-derived graph outputs may use deterministic pseudo metadata and should not be treated as real topology.
- The pilot sample pack is synthetic.
- Real-world validation is still needed.
- Optional Docker support exists but Docker validation is not required and may be not validated.
- External literature review is required before academic submission.

## 10. Future Work

# Future Work Roadmap

## Short-Term

- Real pilot export validation
- Larger lab benchmark
- Better dashboard screenshots
- Demo video

## Medium-Term

- Real Wazuh/Splunk pilot
- Analyst feedback loop
- False-positive review
- Docker validation
- Model calibration expansion

## Long-Term

- Canonical TGN/TGAT experiments only if justified
- Larger real telemetry
- Production hardening
- SOC workflow integration
- Privacy-preserving telemetry learning

## 11. Conclusion

Cyber TGNN AI demonstrates a claim-controlled, graph-temporal analyst-support MVP for defensive security telemetry research. The citation-integrated draft provides a stronger academic scaffold, but the work remains a draft until references are manually verified and real pilot validation is completed.

## References

```bibtex
@article{aghili2025privacylogs, title={Protecting Privacy in Software Logs: What Should Be Anonymized?}, author={Aghili, Roozbeh and Li, Heng and Khomh, Foutse}, journal={Proceedings of the ACM on Software Engineering}, volume={2}, year={2025}, doi={10.1145/3715779}}

@article{aghili2025sdlog, title={SDLog: A Deep Learning Framework for Detecting Sensitive Information in Software Logs}, author={Aghili, Roozbeh and Wu, Xingfang and Khomh, Foutse and Li, Heng}, journal={arXiv preprint arXiv:2505.14976}, year={2025}, doi={10.48550/arXiv.2505.14976}}

@article{bargale2025eventloganonymization, title={Privacy-Preserving Anonymization of System and Network Event Logs Using Salt-Based Hashing and Temporal Noise}, author={Bargale, Shreyas and Vakati Venkata, Akshit and Singh, Jaimandeep and Rebeiro, Chester}, journal={arXiv preprint arXiv:2507.21904}, year={2025}, doi={10.48550/arXiv.2507.21904}}

@article{chen2021logsurvey, title={Experience Report: Deep Learning-based System Log Analysis for Anomaly Detection}, author={Chen, Zhuangbin and Liu, Jinyang and Gu, Wenwei and Su, Yuxin and Lyu, Michael R.}, journal={arXiv preprint arXiv:2107.05908}, year={2021}, doi={10.48550/arXiv.2107.05908}}

@article{dong2016gid, title={GID: Graph-based Intrusion Detection on Massive Process Traces for Enterprise Security Systems}, author={Dong, Boxiang and Chen, Zhengzhang and Wang, Hui and Tang, Lu-An and Zhang, Kai and Lin, Ying and Chen, Haifeng and Jiang, Guofei}, journal={arXiv preprint arXiv:1608.02639}, year={2016}}

@inproceedings{du2017deeplog, title={DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning}, author={Du, Min and Li, Feifei and Zheng, Guineng and Srikumar, Vivek}, year={2017}, note={metadata should be manually checked against the original venue before submission}}

@article{fan2004prefixpreserving, title={Prefix-preserving IP address anonymization: measurement-based security evaluation and a new cryptography-based scheme}, author={Fan, Jinliang and Xu, Jun and Ammar, Mostafa H. and Moon, Sue B.}, journal={Computer Networks}, volume={46}, number={2}, pages={253--272}, year={2004}, doi={10.1016/j.comnet.2004.03.033}}

@article{gao2021threatraptor, title={A System for Efficiently Hunting for Cyber Threats in Computer Systems Using Threat Intelligence}, author={Gao, Peng and Shao, Fei and Liu, Xiaoyuan and Xiao, Xusheng and Liu, Haoyuan and Qin, Zheng and Xu, Fengyuan and Mittal, Prateek and Kulkarni, Sanjeev R. and Song, Dawn}, journal={arXiv preprint arXiv:2101.06761}, year={2021}}

@inproceedings{geifman2019selectivenet, title={SelectiveNet: A Deep Neural Network with an Integrated Reject Option}, author={Geifman, Yonatan and El-Yaniv, Ran}, booktitle={Proceedings of Machine Learning Research}, volume={97}, pages={2151--2159}, year={2019}, url={https://proceedings.mlr.press/v97/geifman19a.html}}

@article{ghosh2023ostinato, title={OSTINATO: Cross-host Attack Correlation Through Attack Activity Similarity Detection}, author={Ghosh, Sutanu Kumar and Satvat, Kiavash and Gjomemo, Rigel and Venkatakrishnan, V. N.}, journal={arXiv preprint arXiv:2312.09321}, year={2023}}

@inproceedings{guo2017calibration, title={On Calibration of Modern Neural Networks}, author={Guo, Chuan and Pleiss, Geoff and Sun, Yu and Weinberger, Kilian Q.}, booktitle={Proceedings of Machine Learning Research}, volume={70}, pages={1321--1330}, year={2017}, url={https://proceedings.mlr.press/v70/guo17a.html}}

@article{guo2021logbert, title={LogBERT: Log Anomaly Detection via BERT}, author={Guo, Haixuan and Yuan, Shuhan and Wu, Xintao}, journal={arXiv preprint arXiv:2103.04475}, year={2021}, doi={10.48550/arXiv.2103.04475}}

@article{hamilton2017graphsage, title={Inductive Representation Learning on Large Graphs}, author={Hamilton, William L. and Ying, Rex and Leskovec, Jure}, journal={arXiv preprint arXiv:1706.02216}, year={2017}}

@inproceedings{hassan2019nodoze, title={NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage}, author={Hassan, Wajih Ul and Guo, Shengjian and Li, Ding and Chen, Zhengzhang and Jee, Kangkook and Li, Zhichun and Bates, Adam}, booktitle={Network and Distributed Systems Security Symposium}, year={2019}, note={metadata recovered from academic reference list; final venue page should be manually checked}}

@article{huang2023tgb, title={Temporal Graph Benchmark for Machine Learning on Temporal Graphs}, author={Huang, Shenyang and Poursafaei, Farimah and Danovitch, Jacob and Fey, Matthias and Hu, Weihua and Rossi, Emanuele and Leskovec, Jure and Bronstein, Michael and Rabusseau, Guillaume and Rabbany}, journal={arXiv preprint arXiv:2307.01026}, year={2023}}

@article{kumar2019jodie, title={Predicting Dynamic Embedding Trajectory in Temporal Interaction Networks}, author={Kumar, Srijan and Zhang, Xikun and Leskovec, Jure}, journal={arXiv preprint arXiv:1908.01207}, year={2019}}

@inproceedings{lakshminarayanan2017deepensembles, title={Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles}, author={Lakshminarayanan, Balaji and Pritzel, Alexander and Blundell, Charles}, booktitle={Advances in Neural Information Processing Systems 30}, year={2017}, url={https://papers.nips.cc/paper/7219-simple-and-scalable-predictive-uncertainty-estimation-using-deep-ensembles}}

@article{le2022howfar, title={Log-based Anomaly Detection with Deep Learning: How Far Are We?}, author={Le, Van-Hoang and Zhang, Hongyu}, journal={arXiv preprint arXiv:2202.04301}, year={2022}}

@article{li2024marlin, title={Marlin: Knowledge-Driven Analysis of Provenance Graphs for Efficient and Robust Detection of Cyber Attacks}, author={Li, Zhenyuan and Wei, Yangyang and Shen, Xiangmin and Wang, Lingzhi and Chen, Yan and Xu, Haitao and Ji, Shouling and Zhang, Fan and Hou, Liang and Liu, Wenmao and Zhang, Xuhong and Ying, Jianwei}, journal={arXiv preprint arXiv:2403.12541}, year={2024}}

@inproceedings{liu2019deepgamblers, title={Deep Gamblers: Learning to Abstain with Portfolio Theory}, author={Liu, Ziyin and Wang, Zhikang and Liang, Paul Pu and Salakhutdinov, Ruslan and Morency, Louis-Philippe and Ueda, Masahito}, booktitle={Advances in Neural Information Processing Systems 32}, year={2019}, url={https://proceedings.neurips.cc/paper_files/paper/2019/hash/0c4b1eeb45c90b52bfb9d07943d855ab-Abstract.html}}

@article{lv2021heterogeneouscyber, title={A Heterogeneous Graph Learning Model for Cyber-Attack Detection}, author={Lv, Mingqi and Dong, Chengyu and Chen, Tieming and Zhu, Tiantian and Song, Qijie and Fan, Yuan}, journal={arXiv preprint arXiv:2112.08986}, year={2021}}

@inproceedings{ma2016protracer, title={ProTracer: towards practical provenance tracing by alternating between logging and tainting}, author={Ma, Shiqing and Zhang, Xiangyu and Xu, Dongyan}, booktitle={23rd Annual Network and Distributed System Security Symposium}, year={2016}, doi={10.14722/ndss.2016.23350}}

@inproceedings{meng2019loganomaly, title={LogAnomaly: Unsupervised Detection of Sequential and Quantitative Anomalies in Unstructured Logs}, author={Meng, Weibin and Liu, Ying and Zhu, Yichen and Zhang, Shenglin and Pei, Dan and Liu, Yuqing and Chen, Yihao and Zhang, Ruizhi and Tao, Shimin and Sun, Pei and Zhou, Rong}, booktitle={Proceedings of the Twenty-Eighth International Joint Conference on Artificial Intelligence}, pages={4739--4745}, year={2019}, doi={10.24963/ijcai.2019/658}}

@article{milajerdi2018holmes, title={HOLMES: Real-time APT Detection through Correlation of Suspicious Information Flows}, author={Milajerdi, Sadegh M. and Gjomemo, Rigel and Eshete, Birhanu and Sekar, R. and Venkatakrishnan, V. N.}, journal={arXiv preprint arXiv:1810.01594}, year={2018}}

@article{milajerdi2019poirot, title={POIROT: Aligning Attack Behavior with Kernel Audit Records for Cyber Threat Hunting}, author={Milajerdi, Sadegh M. and Eshete, Birhanu and Gjomemo, Rigel and Venkatakrishnan, V. N.}, journal={arXiv preprint arXiv:1910.00056}, year={2019}}

@article{oesch2020socusability, title={An Assessment of the Usability of Machine Learning Based Tools for the Security Operations Center}, author={Oesch, Sean and Bridges, Robert and Smith, Jared and Beaver, Justin and Goodall, John and Huffer, Kelly and Miles, Craig and Scofield, Dan}, journal={arXiv preprint arXiv:2012.09013}, year={2020}}

@article{oliver2024carbonfilter, title={Carbon Filter: Real-time Alert Triage Using Large Scale Clustering and Fast Search}, author={Oliver, Jonathan and Batta, Raghav and Bates, Adam and Inam, Muhammad Adil and Mehta, Shelly and Xia, Shugao}, journal={arXiv preprint arXiv:2405.04691}, year={2024}}

@inproceedings{ovadia2019shiftuncertainty, title={Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift}, author={Ovadia, Yaniv and Fertig, Emily and Ren, Jie and Nado, Zachary and Sculley, D. and Nowozin, Sebastian and Dillon, Joshua and Lakshminarayanan, Balaji and Snoek, Jasper}, booktitle={Advances in Neural Information Processing Systems 32}, year={2019}, url={https://arxiv.org/abs/1906.02530}}

@article{pareja2019evolvegcn, title={EvolveGCN: Evolving Graph Convolutional Networks for Dynamic Graphs}, author={Pareja, Aldo and Domeniconi, Giacomo and Chen, Jie and Ma, Tengfei and Suzumura, Toyotaro and Kanezashi, Hiroki and Kaler, Tim and Schardl, Tao B. and Leiserson, Charles E.}, journal={arXiv preprint arXiv:1902.10191}, year={2019}}

@article{rossi2020tgn, title={Temporal Graph Networks for Deep Learning on Dynamic Graphs}, author={Rossi, Emanuele and Chamberlain, Ben and Frasca, Fabrizio and Eynard, Davide and Monti, Federico and Bronstein, Michael}, journal={arXiv preprint arXiv:2006.10637}, year={2020}}

@article{sankar2018dysat, title={Dynamic Graph Representation Learning via Self-Attention Networks}, author={Sankar, Aravind and Wu, Yanhong and Gou, Liang and Zhang, Wei and Yang, Hao}, journal={arXiv preprint arXiv:1812.09430}, year={2018}}

@inproceedings{slagell2006flaim, title={FLAIM: A Multi-level Anonymization Framework for Computer and Network Logs}, author={Slagell, Adam and Lakkaraju, Kiran and Luo, Katherine}, booktitle={USENIX LISA}, year={2006}, url={https://www.usenix.org/event/lisa06/tech/full_papers/slagell/slagell.pdf}}

@article{trivedi2018dyrep, title={Representation Learning over Dynamic Graphs}, author={Trivedi, Rakshit and Farajtabar, Mehrdad and Biswal, Prasenjeet and Zha, Hongyuan}, journal={arXiv preprint arXiv:1803.04051}, year={2018}}

@inproceedings{ubik2007realtimeanon, title={Real-time anonymization in passive network monitoring}, author={Ubik, Sven and Zejdl, Petr and Halak, Jiri}, booktitle={Third International Conference on Networking and Services}, year={2007}, doi={10.1109/ICNS.2007.100}}

@inproceedings{vanede2022deepcase, title={DEEPCASE: Semi-Supervised Contextual Analysis of Security Events}, author={van Ede, Thijs and Aghakhani, Hojjat and Spahn, Noah and Bortolameotti, Riccardo and Cova, Marco and Continella, Andrea and van Steen, Maarten and Peter, Andreas and Kruegel, Christopher and Vigna, Giovanni}, booktitle={2022 IEEE Symposium on Security and Privacy}, year={2022}, doi={10.1109/SP46214.2022.9833671}}

@article{wang2021threatrace, title={threaTrace: Detecting and Tracing Host-based Threats in Node Level Through Provenance Graph Learning}, author={Wang, Su and Wang, Zhiliang and Zhou, Tao and Yin, Xia and Han, Dongqi and Zhang, Han and Sun, Hongbin and Shi, Xingang and Yang, Jiahai}, journal={arXiv preprint arXiv:2111.04333}, year={2021}}

@article{wilkens2021kcsm, title={Multi-Stage Attack Detection via Kill Chain State Machines}, author={Wilkens, Florian and Ortmann, Felix and Haas, Steffen and Vallentin, Matthias and Fischer, Mathias}, journal={arXiv preprint arXiv:2103.14628}, year={2021}}

@article{xu2020tgat, title={Inductive Representation Learning on Temporal Graphs}, author={Xu, Da and Ruan, Chuanwei and Korpeoglu, Evren and Kumar, Sushant and Achan, Kannan}, journal={arXiv preprint arXiv:2002.07962}, year={2020}}

@article{ying2024sparse, title={SPARSE: Semantic Tracking and Path Analysis for Attack Investigation in Real-time}, author={Ying, Jie and Zhu, Tiantian and Cheng, Wenrui and Yuan, Qixuan and Ma, Mingjun and Xiong, Chunlin and Chen, Tieming and Lv, Mingqi and Chen, Yan}, journal={arXiv preprint arXiv:2405.02629}, year={2024}}
```

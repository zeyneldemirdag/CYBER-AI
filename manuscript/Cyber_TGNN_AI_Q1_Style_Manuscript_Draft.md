# Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing for SOC Analyst Support

## 1. Title Page

**Title:** Cyber TGNN AI: Graph-Temporal Security Telemetry Correlation and Evidence-Aware Decision Routing for SOC Analyst Support

**Manuscript type:** Master manuscript draft v1; Q1-style academic manuscript package.

**Date:** 2026-06-17

**Submission readiness:** academic_submission_ready=False. Manual citation verification and real pilot validation are still required.

## 2. Abstract

Cyber TGNN AI is a defensive research MVP for graph-temporal security telemetry correlation and evidence-aware SOC analyst support. The project converts exported telemetry into a standard event schema, applies deterministic anonymization for pilot-style file intake, builds heterogeneous event-centered and temporal graph representations, evaluates controlled graph-temporal and neural temporal baselines, and produces analyst-facing decision cards through an evidence-aware router. The current manuscript integrates a K1-K39 literature backbone and project evidence from local reports. Results should be interpreted as prototype and shadow-mode evidence, not as production detection certainty. The decision router achieved F1=0.9157 versus the best single-model F1=0.8969 in local controlled evaluation, with high-confidence precision=0.9383 and abstention_rate=0.1754. The system is not production-ready, does not confirm compromises, does not attribute actors, does not replace SIEM/SOAR platforms, and does not claim a full neural TGN/TGAT implementation. Academic submission remains not ready until references are manually verified and real pilot validation is completed.

## 3. Keywords

graph-temporal security analytics; SOC analyst support; evidence-aware decision routing; temporal security graph; telemetry anonymization; shadow-mode validation; uncertainty-aware triage

## 4. Highlights

- Builds a file-based telemetry intake and deterministic anonymization workflow for defensive research.
- Represents security events as heterogeneous graph-temporal evidence for analyst review.
- Evaluates neural temporal baselines, hard-negative protocols, and cold-start settings under local constraints.
- Uses an evidence-aware decision router with confidence, abstention, and claim-control outputs.
- Preserves academic_submission_ready=False until reference verification and real pilot validation are complete.

## 5. Graphical Abstract Caption

Figure 1 summarizes the full Cyber TGNN AI pipeline from exported telemetry to analyst-facing decision support. It demonstrates workflow coverage, not production deployment or confirmed detection.

**Figure 1. Graphical abstract / full Cyber TGNN AI pipeline.** Section: Graphical Abstract Caption. Interpretation: Shows the defensive, read-only telemetry-to-decision-support workflow. Editable source: `manuscript/figures/figure_01_pipeline.svg`.

## 6. Introduction

SOC teams often face fragmented telemetry, alert overload, and limited time for contextual investigation. Prior work on SOC usability, alert triage, provenance triage, and contextual analysis motivates tools that assist analysts without removing human judgment [@oesch2020socusability; @oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase].

Cyber TGNN AI is motivated by the need to organize exported security telemetry into context-preserving evidence rather than isolated rows. Its design draws on security telemetry correlation, provenance-based investigation, graph-based security modeling, and temporal graph learning [@milajerdi2018holmes; @milajerdi2019poirot; @gao2021threatraptor; @ma2016protracer; @xu2020tgat; @rossi2020tgn]. The project is deliberately framed as an analyst-support and shadow-mode MVP.

The contributions are: (1) a file-based telemetry intake and anonymization workflow; (2) a graph-temporal representation pipeline; (3) candidate multi-stage behavior chain construction; (4) neural temporal baseline and robustness evaluation; (5) evidence-aware decision routing; and (6) release, handoff, and claim-control audit packaging.

## 7. Related Work

Alert fatigue and analyst-support literature emphasizes usability, prioritization, and contextual triage rather than fully automated conclusions [@oesch2020socusability; @oliver2024carbonfilter; @hassan2019nodoze; @vanede2022deepcase]. K3 NoDoze remains manually verification-required before submission.

Provenance and correlation systems motivate candidate chain construction and graph-based investigation while requiring careful wording around suspected behavior versus confirmed compromise [@milajerdi2018holmes; @milajerdi2019poirot; @gao2021threatraptor; @ma2016protracer; @ghosh2023ostinato; @wilkens2021kcsm; @ying2024sparse; @li2024marlin].

Graph and heterogeneous graph work supports entity-event representation, while temporal graph learning supports time-ordered interactions and inductive generalization [@dong2016gid; @lv2021heterogeneouscyber; @wang2021threatrace; @hamilton2017graphsage; @xu2020tgat; @rossi2020tgn; @pareja2019evolvegcn; @huang2023tgb].

Log anomaly detection and evaluation studies motivate sequence baselines and caution against overinterpreting benchmark results [@du2017deeplog; @meng2019loganomaly; @chen2021logsurvey; @le2022howfar; @guo2021logbert]. K24 DeepLog remains manually verification-required before submission.

Calibration, uncertainty, abstention, and privacy-preserving log anonymization support the project decision-router and pilot-intake constraints [@guo2017calibration; @lakshminarayanan2017deepensembles; @geifman2019selectivenet; @liu2019deepgamblers; @ovadia2019shiftuncertainty; @fan2004prefixpreserving; @slagell2006flaim; @ubik2007realtimeanon; @aghili2025privacylogs; @bargale2025eventloganonymization; @aghili2025sdlog].

## 8. Materials and Methods

### 8.1 System Overview

Cyber TGNN AI is organized into telemetry intake, preprocessing, graph construction, temporal processing, anomaly scoring, candidate chain analysis, model comparison, decision routing, SOC-style output, dashboard packaging, release packaging, and claim-control documentation. Figure 2 shows the system architecture.

**Figure 2. System architecture.** Section: 8.1. Interpretation: Shows modular boundaries between intake, graph construction, evaluation, router, and reporting. Editable source: `manuscript/figures/figure_02_architecture.svg`.

### 8.2 Telemetry Intake and Deterministic Anonymization

The intake layer maps exported sample, CICIDS-style, Cloudflare-like, Splunk-like, Wazuh-like, Nginx-like, Linux authentication, and Windows Security-style inputs into a standard event schema. Deterministic anonymization supports repeatable shadow-mode review without live credentials. Figure 3 shows the intake workflow. Algorithm 1 summarizes the process.

**Algorithm 1. Telemetry intake and anonymization.**
1. Read exported telemetry file.
2. Detect or select source adapter.
3. Map fields into the standard event schema.
4. Apply deterministic anonymization to sensitive fields.
5. Validate schema and write adapted logs.

**Figure 3. Telemetry intake and anonymization workflow.** Section: 8.2. Interpretation: Shows file-based adapters and deterministic anonymization before analysis. Editable source: `manuscript/figures/figure_03_intake_anonymization.svg`.

### 8.3 Heterogeneous Temporal Security Graph Construction

Equation 1 defines the heterogeneous temporal graph as G_t=(V,E_t,X_v,X_e,T), where V contains entity and event nodes, E_t contains timestamped relations, X_v and X_e contain node and edge attributes, and T is the ordered event-time domain. Equation 2 defines temporal edge construction as e_i=(u_i,v_i,type_i,t_i,x_i), sorted by t_i and optionally assigned to time windows.

Figure 4 shows the schema and Algorithm 2 summarizes construction.

**Algorithm 2. Graph-temporal construction.**
1. Read cleaned event logs.
2. Create stable entity and event nodes.
3. Create event-centered and optional entity-expanded edges.
4. Sort edges chronologically.
5. Export graph tables and temporal edge streams.

**Figure 4. Heterogeneous temporal security graph schema.** Section: 8.3. Interpretation: Shows event, entity, edge, and temporal attributes without claiming real topology. Editable source: `manuscript/figures/figure_04_graph_schema.svg`.

### 8.4 Graph-Temporal Anomaly and Candidate Chain Analysis

Equation 3 defines the graph-temporal anomaly score as a weighted combination of entity frequency anomaly, path rarity, temporal burst, graph novelty, sequence anomaly, and TGNN-style memory intensity. Equation 4 defines the candidate chain score as an aggregation over temporally compatible event links and evidence consistency. These are triage signals, not confirmed attack attribution.

Figure 5 illustrates candidate chain construction.

**Algorithm 3. Candidate chain extraction.**
1. Read temporal edge stream.
2. Identify temporally compatible event transitions.
3. Aggregate graph and sequence evidence.
4. Rank candidate chains for analyst review.
5. Preserve alternative explanations and missing evidence notes.

**Figure 5. Candidate multi-stage behavior chain construction.** Section: 8.4. Interpretation: Shows candidate chain assembly as triage context, not confirmed compromise. Editable source: `manuscript/figures/figure_05_candidate_chain.svg`.

### 8.5 Neural Temporal Baselines

The project includes dependency-safe neural temporal baselines and TGNN-style memory MVP components. These components are used for controlled research comparison and do not constitute a full neural TGN/TGAT implementation.

### 8.6 Hard-Negative and Cold-Start Evaluation Protocols

Chronological splitting, hard-negative tests, and cold-start evaluation reduce leakage risk and stress the project under more realistic local validation conditions. Figure 6 maps the evaluation flow.

**Figure 6. Neural temporal baseline and evaluation protocols.** Section: 8.5-8.6. Interpretation: Shows chronological splits, hard-negative, and cold-start evaluation controls. Editable source: `manuscript/figures/figure_06_neural_temporal_eval.svg`.

### 8.7 Evidence-Aware Decision Router

Equation 5 defines calibrated confidence as a transformed model score calibrated on validation data where available. Equation 6 defines the router decision rule: route to a model-supported decision only when confidence, agreement, and evidence thresholds are met; otherwise abstain or request analyst review. Algorithm 4 summarizes the router.

**Algorithm 4. Evidence-aware decision routing.**
1. Load model outputs and evidence summaries.
2. Compute confidence, agreement, and reason features.
3. Apply validation-only calibration where available.
4. Route high-confidence cases to decision cards.
5. Abstain or request review when evidence is insufficient.

**Figure 7. Evidence-aware decision router.** Section: 8.7. Interpretation: Shows confidence, abstention, and analyst-facing decision routing. Editable source: `manuscript/figures/figure_07_decision_router.svg`.

### 8.8 Release, Handoff, and Claim-Control Audit

The release and handoff layers package reproducibility artifacts, claim-control documentation, and non-claim constraints. Figure 9 shows the claim-to-evidence map.

**Figure 9. Claim-to-evidence and release-readiness map.** Section: 8.8. Interpretation: Shows claim-control, evidence traceability, and non-claim governance. Editable source: `manuscript/figures/figure_09_claim_evidence.svg`.

## 9. Results

### 9.1 End-to-End Pipeline Validation

At task start, the known validation result was 243 passed. After Sprint-38, the local suite reported 248 passed. These are local software tests, not production validation.

### 9.2 Telemetry Intake and Graph Construction Results

The project generated graph and temporal outputs for sample, CICIDS-style, Cloudflare-like, Splunk-like, Wazuh-like, pilot sample, and CICIDS2017 benchmark-preparation workflows. When metadata was pseudo-generated for flow-feature-only CICIDS2017 data, the project explicitly marked pseudo_metadata_used=True and avoided topology claims.

### 9.3 Neural Temporal Baseline Results

Neural temporal components were evaluated as local research baselines and dependency-safe prototypes. Missing or unavailable dependency contexts were safely skipped rather than treated as failed production capability.

### 9.4 Hard-Negative and Cold-Start Results

Hard-negative and cold-start reports were generated to stress temporal generalization and entity novelty. The manuscript treats these as local robustness probes rather than real-world deployment evidence.

### 9.5 Decision Router Results

The decision router reported F1=0.9157 compared with best single-model F1=0.8969, a local gain of +0.0188. High-confidence precision was 0.9383 and abstention_rate was 0.1754. Figure 7 and Figure 8 show router and SOC card interpretation.

**Figure 8. SOC decision card/dashboard interpretation.** Section: 9.5. Interpretation: Shows cautious SOC-style explanation, risk, and recommendation outputs. Editable source: `manuscript/figures/figure_08_soc_card.svg`.

### 9.6 Pilot Sample E2E and Release Packaging Results

Sprint-32 generated and processed six synthetic pilot sample files: 6 sample files generated, detected, ready, anonymized; shadow pipeline completed; graph outputs created; drift completed. Sprint-34 reported release_bundle_created=True, critical_findings=0, docker_status=not_validated. These results support reproducible review and shadow-mode demonstration, not production readiness.

## 10. Discussion

The project contribution is a controlled, claim-safe integration of telemetry intake, graph-temporal representation, robustness-oriented evaluation, and evidence-aware decision routing. The strongest practical value is the ability to convert heterogeneous exported telemetry into inspectable graph-temporal evidence and cautious SOC-style decision cards. The main limitation is that current validation is local and prototype-oriented.

## 11. Threats to Validity

Threats include synthetic pilot data, limited real exported telemetry, benchmark artifacts, pseudo metadata for flow-feature-only CICIDS2017 files, dependency-safe model substitutes, and unverified citation metadata. These threats prevent submission-readiness and production-readiness claims.

## 12. Limitations and Non-Claims

Cyber TGNN AI is not production-ready. It does not claim APT detection, confirmed compromise detection, actor attribution, automated response, SIEM/SOAR replacement, or full neural TGN/TGAT implementation. It is a defensive analyst-support MVP and paper draft package.

## 13. Practical Implications and Recommendations

The project can support analyst review, portfolio demonstration, research planning, and pilot preparation. Recommended next steps are manual citation verification, real pilot export validation, expanded benchmark sampling, analyst feedback collection, and stricter external evaluation.

## 14. Conclusion and Future Work

Cyber TGNN AI demonstrates a structured path from exported telemetry to graph-temporal evidence and analyst-facing decision support. Future work should prioritize real pilot validation, verified literature metadata, larger benchmark evaluation, and carefully scoped neural temporal experiments.

## 15. Declaration of Generative AI and AI-Assisted Technologies

This manuscript draft and supporting documentation were prepared with AI-assisted drafting and coding support. All citations, claims, and metrics require human verification before academic submission. The project does not rely on generated text as evidence of scientific validity.

## 16. References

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

## 17. Appendices

Appendix A contains the claim-to-evidence matrix. Appendix B contains metric traceability. Appendix C contains limitations and non-claims. These appendices are also exported under `manuscript/appendices/`.

### Core Table Index

| Table | Purpose | Traceability |
| --- | --- | --- |
| Table 1 | Literature positioning matrix | `manuscript/tables/table_plan.md` |
| Table 2 | Supported telemetry sources and generated artifacts | `manuscript/tables/table_plan.md` |
| Table 3 | Graph schema: node types, edge types, temporal attributes | `manuscript/tables/table_plan.md` |
| Table 4 | Sprint/output traceability table | `manuscript/tables/table_plan.md` |
| Table 5 | Model and decision-router metric summary | `manuscript/tables/table_plan.md` |
| Table 6 | Hard-negative and cold-start protocol comparison | `manuscript/tables/table_plan.md` |
| Table 7 | Claim-to-evidence matrix | `manuscript/tables/table_plan.md` |
| Table 8 | Limitations and non-claims | `manuscript/tables/table_plan.md` |

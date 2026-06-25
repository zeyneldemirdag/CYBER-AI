# Cyber TGNN AI için K1-K27 literatür kurtarma paketi

Bu dosya, Deep Research ekranında görünen K1-K27 çıktısının pratik Markdown kopyasıdır. Sprint-37 ingestion için `references/deep-research-report-k1-k27.md` adına koyulabilir.

Notlar:
- K3 NoDoze ve K24 DeepLog için final akademik gönderim öncesi manuel venue/DOI kontrolü gereklidir.
- MPI / provenance graph investigation etiketi bu geçişte bağımsız paper olarak çözülemedi; ProTracer, POIROT, SPARSE ve Marlin ile kapatmak daha güvenlidir.
- Bu kaynaklar Cyber TGNN AI için production/confirmed compromise/APT attribution claim’i üretmek için değil, analyst-support, correlation, graph-temporal modeling ve evidence-aware routing çerçevesini akademik zemine oturtmak için kullanılmalıdır.

## Claim grupları

C1: SOC ekipleri yüksek hacimli alarm ve log yükü altında çalışır; alert fatigue ve triage problemi vardır.  
C2: Tekil alarmlar yerine ilişkili olayların korelasyonu analist desteği için değerlidir.  
C3: Provenance graph ve security event graph yaklaşımları olay ilişkilerini ve candidate attack chains analiz etmek için kullanılabilir.  
C4: Graph-based ve heterogeneous graph yaklaşımları siber güvenlik telemetrisi modellemede kullanılabilir.  
C5: Temporal graph learning yöntemleri zamansal olay ilişkilerini modellemek için akademik olarak geçerli bir model ailesidir.  
C6: Inductive / cold-start graph learning problemi security telemetry gibi değişken ortamlarda önemlidir.  
C7: Log anomaly detection için sequence/deep learning yaklaşımları yaygın bir akademik temeldir.  
C8: Cyber TGNN AI, üretim SOC sistemi değil; analyst-support, shadow-mode, graph-temporal decision-support MVP olarak konumlandırılmalıdır.

---

## K1 — An Assessment of the Usability of Machine Learning Based Tools for the Security Operations Center
Authors: Sean Oesch, Robert Bridges, Jared Smith, Justin Beaver, John Goodall, Kelly Huffer, Craig Miles, Dan Scofield  
Year/Venue: 2020, arXiv preprint  
DOI or official URL: arXiv:2012.09013  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: SOC analistlerinin ML tabanlı araçları kullanımında zihinsel model, güven, kullanılabilirlik ve yanlış kullanıma ilişkin sorunları ortaya koyar.  
Supports project section: P1  
Supported claim: C1, C8  
Topic tags: SOC; analyst workflow; usability; alert triage; human-in-the-loop  
BibTeX: `@article{oesch2020socusability, title={An Assessment of the Usability of Machine Learning Based Tools for the Security Operations Center}, author={Oesch, Sean and Bridges, Robert and Smith, Jared and Beaver, Justin and Goodall, John and Huffer, Kelly and Miles, Craig and Scofield, Dan}, journal={arXiv preprint arXiv:2012.09013}, year={2020}}`

## K2 — Carbon Filter: Real-time Alert Triage Using Large Scale Clustering and Fast Search
Authors: Jonathan Oliver, Raghav Batta, Adam Bates, Muhammad Adil Inam, Shelly Mehta, Shugao Xia  
Year/Venue: 2024, arXiv preprint  
DOI or official URL: arXiv:2405.04691  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Alert fatigue ve yüksek false-positive yükünü ölçeklenebilir triage ile azaltmaya odaklanır.  
Supports project section: P1, P2  
Supported claim: C1, C2, C8  
Topic tags: alert fatigue; triage; SOC; prioritization  
BibTeX: `@article{oliver2024carbonfilter, title={Carbon Filter: Real-time Alert Triage Using Large Scale Clustering and Fast Search}, author={Oliver, Jonathan and Batta, Raghav and Bates, Adam and Inam, Muhammad Adil and Mehta, Shelly and Xia, Shugao}, journal={arXiv preprint arXiv:2405.04691}, year={2024}}`

## K3 — NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage
Authors: Wajih Ul Hassan, Shengjian Guo, Ding Li, Zhengzhang Chen, Kangkook Jee, Zhichun Li, Adam Bates  
Year/Venue: 2019, Network and Distributed Systems Security Symposium  
DOI or official URL: original venue page not re-fetched in this pass; recovered via DeepCASE reference list  
Open PDF status: open PDF not verified  
Open PDF URL if officially available: unknown  
Short summary: Provenance tabanlı otomatik triage yaklaşımıyla threat alert fatigue sorununa odaklanır.  
Supports project section: P1, P2  
Supported claim: C1, C2, C3, C8  
Topic tags: alert fatigue; provenance triage; SOC; threat hunting  
Manual verification: required  
BibTeX: `@inproceedings{hassan2019nodoze, title={NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage}, author={Hassan, Wajih Ul and Guo, Shengjian and Li, Ding and Chen, Zhengzhang and Jee, Kangkook and Li, Zhichun and Bates, Adam}, booktitle={Network and Distributed Systems Security Symposium}, year={2019}, note={metadata recovered from academic reference list; final venue page should be manually checked}}`

## K4 — DEEPCASE: Semi-Supervised Contextual Analysis of Security Events
Authors: Thijs van Ede, Hojjat Aghakhani, Noah Spahn, Riccardo Bortolameotti, Marco Cova, Andrea Continella, Maarten van Steen, Andreas Peter, Christopher Kruegel, Giovanni Vigna  
Year/Venue: 2022, IEEE Symposium on Security and Privacy  
DOI or official URL: 10.1109/SP46214.2022.9833671  
Open PDF status: yes  
Open PDF URL if officially available: UCSB-hosted PDF  
Short summary: Tekil event yerine event context kullanarak security events’i gruplayıp operator workload’u düşürür.  
Supports project section: P1, P2  
Supported claim: C1, C2, C8  
Topic tags: contextual analysis; SOC; alert triage; correlation; explainability  
BibTeX: `@inproceedings{vanede2022deepcase, title={DEEPCASE: Semi-Supervised Contextual Analysis of Security Events}, author={van Ede, Thijs and Aghakhani, Hojjat and Spahn, Noah and Bortolameotti, Riccardo and Cova, Marco and Continella, Andrea and van Steen, Maarten and Peter, Andreas and Kruegel, Christopher and Vigna, Giovanni}, booktitle={2022 IEEE Symposium on Security and Privacy}, year={2022}, doi={10.1109/SP46214.2022.9833671}}`

## K5 — HOLMES: Real-time APT Detection through Correlation of Suspicious Information Flows
Authors: Sadegh M. Milajerdi, Rigel Gjomemo, Birhanu Eshete, R. Sekar, V. N. Venkatakrishnan  
Year/Venue: 2018, arXiv preprint  
DOI or official URL: arXiv:1810.01594  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Suspicious information flows korelasyonu ile yüksek seviyeli saldırı özeti üretir; candidate-chain / attack summary graph mantığını destekler.  
Supports project section: P2  
Supported claim: C2, C3  
Topic tags: provenance; attack correlation; information flows; investigation graph  
BibTeX: `@article{milajerdi2018holmes, title={HOLMES: Real-time APT Detection through Correlation of Suspicious Information Flows}, author={Milajerdi, Sadegh M. and Gjomemo, Rigel and Eshete, Birhanu and Sekar, R. and Venkatakrishnan, V. N.}, journal={arXiv preprint arXiv:1810.01594}, year={2018}}`

## K6 — POIROT: Aligning Attack Behavior with Kernel Audit Records for Cyber Threat Hunting
Authors: Sadegh M. Milajerdi, Birhanu Eshete, Rigel Gjomemo, V. N. Venkatakrishnan  
Year/Venue: 2019, arXiv preprint  
DOI or official URL: arXiv:1910.00056  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: CTI ilişkilerini provenance graph ile eşleyerek attack steps arar.  
Supports project section: P2  
Supported claim: C2, C3  
Topic tags: threat hunting; provenance graph; CTI correlation; graph matching  
BibTeX: `@article{milajerdi2019poirot, title={POIROT: Aligning Attack Behavior with Kernel Audit Records for Cyber Threat Hunting}, author={Milajerdi, Sadegh M. and Eshete, Birhanu and Gjomemo, Rigel and Venkatakrishnan, V. N.}, journal={arXiv preprint arXiv:1910.00056}, year={2019}}`

## K7 — A System for Efficiently Hunting for Cyber Threats in Computer Systems Using Threat Intelligence
Authors: Peng Gao, Fei Shao, Xiaoyuan Liu, Xusheng Xiao, Haoyuan Liu, Zheng Qin, Fengyuan Xu, Prateek Mittal, Sanjeev R. Kulkarni, Dawn Song  
Year/Venue: 2021, arXiv preprint  
DOI or official URL: arXiv:2101.06761  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: ThreatRaptor sistemiyle OSCTI’den davranış çıkarıp system audit logs üzerinde avlama yapar.  
Supports project section: P2  
Supported claim: C2, C3  
Topic tags: ThreatRaptor; CTI; query synthesis; audit logs  
BibTeX: `@article{gao2021threatraptor, title={A System for Efficiently Hunting for Cyber Threats in Computer Systems Using Threat Intelligence}, author={Gao, Peng and Shao, Fei and Liu, Xiaoyuan and Xiao, Xusheng and Liu, Haoyuan and Qin, Zheng and Xu, Fengyuan and Mittal, Prateek and Kulkarni, Sanjeev R. and Song, Dawn}, journal={arXiv preprint arXiv:2101.06761}, year={2021}}`

## K8 — ProTracer: towards practical provenance tracing by alternating between logging and tainting
Authors: Shiqing Ma, Xiangyu Zhang, Dongyan Xu  
Year/Venue: 2016, NDSS 2016  
DOI or official URL: 10.14722/ndss.2016.23350  
Open PDF status: yes  
Open PDF URL if officially available: Rutgers open-access record / NDSS PDF  
Short summary: Lightweight provenance tracing ile saldırı causal graph’larını daha pratik hale getirir.  
Supports project section: P2  
Supported claim: C3  
Topic tags: provenance tracing; causal graph; attack investigation  
BibTeX: `@inproceedings{ma2016protracer, title={ProTracer: towards practical provenance tracing by alternating between logging and tainting}, author={Ma, Shiqing and Zhang, Xiangyu and Xu, Dongyan}, booktitle={23rd Annual Network and Distributed System Security Symposium}, year={2016}, doi={10.14722/ndss.2016.23350}}`

## K9 — OSTINATO: Cross-host Attack Correlation Through Attack Activity Similarity Detection
Authors: Sutanu Kumar Ghosh, Kiavash Satvat, Rigel Gjomemo, V. N. Venkatakrishnan  
Year/Venue: 2023, arXiv preprint  
DOI or official URL: arXiv:2312.09321  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Çoklu host üzerinde benzer TTP’leri ilişkilendirerek cross-host correlation yapar.  
Supports project section: P2  
Supported claim: C2, C3  
Topic tags: cross-host correlation; TTP similarity; threat hunting  
BibTeX: `@article{ghosh2023ostinato, title={OSTINATO: Cross-host Attack Correlation Through Attack Activity Similarity Detection}, author={Ghosh, Sutanu Kumar and Satvat, Kiavash and Gjomemo, Rigel and Venkatakrishnan, V. N.}, journal={arXiv preprint arXiv:2312.09321}, year={2023}}`

## K10 — Multi-Stage Attack Detection via Kill Chain State Machines
Authors: Florian Wilkens, Felix Ortmann, Steffen Haas, Matthias Vallentin, Mathias Fischer  
Year/Venue: 2021, arXiv preprint  
DOI or official URL: arXiv:2103.14628  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Çok sayıda singleton alert’i daha küçük attack-scenario graph’lara indirger.  
Supports project section: P2  
Supported claim: C2, C3  
Topic tags: multi-stage attack; kill chain; scenario graph; summarization  
BibTeX: `@article{wilkens2021kcsm, title={Multi-Stage Attack Detection via Kill Chain State Machines}, author={Wilkens, Florian and Ortmann, Felix and Haas, Steffen and Vallentin, Matthias and Fischer, Mathias}, journal={arXiv preprint arXiv:2103.14628}, year={2021}}`

## K11 — SPARSE: Semantic Tracking and Path Analysis for Attack Investigation in Real-time
Authors: Jie Ying, Tiantian Zhu, Wenrui Cheng, Qixuan Yuan, Mingjun Ma, Chunlin Xiong, Tieming Chen, Mingqi Lv, Yan Chen  
Year/Venue: 2024, arXiv preprint  
DOI or official URL: arXiv:2405.02629  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Büyük provenance graph’lardan real-time kritik component graph çıkarır.  
Supports project section: P2  
Supported claim: C3  
Topic tags: provenance graph; path analysis; attack investigation  
BibTeX: `@article{ying2024sparse, title={SPARSE: Semantic Tracking and Path Analysis for Attack Investigation in Real-time}, author={Ying, Jie and Zhu, Tiantian and Cheng, Wenrui and Yuan, Qixuan and Ma, Mingjun and Xiong, Chunlin and Chen, Tieming and Lv, Mingqi and Chen, Yan}, journal={arXiv preprint arXiv:2405.02629}, year={2024}}`

## K12 — Marlin: Knowledge-Driven Analysis of Provenance Graphs for Efficient and Robust Detection of Cyber Attacks
Authors: Zhenyuan Li, Yangyang Wei, Xiangmin Shen, Lingzhi Wang, Yan Chen, Haitao Xu, Shouling Ji, Fan Zhang, Liang Hou, Wenmao Liu, Xuhong Zhang, Jianwei Ying  
Year/Venue: 2024, arXiv preprint  
DOI or official URL: arXiv:2403.12541  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Query graph ile provenance graph alignment yapar; knowledge-guided graph analysis ve yorumlanabilir altgraf bulma açısından güçlüdür.  
Supports project section: P2, P3  
Supported claim: C3, C4  
Topic tags: provenance graph; alignment; interpretable detection  
BibTeX: `@article{li2024marlin, title={Marlin: Knowledge-Driven Analysis of Provenance Graphs for Efficient and Robust Detection of Cyber Attacks}, author={Li, Zhenyuan and Wei, Yangyang and Shen, Xiangmin and Wang, Lingzhi and Chen, Yan and Xu, Haitao and Ji, Shouling and Zhang, Fan and Hou, Liang and Liu, Wenmao and Zhang, Xuhong and Ying, Jianwei}, journal={arXiv preprint arXiv:2403.12541}, year={2024}}`

## K13 — GID: Graph-based Intrusion Detection on Massive Process Traces for Enterprise Security Systems
Authors: Boxiang Dong, Zhengzhang Chen, Hui Wang, Lu-An Tang, Kai Zhang, Ying Lin, Haifeng Chen, Guofei Jiang  
Year/Venue: 2016, arXiv preprint  
DOI or official URL: arXiv:1608.02639  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Heterogeneous process traces’i graph olarak modelliyor ve suspicious paths arıyor.  
Supports project section: P3  
Supported claim: C4  
Topic tags: graph IDS; process traces  
BibTeX: `@article{dong2016gid, title={GID: Graph-based Intrusion Detection on Massive Process Traces for Enterprise Security Systems}, author={Dong, Boxiang and Chen, Zhengzhang and Wang, Hui and Tang, Lu-An and Zhang, Kai and Lin, Ying and Chen, Haifeng and Jiang, Guofei}, journal={arXiv preprint arXiv:1608.02639}, year={2016}}`

## K14 — A Heterogeneous Graph Learning Model for Cyber-Attack Detection
Authors: Mingqi Lv, Chengyu Dong, Tieming Chen, Tiantian Zhu, Qijie Song, Yuan Fan  
Year/Venue: 2021, arXiv preprint  
DOI or official URL: arXiv:2112.08986  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Provenance verisini heterogeneous graph’a çevirip malicious/benign ayrımı yapar.  
Supports project section: P3  
Supported claim: C4  
Topic tags: heterogeneous graph; provenance  
BibTeX: `@article{lv2021heterogeneouscyber, title={A Heterogeneous Graph Learning Model for Cyber-Attack Detection}, author={Lv, Mingqi and Dong, Chengyu and Chen, Tieming and Zhu, Tiantian and Song, Qijie and Fan, Yuan}, journal={arXiv preprint arXiv:2112.08986}, year={2021}}`

## K15 — threaTrace: Detecting and Tracing Host-based Threats in Node Level Through Provenance Graph Learning
Authors: Su Wang, Zhiliang Wang, Tao Zhou, Xia Yin, Dongqi Han, Han Zhang, Hongbin Sun, Xingang Shi, Jiahai Yang  
Year/Venue: 2021, arXiv preprint  
DOI or official URL: arXiv:2111.04333  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Provenance graph üzerinde GraphSAGE uyarlamasıyla node-level threat detection yapar.  
Supports project section: P3, P4  
Supported claim: C4, C6  
Topic tags: GraphSAGE; provenance; inductive  
BibTeX: `@article{wang2021threatrace, title={threaTrace: Detecting and Tracing Host-based Threats in Node Level Through Provenance Graph Learning}, author={Wang, Su and Wang, Zhiliang and Zhou, Tao and Yin, Xia and Han, Dongqi and Zhang, Han and Sun, Hongbin and Shi, Xingang and Yang, Jiahai}, journal={arXiv preprint arXiv:2111.04333}, year={2021}}`

## K16 — Inductive Representation Learning on Large Graphs
Authors: William L. Hamilton, Rex Ying, Jure Leskovec  
Year/Venue: 2017, arXiv preprint  
DOI or official URL: arXiv:1706.02216  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: GraphSAGE ile unseen nodes için function-based inductive embeddings üretir.  
Supports project section: P4  
Supported claim: C4, C6  
Topic tags: GraphSAGE; inductive  
BibTeX: `@article{hamilton2017graphsage, title={Inductive Representation Learning on Large Graphs}, author={Hamilton, William L. and Ying, Rex and Leskovec, Jure}, journal={arXiv preprint arXiv:1706.02216}, year={2017}}`

## K17 — Inductive Representation Learning on Temporal Graphs
Authors: Da Xu, Chuanwei Ruan, Evren Korpeoglu, Sushant Kumar, Kannan Achan  
Year/Venue: 2020, arXiv preprint  
DOI or official URL: arXiv:2002.07962  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: TGAT ile time encoding + attention üzerinden temporal graph’larda inductive inference yapar.  
Supports project section: P4  
Supported claim: C5, C6  
Topic tags: TGAT; temporal attention  
BibTeX: `@article{xu2020tgat, title={Inductive Representation Learning on Temporal Graphs}, author={Xu, Da and Ruan, Chuanwei and Korpeoglu, Evren and Kumar, Sushant and Achan, Kannan}, journal={arXiv preprint arXiv:2002.07962}, year={2020}}`

## K18 — Temporal Graph Networks for Deep Learning on Dynamic Graphs
Authors: Emanuele Rossi, Ben Chamberlain, Fabrizio Frasca, Davide Eynard, Federico Monti, Michael Bronstein  
Year/Venue: 2020, arXiv preprint  
DOI or official URL: arXiv:2006.10637  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: TGN memory modülleriyle event-stream dynamic graph learning için jenerik çerçeve önerir.  
Supports project section: P4  
Supported claim: C5  
Topic tags: TGN; memory; dynamic graphs  
BibTeX: `@article{rossi2020tgn, title={Temporal Graph Networks for Deep Learning on Dynamic Graphs}, author={Rossi, Emanuele and Chamberlain, Ben and Frasca, Fabrizio and Eynard, Davide and Monti, Federico and Bronstein, Michael}, journal={arXiv preprint arXiv:2006.10637}, year={2020}}`

## K19 — EvolveGCN: Evolving Graph Convolutional Networks for Dynamic Graphs
Authors: Aldo Pareja, Giacomo Domeniconi, Jie Chen, Tengfei Ma, Toyotaro Suzumura, Hiroki Kanezashi, Tim Kaler, Tao B. Schardl, Charles E. Leiserson  
Year/Venue: 2019, arXiv preprint  
DOI or official URL: arXiv:1902.10191  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Node embedding’leri doğrudan evirmek yerine GCN parametrelerini zaman içinde evrimleştirir.  
Supports project section: P4  
Supported claim: C5, C6  
Topic tags: EvolveGCN; dynamic GCN  
BibTeX: `@article{pareja2019evolvegcn, title={EvolveGCN: Evolving Graph Convolutional Networks for Dynamic Graphs}, author={Pareja, Aldo and Domeniconi, Giacomo and Chen, Jie and Ma, Tengfei and Suzumura, Toyotaro and Kanezashi, Hiroki and Kaler, Tim and Schardl, Tao B. and Leiserson, Charles E.}, journal={arXiv preprint arXiv:1902.10191}, year={2019}}`

## K20 — Representation Learning over Dynamic Graphs
Authors: Rakshit Trivedi, Mehrdad Farajtabar, Prasenjeet Biswal, Hongyuan Zha  
Year/Venue: 2018, arXiv preprint  
DOI or official URL: arXiv:1803.04051  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: DyRep ile evolving embeddings ve two-timescale point processes yaklaşımını sunar.  
Supports project section: P4  
Supported claim: C5  
Topic tags: DyRep; point process  
BibTeX: `@article{trivedi2018dyrep, title={Representation Learning over Dynamic Graphs}, author={Trivedi, Rakshit and Farajtabar, Mehrdad and Biswal, Prasenjeet and Zha, Hongyuan}, journal={arXiv preprint arXiv:1803.04051}, year={2018}}`

## K21 — Predicting Dynamic Embedding Trajectory in Temporal Interaction Networks
Authors: Srijan Kumar, Xikun Zhang, Jure Leskovec  
Year/Venue: 2019, arXiv preprint  
DOI or official URL: arXiv:1908.01207  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: JODIE kullanıcı/öğe etkileşimlerinin embedding trajectory’sini öğrenir.  
Supports project section: P4  
Supported claim: C5  
Topic tags: JODIE; temporal interactions  
BibTeX: `@article{kumar2019jodie, title={Predicting Dynamic Embedding Trajectory in Temporal Interaction Networks}, author={Kumar, Srijan and Zhang, Xikun and Leskovec, Jure}, journal={arXiv preprint arXiv:1908.01207}, year={2019}}`

## K22 — Dynamic Graph Representation Learning via Self-Attention Networks
Authors: Aravind Sankar, Yanhong Wu, Liang Gou, Wei Zhang, Hao Yang  
Year/Venue: 2018, arXiv preprint  
DOI or official URL: arXiv:1812.09430  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: DySAT self-attention ile hem structural hem temporal boyutu birlikte işler.  
Supports project section: P4  
Supported claim: C5  
Topic tags: DySAT; self-attention  
BibTeX: `@article{sankar2018dysat, title={Dynamic Graph Representation Learning via Self-Attention Networks}, author={Sankar, Aravind and Wu, Yanhong and Gou, Liang and Zhang, Wei and Yang, Hao}, journal={arXiv preprint arXiv:1812.09430}, year={2018}}`

## K23 — Temporal Graph Benchmark for Machine Learning on Temporal Graphs
Authors: Shenyang Huang, Farimah Poursafaei, Jacob Danovitch, Matthias Fey, Weihua Hu, Emanuele Rossi, Jure Leskovec, Michael Bronstein, Guillaume Rabusseau, Reihaneh Rabbany  
Year/Venue: 2023, arXiv preprint  
DOI or official URL: arXiv:2307.01026  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Temporal graph modellerinin gerçekçi ve tekrarlanabilir değerlendirmeye ihtiyaç duyduğunu gösterir.  
Supports project section: P4  
Supported claim: C5, C6  
Topic tags: benchmark; temporal graphs; reproducibility  
BibTeX: `@article{huang2023tgb, title={Temporal Graph Benchmark for Machine Learning on Temporal Graphs}, author={Huang, Shenyang and Poursafaei, Farimah and Danovitch, Jacob and Fey, Matthias and Hu, Weihua and Rossi, Emanuele and Leskovec, Jure and Bronstein, Michael and Rabusseau, Guillaume and Rabbany}, journal={arXiv preprint arXiv:2307.01026}, year={2023}}`

## K24 — DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning
Authors: Min Du, Feifei Li, Guineng Zheng, Vivek Srikumar  
Year/Venue: 2017, original venue should be manually re-checked before submission  
DOI or official URL: official venue/DOI not re-fetched in this pass  
Open PDF status: open PDF not verified  
Open PDF URL if officially available: unknown  
Short summary: LSTM ile forecasting-style log anomaly detection’i popülerleştiren temel çalışmadır.  
Supports project section: P5  
Supported claim: C7  
Topic tags: LSTM; forecasting; log anomaly  
Manual verification: required  
BibTeX: `@inproceedings{du2017deeplog, title={DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning}, author={Du, Min and Li, Feifei and Zheng, Guineng and Srikumar, Vivek}, year={2017}, note={metadata should be manually checked against the original venue before submission}}`

## K25 — LogAnomaly: Unsupervised Detection of Sequential and Quantitative Anomalies in Unstructured Logs
Authors: Weibin Meng, Ying Liu, Yichen Zhu, Shenglin Zhang, Dan Pei, Yuqing Liu, Yihao Chen, Ruizhi Zhang, Shimin Tao, Pei Sun, Rong Zhou  
Year/Venue: 2019, Proceedings of the Twenty-Eighth International Joint Conference on Artificial Intelligence  
DOI or official URL: 10.24963/ijcai.2019/658  
Open PDF status: yes  
Open PDF URL if officially available: IJCAI PDF  
Short summary: Template semantics ile hem sequential hem quantitative anomaly’yi birlikte ele alır.  
Supports project section: P5  
Supported claim: C7  
Topic tags: LogAnomaly; unsupervised log anomaly; template semantics  
BibTeX: `@inproceedings{meng2019loganomaly, title={LogAnomaly: Unsupervised Detection of Sequential and Quantitative Anomalies in Unstructured Logs}, author={Meng, Weibin and Liu, Ying and Zhu, Yichen and Zhang, Shenglin and Pei, Dan and Liu, Yuqing and Chen, Yihao and Zhang, Ruizhi and Tao, Shimin and Sun, Pei and Zhou, Rong}, booktitle={Proceedings of the Twenty-Eighth International Joint Conference on Artificial Intelligence}, pages={4739--4745}, year={2019}, doi={10.24963/ijcai.2019/658}}`

## K26 — Experience Report: Deep Learning-based System Log Analysis for Anomaly Detection
Authors: Zhuangbin Chen, Jinyang Liu, Wenwei Gu, Yuxin Su, Michael R. Lyu  
Year/Venue: 2021, arXiv preprint  
DOI or official URL: 10.48550/arXiv.2107.05908  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: DL tabanlı log anomaly detector’ları karşılaştırır ve pratik/yeniden-uygulanabilirlik sorunlarına işaret eder.  
Supports project section: P5  
Supported claim: C7, C8  
Topic tags: evaluation; reproducibility; log anomaly  
BibTeX: `@article{chen2021logsurvey, title={Experience Report: Deep Learning-based System Log Analysis for Anomaly Detection}, author={Chen, Zhuangbin and Liu, Jinyang and Gu, Wenwei and Su, Yuxin and Lyu, Michael R.}, journal={arXiv preprint arXiv:2107.05908}, year={2021}, doi={10.48550/arXiv.2107.05908}}`

## K27 — Log-based Anomaly Detection with Deep Learning: How Far Are We?
Authors: Van-Hoang Le, Hongyu Zhang  
Year/Venue: 2022, arXiv preprint  
DOI or official URL: arXiv:2202.04301  
Open PDF status: yes  
Open PDF URL if officially available: arXiv PDF  
Short summary: Veri seçimi, pencereleme ve evaluation protocol’ün sonucu ciddi biçimde etkilediğini gösterir.  
Supports project section: P5  
Supported claim: C7, C8  
Topic tags: evaluation pitfalls; log anomaly  
BibTeX: `@article{le2022howfar, title={Log-based Anomaly Detection with Deep Learning: How Far Are We?}, author={Le, Van-Hoang and Zhang, Hongyu}, journal={arXiv preprint arXiv:2202.04301}, year={2022}}`

---

# CSV formatında kaynak tablosu

```csv
ref_id,title,year,venue_or_source,supports_project_section,supported_claim,topic_tags,manual_verification
K1,An Assessment of the Usability of Machine Learning Based Tools for the Security Operations Center,2020,arXiv,P1,"C1|C8","SOC;usability;analyst workflow",no
K2,Carbon Filter: Real-time Alert Triage Using Large Scale Clustering and Fast Search,2024,arXiv,"P1|P2","C1|C2|C8","alert fatigue;triage;SOC",no
K3,NoDoze: Combatting Threat Alert Fatigue with Automated Provenance Triage,2019,NDSS,"P1|P2","C1|C2|C3|C8","provenance triage;alert fatigue",yes
K4,DEEPCASE: Semi-Supervised Contextual Analysis of Security Events,2022,IEEE S&P,"P1|P2","C1|C2|C8","contextual analysis;SOC;correlation",no
K5,HOLMES: Real-time APT Detection through Correlation of Suspicious Information Flows,2018,arXiv,P2,"C2|C3","information flows;correlation;summary graph",no
K6,POIROT: Aligning Attack Behavior with Kernel Audit Records for Cyber Threat Hunting,2019,arXiv,P2,"C2|C3","CTI;provenance;graph matching",no
K7,A System for Efficiently Hunting for Cyber Threats in Computer Systems Using Threat Intelligence,2021,arXiv,P2,"C2|C3","ThreatRaptor;CTI;query synthesis",no
K8,ProTracer: towards practical provenance tracing by alternating between logging and tainting,2016,NDSS,P2,"C3","provenance tracing;causal graph",no
K9,OSTINATO: Cross-host Attack Correlation Through Attack Activity Similarity Detection,2023,arXiv,P2,"C2|C3","cross-host correlation;TTP similarity",no
K10,Multi-Stage Attack Detection via Kill Chain State Machines,2021,arXiv,P2,"C2|C3","kill chain;scenario graph",no
K11,SPARSE: Semantic Tracking and Path Analysis for Attack Investigation in Real-time,2024,arXiv,P2,C3,"path analysis;attack investigation",no
K12,Marlin: Knowledge-Driven Analysis of Provenance Graphs for Efficient and Robust Detection of Cyber Attacks,2024,arXiv,"P2|P3","C3|C4","provenance graph;alignment",no
K13,GID: Graph-based Intrusion Detection on Massive Process Traces for Enterprise Security Systems,2016,arXiv,P3,C4,"graph IDS;process traces",no
K14,A Heterogeneous Graph Learning Model for Cyber-Attack Detection,2021,arXiv,P3,C4,"heterogeneous graph;provenance",no
K15,threaTrace: Detecting and Tracing Host-based Threats in Node Level Through Provenance Graph Learning,2021,arXiv,"P3|P4","C4|C6","GraphSAGE;provenance;inductive",no
K16,Inductive Representation Learning on Large Graphs,2017,arXiv,P4,"C4|C6","GraphSAGE;inductive",no
K17,Inductive Representation Learning on Temporal Graphs,2020,arXiv,P4,"C5|C6","TGAT;temporal attention",no
K18,Temporal Graph Networks for Deep Learning on Dynamic Graphs,2020,arXiv,P4,C5,"TGN;memory;dynamic graphs",no
K19,EvolveGCN: Evolving Graph Convolutional Networks for Dynamic Graphs,2019,arXiv,P4,"C5|C6","EvolveGCN;dynamic GCN",no
K20,Representation Learning over Dynamic Graphs,2018,arXiv,P4,C5,"DyRep;point process",no
K21,Predicting Dynamic Embedding Trajectory in Temporal Interaction Networks,2019,arXiv,P4,C5,"JODIE;temporal interactions",no
K22,Dynamic Graph Representation Learning via Self-Attention Networks,2018,arXiv,P4,C5,"DySAT;self-attention",no
K23,Temporal Graph Benchmark for Machine Learning on Temporal Graphs,2023,arXiv,P4,"C5|C6","benchmark;reproducibility",no
K24,DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning,2017,manual-recover-from-review,P5,C7,"LSTM;forecasting;log anomaly",yes
K25,LogAnomaly: Unsupervised Detection of Sequential and Quantitative Anomalies in Unstructured Logs,2019,IJCAI,P5,C7,"template semantics;log anomaly",no
K26,Experience Report: Deep Learning-based System Log Analysis for Anomaly Detection,2021,arXiv,P5,"C7|C8","evaluation;reproducibility",no
K27,Log-based Anomaly Detection with Deep Learning: How Far Are We?,2022,arXiv,P5,"C7|C8","evaluation pitfalls;protocol sensitivity",no
```

# Related Work için önerilen alt başlıklar

- SOC analyst overload, alert fatigue ve human-centered analyst support
- Security telemetry correlation, provenance graphs ve candidate-chain reasoning
- Graph-based ve heterogeneous graph modeling for security telemetry
- Temporal graph learning, inductive generalization ve benchmark disiplini
- Log anomaly detection baselines, evaluation pitfalls ve why abstention matters

# Makaledeki bölüm yerleşimi

- Introduction: K1, K2, K3, K4
- Related Work / SOC context: K1–K4
- Related Work / Correlation & Provenance: K5–K12
- Methodology / Graph Representation Rationale: K13–K16
- Methodology / Temporal Modeling Rationale: K17–K23
- Experimental Setup / Baselines: K24–K27
- Discussion / Limitations: K23, K26, K27
- Positioning / Non-Claims: K1, K4, K26, K27

# Mutlaka manuel doğrulanması gereken noktalar

- K3 NoDoze: final submission öncesi özgün NDSS sayfası ayrıca kontrol edilmeli.
- K24 DeepLog: final referans biçimi için özgün ACM/venue sayfası tekrar açılmalı.
- MPI / provenance graph investigation: bağımsız paper kimliği olarak çözülemedi; ProTracer, POIROT, SPARSE ve Marlin ile kapatmak daha güvenli.

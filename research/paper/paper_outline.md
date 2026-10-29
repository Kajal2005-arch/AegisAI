# AegisAI Journal Paper: Complete Master Outline & Research Evidence Map

---

## TITLE
**AegisAI: An Explainable Swarm-Intelligence-Optimized Ensemble Architecture for High-Throughput Network Intrusion Detection and Autonomous Security Operations**

---


---

# PAPER 1 SCOPE LOCK — INTEGRATED SOC + SOCIETAL IMPACT PAPER

**Primary Contribution Definition**:
An integrated AI-assisted cybersecurity monitoring and SOC-oriented platform, evaluated through controlled evidence from its ML intrusion-detection subsystem, with emphasis on practical and societal relevance.

### Primary Topics for Paper 1 (Current Paper):
- Cybersecurity problem and societal relevance
- AegisAI integrated architecture
- Network monitoring (Pcap4J)
- Kafka/event streaming
- ML-based intrusion detection at high level
- Ensemble learning at high level
- ACO feature selection at high level
- SHAP/explainability at high level
- Vulnerability assessment (CVE correlation)
- YARA signature scanning
- VirusTotal threat intelligence
- Honeypot decoy monitoring
- Incident lifecycle management
- SOC dashboard visualization
- Controlled benchmark evidence
- Practical applications
- Societal impact
- Responsible AI and human-in-the-loop operational principles
- Limitations and cross-dataset generalization at a high level

### Topics Reserved for Future Paper 2 (Advanced Swarm Feature Selection & Nested Statistical Validation):
- Detailed ACO algorithm formulation and pheromone mathematics
- ACO vs. PSO algorithmic comparison
- Detailed multi-method feature-selection comparison (RFE, Mutual Information, Gini Gain)
- Comprehensive repeated 15-fold statistical validation tables and pairwise Wilcoxon hypothesis testing
- Nested ACO fold-by-fold execution and evaluation
- Feature-selection Jaccard stability analysis ($32.41\% \pm 8.20\%$) and core invariant analysis
- Granular per-category attack analysis and confusion matrix dynamics

### Topics Reserved for Future Paper 3 (Cross-Dataset Domain Adaptation & Transfer Generalization):
- Detailed UNSW-NB15 <-> CICIDS2017 transfer experiments
- 8-feature core vs. 12-feature extended compatibility mappings
- Systematic domain-shift and baseline distribution drift analysis
- Detailed cross-dataset confusion matrices and transfer collapse mechanics
- Feature-semantic harmonization and parser ontology analysis

### Potential Future Paper 4 (High-Throughput Streaming & Production Line-Rate Engineering):
- Real-time AegisAI system benchmarking
- Kafka distributed streaming throughput
- End-to-end event latency from packet capture to SOC alert
- Hardware resource utilization and memory profiling
- Long-duration continuous monitoring and drift adaptation
- Live-network pilot deployment validation

---

## ABSTRACT
- **Context & Motivation**: The escalating volume, velocity, and sophistication of cyber threats require high-throughput Network Intrusion Detection Systems (NIDS) that combine sub-millisecond inference, high detection sensitivity, low false alarm rates, and transparent explainability for Security Operations Center (SOC) analysts. [CITATION REQUIRED]
- **Problem & Gap**: Modern high-dimensional network flow data suffers from severe feature redundancy, computational latency bottlenecks in swarm-based optimization, "black-box" decision opacity, and optimistic evaluation bias caused by non-nested feature selection workflows. [CITATION REQUIRED]
- **Proposed Solution (AegisAI)**: A unified cyber-defense platform integrating an Ant Colony Optimization (ACO) metaheuristic feature selector with a multi-model soft-voting ensemble (Random Forest, XGBoost, and LightGBM), explainable AI (SHAP TreeExplainer), and a real-time event-streaming pipeline (Kafka + Spring Boot microservices).
- **Key Experimental Findings**:
  - Across 42 raw features on UNSW-NB15, ACO compresses dimensionality by [VERIFY FROM MASTER MATRIX: 52.38% reduction to 20 features / 62.38% reduction to 15.80 features in nested CV] while preserving high attack detection recall [VERIFY FROM MASTER MATRIX: 96.46% holdout, 95.89% ± 0.75% nested CV] and F1-score [VERIFY FROM MASTER MATRIX: 96.68% holdout, 96.12% ± 0.64% nested CV].
  - 15-fold repeated cross-validation and nested 5-fold cross-validation prove zero performance collapse under strict fold isolation [VERIFY FROM MASTER MATRIX: F1 96.12% ± 0.64%, ROC-AUC 99.27% ± 0.17%].
  - Sub-millisecond inference latency [VERIFY FROM MASTER MATRIX: 27.60–43.80 μs/sample] supports wire-speed inspection exceeding 20,000+ packets/sec.
  - Cross-dataset zero-shot evaluation (UNSW-NB15 ↔ CICIDS2017) demonstrates severe cross-testbed domain shift [VERIFY FROM MASTER MATRIX: F1 drops to 0.1706–0.3518 on CICIDS, 0.00% on UNSW], emphasizing the necessity of domain-adaptive retraining.
- **Significance**: Provides a scientifically audited, end-to-end open architectural blueprint for resilient, interpretable, and computationally efficient NIDS deployment.

---

## KEYWORDS
Network Intrusion Detection System (NIDS); Ant Colony Optimization (ACO); Swarm Intelligence; Ensemble Learning; Explainable Artificial Intelligence (XAI); SHAP; UNSW-NB15; CICIDS2017; Real-Time Stream Processing; Security Operations Center (SOC).

---

## 1. INTRODUCTION
### 1.1 Background
- Exponential increase in network traffic volume, distributed Denial of Service (DDoS), ransomware, and multi-stage advanced persistent threats (APTs) in enterprise and cloud environments. [CITATION REQUIRED]
- Evolution of NIDS from traditional signature-based inspection (e.g., Snort, Suricata rules) to machine learning and behavioral anomaly detection. [CITATION REQUIRED]
- Need for modern NIDS to operate within strict operational constraints: high throughput (>10 Gbps / tens of thousands flows/sec), low false positive rate (FPR < 5%), and sub-millisecond inference latency. [CITATION REQUIRED]

### 1.2 Problem Statement
- High-dimensional network flow records (e.g., 40–80+ features per flow) contain significant collinearity, noise, and redundant metrics that degrade classifier throughput and increase false alarms. [CITATION REQUIRED]
- Multi-model ensembles improve predictive robustness but are computationally expensive if evaluated on full feature spaces without optimized selection. [CITATION REQUIRED]
- High false positive alarms overwhelm SOC analysts ("alert fatigue"), while black-box decisions hinder rapid incident triage and automated remediation. [CITATION REQUIRED]

### 1.3 Motivation
- Metaheuristic swarm intelligence algorithms (specifically Ant Colony Optimization) offer powerful global combinatorial search capabilities for feature subset optimization. [CITATION REQUIRED]
- Combining metaheuristic feature selection with heterogeneous ensemble learning (Bagging + Gradient Boosting) can achieve Pareto-optimal trade-offs between predictive accuracy and real-time execution latency. [VERIFY FROM MASTER MATRIX]
- Integrating SHAP-based local and global feature attributions provides human-interpretable justifications for every automated alert. [CITATION REQUIRED]

### 1.4 Research Gap
- Existing NIDS literature frequently evaluates feature selection once on the entire dataset or training set without nested cross-validation, introducing subtle data leakage and optimistic evaluation bias. [CITATION REQUIRED]
- Few studies benchmark swarm-based feature selection against both filter/wrapper alternatives and across diverse multi-model ensemble architectures (soft voting, optimized weighted voting, stacking). [CITATION REQUIRED]
- Cross-dataset generalization limits are rarely evaluated using semantic feature harmonization to quantify real-world transferability across independent capture testbeds. [CITATION REQUIRED]

### 1.5 Objectives
- Design and implement **AegisAI**, an end-to-end cyber defense system integrating streaming telemetry ingestion, swarm-optimized feature selection, ensemble classification, and explainability.
- Perform a strict, audited benchmark of individual classifiers, soft voting ensembles, simplex-optimized weighted ensembles, and meta-learner stacking ensembles on standard datasets (UNSW-NB15 and CICIDS2017). [VERIFY FROM MASTER MATRIX]
- Conduct rigorous statistical validation (15-fold repeated CV and 5-fold nested CV) to quantify performance stability, feature selection frequency, and Jaccard similarity across partitions. [VERIFY FROM MASTER MATRIX]
- Quantify cross-dataset generalization limits via zero-shot transfer between UNSW-NB15 and CICIDS2017. [VERIFY FROM MASTER MATRIX]

### 1.6 Contributions
- **C1: Swarm-Optimized Feature Selection Pipeline**: Formulation of an unconstrained ACO feature selector using ANOVA F-value heuristics and fast decision-tree proxies that achieves [VERIFY FROM MASTER MATRIX: 52.4%–62.4%] dimensionality reduction without loss of attack detection recall.
- **C2: Heterogeneous Ensemble Architecture**: Rigorous design and empirical benchmarking of soft-voting (RF+XGB), simplex-weighted (RF+XGB+LGBM), and stacking (meta-logistic regression) ensembles delivering [VERIFY FROM MASTER MATRIX: F1 > 96.6%, Recall > 96.4%, FNR < 3.5%] on UNSW-NB15.
- **C3: Nested Cross-Validation & Stability Audit**: Methodological validation proving zero performance collapse under strict fold isolation [VERIFY FROM MASTER MATRIX: nested CV F1 96.12% ± 0.64% vs. holdout 96.68%] and identifying invariant core telemetry features (`sttl`, `swin`, `ct_dst_src_ltm`).
- **C4: Transparent Decision Support**: SHAP TreeExplainer integration producing real-time flow-level waterfall/force plots and global beeswarm importance rankings for automated SOC alert explanation.
- **C5: Production-Ready Microservice Platform**: Practical architecture integrating Spring Boot, Apache Kafka, and a high-performance Python inference engine processing [VERIFY FROM MASTER MATRIX: 27.60–43.80 μs/sample] in real time.

---

## 2. RELATED WORK
### 2.1 Network Intrusion Detection Systems (NIDS)
- Overview of anomaly-based vs. signature-based NIDS; historical benchmarks (KDD Cup 99, NSL-KDD) and their recognized modern limitations. [CITATION REQUIRED]
- Emergence of contemporary realistic NIDS benchmarks: UNSW-NB15 (synthetic attack injections, modern traffic dynamics) and CICIDS2017 (diverse attack profiles, high volume). [CITATION REQUIRED]

### 2.2 Ensemble Learning for IDS
- Bagging (Random Forest) vs. Boosting (XGBoost, LightGBM, CatBoost) in network security applications. [CITATION REQUIRED]
- Voting ensembles (hard vs. soft probability averaging) and meta-learner stacking architectures for NIDS. [CITATION REQUIRED]
- Trade-offs between ensemble complexity, training time, memory footprint, and real-time streaming inference latency. [CITATION REQUIRED]

### 2.3 Feature Selection for IDS
- Taxonomy of feature selection: Filter methods (Information Gain, Chi-Square, Mutual Information), Wrapper methods (RFE, forward/backward selection), and Embedded methods (Tree Gini importance, LASSO). [CITATION REQUIRED]
- Limitations of standalone filters (ignoring feature interactions) and wrappers (high computational cost on large network datasets). [CITATION REQUIRED]

### 2.4 ACO-Based and Swarm Feature Selection
- Principles of Ant Colony Optimization (pheromone trail deposition, evaporation, heuristic desirability) applied to discrete subset selection. [CITATION REQUIRED]
- Particle Swarm Optimization (PSO), Genetic Algorithms (GA), and Grey Wolf Optimization (GWO) in intrusion detection. [CITATION REQUIRED]
- Search efficiency, convergence properties, and subset cardinality dynamics in swarm feature selection. [CITATION REQUIRED]

### 2.5 Explainable Artificial Intelligence (XAI) in Intrusion Detection
- The "black-box" dilemma in cybersecurity: why SOC analysts reject unexplained automated alerts. [CITATION REQUIRED]
- Local vs. global explainability methods: LIME, SHAP (Shapley Additive exPlanations), and TreeExplainer efficiency for tree-based models. [CITATION REQUIRED]

### 2.6 Integrated SOC / Cybersecurity Platforms
- Architectural patterns for modern SIEM/SOAR platforms: message brokers (Kafka, RabbitMQ), microservice orchestration, and live event streaming. [CITATION REQUIRED]
- Bridging the gap between offline academic ML models and production wire-speed packet processing pipelines. [CITATION REQUIRED]

### 2.7 Research Gap Summary
- Synthesis of gaps in existing literature: lack of nested CV auditing for swarm feature selectors, lack of multi-model ensemble comparisons under identical holdout isolation, and scarce empirical data on cross-dataset zero-shot degradation. [CITATION REQUIRED]

---

## 3. METHODOLOGY
### 3.1 AegisAI System Architecture
- Multi-tier architectural overview: Packet Capture / Flow Ingestion $	o$ Feature Extraction $	o$ Kafka Streaming Engine $	o$ Python ML Detection Microservice $	o$ Spring Boot REST API & WebSocket Server $	o$ SOC Dashboard.
- Communication protocols: JSON event schemas, asynchronous pub/sub channels, WebSocket push notifications for sub-second alert dispatch.

### 3.2 Network Monitoring and Event Pipeline
- Packet sniffing via libpcap/WinPcap/Scapy and flow aggregation logic (source/destination IP, ports, protocols, packet sizes, inter-arrival times, TCP flags, state tracking).
- Live flow windowing and statistical telemetry generation matching standard tabular feature formats.

### 3.3 Kafka-Based Event Streaming
- Partitioning strategy, topic structure (`network-events`, `ids-alerts`, `model-telemetry`), consumer group load-balancing, and delivery guarantees (at-least-once).
- End-to-end latency profiling from raw packet capture to alert visualizer.

### 3.4 Machine Learning Pipeline Overview
- Modular pipeline lifecycle: Data Preprocessing $	o$ Metaheuristic Feature Selection $	o$ Multi-Model Ensemble Training $	o$ Holdout / Cross-Validation Testing $	o$ SHAP Attribution Generation.

### 3.5 Datasets
- **UNSW-NB15**: Standardized 10,000-sample benchmark partition [VERIFY FROM MASTER MATRIX: 8,000 training, 2,000 holdout test; 42 features; 4,494 Normal, 5,506 Attack across 9 categories].
- **CICIDS2017**: Standardized 10,000-sample benchmark partition [VERIFY FROM MASTER MATRIX: 8,000 training, 2,000 holdout test; 68 active features; 5,000 Normal, 5,000 Attack across 7 categories].

### 3.6 Data Preprocessing
- Handling categorical variables (`proto`, `service`, `state`) via target-independent integer encoding / frequency mapping.
- Numerical feature normalization via `RobustScaler` / `StandardScaler` fitted strictly on training partitions to prevent data leakage.
- Infinity, NaN, and zero-variance constant feature pruning (e.g., dropping 10 constant features in CICIDS2017).

### 3.7 Individual Classifiers
- Mathematical formulation, objective functions, and hyperparameter specifications for:
  - Random Forest ($100$ trees, max depth $12$, Gini impurity)
  - XGBoost ($100$ estimators, max depth $6$, learning rate $0.1$, logloss objective)
  - LightGBM ($100$ estimators, max depth $6$, learning rate $0.1$, GBDT)
  - Decision Tree ($10$ depth baseline), Multi-Layer Perceptron ($64	imes 32$ ReLU baseline), SVM (RBF kernel baseline).

### 3.8 Ensemble Learning Architectures
- **Equal Soft Voting Ensemble**: $\hat{p}(y=1 \mid \mathbf{x}) = rac{1}{M}\sum_{m=1}^M p_m(y=1 \mid \mathbf{x})$
- **Simplex-Optimized Weighted Soft Voting**: $\hat{p}(y=1 \mid \mathbf{x}) = \sum_{m=1}^M w_m p_m(y=1 \mid \mathbf{x})$, where $\sum w_m = 1, w_m \ge 0$, optimized via Nelder-Mead simplex search on out-of-fold validation predictions.
- **Stacking Meta-Learner**: Base learners (RF, XGB, LGBM) generate 5-fold out-of-fold probability vectors $\mathbf{Z} \in \mathbb{R}^{N 	imes 3}$, passed to a Level-1 Logistic Regression meta-classifier: $\hat{y} = \sigma(\mathbf{w}^T \mathbf{Z} + b)$.

### 3.9 Ant Colony Optimization (ACO) Feature Selection
- Pheromone representation $	au_i \in [	au_{\min}, 	au_{\max}]$, initialized at $	au_0 = 1.0$.
- Heuristic desirability $\eta_i$ computed via ANOVA F-statistic on training partition: $\eta_i = rac{F_i - F_{\min}}{F_{\max} - F_{\min}} + \epsilon$.
- Ant subset generation via independent Bernoulli transition probabilities: $P_i = rac{	au_i^lpha \eta_i^eta}{	au_i^lpha \eta_i^eta + (1 - 	au_i^lpha \eta_i^eta)}$ with fallback sampling if $|S|=0$.
- Fitness evaluation function: $	ext{Fitness}(S) = 	ext{F1}_{	ext{CV-3}}(S) - \gamma rac{|S|}{D}$ using a fast Decision Tree proxy ($D=42, \gamma=0.01$).
- Pheromone trail evaporation $	au_i \leftarrow (1 - 
ho)	au_i$ and global reinforcement $	au_i \leftarrow 	au_i + \Delta 	au_i^{	ext{best}}$, bounded by $[	au_{\min}, 	au_{\max}] = [0.05, 5.0]$.

### 3.10 SHAP Explainability Integration
- Shapley value calculation based on cooperative game theory: $\phi_i(x) = \sum_{S \subseteq F \setminus \{i\}} rac{|S|!(|F| - |S| - 1)!}{|F|!} [f_x(S \cup \{i\}) - f_x(S)]$.
- TreeExplainer optimization for tree ensembles enabling exact polynomial-time Shapley computation.
- Generation of local waterfall/force plots and global summary beeswarm distributions.

### 3.11 Attack-Category Breakdown Methodology
- Stratification of detection performance across the 9 UNSW-NB15 attack families: Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, Worms.
- Class-conditional Recall, False Negative Rate, and sample support quantification.

### 3.12 Cross-Dataset Semantic Feature Harmonization
- Formulation of semantic alignment between UNSW-NB15 and CICIDS2017:
  - **Direct 8 Core Flow Features**: `dur`, `spkts`, `dpkts`, `sbytes`, `dbytes`, `rate`, `sload`, `dload` mapped to duration, packet counts, byte counts, and flow rates.
  - **Extended 12 Core Flow Features**: Direct 8 + jitter and inter-packet timing features (`sinpkt`, `dinpkt`, `sjit`, `djit`).
- Zero-shot cross-evaluation protocol: train on dataset A, evaluate on dataset B without fine-tuning.

### 3.13 Statistical Validation Protocol (15-Fold Repeated CV)
- $5	ext{-Fold} 	imes 3	ext{ Repeats}$ ($15$ distinct folds) on the 8,000-sample training partition.
- Computation of sample mean, sample standard deviation ($ddof=1$), and 95% Student's $t$ Confidence Intervals ($df=14, t_{	ext{crit}}=2.1448$).
- Pairwise Wilcoxon signed-rank tests and Holm-Bonferroni adjusted $p$-values for statistical significance.

### 3.14 Nested ACO Validation Protocol (5-Fold Outer CV)
- Complete pipeline nested cross-validation: outer loop partitions training data into 5 folds ($N_{	ext{outer\_train}}=6,400, N_{	ext{outer\_val}}=1,600$).
- ACO feature selection executed *de novo* inside each outer training fold with inner 3-fold CV.
- Outer validation partition strictly isolated until final ensemble evaluation.
- Pairwise Jaccard similarity matrix: $J(A_i, A_j) = rac{|A_i \cap A_j|}{|A_i \cup A_j|}$ across all $inom{5}{2}=10$ unique fold pairs.

---

## 4. EXPERIMENTAL RESULTS
### 4.1 Individual Classifier Results
- Performance comparison on UNSW-NB15 ($N_{	ext{test}}=2,000$, 42 features): [VERIFY FROM MASTER MATRIX: RF (F1 95.43%), XGBoost (F1 97.07%), LightGBM (F1 97.17%), DT (F1 94.73%), MLP (F1 95.26%), SVM (F1 95.12%)].
- Performance comparison on CICIDS2017 ($N_{	ext{test}}=2,000$, 68 features): [VERIFY FROM MASTER MATRIX: RF (F1 99.80%), XGBoost (F1 99.85%), LightGBM (F1 99.85%)].
- Inference latency and training throughput benchmarks [VERIFY FROM MASTER MATRIX: DT 0.85 μs, XGBoost 3.80 μs, LightGBM 2.80 μs, RF 16.20 μs, SVM 45.20 μs].

### 4.2 Multi-Model Ensemble Results
- Comparison of ensemble strategies on UNSW-NB15:
  - RF + XGBoost Soft Voting [VERIFY FROM MASTER MATRIX: Acc 96.35%, Rec 95.91%, F1 96.66%, ROC-AUC 0.9946]
  - 3-Model Equal Voting (RF+XGB+LGBM) [VERIFY FROM MASTER MATRIX: Acc 96.75%, Rec 96.28%, F1 97.03%, ROC-AUC 0.9951]
  - Optimized Weighted Ensemble ($w=[0.12, 0.65, 0.23]$) [VERIFY FROM MASTER MATRIX: Acc 96.80%, Rec 96.28%, F1 97.07%, ROC-AUC 0.9954]
  - Stacking Ensemble with LR Meta-Learner [VERIFY FROM MASTER MATRIX: Acc 96.85%, Rec 96.64%, F1 97.12%, ROC-AUC 0.9952, lowest FNR 3.36% / 37 missed attacks].
- Detailed confusion matrix analysis and ROC curve comparison.

### 4.3 Feature Selection Comparison Results
- Comprehensive benchmark of feature reduction methods on UNSW-NB15 (Target: 20 features):
  - Full 42 Features Baseline [VERIFY FROM MASTER MATRIX: Acc 96.35%, F1 96.66%, FNR 4.09%]
  - ACO Feature Selection (20 feat, 52.38% reduction) [VERIFY FROM MASTER MATRIX: Acc 96.35%, Rec 96.46%, F1 96.68%, FNR 3.54%]
  - PSO Feature Selection (21 feat, 50.00% reduction) [VERIFY FROM MASTER MATRIX: Acc 96.35%, Rec 96.00%, F1 96.66%, FNR 4.00%]
  - Information Gain / Mutual Information Filter (20 feat) [VERIFY FROM MASTER MATRIX: Acc 92.65%, Rec 90.74%, F1 93.15%, FNR 9.26%]
  - Recursive Feature Elimination (RFE, 20 feat) [VERIFY FROM MASTER MATRIX: Acc 96.40%, Rec 96.09%, F1 96.71%, FNR 3.91%]
  - XGBoost Gini Feature Importance (20 feat) [VERIFY FROM MASTER MATRIX: Acc 96.55%, Rec 96.46%, F1 96.85%, FNR 3.54%].
- Key finding: ACO and XGBoost Importance match the lowest missed attack rate (FNR 3.54%), while filter-based Mutual Information suffers substantial detection degradation (FNR 9.26%, F1 93.15%).

### 4.4 Statistical Validation Results (15-Fold Repeated CV)
- Summary statistics across 15 validation folds on UNSW-NB15:
  - Optimized Weighted Ensemble: [VERIFY FROM MASTER MATRIX: F1 0.9687 ± 0.0055, ROC-AUC 0.9944 ± 0.0015, Rank #1 in F1]
  - Stacking Ensemble: [VERIFY FROM MASTER MATRIX: F1 0.9682 ± 0.0046, Recall 0.9653 ± 0.0056, FNR 3.47% ± 0.56%, Rank #1 in Attack Recall]
  - LightGBM: [VERIFY FROM MASTER MATRIX: F1 0.9682 ± 0.0043]
  - XGBoost: [VERIFY FROM MASTER MATRIX: F1 0.9683 ± 0.0056]
  - RF + XGB + LGBM Equal Voting: [VERIFY FROM MASTER MATRIX: F1 0.9676 ± 0.0041]
  - RF + XGB Soft Voting: [VERIFY FROM MASTER MATRIX: F1 0.9660 ± 0.0043]
  - ACO 20-Feature Ensemble: [VERIFY FROM MASTER MATRIX: F1 0.9626 ± 0.0041, Recall 0.9586 ± 0.0056, FNR 4.14% ± 0.56%]
  - Random Forest: [VERIFY FROM MASTER MATRIX: F1 0.9556 ± 0.0036].
- Pairwise statistical significance: Stacking and Optimized Weighted ensembles significantly outperform single models (Holm-Bonferroni adjusted $p < 0.05$).

### 4.5 Nested Unconstrained ACO Validation Results (5 Outer Folds)
- End-to-end dynamic feature selection and evaluation across 5 outer validation folds:
  - Fold 1 ($K=20$): [VERIFY FROM MASTER MATRIX: Acc 96.31%, Prec 96.92%, Rec 96.37%, F1 96.64%, ROC-AUC 0.9931]
  - Fold 2 ($K=14$): [VERIFY FROM MASTER MATRIX: Acc 95.81%, Prec 96.46%, Rec 95.91%, F1 96.19%, ROC-AUC 0.9916]
  - Fold 3 ($K=17$): [VERIFY FROM MASTER MATRIX: Acc 95.19%, Prec 95.37%, Rec 95.91%, F1 95.64%, ROC-AUC 0.9936]
  - Fold 4 ($K=12$): [VERIFY FROM MASTER MATRIX: Acc 94.87%, Prec 95.97%, Rec 94.67%, F1 95.31%, ROC-AUC 0.9904]
  - Fold 5 ($K=16$): [VERIFY FROM MASTER MATRIX: Acc 96.50%, Prec 97.04%, Rec 96.59%, F1 96.81%, ROC-AUC 0.9947].
- Final Nested Summary Metrics ($Mean \pm Std$):
  - Selected Feature Count: **$15.80 \pm 3.03$** (62.38% reduction) [VERIFY FROM MASTER MATRIX]
  - Accuracy: **$95.74\% \pm 0.70\%$** [VERIFY FROM MASTER MATRIX]
  - Precision: **$96.35\% \pm 0.69\%$** [VERIFY FROM MASTER MATRIX]
  - Recall: **$95.89\% \pm 0.75\%$** [VERIFY FROM MASTER MATRIX]
  - F1-Score: **$96.12\% \pm 0.64\%$** [VERIFY FROM MASTER MATRIX]
  - ROC-AUC: **$99.27\% \pm 0.17\%$** [VERIFY FROM MASTER MATRIX]
  - FPR: **$4.45\% \pm 0.86\%$** [VERIFY FROM MASTER MATRIX]
  - FNR: **$4.11\% \pm 0.75\%$** [VERIFY FROM MASTER MATRIX].
- Feature Selection Stability:
  - 100% Core Invariants (5/5 folds): `sttl`, `swin`, `ct_dst_src_ltm` [VERIFY FROM MASTER MATRIX]
  - 80% Stability (4/5 folds): `dwin`, `ct_state_ttl` [VERIFY FROM MASTER MATRIX]
  - Pairwise Jaccard Similarity: **$32.41\% \pm 8.20\%$** (Range: $20.83\%–50.00\%$) [VERIFY FROM MASTER MATRIX].

### 4.6 Attack-Category Granular Results
- Attack family recall on UNSW-NB15 test set ($N=1,101$ attacks across 9 classes):
  - High Detection: Generic (98.5%+), Exploits (96.2%+), Fuzzers (94.0%+), DoS (95.0%+), Reconnaissance (97.0%+) [VERIFY FROM MASTER MATRIX].
  - Minority Attack Performance: Analysis (85.0%+), Backdoor (77.8%+), Shellcode (83.3%+) [VERIFY FROM MASTER MATRIX].
  - Rare Class Observations: Sample support limitations for rare APT attacks and their impact on variance.

### 4.7 Cross-Dataset Generalization Results
- Zero-shot transfer benchmark between UNSW-NB15 and CICIDS2017:
  - **UNSW $	o$ CICIDS (8 Core Features)**: [VERIFY FROM MASTER MATRIX: RF F1 35.18%, XGB F1 25.31%, LGBM F1 29.10%, Voting F1 30.07%, FNR 68.9%–78.6%].
  - **UNSW $	o$ CICIDS (12 Extended Features)**: [VERIFY FROM MASTER MATRIX: RF F1 19.88%, XGB F1 17.48%, LGBM F1 31.00%, Voting F1 17.06%, FNR 74.5%–86.6%].
  - **CICIDS $	o$ UNSW (8 & 12 Core Features)**: [VERIFY FROM MASTER MATRIX: All models predict entirely Normal class; Recall = 0.00%, F1 = 0.00%, FNR = 100%, 0 true positives detected out of 1,101 test attacks].
- Empirical quantification of severe domain shift, different background traffic distributions, and feature scaling divergence across testbeds.

### 4.8 Explainability and SHAP Attribution Results
- Global feature importance: Dominance of `sttl`, `ct_dst_src_ltm`, `sbytes`, `swin`, and `dload` in driving ensemble predictions.
- Local instance explanations: Waterfall plots showing positive and negative Shapley contributions pushing normal vs. malicious classification.
- Correlation between ACO-selected features and top SHAP feature rankings.

---

## 5. DISCUSSION
### 5.1 Main Findings & Synthesis
- Multi-model tree ensembles (RF + XGB + LGBM) achieve state-of-the-art detection on modern NIDS benchmarks when combined with metaheuristic feature compression. [VERIFY FROM MASTER MATRIX]
- Dimensionality reduction of [VERIFY FROM MASTER MATRIX: >50%–60%] preserves attack recall while reducing per-flow feature extraction and memory overhead.

### 5.2 Effect of Ensemble Architecture
- Soft probability averaging dampens individual model variances, while simplex-weighted and stacking ensembles achieve the highest overall F1 and lowest missed attack rates. [VERIFY FROM MASTER MATRIX]
- Trade-off between marginal accuracy gains of stacking (+0.2% F1) and inference latency overhead (stacking requires two-tier prediction).

### 5.3 Effect of Swarm (ACO) vs. Classical Feature Selection
- Swarm search (ACO) discovers synergistic non-linear feature interactions that filter methods (Mutual Information) miss, avoiding severe recall degradation. [VERIFY FROM MASTER MATRIX]
- ACO converges to a compact telemetry core that matches or exceeds wrapper (RFE) performance at a fraction of the full ensemble training budget.

### 5.4 Feature Selection Stability vs. Predictive Stability
- **Dual Nature of Swarm Optimization**:
  - High stability for core telemetry invariants (`sttl`, `swin`, `ct_dst_src_ltm` present in 100% of folds).
  - Moderate Jaccard similarity ($32.41\% \pm 8.20\%$) across complete subsets, reflecting multi-modal search landscapes where alternative correlated network metrics provide equivalent discriminative signal.
  - Exceptionally stable downstream predictive performance ($\sigma_{	ext{F1}} = 0.0064$), proving that the ACO pipeline is robust and generalizable without data leakage.

### 5.5 Attack-Type Performance & Class Imbalance
- High-volume volumetric and exploit attacks are detected with near-perfect recall, while subtle minority attacks (Backdoor, Analysis) suffer from limited training representation. [CITATION REQUIRED]
- Practical strategies for handling extreme class imbalance in real-world SOC telemetry.

### 5.6 Cross-Dataset Generalization & Testbed Divergence
- Severe performance collapse under zero-shot transfer underscores that NIDS models cannot be deployed cross-organization without domain-adaptive retraining or continuous transfer learning. [CITATION REQUIRED]
- Analysis of syntactic vs. semantic feature differences between UNSW-NB15 and CICIDS2017 flow generators.

### 5.7 Practical Implications for AegisAI Platform
- Microservice architecture successfully bridges offline ML benchmarks and production wire-speed packet processing ($<50	ext{ }\mu	ext{s}$ inference).
- SHAP attribution integration effectively eliminates alert opacity and mitigates SOC analyst fatigue.

---

## 6. LIMITATIONS AND FUTURE WORK
- **Resampling Size Limitation**: Standardized 10,000-sample benchmark partitions were utilized for computationally intensive swarm search and repeated CV; scaling to millions of raw flows remains an engineering milestone. [VERIFY FROM MASTER MATRIX]
- **Decision Tree Proxy in Swarm Optimization**: ACO used a fast single Decision Tree proxy to evaluate candidate subsets; future work could explore lightweight gradient boosted proxies. [VERIFY FROM MASTER MATRIX]
- **Minority Class Representation**: Low sample counts for rare attack categories in UNSW-NB15 (Backdoor: 9 flows, Shellcode: 12 flows) introduce higher classification variance. [VERIFY FROM MASTER MATRIX]
- **Cross-Dataset Semantic Feature Alignment**: Direct flow mapping was limited to 8–12 harmonized features, omitting proprietary header flags. [VERIFY FROM MASTER MATRIX]
- **Future Directions**: Active domain adaptation, online continuous incremental learning, and hardware-accelerated (DPDK/eBPF) packet capture pipelines.

---

## 7. CONCLUSION
- Summary of AegisAI's design, empirical validation, and core contributions.
- Reiteration of the verified trade-off: 62.4% feature reduction, 96.12% nested CV F1-score, sub-millisecond inference, and full decision transparency.
- Final concluding statement on the role of explainable, swarm-optimized AI in next-generation autonomous cybersecurity operations.

---

## REFERENCES
- Formal bibliography categorized into:
  1. NIDS Benchmarks & Foundations [CITATION REQUIRED]
  2. Swarm Intelligence & Metaheuristic Feature Selection [CITATION REQUIRED]
  3. Ensemble Learning & Gradient Boosting [CITATION REQUIRED]
  4. Explainable AI & SHAP [CITATION REQUIRED]
  5. Streaming Cyber Defense & SOC Microservice Architectures [CITATION REQUIRED]

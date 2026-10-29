# 5. Discussion

This section synthesizes the empirical findings reported in Section 4, interpreting the observed performance dynamics, algorithmic trade-offs, and critical boundary conditions identified across the AegisAI experimental benchmarks. The discussion explicitly frames these results within the broader context of machine learning for network intrusion detection and autonomous Security Operations Center (SOC) engineering.

---

## 5.1 Main Findings

The controlled evaluations on the UNSW-NB15 and CICIDS2017 benchmarks reveal several core insights:
1. **High Within-Dataset Baseline Fidelity**: Tree-based gradient boosting models (LightGBM and XGBoost) demonstrated strong within-dataset classification performance on UNSW-NB15 holdout data ($F_1 = 0.9717$ and $0.9707$, with $	ext{ROC-AUC} = 0.9953$), outperforming standalone single-tree, neural, and kernelized baselines [VERIFY FROM MASTER MATRIX].
2. **Configuration-Dependent Ensemble Behavior**: While multi-model ensemble architectures (soft voting, simplex-weighted voting, and stacking) consistently yielded competitive holdout metrics ($F_1 = 0.9666	ext{–}0.9712$), statistical cross-validation established that performance gains between advanced voting and meta-learner stacking were configuration-dependent and not universally distinct [VERIFY FROM MASTER MATRIX].
3. **Effective Swarm-Based Dimensionality Reduction**: Unconstrained Ant Colony Optimization (ACO) successfully reduced feature dimensionality by over $50\%	ext{–}62\%$, achieving downstream detection sensitivity ($F_1 = 0.9668$, $	ext{FNR} = 3.54\%$ on holdout) comparable to full-feature baselines and embedded feature selection techniques [VERIFY FROM MASTER MATRIX].
4. **Predictive Invariance vs. Subset Multi-Modality**: The nested 5-fold cross-validation experiment confirmed that while downstream predictive accuracy was stable under strict fold isolation ($F_1 = 0.9612 \pm 0.0064$), the exact composition of selected feature subsets varied considerably across folds (mean pairwise Jaccard similarity of $32.41\%$), demonstrating the existence of multiple functionally equivalent feature subspaces [VERIFY FROM MASTER MATRIX].
5. **Class-Conditional Detection Disparities**: Granular attack-category analysis revealed that high-volume volumetric attacks were detected with near-complete accuracy ($>98\%$), whereas subtle and randomized payload vectors (specifically Fuzzers) accounted for the vast majority of missed detections ($17.24\%	ext{–}19.31\%$ false negative rate) [VERIFY FROM MASTER MATRIX].
6. **Feature Attribution Alignment Without Causal Proof**: SHAP TreeExplainer attributions repeatedly identified Source Time-To-Live (`sttl`), connection counts (`ct_dst_src_ltm`), and window advertisements (`swin`, `dwin`) as primary mathematical drivers of model decisions, aligning closely with the core invariant features selected by ACO [VERIFY FROM MASTER MATRIX].
7. **Severe Cross-Dataset Domain Shift**: In zero-shot cross-dataset evaluations between UNSW-NB15 and CICIDS2017, predictive performance degraded drastically ($F_1$ falling to $0.1706	ext{–}0.3518$ on UNSW $	o$ CICIDS, and $0.00\%$ recall on CICIDS $	o$ UNSW), underscoring that strong within-dataset benchmark metrics cannot be assumed to transfer across disparate network topologies [VERIFY FROM MASTER MATRIX].

---

## 5.2 Ensemble Learning Behavior and Performance Dynamics

Multi-model ensemble learning is widely advocated in the intrusion detection literature under the premise that combining diverse base learners mitigates individual model biases and reduces overall predictive variance [CITATION REQUIRED]. In this study, four ensemble configurations were systematically compared:
- **Two-Model Soft Voting (RF + XGBoost)**: $F_1 = 0.9666$ on holdout; 15-fold CV mean $F_1 = 0.9660 \pm 0.0043$ [VERIFY FROM MASTER MATRIX].
- **Three-Model Equal Soft Voting (RF + XGB + LightGBM)**: $F_1 = 0.9703$ on holdout; 15-fold CV mean $F_1 = 0.9676 \pm 0.0041$ [VERIFY FROM MASTER MATRIX].
- **Simplex-Optimized Weighted Voting**: $F_1 = 0.9707$ on holdout; 15-fold CV mean $F_1 = 0.9687 \pm 0.0055$ [VERIFY FROM MASTER MATRIX].
- **Stacking Meta-Learner (Logistic Regression Meta-Classifier)**: $F_1 = 0.9712$ on holdout; 15-fold CV mean $F_1 = 0.9682 \pm 0.0046$ [VERIFY FROM MASTER MATRIX].

### Statistical Grounding of Ensemble Comparisons
A critical finding from the 15-fold repeated cross-validation and non-parametric hypothesis testing is that **ensemble performance advantages are nuanced and configuration-dependent**:
1. **Inclusion of LightGBM**: Incorporating LightGBM alongside Random Forest and XGBoost in equal voting produced a statistically significant improvement over the two-model RF + XGBoost ensemble ($W = 5.0, p_{	ext{adj}} = 0.0061 < 0.05, d = 1.209$) [VERIFY FROM MASTER MATRIX].
2. **Optimized Weighting vs. Equal Voting**: Although simplex optimization slightly increased mean cross-validation $F_1$ from $0.9676$ to $0.9687$, this difference was **not statistically established** after Holm-Bonferroni correction ($W = 20.0, p_{	ext{raw}} = 0.0413, p_{	ext{adj}} = 0.0827 \ge 0.05$) [VERIFY FROM MASTER MATRIX].
3. **Stacking vs. Optimized Weighting**: Comparing the Level-1 Stacking meta-learner against simplex-weighted voting showed no statistically significant difference ($W = 44.0, p_{	ext{adj}} = 0.3894 \ge 0.05, d = -0.307$) [VERIFY FROM MASTER MATRIX].

### Operational Trade-Offs
These results demonstrate that while ensemble fusion provides marginal improvements in missed attack counts (e.g., Stacking reduced holdout false negatives to $37$ compared to $45$ for RF + XGBoost), constructing increasingly complex meta-learning pipelines does not necessarily yield statistically superior decision boundaries compared to simpler linear or weighted probability averaging. Moreover, stacking incurs a noticeable inference latency penalty ($91.30	ext{ }\mu	ext{s/sample}$ vs. $20.00	ext{–}24.50	ext{ }\mu	ext{s/sample}$ for voting configurations) due to the overhead of two-tier sequential evaluation [VERIFY FROM MASTER MATRIX].

---

## 5.3 Ant Colony Optimization for Feature Selection

High-dimensional network flow data typically contains substantial collinearity, redundant counters, and non-informative protocol flags that increase inference latency and per-flow memory footprints [CITATION REQUIRED]. Swarm intelligence metaheuristics, such as Ant Colony Optimization, explore discrete combinatorial spaces through distributed probabilistic search guided by artificial pheromone trails and heuristic desirability.

### Performance and Dimensionality Trade-Offs
In the standardized UNSW-NB15 feature selection evaluation, ACO achieved:
- A **$52.38\%$ dimensionality reduction** (compressing $42$ candidate features down to $20$ features) [VERIFY FROM MASTER MATRIX].
- A holdout attack recall of **$96.46\%$** ($	ext{FNR} = 3.54\%$, missing $39$ attacks), matching the lowest false negative rate observed across all evaluated feature selectors [VERIFY FROM MASTER MATRIX].
- A holdout F1-score of **$0.9668$**, which is competitive with the full 42-feature ensemble ($F_1 = 0.9666$) [VERIFY FROM MASTER MATRIX].

### Comparative Assessment Against Alternative Selectors
It is essential to state factually that **ACO was not universally the highest-scoring feature selection technique across all metrics**:
- **Embedded XGBoost Gini Importance**: Evaluated on an identical 20-feature budget, embedded tree importance achieved a slightly higher holdout F1-score ($0.9685$ vs. $0.9668$) and an identical false negative rate ($3.54\%$) with lower upfront search time ($0.85	ext{s}$ vs. $14.40	ext{s}$ for ACO) [VERIFY FROM MASTER MATRIX].
- **Recursive Feature Elimination (RFE)**: Achieved $F_1 = 0.9671$ and $	ext{FNR} = 3.91\%$ [VERIFY FROM MASTER MATRIX].
- **Continuous Swarm Optimization (PSO)**: Retained $21$ features, achieving $F_1 = 0.9666$ and $	ext{FNR} = 4.00\%$ [VERIFY FROM MASTER MATRIX].
- **Univariate Information Gain (Mutual Information)**: Suffered severe degradation ($F_1 = 0.9315$, $	ext{FNR} = 9.26\%$ with $102$ missed attacks) [VERIFY FROM MASTER MATRIX].

These comparative results highlight that swarm optimization successfully captures non-linear feature interdependencies that univariate filter methods fail to identify. However, when embedded tree algorithms can extract split-gain importances directly from training data, they offer a computationally leaner alternative to iterative swarm search.

---

## 5.4 Nested Validation and Feature Selection Stability

A pervasive methodological limitation in the machine learning NIDS literature is the execution of feature selection on the aggregate dataset or full training partition prior to cross-validation, which can introduce subtle information leakage and artificially inflate reported stability [CITATION REQUIRED]. To rigorously evaluate the ACO pipeline under strict isolation, a nested 5-fold cross-validation experiment was conducted, executing ACO *de novo* inside each outer training partition ($N_{	ext{outer\_train}} = 6,400$).

### Key Nested Validation Findings
1. **Dynamic Subset Cardinality**: Across outer folds, the unconstrained ACO selector converged to variable subset sizes ($K \in \{20, 14, 17, 12, 16\}$, mean $15.80 \pm 3.03$), achieving a mean dimensionality reduction of **$62.38\%$** [VERIFY FROM MASTER MATRIX].
2. **Predictive Performance Stability**: Despite the dynamic variation in selected feature counts, validation performance across outer folds was remarkably consistent:
   $$	ext{Accuracy} = 95.74\% \pm 0.70\%, \quad 	ext{Recall} = 95.89\% \pm 0.75\%, \quad F_1 = 96.12\% \pm 0.64\%, \quad 	ext{ROC-AUC} = 99.27\% \pm 0.17\%$$
   The small delta relative to the fixed-subset repeated CV ($F_1 = 96.12\%$ vs. $96.26\%$, $\Delta = -0.14	ext{ pp}$) confirms that the high predictive capacity of the ensemble is not an artifact of pre-selection leakage [VERIFY FROM MASTER MATRIX].
3. **Core Invariant Telemetry vs. Variable Contextual Metrics**:
   - **Core Invariants (100% selection across 5/5 folds)**: `sttl` (Source TTL), `swin` (Source Window), and `ct_dst_src_ltm` (Connection Count per IP pair) [VERIFY FROM MASTER MATRIX].
   - **High-Frequency Predictors (80% selection across 4/5 folds)**: `dwin` (Destination Window) and `ct_state_ttl` (State-TTL match) [VERIFY FROM MASTER MATRIX].
   - **Pairwise Jaccard Similarity**: Averaged **$32.41\% \pm 8.20\%$** across all 10 unique fold pairs (range: $20.83\%	ext{–}50.00\%$) [VERIFY FROM MASTER MATRIX].

### Scientific Interpretation of Feature Stability
It is methodologically vital **not to characterize the complete feature subsets as "highly stable"**, given that the mean Jaccard similarity is only $32.41\%$. Rather, the empirical evidence demonstrates a dual-tier behavior:
- A **compact core of invariant telemetry metrics** ($3	ext{–}5$ features) is universally critical for separating attack traffic from normal background noise in UNSW-NB15.
- The remaining contextual feature selections ($10	ext{–}15$ features) exhibit stochastic variability across data partitions because multiple correlated network flow metrics (e.g., packet rates, byte loads, inter-arrival times) provide interchangeable discriminative information to decision tree splits. Thus, ACO discovers distinct, functionally equivalent feature combinations that all achieve consistent downstream accuracy.

---

## 5.5 Attack-Category Behavior and Class Imbalance

Aggregated performance metrics can mask significant variations in detection sensitivity across specific threat vectors [CITATION REQUIRED]. The granular category breakdown on UNSW-NB15 revealed distinct behavioral clusters:

```
Detection Rate Breakdown across Attack Categories:
┌──────────────────────────────┬───────────────────────────────┬──────────────────────────────┐
│ Near-Perfect Detection       │ High Detection Sensitivity    │ Evasion & Minority Classes   │
│ (Recall > 98%)               │ (Recall 95% - 98%)            │ (Elevated Misses / Low N)    │
├──────────────────────────────┼───────────────────────────────┼──────────────────────────────┤
│ • Generic (99.78%)           │ • Exploits (96.65% - 97.40%)  │ • Fuzzers (80.69% - 82.76%)  │
│ • Reconnaissance (98.78%)    │ • DoS (95.83%)                │ • Shellcode (83.33% - 91.67%)│
│                              │                               │ • Analysis (100%*, N=23)     │
│                              │                               │ • Backdoor (100%*, N=9)      │
│                              │                               │ • Worms (No test samples)    │
└──────────────────────────────┴───────────────────────────────┴──────────────────────────────┘
*Caution: 100% detection on Analysis and Backdoor reflects very small sample support (N <= 23).
```

### Analysis of Detection Dynamics
1. **Volumetric and Protocol Exploits**: Volumetric scans (Generic: $99.78\%$, Reconnaissance: $98.78\%$) and common vulnerability triggers (Exploits: $96.65\%	ext{–}97.40\%$, DoS: $95.83\%$) exhibit distinct traffic volume, TTL, and connection-density signatures that tree ensembles separate with high confidence [VERIFY FROM MASTER MATRIX].
2. **Fuzzer Evasion Characteristics**: Fuzzers generated the vast majority of false negatives ($25	ext{–}28$ missed flows out of $39	ext{–}45$ total ensemble misses, resulting in an $	ext{FNR}$ of $17.24\%	ext{–}19.31\%$) [VERIFY FROM MASTER MATRIX]. Fuzzing tools systematically mutate input parameters while maintaining valid session states, creating statistical flow profiles that blend closely into legitimate application traffic.
3. **Small-Sample Support Artifacts**: While categories such as Analysis ($23$ test samples) and Backdoor ($9$ test samples) achieved $100.00\%$ detection in the evaluated test set, these results must be interpreted with extreme caution [VERIFY FROM MASTER MATRIX]. In small sample regimes, performance estimates have high variance, and $100\%$ empirical recall does not imply universal resilience against stealthy command-and-control backdoors.

---

## 5.6 Explainability Findings and Attribution Limits

Model interpretability is essential in operational SOC environments to ensure that automated threat alerts can be validated and acted upon by human analysts without inducing alert fatigue [CITATION REQUIRED]. SHAP TreeExplainer analysis across $200$ test flows provided quantitative attribution insights:

### Convergence on Core Telemetry Drivers
Across all four analyzed model configurations (LightGBM, XGBoost, Soft Voting, and ACO Ensemble), Source Time-To-Live (`sttl`) emerged unanimously as the **single highest-importance feature** (mean absolute SHAP value $0.1940	ext{–}2.5825$) [VERIFY FROM MASTER MATRIX]. Other recurring high-impact features included `ct_dst_src_ltm`, `ct_state_ttl`, `service`, `sbytes`, and `swin` [VERIFY FROM MASTER MATRIX].

### Alignment with Swarm Selection
There is a remarkable structural correspondence between the top SHAP-ranked features and the invariant features selected by ACO across all outer cross-validation folds. Both independent mathematical paradigms—cooperative game-theoretic attribution (SHAP) and metaheuristic subset optimization (ACO)—converged on the same underlying telemetry attributes as the primary discriminators of anomalous flow behavior.

### Critical Attribution Disclaimer
It is methodologically imperative to emphasize that **SHAP attributions indicate internal model feature importance and do not establish physical causality** [CITATION REQUIRED]. For example, a high positive SHAP value for `sttl` reflects that the model's learned decision tree thresholds associate specific TTL ranges with attack instances; it does not demonstrate that altering packet TTL values causes or prevents an attack.

---

## 5.7 Cross-Dataset Generalization and Domain Shift

A central contribution of this work is the empirical evaluation of zero-shot cross-dataset transfer between UNSW-NB15 and CICIDS2017. While many published NIDS studies report near-perfect within-dataset accuracy ($>99\%$), few evaluate cross-testbed generalizability under identical feature semantics [CITATION REQUIRED].

```
Cross-Dataset Generalization Summary (Zero-Shot Transfer):
┌──────────────────────────────────────────────┬──────────────────────────────────────────────┐
│ UNSW-NB15 ──► CICIDS2017 Transfer            │ CICIDS2017 ──► UNSW-NB15 Transfer            │
├──────────────────────────────────────────────┼──────────────────────────────────────────────┤
│ • Substantial Performance Collapse           │ • Complete Detection Breakdown               │
│ • Direct 8 Core: F1 = 25.31% - 35.18%        │ • Direct 8 Core: Recall = 0.00%, F1 = 0.00%  │
│ • Extended 12 Core: F1 = 17.06% - 31.00%     │ • Extended 12 Core: Recall = 0.00%, F1 = 0.00%│
│ • False Negative Rate: 68.90% - 86.60%       │ • False Negative Rate: 100.00% (All Missed)  │
│ • Models missed 689 - 866 of 1,000 attacks   │ • Models predicted 100% of flows as Benign   │
└──────────────────────────────────────────────┴──────────────────────────────────────────────┘
Finding: Within-dataset benchmark performance drastically overstates zero-shot cross-environment transferability.
```

### Interpretation of Cross-Dataset Degradation
1. **UNSW $	o$ CICIDS Performance Drop**: Models trained on UNSW-NB15 experienced substantial performance degradation when evaluated on CICIDS2017, with F1-scores dropping from $>96\%$ to $0.2531	ext{–}0.3518$ on 8 core features (missing $689	ext{–}786$ of $1,000$ test attacks) and $0.1706	ext{–}0.3100$ on 12 features [VERIFY FROM MASTER MATRIX].
2. **CICIDS $	o$ UNSW Zero-Recall Phenomenon**: When models trained on CICIDS2017 were evaluated on UNSW-NB15, all models produced **zero true positive detections** ($	ext{Recall} = 0.00\%, F_1 = 0.00\%, 	ext{FNR} = 100.00\%$), classifying all $1,101$ test attacks as Benign [VERIFY FROM MASTER MATRIX].
3. **Underlying Causes (Domain Shift)**: These results are **consistent with severe cross-dataset domain shift**, driven by:
   - **Baseline Traffic Volume Divergence**: Background packet rates, flow durations, and byte loads in the CICIDS2017 testbed are orders of magnitude larger than those in UNSW-NB15.
   - **Differing Flow Generator Tooling**: UNSW-NB15 utilized the Bro/Zeek and Argus network tools to extract statistical flows, whereas CICIDS2017 used the CICFlowMeter application, introducing subtle differences in inter-arrival timing calculations and header parsing [CITATION REQUIRED].
   - **Attack Signature Differences**: The specific implementations of DoS and brute-force attacks in each testbed generated distinct statistical distributions that unadapted static models could not bridge.

*Scientific Implication*: These findings serve as a stark warning for applied cybersecurity research: **within-dataset cross-validation drastically overstates the real-world generalizability of static ML models**. Supervised classifiers cannot be deployed across disparate enterprise networks without explicit domain adaptation, feature recalibration, or continuous local retraining.

---

## 5.8 Practical Implications for AegisAI SOC Deployment

The empirical results directly inform the engineering architecture of the live AegisAI platform:

```
+---------------------------------------------------------------------------------------------------+
|                           AegisAI Operational Defense & Triage Workflow                           |
+---------------------------------------------------------------------------------------------------+
|  [ Live Network Telemetry ]                                                                       |
|         │                                                                                         |
|         ▼ (Pcap4j Packet Sniffer)                                                                 |
|  [ High-Velocity Flow Stream ] ──► [ Kafka Topic: network-events ]                                |
|                                                    │                                              |
|                                                    ▼                                              |
|                                  [ Python ML Inference Engine ]                                   |
|                                  - 20-Feature ACO Subspace Projection                             |
|                                  - Soft Voting Ensemble Scoring (Latency < 50 μs)                 |
|                                  - SHAP Attribution Generator                                     |
|                                                    │                                              |
|                                                    ▼ (Alert Payloads)                             |
|                                  [ Kafka Topic: ids-alerts ]                                      |
|                                                    │                                              |
|                     ┌──────────────────────────────┴──────────────────────────────┐               |
|                     ▼                                                             ▼               |
|  [ Threat Context Enrichment Service ]                           [ Incident Management Core ]     |
|  - YARA Payload Rule Matching                                    - PostgreSQL Incident Logging    |
|  - VirusTotal IP / Hash Reputation Lookup                        - Dynamic Risk Scoring Matrix    |
|  - Honeypot Decoy Telemetry Cross-Referencing                    - Spring Security JWT Control    |
|                     │                                                             │               |
|                     └──────────────────────────────┬──────────────────────────────┘               |
|                                                    ▼ (WebSocket Push / REST API)                  |
|                                  [ SOC Analyst Dashboard Visualizer ]                             |
|                                  - Sub-Second Alert Feed (< 10 ms Transit)                        |
|                                  - On-Demand SHAP Waterfall Diagnostic Plot                       |
|                                  - Integrated CVE Vulnerability Context                           |
+---------------------------------------------------------------------------------------------------+
```

### Operational Architecture Takeaways
1. **Inference Latency & Throughput**: The swarm-reduced ensemble operates at an inference latency of $27.60	ext{–}43.80	ext{ }\mu	ext{s/sample}$ [VERIFY FROM MASTER MATRIX]. In a multi-threaded streaming architecture, this easily supports real-time classification throughput exceeding $20,000	ext{–}35,000	ext{ flows/second}$ per worker instance, well within the requirements of multi-gigabit enterprise perimeter monitoring.
2. **Decoupled Stream Resilience**: Integrating Apache Kafka ensures that sudden traffic spikes (e.g., volumetric DDoS floods) do not overwhelm the classification engine, providing backpressure buffering and preventing packet drop at the ingestion boundary.
3. **Multi-Signal Defense-in-Depth**: Because static machine learning models suffer from blind spots (such as zero-day fuzzer mutations or domain shift), AegisAI combines ML detection with complementary security mechanisms:
   - **YARA static rule scanning** for known malware signatures in reassembled payloads.
   - **VirusTotal API lookups** for external IP/domain reputation scoring.
   - **Honeypot trap listeners** to capture low-interaction reconnaissance and brute-force attempts.
   - **NVD/CVE integration** to correlate flow anomalies with known host vulnerabilities.
4. **Transparent Analyst Decision Support**: Incorporating SHAP waterfall plots into the web dashboard mitigates alert fatigue by providing human analysts with immediate, transparent justifications for every automated alert.

*Production Disclaimer*: Offline benchmark accuracy (e.g., $96.12\%$ nested CV F1) must not be construed as a guarantee of production detection performance. Real-world deployment requires continuous validation against live enterprise traffic, adaptation to local concept drift, defense against adversarial evasion, and integration with broader endpoint and identity telemetry.

---

## 5.9 Research Contributions

This work makes several distinct contributions to the field of applied machine learning and network security engineering:
1. **Integrated SOC Platform Blueprint**: Demonstrates the practical architectural integration of packet capture, Kafka stream processing, multi-model machine learning inference, explainability engines, and incident triage microservices in an open, cohesive platform.
2. **Empirical Multi-Model Ensemble Benchmark**: Provides an exhaustive, statistically validated comparison of bagging, boosting, soft voting, simplex weighting, and stacking ensembles across identical controlled benchmark partitions.
3. **Nested Cross-Validation of Swarm Feature Selection**: Conducts a rigorous, fold-isolated nested cross-validation of unconstrained Ant Colony Optimization, proving that swarm feature reduction ($62.38\%$ compression) does not cause performance collapse under zero-leakage conditions.
4. **Empirical Characterization of Feature Stability**: Formulates a clear distinction between invariant core telemetry features ($100\%$ selection frequency) and stochastic contextual features ($32.41\%$ mean Jaccard similarity), providing a nuanced understanding of swarm optimization on tabular network data.
5. **Rigorous Cross-Dataset Generalization Benchmark**: Demonstrates and analyzes the severe zero-shot performance degradation occurring across distinct NIDS capture testbeds, providing empirical evidence of domain shift limits.
6. **Statistically Correct Hypothesis Testing**: Employs non-parametric Wilcoxon signed-rank tests with Holm-Bonferroni family-wise error rate corrections, ensuring that reported model comparisons are statistically defensible.

*Explicit Scope Clarification*: This paper does **not** claim to present the first application of ACO to intrusion detection, the first ensemble NIDS, a universally optimal classification algorithm, guaranteed real-time line-rate packet processing across all network tiers, or an infallible defense against zero-day exploits.

---

## 5.10 Overall Interpretation

The empirical evaluation of AegisAI demonstrates that integrating swarm-optimized feature selection, heterogeneous tree ensembles, and explainable AI yields a computationally efficient, highly accurate, and transparent framework for network intrusion detection under controlled benchmark conditions. At the same time, the research highlights critical boundary conditions: meta-learner stacking provides only marginal, configuration-dependent benefits over simpler voting schemes; complete feature subset selections exhibit moderate stochastic variability across data partitions; and supervised models suffer catastrophic failure when transferred across independent network capture environments without domain adaptation.

These findings support the practical utility of AegisAI as a comprehensive SOC engineering architecture, while emphasizing the necessity of continuous local learning, multi-signal defense-in-depth, and rigorous statistical validation in applied cybersecurity research.

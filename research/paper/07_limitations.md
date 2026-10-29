# 7. LIMITATIONS AND FUTURE WORK

This section details the methodological, data-centric, algorithmic, and operational boundaries of the AegisAI study. A rigorous, transparent accounting of experimental constraints is essential to prevent overgeneralization and establish an honest, verifiable foundation for future cybersecurity research.

---

## 7.1 Dataset and Benchmark Limitations

The primary empirical evaluations conducted in this work rely on curated research partitions derived from two established network intrusion detection benchmarks: **UNSW-NB15** and **CICIDS2017** [CITATION REQUIRED]. While these benchmarks reflect modern network protocols and complex attack vectors, several inherent dataset constraints must be recognized:

1. **Controlled Partition Subsampling**: To maintain computational tractability for swarm metaheuristic optimization (which searches across a combinatorial space of $2^{42}$ feature subsets) and repeated 15-fold cross-validation, the primary controlled evaluations utilized standardized 10,000-sample partitions (8,000 training samples, 2,000 holdout test samples) [VERIFY FROM MASTER MATRIX]. While this controlled design enables rigorous paired statistical comparisons across identical training and evaluation folds, it represents a sample of the multi-million-flow parent benchmark repositories.
2. **Benchmark vs. Live Network Distributions**: Both UNSW-NB15 and CICIDS2017 were recorded in closed, simulated testbed environments with synthetically injected attack traffic [CITATION REQUIRED]. Although standardized benchmarks provide essential ground truth for supervised training and reproducible comparison, benchmark traffic distributions may not represent every real-world enterprise or cloud network, where background traffic profiles, protocol distributions, and packet arrival statistics vary continuously.
3. **Uneven Attack-Category Representation**: Attack categories across the benchmark datasets exhibit significant class imbalance. In the 2,000-sample UNSW-NB15 holdout test partition, sample representation ranges from 465 instances for Generic attacks to 23 for Analysis, 12 for Shellcode, 9 for Backdoors, and 0 for Worms [VERIFY FROM MASTER MATRIX]. Consequently, empirical findings reflect varying degrees of statistical support across threat categories.

*Methodological Clarification*: These dataset boundaries do not imply that benchmark evaluation is invalid. Controlled benchmark evaluation provides essential, reproducible evidence of model behavior and comparative algorithmic performance under identical data distributions. However, it exhibits limited external validity when applied directly to uncalibrated, heterogeneous production environments.

---

## 7.2 Cross-Dataset Generalization Limitation

A primary finding of this investigation is the **substantial degradation of classification performance under zero-shot cross-dataset evaluation** between UNSW-NB15 and CICIDS2017 [VERIFY FROM MASTER MATRIX]. This constitutes one of the most critical limitations of supervised machine learning in network security.

### Verified Empirical Generalization Breakdown
- **UNSW-NB15 $	o$ CICIDS2017 Transfer**: Models trained on UNSW-NB15 and evaluated directly on CICIDS2017 traffic using harmonized flow features experienced severe performance degradation: macro $F_1$-scores declined from $>96\%$ within-dataset to $0.2531	ext{–}0.3518$ on 8 core features (with false negative rates between $68.90\%$ and $78.60\%$) and $0.1706	ext{–}0.3100$ on 12 extended features (with false negative rates between $74.50\%$ and $86.60\%$) [VERIFY FROM MASTER MATRIX].
- **CICIDS2017 $	o$ UNSW-NB15 Transfer**: Models trained on CICIDS2017 and evaluated on UNSW-NB15 exhibited complete transfer collapse, producing **zero attack recall and zero $F_1$-score** across all evaluated classifiers ($	ext{Recall} = 0.00\%, F_1 = 0.00\%, 	ext{FNR} = 100.00\%$) [VERIFY FROM MASTER MATRIX]. In this transfer direction, all 1,101 malicious test instances were misclassified as Benign due to severe distribution shifts in baseline feature ranges.

### Methodological Interpretation
These empirical findings conclusively demonstrate that **strong within-dataset benchmark performance does not guarantee cross-environment generalization**. Differences in flow generation tools (Argus/Bro/Zeek vs. CICFlowMeter), underlying network topology baselines, feature extraction definitions, and synthetic attack generation mechanics create severe domain shift [CITATION REQUIRED]. Supervised models learn distribution-specific decision boundaries that do not transfer across disparate capture environments without adaptation.

### Future Research Directions:
- **Domain Adaptation**: Implementing unsupervised domain adaptation (UDA) and adversarial domain alignment (e.g., Domain-Adversarial Neural Networks, DANN) to project disparate network distributions into domain-invariant feature spaces [CITATION REQUIRED].
- **Broader Feature Harmonization**: Developing standardized, parser-agnostic flow feature definitions and robust normalization techniques that eliminate tool-specific parsing artifacts.
- **Additional Datasets**: Evaluating cross-domain transfer across a broader range of contemporary benchmarks (e.g., CSE-CIC-IDS2018, TON_IoT, BoT-IoT).
- **Real Network Traffic Validation**: Validating model transferability and baseline calibration on live enterprise and institutional network captures.
- **Calibration Under Different Environments**: Developing lightweight, few-shot calibration techniques to adapt pre-trained decision thresholds to target network environments without requiring full retraining.

*(Note: These domain adaptation and calibration techniques represent proposed future work and have not been implemented in the current AegisAI platform.)*

---

## 7.3 ACO Feature-Selection Limitations

While the unconstrained Ant Colony Optimization (ACO) algorithm achieved effective dimensionality reduction ($52.38\%	ext{–}62.38\%$ feature space reduction) while maintaining high predictive accuracy, several algorithmic limitations must be highlighted:

1. **Variable Subset Cardinality**: The unconstrained ACO formulation utilizes independent Bernoulli trail probabilities without a strict cardinality constraint. Consequently, selected subset sizes varied across validation folds ($K \in \{20, 14, 17, 12, 16\}$, mean $15.80 \pm 3.03$ features) [VERIFY FROM MASTER MATRIX].
2. **Subset Identity Stability**: Across the 5 outer folds of nested cross-validation, the mean pairwise Jaccard similarity among selected feature subsets was **$32.41\% \pm 8.20\%$** (ranging from $20.83\%$ to $50.00\%$) [VERIFY FROM MASTER MATRIX]. While a core set of invariant telemetry features (`sttl`, `swin`, `ct_dst_src_ltm`) was selected in 100% of folds, other auxiliary features varied between folds. This indicates that while downstream predictive accuracy is highly stable ($F_1 = 96.12\% \pm 0.64\%$), the exact identity of the optimal feature subset exhibits stochastic variability.
3. **Computational Search Overhead**: Iterative swarm optimization requires multiple candidate evaluations ($10	ext{ ants} 	imes 10	ext{ iterations} = 100$ fitness evaluations per run), requiring $13.6	ext{–}14.4	ext{ seconds}$ per fold, compared to $<1	ext{ second}$ for embedded tree importance methods [VERIFY FROM MASTER MATRIX].

### Future Research Directions:
- **Constrained-Cardinality ACO**: Incorporating strict subset size constraints or penalty functions to enforce a predetermined feature budget.
- **Stability-Aware Feature-Selection Objectives**: Formulating multi-objective fitness functions that explicitly maximize feature stability metrics (e.g., Kuncheva index, Jaccard consistency) alongside classification performance [CITATION REQUIRED].
- **Nested Optimization with Additional Stability Criteria**: Integrating ensemble feature selection and consensus pheromone mechanisms across resampled partitions.
- **Evaluation on Additional Datasets**: Benchmarking ACO feature selection stability and convergence dynamics across additional high-dimensional network and endpoint telemetry datasets.

*(Note: These advanced feature-selection variants represent future research avenues and have not yet been implemented.)*

---

## 7.4 Validation and Experimental Design Limitations

The experimental methodology of this study encompassed multiple validation protocols, and the distinction between these designs must be clearly articulated:

```
Comparison of Statistical Validation Protocols in This Study:
┌──────────────────────────────────────────────┬──────────────────────────────────────────────┐
│ Protocol 1: 15-Fold Repeated Cross-Validation│ Protocol 2: 5-Fold Nested Cross-Validation   │
├──────────────────────────────────────────────┼──────────────────────────────────────────────┤
│ • Design: 5 folds x 3 repeats (15 folds total│ • Design: 5 outer folds (N_tr=6,400, N_val=  │
│   on 8,000-sample training partition)        │   1,600) with untouched 2,000 holdout test   │
│ • ACO Execution: Feature subset selected     │ • ACO Execution: Fresh ACO search executed   │
│   globally on the full 8,000 training set    │   independently inside each outer train fold │
│   prior to cross-validation                  │   (using inner 3-fold CV for fitness)        │
│ • Purpose: Evaluates variance of downstream  │ • Purpose: Evaluates end-to-end pipeline     │
│   classifiers on a fixed candidate subspace  │   generalization with zero selection leakage │
│ • Limitation: Fixed subset selection on the  │ • Result: F1 = 96.12% +- 0.64%, confirming   │
│   aggregate training partition               │   robustness without data snooping           │
└──────────────────────────────────────────────┴──────────────────────────────────────────────┘
```

1. **Fixed-Subset Repeated CV Limitation**: In the initial 15-fold repeated cross-validation experiment, the 20-feature ACO subset was selected using the full 8,000-sample training partition prior to repeated cross-validation. This setup rigorously evaluated classifier stability across folds within a fixed feature subspace, but did not measure feature-selection variance.
2. **Methodological Distinction and Nested Correction**: The subsequent nested 5-fold cross-validation experiment corrected this potential feature-selection leakage by running ACO independently inside each outer training fold. Outer validation folds were completely isolated from feature scoring, pheromone updates, and model fitting, confirming that the end-to-end pipeline achieves $F_1 = 96.12\% \pm 0.64\%$ without data snooping [VERIFY FROM MASTER MATRIX].
3. **Controlled Sample Size Scope**: While 10,000-sample partitions and 2,000-sample untouched holdout sets enabled repeated statistical validation, scaling full nested swarm searches to multi-million-record datasets requires distributed parallel computing.

---

## 7.5 Rare Attack Category Limitation

Granular evaluation across individual attack categories revealed critical limitations associated with sample support:

- **Small Sample Support in Minority Classes**: In the 2,000-sample holdout test partition, several attack categories contained very small sample counts: Analysis ($23$ samples), Shellcode ($12$ samples), and Backdoor ($9$ samples) [VERIFY FROM MASTER MATRIX].
- **Zero Representation for Specific Categories**: The Worms attack category contained $0$ samples in the controlled test partition, precluding any empirical evaluation of detection efficacy for this threat class [VERIFY FROM MASTER MATRIX].
- **Caution Against Overinterpreting Small-Sample Metrics**: While evaluated models achieved $100.00\%$ recall on Analysis ($23/23$) and Backdoors ($9/9$), these metrics should not be interpreted as definitive evidence of universal detection capability [VERIFY FROM MASTER MATRIX]. In small-sample regimes, individual classification outcomes cause large percentage shifts, and real-world attack variants may exhibit substantially different signatures.

### Future Research Directions:
- **Larger Stratified Evaluation**: Constructing high-volume stratified test suites with expanded representation of rare, stealthy, and low-volume attack classes.
- **Additional Datasets Containing Rare Attacks**: Evaluating detection capabilities across specialized datasets containing rich samples of worms, advanced persistent threats (APTs), and rootkits.
- **Category-Specific Validation**: Investigating cost-sensitive learning, focal loss formulations, and few-shot anomaly detection techniques tailored specifically to low-frequency threat vectors [CITATION REQUIRED].

---

## 7.6 Real-World Deployment Limitation

A rigorous distinction must be drawn between offline laboratory benchmark evaluation and live enterprise SOC deployment. The current empirical evaluation **does not establish**:

- **Production-Scale Throughput**: While offline per-sample inference latency was measured at $2.80	ext{–}43.80	ext{ }\mu	ext{s/sample}$ ($22,800	ext{–}357,000	ext{ samples/second}$) [VERIFY FROM MASTER MATRIX], production line-rate throughput cannot be inferred from raw per-sample inference speed alone. Live performance is constrained by kernel packet capture overhead, kernel-to-user-space memory copying, sessionization state table management, memory bus bandwidth, and Kafka message serialization [CITATION REQUIRED].
- **Real-World Operational Detection Rate**: Benchmark datasets do not capture the evolving background noise, benign anomalies, and configuration idiosyncrasies of production enterprise networks.
- **Mean Time to Detect (MTTD) and Mean Time to Respond (MTTR)**: AegisAI does **not** claim measured reductions in MTTD or MTTR, as these operational metrics were not directly measured in the offline experimental design. Quantifying MTTD and MTTR requires longitudinal trials in live operational environments with active security operations teams.
- **Operational False-Alert Burden**: In a high-throughput enterprise network processing tens of millions of flows daily, even a seemingly low false positive rate ($	ext{FPR} = 2.56\%	ext{–}4.89\%$) [VERIFY FROM MASTER MATRIX] would generate thousands of false alerts per day, resulting in severe analyst alert fatigue [CITATION REQUIRED].
- **Long-Term Concept-Drift Performance**: The static models evaluated in this work were not tested under continuous, multi-month network streams subject to natural protocol drift, software updates, and changing user behaviors.
- **Robustness Against All Adversarial Traffic**: Offline evaluations did not subject the system to live, targeted adversarial evasion or traffic manipulation.

### Future Research Directions:
- **Controlled Live-Network Pilot**: Deploying passive AegisAI capture probes on live institutional network segments to monitor real-world traffic under controlled oversight.
- **Long-Duration Monitoring**: Evaluating streaming models over multi-month deployments to observe natural operational dynamics.
- **Concept-Drift Evaluation**: Integrating streaming drift detectors (e.g., ADWIN, Page-Hinkley) and evaluating automated online retraining pipelines [CITATION REQUIRED].
- **Analyst-in-the-Loop Evaluation**: Conducting human-subject studies with practicing SOC analysts to evaluate alert triage workflows, investigation times, and cognitive load.
- **Operational Metric Quantification**: Formally measuring MTTD, MTTR, raw alert volume, and false-positive triage burden in live operational environments.

---

## 7.7 Explainability Limitation

Although the integration of Tree SHAP provides valuable local additive feature attributions for model predictions, several interpretability constraints must be recognized:

1. **Attribution vs. Causal Relationships**: SHAP values quantify the mathematical contribution of individual features to the model's internal log-odds score [CITATION REQUIRED]. They provide model attribution but do not establish causal relationships or physical mechanisms in underlying network protocols.
2. **Subsample Evaluation Scope**: Due to the computational cost of background expectation integrals, SHAP attributions were evaluated on a representative subset of 200 test instances against a 50-sample background baseline [VERIFY FROM MASTER MATRIX].
3. **Model-Behavior Analysis Interpretation**: Explainability findings must be interpreted strictly as diagnostic analyses of model behavior rather than absolute explanations of ground-truth network security phenomena.

### Future Research Directions:
- **Broader Test Coverage**: Scaling XAI algorithms to generate attributions across extensive test partitions using accelerated GPU-based explainer frameworks.
- **Analyst-Facing Explanations**: Designing intuitive, role-tailored explanation interfaces that translate raw feature attribution scores into actionable security context for Level-1 and Level-2 SOC analysts.
- **Real-Time Explanation Integration**: Optimizing fast tree explainer implementations to generate real-time attributions for high-priority alerts within the streaming pipeline, if technically validated.
- **Human-Subject/Analyst Usability Evaluation**: Conducting formal user studies where appropriate to assess whether SHAP-based explanations improve analyst triage accuracy, reduce investigation time, and prevent misinterpretation during incident response [CITATION REQUIRED].

---

## 7.8 Security and Adversarial Limitations

Machine learning-based intrusion detection systems operate in inherently adversarial environments and may be affected by well-documented security challenges [CITATION REQUIRED]:

- **Adversarial Manipulation**: Adversaries with knowledge of the feature representation or model architecture can perturb non-critical flow features (e.g., packet sizing, inter-arrival times, or TTL values) to evade detection without disrupting attack payload execution [CITATION REQUIRED].
- **Traffic Obfuscation**: The proliferation of end-to-end encrypted protocols (e.g., TLS 1.3, QUIC) and obfuscation techniques limits the utility of payload inspection and increases reliance on statistical flow metadata, which can be intentionally shaped by attackers [CITATION REQUIRED].
- **Distribution Shift**: Natural and adversary-induced distribution shifts can degrade classification performance over time.
- **Previously Unseen Attack Patterns**: Supervised models cannot reliably detect novel zero-day attack classes that diverge fundamentally from training distributions.

*Explicit Disclaimer*: AegisAI does **not** claim that the current system is robust against all adversarial traffic, targeted evasion, or sophisticated obfuscation threats.

### Future Research Directions:
- **Adversarial Testing**: Systematically evaluating ensemble resilience against adversarial attack frameworks (e.g., FGSM, PGD, and problem-space network evasion toolkits) [CITATION REQUIRED].
- **Robustness Evaluation**: Developing formal robustness bounds and stress-testing models under bounded feature perturbation regimes.
- **Online Adaptation**: Combining supervised classification with online adaptation and unsupervised anomaly detection to flag previously unseen attack patterns.
- **Multi-Source Telemetry**: Integrating host-based telemetry (Sysmon, auditd), DNS logs, and identity context to complement flow-based network inspection.
- **Defense-in-Depth Validation**: Evaluating AegisAI within a multi-layered security architecture where ML-based detection is reinforced by signature-based engines, honeypots, and firewall policies.

---

## 7.9 Scope Limitation of the Current AegisAI Platform

The AegisAI platform incorporates multiple functional subsystems, and the scope of empirical evaluation across these modules must be clearly distinguished:

- **Experimentally Evaluated Modules**: The machine learning intrusion detection subsystem—including base classifiers, voting and stacking ensembles, ACO feature selection, SHAP explainability, and statistical cross-validation—has undergone rigorous, quantitative empirical evaluation across benchmark datasets (detailed in Section 4).
- **Implemented Modules**: Complementary operational services—such as the Pcap4J packet capture engine, Kafka event streaming pipeline, YARA signature engine, VirusTotal API integration, and Spring Boot REST backend—are fully implemented and functionally verified in code; however, they have not undergone large-scale quantitative performance benchmarking across massive malware corpora in this study.
- **Research Prototypes**: Certain enterprise features—such as honeypot decoy deployment, automated CVE vulnerability correlation, and threat map visualizers—operate as research prototypes designed to illustrate end-to-end architectural integration.

*Scope Clarity*: Readers should not imply that every AegisAI platform module has undergone the same quantitative evaluation as the core machine learning detection component.

---

## 7.10 Future Research Roadmap

To systematically address the limitations identified across this work, a structured six-phase research roadmap is established:

```
+───────────────────────────────────────────────────────────────────────────────────────────────────+
│                                  AegisAI Future Research Roadmap                                  │
+───────────────────────────────────────────────────────────────────────────────────────────────────+
│ Phase 1: Broader Datasets and Real Traffic Validation                                             │
│ • Benchmark across additional datasets (CSE-CIC-IDS2018, TON_IoT, BoT-IoT)                        │
│ • Collect and evaluate multi-month passive flow captures from live institutional networks         │
│                                                                                                   │
│ Phase 2: Domain Adaptation and Cross-Environment Generalization                                   │
│ • Implement unsupervised domain adaptation (UDA) and adversarial domain alignment                 │
│ • Develop parser-agnostic standardized flow feature ontologies                                    │
│ • Evaluate cross-environment calibration and transfer learning methods                            │
│                                                                                                   │
│ Phase 3: Stability-Aware and Constrained Feature Selection                                        │
│ • Formulate constrained-cardinality ACO algorithms with explicit feature budgets                  │
│ • Incorporate subset stability metrics (Jaccard consistency, Kuncheva index) into fitness         │
│ • Evaluate nested optimization with additional stability criteria across datasets                 │
│                                                                                                   │
│ Phase 4: Long-Term Drift and Adversarial Evaluation                                               │
│ • Stress-test ensemble robustness against problem-space adversarial network evasion               │
│ • Integrate streaming drift detectors (e.g., ADWIN, Page-Hinkley) for automated model updates     │
│                                                                                                   │
│ Phase 5: Human-in-the-Loop SOC Evaluation                                                         │
│ • Conduct formal usability and cognitive-workload studies with practicing SOC analysts            │
│ • Measure operational metrics: MTTD, MTTR, raw alert volume, and false-positive triage burden     │
│                                                                                                   │
│ Phase 6: Operational Deployment Study                                                             │
│ • Implement kernel-bypass packet ingestion pipelines (DPDK, eBPF/XDP) for line-rate capture      │
│ • Execute long-duration pilot deployments in active enterprise and cloud infrastructure           │
+───────────────────────────────────────────────────────────────────────────────────────────────────+
```

---

## 7.11 Closing Perspective

The current work establishes a controlled research foundation for AegisAI and demonstrates the feasibility of integrating AI-based intrusion detection with broader cybersecurity monitoring capabilities. Further validation under diverse, live and evolving network conditions is required before making stronger claims about operational or societal impact.

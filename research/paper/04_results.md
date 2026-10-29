# 4. Results

This section presents the empirical findings of the **AegisAI** experimental benchmark. All quantitative metrics, confidence intervals, confusion matrices, and statistical hypothesis tests reported herein are drawn directly from the authoritative research artifacts recorded in the Master Experiment Matrix (`research/audit/MASTER_EXPERIMENT_MATRIX.md`).

---

## 4.1 Experimental Configuration

The empirical evaluation was conducted under a standardized, reproducible offline benchmarking framework:
- **UNSW-NB15 Benchmark**: Evaluated on a controlled subset of $N=10,000$ flow records ($4,494$ Normal, $5,506$ Attack) partitioned into an $8,000$-sample training set ($80\%$) and an untouched $2,000$-sample holdout test set ($20\%$: $899$ Normal, $1,101$ Attack) [VERIFY FROM MASTER MATRIX].
- **CICIDS2017 Benchmark**: Evaluated on a controlled subset of $N=10,000$ flow records ($5,000$ Normal, $5,000$ Attack) across Friday and Wednesday captures, partitioned into an $8,000$-sample training set ($80\%$) and an untouched $2,000$-sample holdout test set ($20\%$: $1,000$ Normal, $1,000$ Attack) across $68$ active features [VERIFY FROM MASTER MATRIX].
- **Evaluation Metrics**: Binary classification performance is quantified using Accuracy ($	ext{Acc}$), Precision ($	ext{Prec}$), Recall ($	ext{Rec}$, Attack Sensitivity), Macro F1-Score ($	ext{F1}$), Area Under the ROC Curve ($	ext{ROC-AUC}$), False Positive Rate ($	ext{FPR} = rac{	ext{FP}}{	ext{FP} + 	ext{TN}}$), False Negative Rate ($	ext{FNR} = rac{	ext{FN}}{	ext{FN} + 	ext{TP}}$), pure single-fit training time ($t_{	ext{fit}}$), and per-instance inference latency ($\mu	ext{s/sample}$).
- **Statistical Protocols**: Performance distributions and hypothesis tests were evaluated using a 15-fold Repeated Stratified Cross-Validation ($5	ext{ folds} 	imes 3	ext{ repeats}$) protocol and an independent 5-fold outer Nested ACO Cross-Validation protocol on the $8,000$-sample training partition [VERIFY FROM MASTER MATRIX].

---

## 4.2 Individual Classifier Performance

Table 1 details the empirical performance of individual baseline and tree ensemble classifiers on the untouched $2,000$-sample holdout test partitions of UNSW-NB15 and CICIDS2017.

### Table 1: Individual Classifier Performance on Holdout Test Partitions ($N_{	ext{test}}=2,000$)

| Dataset | Model Architecture | Features | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FPR | FNR | Fit Time (s) | Latency ($\mu	ext{s}$) | Confusion Matrix $[	ext{TN}, 	ext{FP}, 	ext{FN}, 	ext{TP}]$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **UNSW-NB15** | Decision Tree (CART, depth 10) | 42 | $0.9425$ | $0.9575$ | $0.9373$ | $0.9473$ | $0.9687$ | $0.0512$ | $0.0627$ | $0.065$ | $0.85$ | $[853, 46, 69, 1032]$ |
| **UNSW-NB15** | MLP ($64	imes 32$ ReLU) | 42 | $0.9480$ | $0.9525$ | $0.9528$ | $0.9526$ | $0.9856$ | $0.0578$ | $0.0472$ | $3.120$ | $2.10$ | $[847, 52, 52, 1049]$ |
| **UNSW-NB15** | SVM (RBF Kernel, $C=1.0$) | 42 | $0.9465$ | $0.9579$ | $0.9446$ | $0.9512$ | $0.9824$ | $0.0512$ | $0.0554$ | $5.480$ | $45.20$ | $[853, 46, 61, 1040]$ |
| **UNSW-NB15** | Random Forest ($100$ trees, depth 12) | 42 | $0.9500$ | $0.9596$ | $0.9491$ | $0.9543$ | $0.9921$ | $0.0489$ | $0.0509$ | $0.735$ | $16.20$ | $[855, 44, 56, 1045]$ |
| **UNSW-NB15** | XGBoost ($100$ trees, depth 6) | 42 | $0.9680$ | $0.9788$ | $0.9628$ | $0.9707$ | $0.9953$ | $0.0256$ | $0.0372$ | $3.662$ | $3.80$ | $[876, 23, 41, 1060]$ |
| **UNSW-NB15** | LightGBM ($100$ trees, depth 6) | 42 | $0.9690$ | $0.9779$ | $0.9655$ | $0.9717$ | $0.9953$ | $0.0267$ | $0.0345$ | $0.395$ | $2.80$ | $[875, 24, 38, 1063]$ |
| **CICIDS2017** | Random Forest ($100$ trees) | 68 | $0.9980$ | $0.9980$ | $0.9980$ | $0.9980$ | $0.9999$ | $0.0020$ | $0.0020$ | $0.236$ | $15.75$ | $[998, 2, 2, 998]$ |
| **CICIDS2017** | XGBoost ($100$ trees) | 68 | $0.9985$ | $0.9990$ | $0.9980$ | $0.9985$ | $1.0000$ | $0.0010$ | $0.0020$ | $2.855$ | $3.45$ | $[999, 1, 2, 998]$ |
| **CICIDS2017** | LightGBM ($100$ trees) | 68 | $0.9985$ | $0.9990$ | $0.9980$ | $0.9985$ | $0.9999$ | $0.0010$ | $0.0020$ | $0.363$ | $3.03$ | $[999, 1, 2, 998]$ |

[FIGURE: Model Performance Comparison]

### Key Numerical Observations
- On UNSW-NB15, gradient boosted decision tree implementations (LightGBM and XGBoost) achieved higher F1-scores ($0.9717$ and $0.9707$) and lower false negative rates ($3.45\%$ and $3.72\%$) than bagging (Random Forest F1 $0.9543$, FNR $5.09\%$) and single decision trees (DT F1 $0.9473$, FNR $6.27\%$) [VERIFY FROM MASTER MATRIX].
- LightGBM demonstrated the lowest single-model training duration among tree models on UNSW-NB15 ($0.395	ext{s}$) while delivering an inference latency of $2.80	ext{ }\mu	ext{s/sample}$, enabling processing throughput exceeding $350,000	ext{ flows/second}$ on a single CPU core [VERIFY FROM MASTER MATRIX].
- On CICIDS2017, all tree models demonstrated high separability, exceeding $99.80\%$ accuracy and F1-score with only $3	ext{–}4$ total misclassifications out of $2,000$ holdout test flows [VERIFY FROM MASTER MATRIX].

---

## 4.3 Multi-Model Ensemble Performance

Table 2 compares the performance of the four multi-model ensemble architectures across both the single holdout evaluation and the repeated 15-fold cross-validation benchmark on UNSW-NB15.

### Table 2: Ensemble Architecture Performance on UNSW-NB15

| Ensemble Configuration | Model Constituents | Fusion Strategy | Holdout Accuracy | Holdout F1-Score | Holdout FNR (Misses) | 15-Fold CV Mean F1 ($\pm 	ext{Std}$) | 15-Fold CV Mean Recall ($\pm 	ext{Std}$) | 15-Fold CV Mean ROC-AUC | Inference Latency ($\mu	ext{s}$) | Holdout Confusion Matrix $[	ext{TN}, 	ext{FP}, 	ext{FN}, 	ext{TP}]$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RF + XGB Soft Voting** | RF, XGBoost | Equal Soft Average $[0.5, 0.5]$ | $0.9635$ | $0.9666$ | $4.09\%$ ($45$) | $0.9660 \pm 0.0043$ | $0.9609 \pm 0.0060$ | $0.9939 \pm 0.0017$ | $21.90$ | $[871, 28, 45, 1056]$ |
| **3-Model Equal Voting** | RF, XGB, LGBM | Equal Soft Average $[1/3, 1/3, 1/3]$ | $0.9675$ | $0.9703$ | $3.72\%$ ($41$) | $0.9676 \pm 0.0041$ | $0.9631 \pm 0.0051$ | $0.9943 \pm 0.0015$ | $24.50$ | $[875, 24, 41, 1060]$ |
| **Optimized Weighted** | RF, XGB, LGBM | Simplex Weights $[0.12, 0.65, 0.23]$ | $0.9680$ | $0.9707$ | $3.72\%$ ($41$) | $0.9687 \pm 0.0055$ | $0.9639 \pm 0.0067$ | $0.9944 \pm 0.0015$ | $20.00$ | $[876, 23, 41, 1060]$ |
| **Stacking Meta-Learner**| RF, XGB, LGBM $	o$ LR | Level-1 Logistic Regression | $0.9685$ | $0.9712$ | $\mathbf{3.36\%}$ ($\mathbf{37}$) | $0.9682 \pm 0.0046$ | $\mathbf{0.9653 \pm 0.0056}$ | $0.9944 \pm 0.0015$ | $91.30$ | $[873, 26, 37, 1064]$ |

### Analysis of Ensemble Dynamics
- **Missed Attack Reduction**: On the holdout partition, the Stacking Ensemble achieved the lowest false negative rate ($3.36\%$, missing $37$ attacks), representing a reduction of $8$ missed intrusions relative to the two-model soft voting ensemble ($45$ missed attacks) [VERIFY FROM MASTER MATRIX].
- **Holdout vs. Cross-Validation Consistency**: In cross-validation, the Optimized Weighted Ensemble achieved a mean F1 of $0.9687 \pm 0.0055$, while the Stacking Ensemble achieved $0.9682 \pm 0.0046$ and the highest mean attack recall ($0.9653 \pm 0.0056$) [VERIFY FROM MASTER MATRIX].
- **Latency Trade-Off**: While soft voting and weighted ensembles operate at $20.00	ext{–}24.50	ext{ }\mu	ext{s/sample}$, stacking requires a two-tiered inference pipeline that increases latency to $91.30	ext{ }\mu	ext{s/sample}$, though remaining comfortably within the sub-millisecond real-time operational window [VERIFY FROM MASTER MATRIX].

---

## 4.4 Feature Selection Evaluation

Table 3 evaluates the unconstrained Ant Colony Optimization (ACO) algorithm against alternative feature selection paradigms on UNSW-NB15 under the unified RF + XGBoost soft-voting classifier.

### Table 3: Feature Selection Comparison on UNSW-NB15 ($N_{	ext{test}}=2,000$)

| Feature Selection Method | Selection Paradigm | Retained Features | Reduction (%) | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FPR | FNR | Selection Time (s) | Downstream Latency ($\mu	ext{s}$) | Confusion Matrix $[	ext{TN}, 	ext{FP}, 	ext{FN}, 	ext{TP}]$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Full Baseline (All 42)** | None | 42 | $0.00\%$ | $0.9635$ | $0.9742$ | $0.9591$ | $0.9666$ | $0.9946$ | $0.0311$ | $0.0409$ | — | $21.90$ | $[871, 28, 45, 1056]$ |
| **Ant Colony Opt. (ACO)** | Swarm Metaheuristic | **20** | **52.38%** | $0.9635$ | $0.9690$ | $0.9646$ | $0.9668$ | $0.9939$ | $0.0378$ | $\mathbf{0.0354}$ | $14.40$ | $43.80$ | $[865, 34, 39, 1062]$ |
| **Particle Swarm (PSO)** | Swarm Continuous | 21 | $50.00\%$ | $0.9635$ | $0.9733$ | $0.9600$ | $0.9666$ | $0.9946$ | $0.0323$ | $0.0400$ | $20.79$ | $28.00$ | $[870, 29, 44, 1057]$ |
| **Information Gain (MI)** | Univariate Filter | 20 | $52.38\%$ | $0.9265$ | $0.9569$ | $0.9074$ | $0.9315$ | $0.9836$ | $0.0501$ | $0.0926$ | $0.28$ | $27.40$ | $[854, 45, 102, 999]$ |
| **RFE (Recursive Elim.)** | Wrapper (DT proxy) | 20 | $52.38\%$ | $0.9640$ | $0.9733$ | $0.9609$ | $0.9671$ | $0.9939$ | $0.0323$ | $0.0391$ | $0.45$ | $27.80$ | $[870, 29, 43, 1058]$ |
| **XGBoost Importance** | Embedded Gini Gain | 20 | $52.38\%$ | $0.9655$ | $0.9725$ | $0.9646$ | $0.9685$ | $0.9952$ | $0.0334$ | $\mathbf{0.0354}$ | $0.85$ | $27.10$ | $[869, 30, 39, 1062]$ |

[FIGURE: ACO Feature Reduction]

### Comparison of Feature Selection Dynamics
- **Dimensionality Reduction vs. Detection Sensitivity**: ACO compressed the feature space by $52.38\%$ ($20/42$ features) while improving holdout attack recall from $0.9591$ to $0.9646$ (FNR dropped from $4.09\%$ to $3.54\%$, missing $6$ fewer attacks than the full 42-feature baseline) [VERIFY FROM MASTER MATRIX].
- **Swarm vs. Filter Performance**: Univariate Information Gain (Mutual Information) suffered severe degradation when constrained to 20 features (F1 dropped to $0.9315$, FNR surged to $9.26\%$ with $102$ missed attacks). This demonstrates that filter methods fail to capture non-linear feature interactions that ACO successfully identifies [VERIFY FROM MASTER MATRIX].
- **ACO vs. Embedded Importance**: Embedded XGBoost Gini importance achieved slightly higher F1 ($0.9685$) and identical low FNR ($3.54\%$). While ACO is competitive with wrapper and embedded approaches, it is not universally the highest-scoring selector across all possible tabular metrics [VERIFY FROM MASTER MATRIX].

---

## 4.5 Repeated Statistical Validation Results (15-Fold Repeated CV)

Table 4 details the aggregated statistical metrics across the 15 paired validation folds on $X_{	ext{train}}$ ($N=8,000$), alongside the formal non-parametric hypothesis tests.

### Table 4: 15-Fold Repeated Stratified Cross-Validation Summary & Statistical Tests

| Model Architecture | 15-Fold Mean Accuracy | 15-Fold Mean Precision | 15-Fold Mean Recall | 15-Fold Mean F1 ($\pm 	ext{Std}$) | 95% Confidence Interval (F1) | 15-Fold Mean ROC-AUC | 15-Fold Mean FPR | 15-Fold Mean FNR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Forest** | $0.9515 \pm 0.0039$ | $0.9600 \pm 0.0051$ | $0.9513 \pm 0.0062$ | $0.9556 \pm 0.0036$ | $[0.9536, 0.9576]$ | $0.9916 \pm 0.0022$ | $0.0483 \pm 0.0065$ | $0.0487 \pm 0.0062$ |
| **XGBoost** | $0.9658 \pm 0.0057$ | $0.9727 \pm 0.0062$ | $0.9641 \pm 0.0065$ | $0.9683 \pm 0.0056$ | $[0.9652, 0.9715]$ | $0.9942 \pm 0.0016$ | $0.0321 \pm 0.0076$ | $0.0359 \pm 0.0065$ |
| **LightGBM** | $0.9657 \pm 0.0044$ | $0.9729 \pm 0.0054$ | $0.9635 \pm 0.0051$ | $0.9682 \pm 0.0043$ | $[0.9658, 0.9706]$ | $0.9942 \pm 0.0015$ | $0.0317 \pm 0.0068$ | $0.0365 \pm 0.0051$ |
| **RF + XGB Voting** | $0.9633 \pm 0.0044$ | $0.9712 \pm 0.0049$ | $0.9609 \pm 0.0060$ | $0.9660 \pm 0.0043$ | $[0.9636, 0.9684]$ | $0.9939 \pm 0.0017$ | $0.0338 \pm 0.0061$ | $0.0391 \pm 0.0060$ |
| **3-Model Equal Vote** | $0.9651 \pm 0.0042$ | $0.9722 \pm 0.0050$ | $0.9631 \pm 0.0051$ | $0.9676 \pm 0.0041$ | $[0.9653, 0.9699]$ | $0.9943 \pm 0.0015$ | $0.0326 \pm 0.0062$ | $0.0369 \pm 0.0051$ |
| **Optimized Weighted**| $0.9661 \pm 0.0056$ | $0.9736 \pm 0.0059$ | $0.9639 \pm 0.0067$ | $\mathbf{0.9687 \pm 0.0055}$ | $[0.9656, 0.9718]$ | $\mathbf{0.9944 \pm 0.0015}$ | $0.0310 \pm 0.0073$ | $0.0361 \pm 0.0067$ |
| **Stacking Ensemble** | $0.9655 \pm 0.0047$ | $0.9712 \pm 0.0055$ | $\mathbf{0.9653 \pm 0.0056}$ | $0.9682 \pm 0.0046$ | $[0.9656, 0.9708]$ | $\mathbf{0.9944 \pm 0.0015}$ | $0.0341 \pm 0.0069$ | $\mathbf{0.0347 \pm 0.0056}$ |
| **ACO 20-Feature** | $0.9598 \pm 0.0042$ | $0.9668 \pm 0.0049$ | $0.9586 \pm 0.0056$ | $0.9626 \pm 0.0041$ | $[0.9603, 0.9648]$ | $0.9937 \pm 0.0017$ | $0.0387 \pm 0.0061$ | $0.0414 \pm 0.0056$ |

[FIGURE: Statistical Validation]

### Pairwise Hypothesis Tests (Wilcoxon Signed-Rank with Holm-Bonferroni Correction)
Across the 15 paired folds, hypothesis tests yielded the following conclusions:
1. **XGBoost vs. Random Forest**: $W=0.0, p_{	ext{raw}}=6.1 	imes 10^{-5}, p_{	ext{adj}}=0.000427 < 0.05, d=2.614$. The performance difference is **statistically significant** [VERIFY FROM MASTER MATRIX].
2. **LightGBM vs. Random Forest**: $W=0.0, p_{	ext{raw}}=6.1 	imes 10^{-5}, p_{	ext{adj}}=0.000427 < 0.05, d=3.512$. The performance difference is **statistically significant** [VERIFY FROM MASTER MATRIX].
3. **RF + XGBoost vs. XGBoost**: $W=8.0, p_{	ext{raw}}=0.001526, p_{	ext{adj}}=0.006104 < 0.05, d=-1.011$. The performance difference is **statistically significant** (standalone XGBoost achieved slightly higher mean F1 than equal two-model soft voting) [VERIFY FROM MASTER MATRIX].
4. **3-Model Equal Voting vs. RF + XGBoost**: $W=5.0, p_{	ext{raw}}=0.001782, p_{	ext{adj}}=0.006104 < 0.05, d=1.209$. The performance difference is **statistically significant** (incorporating LightGBM significantly improved the soft voting ensemble) [VERIFY FROM MASTER MATRIX].
5. **Optimized Weighted vs. 3-Model Equal Voting**: $W=20.0, p_{	ext{raw}}=0.041327, p_{	ext{adj}}=0.082654 \ge 0.05, d=0.590$. The difference is **not statistically established** after family-wise error rate correction [VERIFY FROM MASTER MATRIX].
6. **Stacking vs. Optimized Weighted Ensemble**: $W=44.0, p_{	ext{raw}}=0.389404, p_{	ext{adj}}=0.389404 \ge 0.05, d=-0.307$. The difference between stacking and simplex weighting is **not statistically established** [VERIFY FROM MASTER MATRIX].
7. **ACO 20-Feature vs. Full-Feature RF + XGBoost**: $W=0.0, p_{	ext{raw}}=6.1 	imes 10^{-5}, p_{	ext{adj}}=0.000427 < 0.05, d=-1.315$. The performance difference between the 20-feature subset and the full 42-feature ensemble is **statistically significant** in the reported fixed-subspace cross-validation ($0.9626$ vs. $0.9660$, $\Delta = -0.34	ext{ pp}$) [VERIFY FROM MASTER MATRIX].

---

## 4.6 Nested ACO Validation Results

Table 5 reports the fold-by-fold results of the independent Nested Unconstrained ACO validation experiment across the 5 outer folds.

### Table 5: Nested Unconstrained ACO Validation Across 5 Outer Folds

| Outer Fold | Training Partition ($N_{	ext{tr}}$) | Validation Partition ($N_{	ext{val}}$) | Selected Features ($K$) | Train CV F1 | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FPR | FNR | Outer Confusion Matrix $[	ext{TN}, 	ext{FP}, 	ext{FN}, 	ext{TP}]$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fold 1** | $6,400$ | $1,600$ | **20** | $0.9399$ | $0.9631$ | $0.9692$ | $0.9637$ | $0.9664$ | $0.9931$ | $0.0376$ | $0.0363$ | $[692, 27, 32, 849]$ |
| **Fold 2** | $6,400$ | $1,600$ | **14** | $0.9368$ | $0.9581$ | $0.9646$ | $0.9591$ | $0.9619$ | $0.9916$ | $0.0431$ | $0.0409$ | $[688, 31, 36, 845]$ |
| **Fold 3** | $6,400$ | $1,600$ | **17** | $0.9357$ | $0.9519$ | $0.9537$ | $0.9591$ | $0.9564$ | $0.9936$ | $0.0570$ | $0.0409$ | $[678, 41, 36, 845]$ |
| **Fold 4** | $6,400$ | $1,600$ | **12** | $0.9394$ | $0.9487$ | $0.9597$ | $0.9467$ | $0.9531$ | $0.9904$ | $0.0487$ | $0.0533$ | $[684, 35, 47, 834]$ |
| **Fold 5** | $6,400$ | $1,600$ | **16** | $0.9339$ | $0.9650$ | $0.9704$ | $0.9659$ | $0.9681$ | $0.9947$ | $0.0362$ | $0.0341$ | $[693, 26, 30, 851]$ |
| **Mean** | $6,400$ | $1,600$ | **15.80** | $0.9371$ | **0.9574** | **0.9635** | **0.9589** | **0.9612** | **0.9927** | **0.0445** | **0.0411** | — |
| **Std Dev** | — | — | **3.03** | $0.0025$ | **0.0070** | **0.0069** | **0.0075** | **0.0064** | **0.0017** | **0.0086** | **0.0075** | — |
| **95% CI** | — | — | $[12.03, 19.57]$ | — | $[0.9487, 0.9661]$ | $[0.9550, 0.9721]$ | $[0.9496, 0.9682]$ | $[0.9533, 0.9691]$ | $[0.9905, 0.9948]$ | $[0.0339, 0.0552]$ | $[0.0318, 0.0504]$ | — |

[FIGURE: Nested ACO Feature Stability]

### Feature Selection Stability Analysis
- **Dynamic Subset Cardinality**: The number of features selected by ACO varied between $12$ and $20$ across outer folds, with a mean of **$15.80 \pm 3.03$** features ($62.38\%$ mean dimensionality reduction) [VERIFY FROM MASTER MATRIX].
- **Core Invariant Features**: Across the 5 outer folds, $3$ features were selected in **$100\%$ (5/5)** of folds: `sttl`, `swin`, and `ct_dst_src_ltm`. Two additional features were selected in **$80\%$ (4/5)** of folds: `dwin` and `ct_state_ttl` [VERIFY FROM MASTER MATRIX].
- **Pairwise Jaccard Similarity**: Across all $10$ unique fold pairs, pairwise Jaccard similarity averaged **$32.41\% \pm 8.20\%$** (range: $20.83\%	ext{–}50.00\%$, 95% CI: $[26.55\%, 38.28\%]$) [VERIFY FROM MASTER MATRIX].
- **Stability Interpretation**: While predictive performance remained highly stable across outer folds ($\sigma_{	ext{F1}} = 0.0064$), the exact complete feature subsets exhibited moderate variability ($J pprox 32.41\%$). This reflects the presence of collinear telemetry features in network flows, where multiple alternative subsets provide equivalent classification fitness to tree ensembles.

---

## 4.7 Attack-Category Performance

Table 6 breaks down detection performance across the 9 attack categories present in the $2,000$-sample UNSW-NB15 holdout test partition ($899$ Normal, $1,101$ Attack) for both the full-feature ensemble and the ACO 20-feature ensemble.

### Table 6: Granular Attack-Category Recall Breakdown on UNSW-NB15 Holdout ($N_{	ext{test}}=2,000$)

| Attack Category | Test Sample Support | Full Ensemble Detected (Missed) | Full Ensemble Recall (%) | Full Ensemble FNR (%) | ACO Ensemble Detected (Missed) | ACO Ensemble Recall (%) | ACO Ensemble FNR (%) | Sample Support Characterization |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Normal (Benign)** | 899 | $871$ ($28$) | $96.89\%$ | $3.11\%$ | $865$ ($34$) | $96.22\%$ | $3.78\%$ | Large Sample Support |
| **Generic** | 465 | $464$ ($1$) | $99.78\%$ | $0.22\%$ | $464$ ($1$) | $99.78\%$ | $0.22\%$ | High Sample Support |
| **Exploits** | 269 | $260$ ($9$) | $96.65\%$ | $3.35\%$ | $262$ ($7$) | $97.40\%$ | $2.60\%$ | Moderate Sample Support |
| **Fuzzers** | 145 | $117$ ($28$) | $80.69\%$ | $19.31\%$ | $120$ ($25$) | $82.76\%$ | $17.24\%$ | Moderate Sample Support |
| **DoS** | 96 | $92$ ($4$) | $95.83\%$ | $4.17\%$ | $92$ ($4$) | $95.83\%$ | $4.17\%$ | Moderate Sample Support |
| **Reconnaissance** | 82 | $81$ ($1$) | $98.78\%$ | $1.22\%$ | $81$ ($1$) | $98.78\%$ | $1.22\%$ | Moderate Sample Support |
| **Analysis** | 23 | $23$ ($0$) | $100.00\%$ | $0.00\%$ | $23$ ($0$) | $100.00\%$ | $0.00\%$ | Small Sample Support (Low N) |
| **Shellcode** | 12 | $10$ ($2$) | $83.33\%$ | $16.67\%$ | $11$ ($1$) | $91.67\%$ | $8.33\%$ | Small Sample Support (Low N) |
| **Backdoor** | 9 | $9$ ($0$) | $100.00\%$ | $0.00\%$ | $9$ ($0$) | $100.00\%$ | $0.00\%$ | Small Sample Support (Low N) |
| **Worms** | 0 | — | — | — | — | — | — | Zero Test Support |

[FIGURE: Attack Category Performance]

### Key Category Findings
- **High-Volume Detection**: Volumetric and exploit attacks (Generic: $99.78\%$, Reconnaissance: $98.78\%$, Exploits: $96.65\%	ext{–}97.40\%$, DoS: $95.83\%$) were detected with high sensitivity [VERIFY FROM MASTER MATRIX].
- **Fuzzer Evasion**: Fuzzers produced the largest absolute share of false negatives ($25	ext{–}28$ missed flows out of $39	ext{–}45$ total ensemble misses, yielding an FNR of $17.24\%	ext{–}19.31\%$), reflecting the randomized payload mutations characteristic of fuzzer traffic [VERIFY FROM MASTER MATRIX].
- **Small Sample Artifacts**: While Analysis ($23$ flows) and Backdoor ($9$ flows) achieved $100.00\%$ detection rates, these results reflect low sample representation in the holdout partition rather than definitive architectural invulnerability [VERIFY FROM MASTER MATRIX].
- **Worms**: No Worm flows were present in the $2,000$-sample holdout partition, precluding empirical evaluation for this category in this benchmark.

---

## 4.8 Cross-Dataset Generalization Results

Table 7 reports the zero-shot cross-dataset evaluation between UNSW-NB15 and CICIDS2017 across the harmonized 8-feature and 12-feature flow representations.

### Table 7: Zero-Shot Cross-Dataset Transfer Benchmark ($N_{	ext{test}}=2,000$)

| Transfer Evaluation Direction | Feature Alignment | Model Architecture | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FPR | FNR | True Positives ($N_{	ext{att}}=1000/1101$) | Missed Attacks |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **UNSW $	o$ CICIDS** | Direct 8 Core | Random Forest | $0.4270$ | $0.4049$ | $0.3110$ | $0.3518$ | $0.4335$ | $0.4570$ | $0.6890$ | $311$ / 1,000 | $689$ |
| **UNSW $	o$ CICIDS** | Direct 8 Core | XGBoost | $0.3685$ | $0.3097$ | $0.2140$ | $0.2531$ | $0.4301$ | $0.4770$ | $0.7860$ | $214$ / 1,000 | $786$ |
| **UNSW $	o$ CICIDS** | Direct 8 Core | LightGBM | $0.3910$ | $0.3482$ | $0.2500$ | $0.2910$ | $0.4348$ | $0.4680$ | $0.7500$ | $250$ / 1,000 | $750$ |
| **UNSW $	o$ CICIDS** | Direct 8 Core | RF + XGB Voting | $0.3930$ | $0.3546$ | $0.2610$ | $0.3007$ | $0.4175$ | $0.4750$ | $0.7390$ | $261$ / 1,000 | $739$ |
| **UNSW $	o$ CICIDS** | Extended 12 Core | Random Forest | $0.3230$ | $0.2435$ | $0.1680$ | $0.1988$ | $0.2847$ | $0.5220$ | $0.8320$ | $168$ / 1,000 | $832$ |
| **UNSW $	o$ CICIDS** | Extended 12 Core | XGBoost | $0.3625$ | $0.2477$ | $0.1350$ | $0.1748$ | $0.3281$ | $0.4100$ | $0.8650$ | $135$ / 1,000 | $865$ |
| **UNSW $	o$ CICIDS** | Extended 12 Core | LightGBM | $0.4325$ | $0.3953$ | $0.2550$ | $0.3100$ | $0.4167$ | $0.3900$ | $0.7450$ | $255$ / 1,000 | $745$ |
| **UNSW $	o$ CICIDS** | Extended 12 Core | RF + XGB Voting | $0.3485$ | $0.2347$ | $0.1340$ | $0.1706$ | $0.2639$ | $0.4370$ | $0.8660$ | $134$ / 1,000 | $866$ |
| **CICIDS $	o$ UNSW** | Direct 8 Core | Random Forest | $0.4495$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.6234$ | $0.0000$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Direct 8 Core | XGBoost | $0.4490$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.7046$ | $0.0011$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Direct 8 Core | LightGBM | $0.4490$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.7461$ | $0.0011$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Direct 8 Core | RF + XGB Voting | $0.4495$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.6754$ | $0.0000$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Extended 12 Core | Random Forest | $0.4495$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.5321$ | $0.0000$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Extended 12 Core | XGBoost | $0.4485$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.6623$ | $0.0022$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Extended 12 Core | LightGBM | $0.4480$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.5953$ | $0.0033$ | $1.0000$ | $0$ / 1,101 | $1,101$ |
| **CICIDS $	o$ UNSW** | Extended 12 Core | RF + XGB Voting | $0.4485$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.5608$ | $0.0022$ | $1.0000$ | $0$ / 1,101 | $1,101$ |

[FIGURE: Cross-Dataset Generalization]

### Empirical Findings on Domain Shift
- **Severe Performance Collapse**: In all zero-shot transfer configurations, predictive performance degraded substantially relative to within-dataset benchmarks ($>96\%$ F1 dropped to $0.00\%	ext{–}35.18\%$ F1) [VERIFY FROM MASTER MATRIX].
- **UNSW $	o$ CICIDS Degradation**: When trained on UNSW-NB15 and evaluated on CICIDS2017, F1-scores fell to $0.2531	ext{–}0.3518$ on 8 core features (FNR $68.90\%	ext{–}78.60\%$) and $0.1706	ext{–}0.3100$ on 12 features (FNR $74.50\%	ext{–}86.60\%$) [VERIFY FROM MASTER MATRIX].
- **CICIDS $	o$ UNSW Failure**: When trained on CICIDS2017 and evaluated on UNSW-NB15, all evaluated models predicted virtually $100\%$ of flows as Benign (Recall $=0.00\%$, F1 $=0.00\%$, FNR $=100.00\%$, detecting $0$ true positive attacks out of $1,101$ test instances) [VERIFY FROM MASTER MATRIX].
- **Explanation**: This zero-recall result is a factual property of extreme distribution shift in baseline traffic scales (e.g., CICIDS2017 packet rate distributions are orders of magnitude higher than UNSW-NB15), causing unadapted decision boundaries to classify all target flows as benign background noise.

---

## 4.9 SHAP Explainability Results

Table 8 summarizes the feature importance rankings generated by SHAP TreeExplainer across $200$ explained test instances evaluated against a $50$-sample background distribution from UNSW-NB15 [VERIFY FROM MASTER MATRIX].

### Table 8: Top 10 Features by Mean Absolute SHAP Value across Model Architectures

| Rank | LightGBM Feature (Mean \|SHAP\|) | XGBoost Feature (Mean \|SHAP\|) | RF + XGBoost Voting Feature (Mean \|SHAP\|) | ACO 20-Feature Ensemble Feature (Mean \|SHAP\|) |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `sttl` ($2.5825$) | `sttl` ($0.2967$) | `sttl` ($0.1940$) | `sttl` ($0.1964$) |
| **2** | `ct_state_ttl` ($1.3799$) | `ct_dst_src_ltm` ($0.0913$) | `ct_dst_src_ltm` ($0.0671$) | `ct_dst_src_ltm` ($0.0736$) |
| **3** | `ct_dst_src_ltm` ($0.8227$) | `service` ($0.0511$) | `service` ($0.0355$) | `swin` ($0.0577$) |
| **4** | `ct_dst_sport_ltm` ($0.7143$) | `sbytes` ($0.0333$) | `sbytes` ($0.0320$) | `ct_state_ttl` ($0.0373$) |
| **5** | `service` ($0.6179$) | `ct_dst_sport_ltm` ($0.0317$) | `ct_state_ttl` ($0.0304$) | `sbytes` ($0.0351$) |
| **6** | `sbytes` ($0.4496$) | `ct_srv_dst` ($0.0270$) | `dload` ($0.0249$) | `dload` ($0.0337$) |
| **7** | `proto` ($0.3735$) | `smean` ($0.0263$) | `ct_dst_sport_ltm` ($0.0248$) | `rate` ($0.0304$) |
| **8** | `tcprtt` ($0.3124$) | `swin` ($0.0256$) | `smean` ($0.0210$) | `smean` ($0.0274$) |
| **9** | `smean` ($0.2788$) | `dload` ($0.0229$) | `swin` ($0.0205$) | `dwin` ($0.0225$) |
| **10**| `dbytes` ($0.2442$) | `rate` ($0.0224$) | `ct_srv_dst` ($0.0178$) | `response_body_len` ($0.0197$) |

[FIGURE: SHAP Global Importance]

### Explainability Observations
- **Dominance of Source TTL**: Across all four evaluated model architectures, `sttl` (Source Time-To-Live) was unanimously identified as the highest-impact discriminative feature [VERIFY FROM MASTER MATRIX].
- **Overlap with ACO Invariants**: The top SHAP features (`sttl`, `ct_dst_src_ltm`, `swin`, `ct_state_ttl`, `sbytes`) correspond directly with the core invariant features selected in $80\%	ext{–}100\%$ of outer folds during nested ACO cross-validation [VERIFY FROM MASTER MATRIX].
- **Causality Disclaimer**: High SHAP attributions demonstrate that these telemetry metrics strongly influence the trained models' mathematical outputs; they do not prove that altering these specific network packet headers will causally remediate the underlying attack behavior.

---

## 4.10 AegisAI Operational Integration

The offline research models were integrated directly into the live **AegisAI** microservice architecture:
- **Telemetry Flow**: Network capture drivers capture live packets $	o$ Pcap4J sessionizes flows $	o$ JSON records are published to Kafka topic `network-events` $	o$ the Python ML service executes inference $	o$ alert payloads are dispatched to topic `ids-alerts` $	o$ Spring Boot persists incidents in PostgreSQL and pushes updates over WebSockets (`/ws/alerts`) to the SOC dashboard.
- **Latency Budget**: With an inference latency of $27.60	ext{–}43.80	ext{ }\mu	ext{s/sample}$ for the ACO-reduced ensemble, the ML pipeline accounts for less than $5\%$ of total end-to-end event transit time ($<10	ext{ ms}$ including network buffer and WebSocket rendering) [VERIFY FROM MASTER MATRIX].
- **Production Disclaimer**: While benchmark metrics confirm high classification fidelity under controlled test sets, production detection performance in live enterprise networks will depend on network traffic dynamics, noise characteristics, and appropriate domain adaptation.

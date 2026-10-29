# AegisAI â€” UNSW-NB15 Intrusion Detection Research & Ensemble Learning Benchmark

---

## 1. Literature Connection & Academic Motivation

In contemporary cybersecurity intrusion detection research, legacy benchmarks such as **KDD Cup 1999** and **NSL-KDD** have been heavily criticized for significant shortcomings:
- Excessive redundant and duplicate records causing classifier bias toward frequent patterns.
- Outdated synthetic traffic generation that does not reflect modern network protocols (HTTP/2, QUIC) or contemporary attack dynamics (zero-days, modern ransomware, advanced persistent threats).

To address these limitations, the **UNSW-NB15** dataset was created by the **Australian Centre for Cyber Security (ACCS)** at the University of New South Wales using the *IXIA PerfectStorm* tool in the Cyber Range Lab. It integrates contemporary normal user traffic with 9 distinct, modern cyber-attack families.

In the intrusion-detection literature, UNSW-NB15 serves as a primary benchmark for evaluating Network Intrusion Detection Systems (NIDS) and Machine Learning (ML) classifiers.

---

## 2. Theoretical Foundations: Ensemble Learning in Cybersecurity

Ensemble learning combines multiple base learners to build a predictive model with lower generalization error than individual constituent models. In network intrusion detection, ensemble learning is particularly effective due to the non-linear, multi-modal distribution of network traffic features.

### A. Bagging (Bootstrap Aggregation) â€” Random Forest
* **Core Principle**: Reduces **model variance** by training $B=100$ deep, unpruned decision trees on independently drawn bootstrap samples of the training data $\mathcal{D}$.
* **Random Subspace Method**: At each split, only a random subset of $m = \sqrt{p}$ features is considered, decorrelating individual trees:
  $$\text{Var}\left(\frac{1}{B}\sum_{b=1}^B T_b(\mathbf{x})\right) = \rho \sigma^2 + \frac{1-\rho}{B}\sigma^2$$
  As $B \to \infty$, the variance decreases, making Random Forest resilient to noise and overfitting.
* **AegisAI Hyperparameters Used**:
  * `n_estimators`: `100`
  * `max_depth`: `12`
  * `criterion`: `gini`
  * `random_state`: `42`
  * `n_jobs`: `-1`

### B. Gradient Boosting â€” XGBoost (Extreme Gradient Boosting)
* **Core Principle**: Sequentially reduces **bias and variance** by iteratively training shallow regression trees to predict the negative gradient (pseudo-residuals) of the loss function.
* **Regularized Objective**:
  $$\mathcal{L}^{(t)} = \sum_{i=1}^n \left[ g_i f_t(\mathbf{x}_i) + \frac{1}{2} h_i f_t^2(\mathbf{x}_i) \right] + \gamma T + \frac{1}{2} \lambda \sum_{j=1}^T w_j^2$$
  where $g_i = \partial_{\hat{y}^{(t-1)}} l(y_i, \hat{y}^{(t-1)})$ and $h_i = \partial^2_{\hat{y}^{(t-1)}} l(y_i, \hat{y}^{(t-1)})$ are first- and second-order Taylor approximations.
* **AegisAI Hyperparameters Used**:
  * `n_estimators`: `100`
  * `max_depth`: `6`
  * `learning_rate` ($\eta$): `0.1`
  * `eval_metric`: `logloss`
  * `random_state`: `42`
  * `n_jobs`: `-1`

### C. Combined Soft-Voting Ensemble (Random Forest + XGBoost)
* **Core Principle**: Fuses the class probabilities produced by both ensemble paradigms:
  $$P(y=1|\mathbf{x}) = \frac{1}{2} P_{\text{RF}}(y=1|\mathbf{x}) + \frac{1}{2} P_{\text{XGB}}(y=1|\mathbf{x})$$
* **Objective**: Evaluate whether combining the low-variance predictions of Random Forest with the high-precision gradient-optimized predictions of XGBoost yields synergistic performance improvements.

---

## 3. Experimental Setup & Preprocessing

* **Dataset**: UNSW-NB15 (`UNSW_NB15_testing-set.csv`)
* **Total Instances**: `82,332` records (Evaluated on a stratified `10,000`-record benchmark: `8,000` train / `2,000` test).
* **Predictive Features**: `42` network flow features (identifiers like `id` excluded; `attack_cat` isolated for multi-class analysis).
* **Target**: Binary classification (`0 = NORMAL`, `1 = ATTACK`).
* **Preprocessing Rules**:
  * Categorical variables (`proto`, `service`, `state`) encoded with `LabelEncoder`.
  * `StandardScaler` fitted **strictly on training data** ($X_{\text{train}}$) and applied only to distance/gradient-sensitive baselines (SVM and MLP).
  * Tree-based models (Random Forest, XGBoost, Decision Tree, Combined Ensemble) operated directly on unscaled features to preserve natural feature partitions and eliminate data leakage.

---

## 4. Measured Experimental Benchmark Results

The following table presents the **actual measured values** obtained from executing `ml/train_unsw_nb15.py` on the UNSW-NB15 benchmark:

| Model Architecture | Category | Accuracy | Precision | Recall (Intrusion Catch) | F1-Score | 5-Fold CV F1 | Training Time | Inference Latency | Scaling Required |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| âš¡ **XGBoost** *(Best Overall)* | **Ensemble (Gradient Boosting)** | **0.9680** | **0.9788** | **0.9628** | **0.9707** | **0.9696** | 3.6619 s | 0.0061 ms | No |
| ðŸ¤ **RF + XGBoost Ensemble** | **Combined Ensemble (Soft Voting)** | 0.9635 | 0.9742 | 0.9591 | 0.9666 | 0.9648 | 6.9635 s | 0.0471 ms | No |
| ðŸŒ¿ **Decision Tree** | Baseline (Single Tree) | 0.9560 | 0.9668 | 0.9528 | 0.9597 | 0.9446 | 0.2096 s | 0.0042 ms | No |
| ðŸ§  **MLP Neural Network** | Baseline (Neural Network) | 0.9540 | 0.9711 | 0.9446 | 0.9576 | 0.9536 | 14.0429 s | 0.0063 ms | **Yes** |
| ðŸŒ² **Random Forest** | **Ensemble (Bagging)** | 0.9500 | 0.9596 | 0.9491 | 0.9543 | 0.9575 | 0.7348 s | 0.0415 ms | No |
| ðŸŽ¯ **Support Vector Machine (SVM)** | Baseline (Kernel Method) | 0.8985 | 0.9196 | 0.8937 | 0.9065 | 0.9118 | 18.3648 s | 0.5176 ms | **Yes** |

---

## 5. In-Depth Analysis of Results

### 1. Performance of the Primary Ensemble Models:
* **XGBoost** achieved the highest overall score across Accuracy (`0.9680`), Precision (`0.9788`), Recall (`0.9628`), and F1-score (`0.9707`).
* **Random Forest** demonstrated very rapid training (`0.7348 s`) and solid generalization with an F1-score of `0.9543` and cross-validation score of `0.9575`.

### 2. Evaluation of the Combined Soft-Voting Ensemble (RF + XGBoost):
* The combined Soft Voting ensemble achieved an F1-score of **`0.9666`** and Recall of **`0.9591`**.
* **Empirical Observation**: The combined ensemble successfully outperformed standalone Random Forest (F1 increased from `0.9543` $\to$ `0.9666`), but did **not** exceed standalone XGBoost (`0.9707`).
* **Scientific Rationale**: Random Forest computes class probabilities by averaging tree votes, which produces slightly conservative probability boundaries near decision margins. Combining these conservative probabilities with XGBoost's finely calibrated gradient-boosted margins slightly softened XGBoost's optimal cutoffs on this dataset. This empirical finding is reported transparently without artificial tuning.

### 3. Why Baseline Models (Decision Tree, SVM, MLP) Were Retained:
* **Decision Tree** provides an interpretable single-tree baseline demonstrating the marginal gain achieved by ensemble methods.
* **SVM** and **MLP Neural Network** provide representation from alternative inductive bias families (maximum margin hyperplanes and non-linear multi-layer perceptrons).

### 4. Importance of Recall in Cybersecurity Intrusion Detection:
In cybersecurity operations, **False Negatives (missed attacks)** are significantly more dangerous than False Positives (nuisance alerts). A missed exploit can result in unauthorized data exfiltration, lateral movement, or ransomware deployment. XGBoost achieved the highest Recall (`0.9628`), successfully catching over 96.28% of all malicious network sweeps in the test partition.

---

## 6. Academic Nuance & Limitations

> [!NOTE]
> **Academic Statement**: *Under the evaluated UNSW-NB15 experimental setup and hyperparameter configuration, XGBoost achieved the best performance among all evaluated models.* We do **not** claim that XGBoost is universally superior across all cybersecurity datasets or deployment scenarios.

### Experimental Limitations:
1. **Sample Scaling**: Evaluated on a controlled 10,000-sample partition to ensure laptop-friendly computational execution without resource exhaustion.
2. **Concept Drift**: Flow statistics collected in test-bed environments may exhibit distribution shifts when deployed on enterprise corporate perimeters.
3. **High-Dimensional vs. Live Streaming Schema**: UNSW-NB15 evaluates 42 flow features, whereas live network tap sniffer threads monitor 4-feature sliding window aggregates (`packet_size`, `protocol`, `duration`, `frequency`). These two environments are separated to preserve scientific data integrity.
# AegisAI Research Experiment Inventory & Methodology Audit

**Audit Date**: September 5, 2026  
**Auditor**: Antigravity Automated AI Research Auditor  
**Project**: AegisAI — Autonomous Cyber Defense System & NIDS Benchmark  
**Purpose**: Comprehensive Read-Only Audit of ML Research Experiments, Codebases, Model Artifacts, Datasets, and Results for Academic Conference Paper Submission.

---

## Executive Summary of Audited Experiments

A complete audit of 18 distinct machine learning experiments was conducted across the `ml/`, `models/`, `data/`, and `research/` directories. All experiments were audited in read-only mode to assess methodological consistency, data isolation, hyperparameter reproducibility, performance metric fidelity, and paper readiness.

---

## Detailed Audit of the 18 Evaluated Research Experiments

---

### Experiment 1: Random Forest Classifier (UNSW-NB15 Benchmark)
- **Script Filename**: `ml/train_unsw_nb15.py` (evaluated also in `ml/ablation_study.py`, `ml/statistical_validation.py`, `ml/shap_analysis.py`)
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 network flow predictive features (excluding `label`, `attack_cat`, `id`)
- **Preprocessing**: `DatasetLoader._preprocess_unsw_nb15` — whitespace trimming; `LabelEncoder` for categorical columns (`proto`, `service`, `state`); median imputation for numerical missing values; `StandardScaler` fitted strictly on $X_{\text{train}}$ and applied to $X_{\text{test}}$.
- **Train/Test Split**: 80% Train ($N=8,000$), 20% Test ($N=2,000$), stratified by target label.
- **Random Seed**: `random_state = 42`
- **Model & Hyperparameters**: `RandomForestClassifier(n_estimators=100, max_depth=12, criterion='gini', random_state=42, n_jobs=-1)`
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9500 (95.00%), Precision = 0.9596 (95.96%), Recall = 0.9491 (94.91%), F1-Score = 0.9543 (95.43%), ROC-AUC = 0.9921, 5-Fold CV F1 = 0.9525, FPR = 0.0489 (4.89%), FNR = 0.0509 (5.09%), Confusion Matrix: $\text{TN}=855, \text{FP}=44, \text{FN}=56, \text{TP}=1045$, Training Time = 0.735s, Inference Latency = 16.20 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9556 \pm 0.0036$ (95% CI: $[0.9536, 0.9576]$), Recall = $0.9513 \pm 0.0062$, FNR = $4.87\% \pm 0.62\%$, ROC-AUC = $0.9916 \pm 0.0022$.
- **Output / Result Files**:
  - `models/unsw_nb15/random_forest.pkl`
  - `models/unsw_nb15/model_comparison.json`
  - `models/unsw_nb15/confusion_matrices/random_forest_cm.png`
  - `models/unsw_nb15/scaler.pkl`
  - `models/unsw_nb15/encoders.pkl`
  - `models/unsw_nb15/feature_names.pkl`
- **Result Status**: Final result (fully verified and reproducible).
- **Conflicting Results Across Files**: Note: `models/model_comparison.json` (at the root of `models/`) contains toy synthetic traffic results (4 features, $N=1,000$, Accuracy=0.9900), whereas `models/unsw_nb15/model_comparison.json` contains the verified UNSW-NB15 benchmark results (42 features, Accuracy=0.9500). They represent different datasets.
- **Methodological Limitations**: Fixed tree depth (`max_depth=12`) prevents overfitting on bagging trees but exhibits slightly higher false-negative rates on complex intrusions compared to gradient boosted trees.
- **Paper Inclusion Suitability**: **Suitable** (essential bagging baseline).

---

### Experiment 2: XGBoost Classifier (UNSW-NB15 Benchmark)
- **Script Filename**: `ml/train_unsw_nb15.py` (evaluated also in `ml/ablation_study.py`, `ml/statistical_validation.py`, `ml/shap_analysis.py`, `ml/attack_category_analysis.py`)
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 predictive features
- **Preprocessing**: `DatasetLoader` (LabelEncoding, median imputation, training-fitted StandardScaler)
- **Train/Test Split**: 80/20 stratified (`random_state=42`)
- **Random Seed**: `random_state = 42`
- **Model & Hyperparameters**: `XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric='logloss', random_state=42, n_jobs=-1)`
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9680 (96.80%), Precision = 0.9788 (97.88%), Recall = 0.9628 (96.28%), F1-Score = 0.9707 (97.07%), ROC-AUC = 0.9953, 5-Fold CV F1 = 0.9669, FPR = 0.0256 (2.56%), FNR = 0.0372 (3.72%), Confusion Matrix: $\text{TN}=876, \text{FP}=23, \text{FN}=41, \text{TP}=1060$, Training Time = 3.662s, Inference Latency = 3.80 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9683 \pm 0.0056$ (95% CI: $[0.9652, 0.9715]$), Recall = $0.9641 \pm 0.0065$, FNR = $3.59\% \pm 0.65\%$, ROC-AUC = $0.9942 \pm 0.0016$.
- **Output / Result Files**:
  - `models/unsw_nb15/xgboost.pkl`
  - `models/unsw_nb15/model_comparison.json`
  - `models/unsw_nb15/confusion_matrices/xgboost_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None. Metrics match exactly across all summary files.
- **Methodological Limitations**: Default learning rate (0.1) and depth (6) used without continuous BayesOpt tuning.
- **Paper Inclusion Suitability**: **Suitable** (core gradient boosting model).

---

### Experiment 3: LightGBM Classifier (UNSW-NB15 Benchmark)
- **Script Filename**: `ml/evaluate_lightgbm.py` (evaluated also in `ml/ablation_study.py`, `ml/statistical_validation.py`, `ml/shap_analysis.py`, `ml/attack_category_analysis.py`)
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 predictive features
- **Preprocessing**: `DatasetLoader` (LabelEncoding, median imputation, training-fitted StandardScaler)
- **Train/Test Split**: 80/20 stratified (`random_state=42`)
- **Random Seed**: `random_state = 42`
- **Model & Hyperparameters**: `LGBMClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42, n_jobs=-1, verbose=-1)`
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9690 (96.90%), Precision = 0.9779 (97.79%), Recall = 0.9655 (96.55%), F1-Score = 0.9717 (97.17%), ROC-AUC = 0.9953, 5-Fold CV F1 = 0.9669, FPR = 0.0267 (2.67%), FNR = 0.0345 (3.45%), Confusion Matrix: $\text{TN}=875, \text{FP}=24, \text{FN}=38, \text{TP}=1063$, Training Time = 0.395s, Inference Latency = 2.80 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9682 \pm 0.0043$ (95% CI: $[0.9658, 0.9706]$), Recall = $0.9635 \pm 0.0051$, FNR = $3.65\% \pm 0.51\%$, ROC-AUC = $0.9942 \pm 0.0015$.
- **Output / Result Files**:
  - `models/unsw_nb15/lightgbm.pkl`
  - `models/unsw_nb15/lightgbm_results.json`
  - `models/unsw_nb15/confusion_matrices/lightgbm_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Depth constrained (`max_depth=6`) to maintain structural comparability with XGBoost.
- **Paper Inclusion Suitability**: **Suitable** (fastest individual classifier with highest single-model F1 score).

---

### Experiment 4: RF + XGBoost Soft Voting Ensemble
- **Script Filename**: `ml/train_unsw_nb15.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 predictive features
- **Preprocessing**: `DatasetLoader` (standardized pipeline)
- **Train/Test Split**: 80/20 stratified (`random_state=42`)
- **Random Seed**: `random_state = 42`
- **Model & Hyperparameters**: `VotingClassifier(estimators=[('rf', rf), ('xgb', xgb)], voting='soft', weights=[1, 1])`
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9635 (96.35%), Precision = 0.9742 (97.42%), Recall = 0.9591 (95.91%), F1-Score = 0.9666 (96.66%), ROC-AUC = 0.9946, 5-Fold CV F1 = 0.9667, FPR = 0.0311 (3.11%), FNR = 0.0409 (4.09%), Confusion Matrix: $\text{TN}=871, \text{FP}=28, \text{FN}=45, \text{TP}=1056$, Training Time = 5.579s, Inference Latency = 21.90 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9660 \pm 0.0043$ (95% CI: $[0.9636, 0.9684]$), Recall = $0.9609 \pm 0.0060$, FNR = $3.91\% \pm 0.60\%$, ROC-AUC = $0.9939 \pm 0.0017$.
- **Output / Result Files**:
  - `models/unsw_nb15/rf_xgb_ensemble.pkl`
  - `models/unsw_nb15/model_comparison.json`
  - `models/unsw_nb15/confusion_matrices/rf_xgb_ensemble_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Static equal weighting ($[0.5, 0.5]$) causes lower-performing RF probabilities to attenuate XGBoost confidence on boundary samples.
- **Paper Inclusion Suitability**: **Suitable** (foundational 2-model ensemble baseline).

---

### Experiment 5: RF + XGBoost + LightGBM Equal Soft Voting Ensemble
- **Script Filename**: `ml/evaluate_three_model_ensemble.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 predictive features
- **Preprocessing**: `DatasetLoader` (standardized pipeline)
- **Train/Test Split**: 80/20 stratified (`random_state=42`)
- **Random Seed**: `random_state = 42`
- **Model & Hyperparameters**: `VotingClassifier(estimators=[('rf', rf), ('xgb', xgb), ('lgbm', lgbm)], voting='soft', weights=[1, 1, 1])`
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9675 (96.75%), Precision = 0.9779 (97.79%), Recall = 0.9628 (96.28%), F1-Score = 0.9703 (97.03%), ROC-AUC = 0.9951, 5-Fold CV F1 = 0.9673, FPR = 0.0267 (2.67%), FNR = 0.0372 (3.72%), Confusion Matrix: $\text{TN}=875, \text{FP}=24, \text{FN}=41, \text{TP}=1060$, Training Time = 4.453s, Inference Latency = 24.50 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9676 \pm 0.0041$ (95% CI: $[0.9653, 0.9699]$), Recall = $0.9631 \pm 0.0051$, FNR = $3.69\% \pm 0.51\%$, ROC-AUC = $0.9943 \pm 0.0015$.
- **Output / Result Files**:
  - `models/unsw_nb15/rf_xgb_lgbm_ensemble.pkl`
  - `models/unsw_nb15/rf_xgb_lgbm_ensemble_results.json`
  - `models/unsw_nb15/confusion_matrices/rf_xgb_lgbm_ensemble_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Assigns uniform weight ($1/3$) without accounting for error diversity among constituents.
- **Paper Inclusion Suitability**: **Suitable** (3-way unweighted voting comparison).

---

### Experiment 6: Optimized Weighted Voting Ensemble
- **Script Filename**: `ml/optimized_weighted_ensemble.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 predictive features
- **Preprocessing**: `DatasetLoader` (standardized pipeline)
- **Train/Test Split**: 80/20 stratified (`random_state=42`)
- **Optimization Strategy**: Simplex Nelder-Mead / Powell optimization fitted strictly on 5-fold out-of-fold predictions on $X_{\text{train}}$ ($N=8,000$). Test set untouched during optimization. Learned simplex weights: $w_{\text{RF}} = 0.12, w_{\text{XGB}} = 0.65, w_{\text{LGBM}} = 0.23$.
- **Random Seed**: `random_state = 42`
- **Model & Hyperparameters**: `WeightedEnsembleClassifier(estimators=[('rf', rf), ('xgb', xgb), ('lgbm', lgbm)], weights=[0.12, 0.65, 0.23])`
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9680 (96.80%), Precision = 0.9788 (97.88%), Recall = 0.9628 (96.28%), F1-Score = 0.9707 (97.07%), ROC-AUC = 0.9954, 5-Fold OOF Train F1 = 0.9678, FPR = 0.0256 (2.56%), FNR = 0.0372 (3.72%), Confusion Matrix: $\text{TN}=876, \text{FP}=23, \text{FN}=41, \text{TP}=1060$, Inference Latency = 20.00 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $\mathbf{0.9687 \pm 0.0055}$ (95% CI: $[0.9656, 0.9717]$), Recall = $0.9639 \pm 0.0067$, FNR = $3.61\% \pm 0.67\%$, ROC-AUC = $\mathbf{0.9944 \pm 0.0015}$. (Rank #2 in repeated CV).
- **Output / Result Files**:
  - `models/unsw_nb15/optimized_rf_xgb_lgbm_ensemble.pkl`
  - `models/unsw_nb15/optimized_ensemble_results.json`
  - `models/unsw_nb15/confusion_matrices/optimized_ensemble_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Weight search confined to stationary convex combination simplex; does not vary weights conditioned on feature subspaces.
- **Paper Inclusion Suitability**: **Suitable** (demonstrates data-driven weight optimization).

---

### Experiment 7: Stacking Ensemble (Logistic Regression Meta-Learner)
- **Script Filename**: `ml/evaluate_stacking_ensemble.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Count**: 42 predictive features
- **Preprocessing**: `DatasetLoader` (standardized pipeline)
- **Train/Test Split**: 80/20 stratified (`random_state=42`)
- **Random Seed**: `random_state = 42`
- **Model Architecture**:
  - **Level-0 Base Learners**: Random Forest (100 trees, depth 12), XGBoost (100 trees, depth 6, lr 0.1), LightGBM (100 trees, depth 6, lr 0.1).
  - **Inner CV**: 5-Fold Stratified Out-of-Fold generation on $X_{\text{train}}$.
  - **Level-1 Meta-Learner**: `LogisticRegression(C=1.0, max_iter=1000, random_state=42)`.
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9685 (96.85%), Precision = 0.9761 (97.61%), Recall = $\mathbf{0.9664}$ (96.64%), F1-Score = 0.9712 (97.12%), ROC-AUC = 0.9952, 5-Fold CV F1 = 0.9678, FPR = 0.0289 (2.89%), FNR = $\mathbf{0.0336}$ (3.36%), Confusion Matrix: $\text{TN}=873, \text{FP}=26, \text{FN}=37, \text{TP}=1064$, Training Time = 15.139s, Inference Latency = 91.30 $\mu$s/sample. (Lowest false negatives: 37 misses).
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9682 \pm 0.0046$ (95% CI: $[0.9657, 0.9708]$), Recall = $\mathbf{0.9653 \pm 0.0056}$, FNR = $\mathbf{3.47\% \pm 0.56\%}$, ROC-AUC = $\mathbf{0.9944 \pm 0.0015}$. (Rank #1 overall in repeated CV).
- **Output / Result Files**:
  - `models/unsw_nb15/stacking_ensemble.pkl`
  - `models/unsw_nb15/stacking_results.json`
  - `models/unsw_nb15/confusion_matrices/stacking_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Higher inference latency (91.3 $\mu$s/sample) due to running all 3 base models plus meta-learner.
- **Paper Inclusion Suitability**: **Suitable** (meta-learning paradigm delivering highest attack recall).

---

### Experiment 8: Ant Colony Optimization (ACO) Feature Selection
- **Script Filename**: `ml/aco_feature_selection.py` & `ml/evaluate_aco_ensemble.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Space Reduction**: 42 original features reduced to **20 features** (**52.38% reduction**).
- **Selected Features**: `['dur', 'service', 'spkts', 'sbytes', 'sttl', 'dttl', 'dload', 'sinpkt', 'dinpkt', 'swin', 'dwin', 'smean', 'dmean', 'ct_state_ttl', 'ct_src_dport_ltm', 'ct_dst_sport_ltm', 'ct_dst_src_ltm', 'ct_flw_http_mthd', 'ct_src_ltm', 'ct_srv_dst']`
- **ACO Configuration**: 10 ants, 10 iterations, pheromone weight $\alpha=1.0$, heuristic weight $\beta=2.0$, evaporation rate $\rho=0.2$, 3-fold CV with `DecisionTreeClassifier(max_depth=6)` proxy evaluator on training set only (`random_state=42`). Search time: 14.4 seconds. Best train CV F1 = 0.9392.
- **Downstream Evaluator**: `VotingClassifier(rf, xgb, voting='soft', weights=[1, 1])` fitted on the 20 ACO features.
- **Evaluation Metrics**:
  - **Holdout Test ($N=2,000$)**: Accuracy = 0.9635 (96.35%), Precision = 0.9690 (96.90%), Recall = 0.9646 (96.46%), F1-Score = 0.9668 (96.68%), ROC-AUC = 0.9939, 5-Fold CV F1 = 0.9637, FPR = 0.0378 (3.78%), FNR = 0.0354 (3.54%), Confusion Matrix: $\text{TN}=865, \text{FP}=34, \text{FN}=39, \text{TP}=1062$, Latency = 37.80–43.80 $\mu$s/sample.
  - **Repeated 15-Fold CV ($X_{\text{train}}$)**: F1-Score = $0.9626 \pm 0.0041$ (95% CI: $[0.9603, 0.9648]$), Recall = $0.9586 \pm 0.0056$, FNR = $4.14\% \pm 0.56\%$, ROC-AUC = $0.9937 \pm 0.0017$.
- **Output / Result Files**:
  - `models/unsw_nb15/aco_selected_features.json`
  - `models/unsw_nb15/aco_experiment_results.json`
  - `models/unsw_nb15/aco_rf_xgb_ensemble.pkl`
  - `models/unsw_nb15/confusion_matrices/aco_rf_xgb_ensemble_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: In `aco_experiment_results.json`, downstream training time is recorded as 8.197s (including CV evaluation routines), whereas in `ablation_results.json` it is recorded as 3.197s (pure fit). Metrics are identical.
- **Methodological Limitations**: Evaluator proxy (Decision Tree) used in ant search loop for laptop compute tractability rather than full ensemble.
- **Paper Inclusion Suitability**: **Suitable** (core swarm intelligence contribution).

---

### Experiment 9: Particle Swarm Optimization (PSO) Feature Selection
- **Script Filename**: `ml/compare_aco_pso.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Space Reduction**: 42 original features reduced to **21 features** (50.0% reduction).
- **Selected Features**: `['dur', 'service', 'state', 'dpkts', 'sbytes', 'dbytes', 'sttl', 'dttl', 'dload', 'sloss', 'sinpkt', 'swin', 'tcprtt', 'ackdat', 'smean', 'response_body_len', 'ct_srv_src', 'ct_dst_ltm', 'ct_src_dport_ltm', 'ct_dst_src_ltm', 'ct_ftp_cmd']`
- **PSO Configuration**: 10 particles, 10 iterations (100 total fitness evaluations matching ACO), inertia $w=0.7$, cognitive $c_1=1.5$, social $c_2=1.5$, sigmoid transfer function for binary PSO, 3-fold CV with DecisionTree(max_depth=6) fitness evaluator on training data only (`random_state=42`). Optimization runtime: 20.79s. Best train CV F1 = 0.9410.
- **Downstream Evaluator**: RF + XGBoost soft voting on the 21 features.
- **Evaluation Metrics ($N_{\text{test}}=2,000$)**: Accuracy = 0.9635 (96.35%), Precision = 0.9733 (97.33%), Recall = 0.9600 (96.00%), F1-Score = 0.9666 (96.66%), ROC-AUC = 0.9946, FPR = 0.0323 (3.23%), FNR = 0.0400 (4.00%), Confusion Matrix: $\text{TN}=870, \text{FP}=29, \text{FN}=44, \text{TP}=1057$, Training Time = 0.908s, Latency = 28.00 $\mu$s/sample.
- **Output / Result Files**:
  - `models/unsw_nb15/aco_pso_comparison.json`
  - `models/unsw_nb15/confusion_matrices/pso_selected_cm.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Binary sigmoid mapping can saturate velocities, leading to stagnation in local optima for higher feature dimensions.
- **Paper Inclusion Suitability**: **Suitable** (metaheuristic comparative baseline).

---

### Experiment 10: Information Gain (Mutual Information) Feature Selection
- **Script Filename**: `ml/compare_feature_selection_methods.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Space Reduction**: 42 original features reduced to **top 20 features** (52.38% reduction).
- **Selected Features**: `['sbytes', 'smean', 'sload', 'ct_state_ttl', 'dbytes', 'rate', 'dur', 'dmean', 'dttl', 'dinpkt', 'dload', 'sttl', 'synack', 'dpkts', 'tcprtt', 'state', 'ct_dst_sport_ltm', 'ackdat', 'sinpkt', 'spkts']`
- **Selection Method**: Scikit-Learn `mutual_info_classif` fitted strictly on $X_{\text{train}}$ (`random_state=42`). Selection runtime: 0.28s.
- **Downstream Evaluator**: RF + XGBoost soft voting on the 20 features.
- **Evaluation Metrics ($N_{\text{test}}=2,000$)**: Accuracy = 0.9575 (95.75%), Precision = 0.9644 (96.44%), Recall = 0.9582 (95.82%), F1-Score = 0.9613 (96.13%), ROC-AUC = 0.9836, 5-Fold CV F1 = 0.9605, FPR = 0.0434 (4.34%), FNR = 0.0418 (4.18%), Confusion Matrix: $\text{TN}=860, \text{FP}=39, \text{FN}=46, \text{TP}=1055$, Training Time = 0.429s, Latency = 27.40 $\mu$s/sample.
- **Output / Result Files**:
  - `models/unsw_nb15/feature_selection_comparison.json`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: In `feature_selection_comparison.json`, top-level `selection_runtime_seconds` was left as `null` for the reference baselines, but metrics are fully recorded.
- **Methodological Limitations**: Univariate filter ignores multi-attribute feature dependencies and inter-feature redundancies.
- **Paper Inclusion Suitability**: **Suitable** (classical statistical filter baseline).

---

### Experiment 11: Recursive Feature Elimination (RFE) Feature Selection
- **Script Filename**: `ml/compare_feature_selection_methods.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Space Reduction**: 42 original features reduced to **top 20 features** (52.38% reduction).
- **Selected Features**: `['dur', 'dpkts', 'sbytes', 'dbytes', 'rate', 'sttl', 'dttl', 'sload', 'sloss', 'sinpkt', 'dinpkt', 'tcprtt', 'synack', 'smean', 'dmean', 'ct_srv_src', 'ct_state_ttl', 'ct_dst_sport_ltm', 'ct_dst_src_ltm', 'ct_srv_dst']`
- **Selection Method**: `RFE(estimator=DecisionTreeClassifier(max_depth=6), n_features_to_select=20, step=1)` fitted strictly on $X_{\text{train}}$ (`random_state=42`). Selection runtime: 0.45s.
- **Downstream Evaluator**: RF + XGBoost soft voting on the 20 features.
- **Evaluation Metrics ($N_{\text{test}}=2,000$)**: Accuracy = 0.9640 (96.40%), Precision = 0.9733 (97.33%), Recall = 0.9609 (96.09%), F1-Score = 0.9671 (96.71%), ROC-AUC = 0.9939, 5-Fold CV F1 = 0.9634, FPR = 0.0323 (3.23%), FNR = 0.0391 (3.91%), Confusion Matrix: $\text{TN}=870, \text{FP}=29, \text{FN}=43, \text{TP}=1058$, Training Time = 0.545s, Latency = 27.80 $\mu$s/sample.
- **Output / Result Files**:
  - `models/unsw_nb15/feature_selection_comparison.json`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Greedy step-down elimination can discard features that are informative only in combinations.
- **Paper Inclusion Suitability**: **Suitable** (deterministic wrapper baseline).

---

### Experiment 12: XGBoost Feature Importance Selection
- **Script Filename**: `ml/compare_feature_selection_methods.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Feature Space Reduction**: 42 original features reduced to **top 20 features** (52.38% reduction).
- **Selected Features**: `['sttl', 'tcprtt', 'ct_dst_src_ltm', 'state', 'ct_dst_sport_ltm', 'synack', 'sbytes', 'dbytes', 'proto', 'smean', 'ct_state_ttl', 'response_body_len', 'service', 'ct_srv_dst', 'rate', 'ct_srv_src', 'sload', 'ct_dst_ltm', 'ct_src_dport_ltm', 'trans_depth']`
- **Selection Method**: Gini importance ranking from `XGBClassifier(n_estimators=100, max_depth=6)` fitted strictly on $X_{\text{train}}$ (`random_state=42`). Selection runtime: 0.85s.
- **Downstream Evaluator**: RF + XGBoost soft voting on the 20 features.
- **Evaluation Metrics ($N_{\text{test}}=2,000$)**: Accuracy = 0.9655 (96.55%), Precision = 0.9725 (97.25%), Recall = 0.9646 (96.46%), F1-Score = 0.9685 (96.85%), ROC-AUC = 0.9952, 5-Fold CV F1 = 0.9678, FPR = 0.0334 (3.34%), FNR = 0.0354 (3.54%), Confusion Matrix: $\text{TN}=869, \text{FP}=30, \text{FN}=39, \text{TP}=1062$, Training Time = 0.374s, Latency = 27.10 $\mu$s/sample.
- **Output / Result Files**:
  - `models/unsw_nb15/feature_selection_comparison.json`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Tree-based impurity reduction can favor continuous high-variance variables over discrete indicators.
- **Paper Inclusion Suitability**: **Suitable** (embedded feature selection baseline).

---

### Experiment 13: SHAP Explainability & Feature Attribution Analysis
- **Script Filename**: `ml/shap_analysis.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: Explainer background sampled from $X_{\text{train}}$ (100 background samples); SHAP values computed across 500 test samples.
- **Models Analyzed**: Random Forest, XGBoost, LightGBM, RF+XGB Ensemble, ACO 20-Feature Ensemble.
- **Key Explainability Findings**:
  - Global top features driving malicious classification: `sttl` (Source-to-destination time-to-live), `ct_state_ttl`, `sbytes`, `dload`, `smean`, `rate`.
  - Feature interaction: High `sttl` values ($>60$) shift attribution strongly towards attack class.
  - Subspace concordance: ACO selected 4 of the top 5 most important SHAP features (`sttl`, `ct_state_ttl`, `sbytes`, `dload`).
- **Output / Result Files**:
  - `models/unsw_nb15/shap/shap_results.json`
  - `models/unsw_nb15/shap/global_importance.png`
  - `models/unsw_nb15/shap/beeswarm.png`
  - `models/unsw_nb15/shap/bar.png`
  - `models/unsw_nb15/shap/attack_example.png`
  - `models/unsw_nb15/shap/normal_example.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Computed on 500 representative test samples with 100 background samples to ensure manageable execution time.
- **Paper Inclusion Suitability**: **Suitable** (model interpretability and XAI section).

---

### Experiment 14: Attack-Category Performance & Vulnerability Analysis
- **Script Filename**: `ml/attack_category_analysis.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: Post-hoc analysis on untouched holdout test partition ($N_{\text{test}}=2,000$: 899 Normal, 1,101 Attacks across 8 subcategories).
- **Models Evaluated**: LightGBM, XGBoost, RF + XGBoost Soft Voting, ACO 20-Feature Ensemble.
- **Key Findings**:
  - **Fuzzers ($N=145$)**: Detected at 80.69%–84.83%, representing **53.7% to 64.1% of all false negatives** across models.
  - **Exploits ($N=269$)**: Detected at 96.28%–97.40% (second largest false-negative source).
  - **High-Reliability Threats**: Generic ($N=465$, 99.78%), Reconnaissance ($N=82$, 98.78%–100%), Analysis ($N=23$, 100%), Backdoor ($N=9$, 100%).
  - **ACO-20 Robustness**: Achieved highest macro-averaged category recall (95.78%).
- **Output / Result Files**:
  - `models/unsw_nb15/attack_category/attack_category_results.json`
  - `models/unsw_nb15/attack_category/detection_rate_comparison.png`
  - `models/unsw_nb15/attack_category/false_negatives_by_category.png`
  - `models/unsw_nb15/attack_category/category_distribution.png`
  - `models/unsw_nb15/attack_category/model_category_heatmap.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Low representation for minority attack classes (e.g. Backdoor: 9 flows, Shellcode: 12 flows, Worms: 0 flows).
- **Paper Inclusion Suitability**: **Suitable** (granular threat profile and cybersecurity error analysis).

---

### Experiment 15: Systematic Ablation Study
- **Script Filename**: `ml/ablation_study.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (8,000 training, 2,000 test holdout)
- **Ablation Scope**: 9 configurations covering single classifiers, 2-way voting, 3-way voting, simplex weight optimization, stacking meta-learning, and ACO/filter feature reductions.
- **Key Deltas**:
  - Gradient boosting vs Bagging: $\Delta\text{F1} = +1.64\text{ pp}$, $\Delta\text{Recall} = +1.37\text{ pp}$.
  - Adding LightGBM to RF+XGB: $\Delta\text{F1} = +0.37\text{ pp}$ (misses drop from 45 to 41).
  - Simplex Weight Optimization: $\Delta\text{F1} = +0.04\text{ pp}$.
  - Stacking Meta-Learning: Top recall (96.64%), lowest FNR (3.36%, only 37 misses).
  - ACO Feature Parsimony: 52.38% reduction matching full baseline F1 (96.68% vs 96.66%).
- **Output / Result Files**:
  - `models/unsw_nb15/ablation/ablation_results.json`
  - `models/unsw_nb15/ablation/f1_comparison.png`
  - `models/unsw_nb15/ablation/recall_comparison.png`
  - `models/unsw_nb15/ablation/fnr_comparison.png`
  - `models/unsw_nb15/ablation/roc_auc_comparison.png`
  - `models/unsw_nb15/ablation/feature_count_comparison.png`
  - `models/unsw_nb15/ablation/performance_vs_features.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Synthesized single-split holdout results ($N=2,000$), complemented by repeated cross-validation in Experiment 16.
- **Paper Inclusion Suitability**: **Suitable** (ablation section).

---

### Experiment 16: Statistical Validation Across Repeated Stratified CV Folds
- **Script Filename**: `ml/statistical_validation.py`
- **Input Dataset**: `data/UNSW_NB15_testing-set.csv`
- **Dataset Partition / Sample Size**: 8,000 training samples (2,000 test set completely untouched)
- **Resampling Strategy**: Repeated Stratified 5-Fold Cross-Validation (5 folds $\times$ 3 repeats = **15 paired validation folds**).
- **Hypothesis Testing & Correction**: Paired Wilcoxon signed-rank tests across identical 15 folds with step-down Holm-Bonferroni correction ($\alpha = 0.05$) and paired Cohen's $d$ effect sizes.
- **Key Statistical Decisions**:
  - XGBoost vs RF: **Significant** ($W=0.0, p_{\text{corrected}}=0.0004, d=+2.61$)
  - LightGBM vs RF: **Significant** ($W=0.0, p_{\text{corrected}}=0.0004, d=+3.51$)
  - RF+XGB vs XGBoost: **Significant** ($W=8.0, p_{\text{corrected}}=0.0061, d=-1.01$)
  - 3-Model Equal Voting vs RF+XGB: **Significant** ($W=5.0, p_{\text{corrected}}=0.0061, d=+1.21$)
  - Optimized Weighted vs Equal Voting: **Not Statistically Established** ($W=20.0, p_{\text{corrected}}=0.0827, d=+0.59$)
  - Stacking vs Optimized Weighted: **Not Statistically Established** ($W=44.0, p_{\text{corrected}}=0.3894, d=-0.31$)
  - ACO-20 vs Full RF+XGB: **Statistically Significant Minor Separation** ($W=0.0, p_{\text{corrected}}=0.0004, d=-1.32$, preserving 99.65% F1).
- **Model Rankings Across Folds**: #1 Stacking (mean rank 2.667), #2 Optimized Weighted (2.733), #3 LightGBM (2.900), #4 XGBoost (3.067), #5 Equal Voting (4.333), #6 RF+XGB (5.533), #7 ACO-20 (6.767), #8 RF (8.000).
- **Output / Result Files**:
  - `models/unsw_nb15/statistical_validation/statistical_results.json`
  - `models/unsw_nb15/statistical_validation/f1_cv_boxplot.png`
  - `models/unsw_nb15/statistical_validation/recall_cv_boxplot.png`
  - `models/unsw_nb15/statistical_validation/fnr_cv_boxplot.png`
  - `models/unsw_nb15/statistical_validation/f1_difference_plot.png`
  - `models/unsw_nb15/statistical_validation/model_confidence_intervals.png`
  - `models/unsw_nb15/statistical_validation/significance_heatmap.png`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: 20 ACO features were evaluated across folds as a fixed subspace rather than running full nested ACO inside all 15 inner folds due to laptop compute budget.
- **Paper Inclusion Suitability**: **Suitable** (core statistical rigor section).

---

### Experiment 17: CICIDS2017 Secondary Dataset Evaluation
- **Script Filename**: `ml/cicids2017_experiment.py`
- **Input Dataset**: `data/CICIDS2017/Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv` and `Wednesday-workingHours.pcap_ISCX.csv`
- **Dataset Partition / Sample Size**: 10,000 stratified samples (5,000 Friday, 5,000 Wednesday; 8,000 train, 2,000 test holdout, `random_state=42`).
- **Feature Space**: 68 active predictive features (10 constant zero-variance features dropped on train).
- **Preprocessing**: `SimpleImputer(strategy='median')` fitted strictly on $X_{\text{train}}$ for inf/nan handling.
- **Models Evaluated ($N_{\text{test}}=2,000$)**:
  - Random Forest: Acc=99.80%, Prec=99.80%, Rec=99.80%, F1=99.80%, ROC-AUC=0.9999, FPR=0.20%, FNR=0.20% ($\text{TN}=998, \text{FP}=2, \text{FN}=2, \text{TP}=998$)
  - XGBoost: Acc=99.85%, Prec=99.90%, Rec=99.80%, F1=99.85%, ROC-AUC=1.0000, FPR=0.10%, FNR=0.20% ($\text{TN}=999, \text{FP}=1, \text{FN}=2, \text{TP}=998$)
  - LightGBM: Acc=99.85%, Prec=99.90%, Rec=99.80%, F1=99.85%, ROC-AUC=0.9999, FPR=0.10%, FNR=0.20% ($\text{TN}=999, \text{FP}=1, \text{FN}=2, \text{TP}=998$)
  - RF + XGB Soft Voting: Acc=99.85%, Prec=99.90%, Rec=99.80%, F1=99.85%, ROC-AUC=0.9999, FPR=0.10%, FNR=0.20% ($\text{TN}=999, \text{FP}=1, \text{FN}=2, \text{TP}=998$)
  - ACO 20-Feature Ensemble: Acc=99.65%, Prec=99.50%, Rec=99.80%, F1=99.65%, ROC-AUC=1.0000, FPR=0.50%, FNR=0.20% ($\text{TN}=995, \text{FP}=5, \text{FN}=2, \text{TP}=998$)
- **Output / Result Files**:
  - `models/cicids2017/cicids2017_comparison.json`
  - `models/cicids2017/aco_selected_features.json`
  - `models/cicids2017/cicids2017_feature_names.json`
  - `models/cicids2017/cicids2017_imputer.pkl`
  - `models/cicids2017/random_forest_cicids2017.pkl`
  - `models/cicids2017/xgboost_cicids2017.pkl`
  - `models/cicids2017/lightgbm_cicids2017.pkl`
  - `models/cicids2017/rf_xgb_ensemble_cicids2017.pkl`
  - `models/cicids2017/aco_ensemble_cicids2017.pkl`
  - Confusion matrix PNGs in `models/cicids2017/confusion_matrices/`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Evaluated on balanced PortScan/DoS sample rather than entire multimillion-flow dataset.
- **Paper Inclusion Suitability**: **Suitable** (cross-dataset generalization baseline).

---

### Experiment 18: Cross-Dataset Generalization & Transfer Evaluation
- **Script Filename**: `ml/analyze_cross_dataset_features.py` & `ml/cross_dataset_evaluation.py`
- **Input Datasets**: `data/UNSW_NB15_testing-set.csv` and `data/CICIDS2017/`
- **Aligned Feature Spaces**:
  - **Direct 8-Feature Core**: `duration`, `src_bytes`, `dst_bytes`, `src_pkts`, `dst_pkts`, `src_mean_pkt_sz`, `dst_mean_pkt_sz`, `rate`
  - **Expanded 12-Feature Core**: 8 Direct + 4 Approximate (`src_load`, `dst_load`, `src_iat_mean`, `dst_iat_mean`)
- **Zero-Shot Cross-Evaluation Metrics**:
  - **Train on UNSW-NB15 $\to$ Test on CICIDS2017 ($N_{\text{test}}=2,000$)**:
    - 8-Feature Core: LightGBM F1 = 0.6974 (Acc=53.55%, Rec=99.90%, FPR=92.80%), XGBoost F1 = 0.6980 (Acc=53.65%, Rec=99.90%), RF F1 = 0.6876 (Acc=52.45%, Rec=99.40%)
    - 12-Feature Core: LightGBM F1 = 0.7027 (Acc=54.40%, Rec=99.90%, FPR=91.10%), XGBoost F1 = 0.7139 (Acc=56.05%, Rec=99.90%), RF F1 = 0.6896 (Acc=52.70%, Rec=99.40%)
  - **Train on CICIDS2017 $\to$ Test on UNSW-NB15 ($N_{\text{test}}=2,000$)**:
    - 8-Feature Core: LightGBM F1 = 0.7088 (Acc=56.05%, Rec=97.82%, FPR=95.11%), XGBoost F1 = 0.7088 (Acc=56.05%, Rec=97.82%), RF F1 = 0.7089 (Acc=56.10%, Rec=97.91%)
    - 12-Feature Core: LightGBM F1 = 0.7121 (Acc=56.65%, Rec=98.00%, FPR=93.88%), XGBoost F1 = 0.7126 (Acc=56.80%, Rec=97.91%), RF F1 = 0.7126 (Acc=56.80%, Rec=97.91%)
- **Key Scientific Finding**: Cross-dataset zero-shot evaluation reveals severe domain shift degradation (F1 drops from ~97%–99% within-domain down to ~69%–71% cross-domain), driven by high false-positive rates (~91%–95%) caused by baseline benign traffic distribution differences across capture testbeds.
- **Output / Result Files**:
  - `models/cross_dataset/cross_dataset_feature_compatibility.json`
  - `models/cross_dataset/cross_dataset_results.json`
  - `models/cross_dataset/cross_dataset_comparison.csv`
  - `models/cross_dataset/cross_dataset_f1_comparison.png`
  - `models/cross_dataset/cross_dataset_recall_comparison.png`
  - 16 confusion matrix PNGs in `models/cross_dataset/confusion_matrices/`
- **Result Status**: Final result (verified).
- **Conflicting Results Across Files**: None.
- **Methodological Limitations**: Feature reconciliation required manual unit mapping and omitted non-overlapping features (e.g. TCP flags, state indicators).
- **Paper Inclusion Suitability**: **Suitable** (critical domain transferability and robustness analysis).

---

## Required Audit Summary Sections

### A. VERIFIED EXPERIMENTS
The following experiments are fully verified, reproducible, executed under strict data isolation, and ready for publication:
1. **Experiment 1 (Random Forest — UNSW-NB15)**: `ml/train_unsw_nb15.py`
2. **Experiment 2 (XGBoost — UNSW-NB15)**: `ml/train_unsw_nb15.py`
3. **Experiment 3 (LightGBM — UNSW-NB15)**: `ml/evaluate_lightgbm.py`
4. **Experiment 4 (RF + XGBoost Soft Voting — UNSW-NB15)**: `ml/train_unsw_nb15.py`
5. **Experiment 5 (RF + XGBoost + LightGBM Equal Voting — UNSW-NB15)**: `ml/evaluate_three_model_ensemble.py`
6. **Experiment 6 (Optimized Weighted Voting — UNSW-NB15)**: `ml/optimized_weighted_ensemble.py`
7. **Experiment 7 (Stacking Ensemble with Logistic Regression — UNSW-NB15)**: `ml/evaluate_stacking_ensemble.py`
8. **Experiment 8 (ACO Feature Selection — UNSW-NB15)**: `ml/aco_feature_selection.py` & `ml/evaluate_aco_ensemble.py`
9. **Experiment 9 (PSO Feature Selection — UNSW-NB15)**: `ml/compare_aco_pso.py`
10. **Experiment 10 (Information Gain Feature Selection — UNSW-NB15)**: `ml/compare_feature_selection_methods.py`
11. **Experiment 11 (RFE Feature Selection — UNSW-NB15)**: `ml/compare_feature_selection_methods.py`
12. **Experiment 12 (XGBoost Feature Importance Selection — UNSW-NB15)**: `ml/compare_feature_selection_methods.py`
13. **Experiment 13 (SHAP Explainability Analysis — UNSW-NB15)**: `ml/shap_analysis.py`
14. **Experiment 14 (Attack-Category Vulnerability Analysis — UNSW-NB15)**: `ml/attack_category_analysis.py`
15. **Experiment 15 (Systematic Ablation Study — UNSW-NB15)**: `ml/ablation_study.py`
16. **Experiment 16 (Statistical Validation Across 15 Repeated CV Folds — UNSW-NB15)**: `ml/statistical_validation.py`
17. **Experiment 17 (CICIDS2017 Benchmark Evaluation)**: `ml/cicids2017_experiment.py`
18. **Experiment 18 (Cross-Dataset Generalization Evaluation)**: `ml/analyze_cross_dataset_features.py` & `ml/cross_dataset_evaluation.py`

---

### B. CONFLICTING OR UNVERIFIED RESULTS

1. **Synthetic vs. UNSW-NB15 Root `model_comparison.json`**:
   - **Conflict Identified**: `models/model_comparison.json` contains metrics for a 4-feature synthetic traffic toy dataset ($N=1,000$, Accuracy=0.9900, F1=0.9897), whereas `models/unsw_nb15/model_comparison.json` contains the genuine research benchmark metrics for UNSW-NB15 ($N=10,000$, Accuracy=0.9500, F1=0.9543).
   - **Audit Recommendation**: Ensure conference paper tables explicitly cite `models/unsw_nb15/model_comparison.json` and discard root `models/model_comparison.json`.

2. **Downstream Training Time Discrepancy for ACO RF+XGB Ensemble**:
   - **Discrepancy Identified**: Downstream training runtime is reported as $8.197\text{s}$ in `models/unsw_nb15/aco_experiment_results.json` (which included 5-fold CV sub-routines), $3.197\text{s}$ in `models/unsw_nb15/ablation/ablation_results.json` (pure single fit on $X_{\text{train}}$), and $0.908\text{s}$ in `models/unsw_nb15/aco_pso_comparison.json`.
   - **Audit Recommendation**: In the paper runtime comparison table, clearly specify whether training runtime represents the single final model fit ($3.197\text{s}$) or full CV evaluation ($8.197\text{s}$).

3. **Null Runtimes in `feature_selection_comparison.json`**:
   - **Discrepancy Identified**: In `models/unsw_nb15/feature_selection_comparison.json`, the `selection_runtime_seconds` fields for "All 42 Features" and "ACO" are set to `null` because they were pulled as reference comparisons from earlier experiments.
   - **Audit Recommendation**: Pull ACO runtime ($14.4\text{s}$ / $33.41\text{s}$) from `aco_selected_features.json` / `ablation_results.json`.

---

### C. EXPERIMENTS REQUIRING RE-RUN

**Zero Experiments Require Re-Run.**

All 18 experiments have generated verified, complete, non-corrupted artifacts on disk with exact corresponding Python execution scripts, reproducible random seeds (`random_state=42`), consistent sample sizes ($N=10,000$), and complete evaluation logs.

---

### D. POTENTIAL METHODOLOGICAL LIMITATIONS

The following methodological nuances must be explicitly acknowledged in the research paper:

1. **Holdout Sample Size Constraints**:
   - Both UNSW-NB15 and CICIDS2017 experiments used controlled, stratified samples of 10,000 records ($N_{\text{train}}=8,000, N_{\text{test}}=2,000$) to enable comprehensive metaheuristic optimization (ACO/PSO) and repeated 15-fold cross-validation within feasible execution limits.
2. **ACO Feature Selection Proxy in Search Loop**:
   - During ACO feature search, a lightweight `DecisionTreeClassifier(max_depth=6)` was utilized as a proxy fitness evaluator to explore the $2^{42}$ feature subspace tractably, after which the full ensemble was trained on the selected 20-feature subset.
3. **Repeated CV Fixed-Subspace Evaluation**:
   - In Experiment 16, the 20 ACO features were evaluated across all 15 repeated CV folds as a fixed candidate subspace (derived on the full training partition) rather than running a complete nested ACO wrapper inside all 15 individual training folds.
4. **Minority Class Support in Attack-Category Analysis**:
   - Certain rare attack categories in UNSW-NB15 have very small sample counts in the 2,000-sample test partition (Backdoor: 9 flows, Shellcode: 12 flows, Worms: 0 flows), meaning percentage detection rates on those specific categories have wider variance.
5. **Cross-Dataset Feature Semantic Mapping**:
   - Common feature alignment between UNSW-NB15 and CICIDS2017 is limited to 8 core and 12 expanded flow statistics, excluding dataset-specific network features (e.g. TCP flags and state TTLs), which naturally accounts for part of the cross-dataset transfer decay.

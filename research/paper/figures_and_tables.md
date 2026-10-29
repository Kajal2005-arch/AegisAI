# Index of Figures and Tables for AegisAI Journal Paper

<!-- AUTHORITATIVE ARTIFACT MAPPING — DERIVED FROM MASTER_EXPERIMENT_MATRIX.MD -->

---

## 1. List of Tables

### Table 1: Comparative Taxonomy of Modern NIDS Benchmarks
- **Dataset**: UNSW-NB15 vs. CICIDS2017 vs. NSL-KDD.
- **Attributes**: Total flows, Feature count, Attack families, Capture year, Synthetic vs. Real-world injection.

### Table 2: Baseline Individual Classifiers on UNSW-NB15 and CICIDS2017
- **Source**: `models/unsw_nb15/model_comparison.json`, `models/unsw_nb15/lightgbm_results.json`, `models/cicids2017/cicids2017_comparison.json` [VERIFY FROM MASTER MATRIX]
- **Models**: Random Forest, XGBoost, LightGBM, Decision Tree, MLP, SVM.
- **Columns**: Accuracy, Precision, Recall, F1-Score, ROC-AUC, FPR, FNR, Fit Time, Latency (μs/sample).

### Table 3: Multi-Model Ensemble Benchmark on UNSW-NB15
- **Source**: `models/unsw_nb15/model_comparison.json`, `models/unsw_nb15/rf_xgb_lgbm_ensemble_results.json`, `models/unsw_nb15/optimized_ensemble_results.json`, `models/unsw_nb15/stacking_results.json` [VERIFY FROM MASTER MATRIX]
- **Architectures**: RF+XGB Soft Voting, 3-Model Equal Voting, Optimized Weighted Ensemble ($w=[0.12, 0.65, 0.23]$), Stacking Ensemble (LR Meta-Learner).
- **Columns**: Accuracy, Precision, Recall, F1-Score, ROC-AUC, FPR, FNR, Confusion Matrix [TN, FP, FN, TP], Missed Attacks.

### Table 4: Feature Selection Methods Comparison Matrix (Target: 20 Features)
- **Source**: `models/unsw_nb15/feature_selection_comparison.json`, `models/unsw_nb15/aco_pso_comparison.json`, `models/unsw_nb15/aco_experiment_results.json` [VERIFY FROM MASTER MATRIX]
- **Methods**: Full 42 Features, ACO (20 feat), PSO (21 feat), Information Gain (20 feat), RFE (20 feat), XGBoost Importance (20 feat).
- **Columns**: Selected Feature Count, Dimensionality Reduction %, Accuracy, Precision, Recall, F1-Score, ROC-AUC, FPR, FNR, Optimization Runtime (s).

### Table 5: Repeated 15-Fold Cross-Validation Summary ($Mean \pm Std$, 95% CI)
- **Source**: `models/unsw_nb15/statistical_validation/statistical_results.json` [VERIFY FROM MASTER MATRIX]
- **Models**: RF, XGBoost, LightGBM, RF+XGB Voting, Equal Voting, Optimized Weighted, Stacking, ACO 20-Feature Ensemble.
- **Columns**: F1 ($Mean \pm Std$), Recall ($Mean \pm Std$), ROC-AUC ($Mean \pm Std$), FPR ($Mean \pm Std$), FNR ($Mean \pm Std$), 95% Confidence Intervals, Rank.

### Table 6: Nested Unconstrained ACO Validation Across 5 Outer Folds
- **Source**: `models/unsw_nb15/nested_aco_validation/nested_aco_results.json`, `models/unsw_nb15/nested_aco_validation/nested_aco_summary.csv` [VERIFY FROM MASTER MATRIX]
- **Rows**: Outer Fold 1, Fold 2, Fold 3, Fold 4, Fold 5, Summary Mean, Summary Std Dev.
- **Columns**: Selected Feature Count ($K$), Train CV F1, Accuracy, Precision, Recall, F1-Score, ROC-AUC, FPR, FNR, Confusion Matrix [TN, FP, FN, TP].

### Table 7: Feature Selection Stability & Frequency Analysis (42 Features)
- **Source**: `models/unsw_nb15/nested_aco_validation/feature_stability.json` [VERIFY FROM MASTER MATRIX]
- **Categories**: Core Invariants (100%), High Stability (80%), Moderate Stability (60%), Contextual (40%), Low-Frequency (20%), Unselected (0%).

### Table 8: Granular Attack-Category Performance Breakdown on UNSW-NB15
- **Source**: `models/unsw_nb15/attack_category_analysis.json` [VERIFY FROM MASTER MATRIX]
- **Categories**: Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, Worms.
- **Columns**: Sample Count, True Positives, False Negatives, Category Recall %, Missed Attack Count.

### Table 9: Cross-Dataset Zero-Shot Generalization Benchmark (UNSW-NB15 ↔ CICIDS2017)
- **Source**: `models/cross_dataset/cross_dataset_results.json` [VERIFY FROM MASTER MATRIX]
- **Configurations**: UNSW $	o$ CICIDS (8 Core), UNSW $	o$ CICIDS (12 Extended), CICIDS $	o$ UNSW (8 Core), CICIDS $	o$ UNSW (12 Extended).
- **Columns**: Model, Accuracy, Precision, Recall, F1-Score, ROC-AUC, FPR, FNR, True Positives, Missed Attacks.

---

## 2. List of Figures

### Figure 1: AegisAI End-to-End System Architecture
- **Description**: Detailed block diagram illustrating network packet capture, Kafka event streaming, ML inference microservice, Spring Boot REST/WebSocket gateway, and the SOC frontend dashboard.
- **Source**: System architectural blueprint.

### Figure 2: Ant Colony Optimization (ACO) Feature Selection Workflow
- **Description**: Flowchart depicting pheromone matrix initialization, ANOVA F-statistic heuristic calculation, independent Bernoulli subset sampling by artificial ants, fast Decision Tree proxy fitness evaluation, pheromone evaporation, and elite reinforcement.
- **Source**: Algorithmic flowchart.

### Figure 3: Multi-Model Ensemble Architectures
- **Description**: Architectural diagrams comparing (a) Soft Probability Voting, (b) Simplex-Optimized Weighted Soft Voting, and (c) Stacking Ensemble with Level-1 Logistic Regression meta-learner.
- **Source**: Ensemble structural schematic.

### Figure 4: Nested Cross-Validation Protocol
- **Description**: Schematic diagram illustrating 5-fold outer cross-validation with inner 3-fold CV feature selection, showing strict fold isolation and untouched holdout test partition.
- **Source**: Validation workflow schematic.

### Figure 5: Repeated Cross-Validation Performance Distributions (15 Folds)
- **Description**: Boxplots showing distribution of F1-scores, Attack Recall, and False Negative Rates across 15 validation folds for all 8 evaluated model configurations.
- **Source**: `models/unsw_nb15/statistical_validation/f1_cv_boxplot.png`, `models/unsw_nb15/statistical_validation/recall_cv_boxplot.png`, `models/unsw_nb15/statistical_validation/fnr_cv_boxplot.png`

### Figure 6: Nested ACO F1 Distribution Across Outer Folds
- **Description**: High-resolution boxplot of validation F1-scores across the 5 outer folds with individual fold jitter points.
- **Source**: `models/unsw_nb15/nested_aco_validation/nested_aco_f1_distribution.png`

### Figure 7: Feature Selection Frequencies Across Outer Folds (42 Features)
- **Description**: Annotated horizontal bar chart displaying selection frequency percentage for all 42 UNSW-NB15 candidate features across the 5 outer folds.
- **Source**: `models/unsw_nb15/nested_aco_validation/nested_aco_feature_frequency.png`

### Figure 8: Pairwise Jaccard Similarity Heatmap Between Outer Fold Feature Subsets
- **Description**: $5 	imes 5$ annotated heatmap displaying pairwise Jaccard similarities between fold feature subsets (Mean: 32.41%).
- **Source**: `models/unsw_nb15/nested_aco_validation/nested_aco_feature_stability.png`

### Figure 9: Global and Local SHAP Attribution Visualizations
- **Description**: (a) Global summary beeswarm plot ranking top discriminative telemetry features; (b) Local waterfall plots explaining specific high-confidence attack and normal classifications.
- **Source**: `models/unsw_nb15/shap_summary.png`, `models/unsw_nb15/shap_waterfall.png`

### Figure 10: Cross-Dataset Zero-Shot Generalization Degradation
- **Description**: Comparative bar chart illustrating the dramatic F1-score drop during zero-shot transfer between UNSW-NB15 and CICIDS2017, demonstrating domain shift.
- **Source**: `models/cross_dataset/cross_dataset_f1_comparison.png`

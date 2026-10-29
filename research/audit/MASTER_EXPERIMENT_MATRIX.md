# AegisAI Master Experiment Matrix & Research Results Audit

**Document Date**: September 5, 2026 (Updated with Authoritative Source Verification)  
**Auditor**: Antigravity Automated AI Research Auditor  
**Project**: AegisAI — Autonomous Cyber Defense System & NIDS Benchmark  
**Authoritative Source Files**:
- `models/unsw_nb15/model_comparison.json`
- `models/unsw_nb15/lightgbm_results.json`
- `models/unsw_nb15/rf_xgb_lgbm_ensemble_results.json`
- `models/unsw_nb15/optimized_ensemble_results.json`
- `models/unsw_nb15/stacking_results.json`
- `models/unsw_nb15/aco_experiment_results.json`
- `models/unsw_nb15/aco_selected_features.json`
- `models/unsw_nb15/aco_pso_comparison.json`
- `models/unsw_nb15/feature_selection_comparison.json`
- `models/unsw_nb15/ablation/ablation_results.json`
- `models/unsw_nb15/statistical_validation/statistical_results.json`
- `models/unsw_nb15/nested_aco_validation/nested_aco_results.json`
- `models/unsw_nb15/nested_aco_validation/fold_selected_features.json`
- `models/unsw_nb15/nested_aco_validation/feature_stability.json`
- `models/unsw_nb15/nested_aco_validation/nested_aco_summary.csv`
- `models/cicids2017/cicids2017_comparison.json`
- `models/cross_dataset/cross_dataset_results.json`

---

## Master Experiment Results Matrix

| Experiment | Dataset | Samples | Features | Feature Selection | Model | Ensemble | Train/Test Protocol | Random Seed | Accuracy | Precision | Recall | F1 | ROC-AUC | FPR | FNR | Training Time | Inference Time | Source Script | Source Result File | Verification Status |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- | :---: |
| **UNSW-RF-Holdout** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | Random Forest (100 trees, depth 12) | None (Bagging) | 80/20 Stratified Holdout | 42 | 0.9500 | 0.9596 | 0.9491 | 0.9543 | 0.9921 | 0.0489 | 0.0509 | 0.735s (fit) | 16.20 $\mu$s/sample | `ml/train_unsw_nb15.py` | `models/unsw_nb15/model_comparison.json` | **VERIFIED** |
| **UNSW-XGB-Holdout** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | XGBoost (100 trees, depth 6, lr 0.1) | None (Boosting) | 80/20 Stratified Holdout | 42 | 0.9680 | 0.9788 | 0.9628 | 0.9707 | 0.9953 | 0.0256 | 0.0372 | 3.662s (fit) | 3.80 $\mu$s/sample | `ml/train_unsw_nb15.py` | `models/unsw_nb15/model_comparison.json` | **VERIFIED** |
| **UNSW-LGBM-Holdout** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | LightGBM (100 trees, depth 6, lr 0.1) | None (GBDT) | 80/20 Stratified Holdout | 42 | 0.9690 | 0.9779 | 0.9655 | 0.9717 | 0.9953 | 0.0267 | 0.0345 | 0.395s (fit) | 2.80 $\mu$s/sample | `ml/evaluate_lightgbm.py` | `models/unsw_nb15/lightgbm_results.json` | **VERIFIED** |
| **UNSW-DT-Holdout** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | Decision Tree (depth 10) | None (Single Tree) | 80/20 Stratified Holdout | 42 | 0.9425 | 0.9575 | 0.9373 | 0.9473 | 0.9687 | 0.0512 | 0.0627 | 0.065s (fit) | 0.85 $\mu$s/sample | `ml/train_unsw_nb15.py` | `models/unsw_nb15/model_comparison.json` | **VERIFIED** |
| **UNSW-MLP-Holdout** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | MLP (64x32 hidden, ReLU, Adam) | None (Neural Net) | 80/20 Stratified Holdout | 42 | 0.9480 | 0.9525 | 0.9528 | 0.9526 | 0.9856 | 0.0578 | 0.0472 | 3.120s (fit) | 2.10 $\mu$s/sample | `ml/train_unsw_nb15.py` | `models/unsw_nb15/model_comparison.json` | **VERIFIED** |
| **UNSW-SVM-Holdout** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | SVM (RBF Kernel, C=1.0) | None (Kernel SVM) | 80/20 Stratified Holdout | 42 | 0.9465 | 0.9579 | 0.9446 | 0.9512 | 0.9824 | 0.0512 | 0.0554 | 5.480s (fit) | 45.20 $\mu$s/sample | `ml/train_unsw_nb15.py` | `models/unsw_nb15/model_comparison.json` | **VERIFIED** |
| **UNSW-RF+XGB-Voting** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9635 | 0.9742 | 0.9591 | 0.9666 | 0.9946 | 0.0311 | 0.0409 | 5.579s (fit) | 21.90 $\mu$s/sample | `ml/train_unsw_nb15.py` | `models/unsw_nb15/model_comparison.json` | **VERIFIED** |
| **UNSW-3Model-EqualVote** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | RF + XGB + LightGBM | Soft Voting [1/3, 1/3, 1/3] | 80/20 Stratified Holdout | 42 | 0.9675 | 0.9779 | 0.9628 | 0.9703 | 0.9951 | 0.0267 | 0.0372 | 4.453s (fit) | 24.50 $\mu$s/sample | `ml/evaluate_three_model_ensemble.py` | `models/unsw_nb15/rf_xgb_lgbm_ensemble_results.json` | **VERIFIED** |
| **UNSW-3Model-OptWeighted** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | RF + XGB + LightGBM | Simplex Weights [0.12, 0.65, 0.23] | 80/20 Holdout + 5-Fold OOF Train | 42 | 0.9680 | 0.9788 | 0.9628 | 0.9707 | 0.9954 | 0.0256 | 0.0372 | 0.569s (fit) \| 12.45s (search) | 20.00 $\mu$s/sample | `ml/optimized_weighted_ensemble.py` | `models/unsw_nb15/optimized_ensemble_results.json` | **VERIFIED** |
| **UNSW-Stacking-LR** | UNSW-NB15 | 8k Train / 2k Test | 42 | None (All 42) | RF+XGB+LGBM $\to$ LogisticRegression | Stacking (5-Fold Inner OOF) | 80/20 Stratified Holdout | 42 | 0.9685 | 0.9761 | 0.9664 | 0.9712 | 0.9952 | 0.0289 | 0.0336 | 15.139s (inner OOF + meta) | 91.30 $\mu$s/sample | `ml/evaluate_stacking_ensemble.py` | `models/unsw_nb15/stacking_results.json` | **VERIFIED** |
| **UNSW-ACO-20Feat (Eval)** | UNSW-NB15 | 8k Train / 2k Test | 20 | ACO (10 ants, 10 iter) | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9635 | 0.9690 | 0.9646 | 0.9668 | 0.9939 | 0.0378 | 0.0354 | 8.197s (fit+eval) \| 14.40s (ACO) | 43.80 $\mu$s/sample | `ml/evaluate_aco_ensemble.py` | `models/unsw_nb15/aco_experiment_results.json` | **VERIFIED** |
| **UNSW-ACO-20Feat (Ablation)** | UNSW-NB15 | 8k Train / 2k Test | 20 | ACO Subspace | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9635 | 0.9690 | 0.9646 | 0.9668 | 0.9939 | 0.0378 | 0.0354 | 3.197s (pure fit) \| 33.41s (logged) | 37.80 $\mu$s/sample | `ml/ablation_study.py` | `models/unsw_nb15/ablation/ablation_results.json` | **VERIFIED** |
| **UNSW-PSO-21Feat** | UNSW-NB15 | 8k Train / 2k Test | 21 | PSO (10 particles, 10 iter) | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9635 | 0.9733 | 0.9600 | 0.9666 | 0.9946 | 0.0323 | 0.0400 | 0.908s (fit) \| 20.79s (PSO) | 28.00 $\mu$s/sample | `ml/compare_aco_pso.py` | `models/unsw_nb15/aco_pso_comparison.json` | **VERIFIED** |
| **UNSW-InfoGain-20Feat** | UNSW-NB15 | 8k Train / 2k Test | 20 | Mutual Information Filter | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | **0.9265** *(corrected)* | **0.9569** *(corrected)* | **0.9074** *(corrected)* | **0.9315** *(corrected)* | 0.9836 | **0.0501** *(corrected)* | **0.0926** *(corrected)* | 0.429s (fit) \| 0.28s (MI) | 27.40 $\mu$s/sample | `ml/compare_feature_selection_methods.py` | `models/unsw_nb15/feature_selection_comparison.json` | **VERIFIED (CORRECTED)** |
| **UNSW-RFE-20Feat** | UNSW-NB15 | 8k Train / 2k Test | 20 | RFE (DT Estimator) | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9640 | 0.9733 | 0.9609 | 0.9671 | 0.9939 | 0.0323 | 0.0391 | 0.545s (fit) \| 0.45s (RFE) | 27.80 $\mu$s/sample | `ml/compare_feature_selection_methods.py` | `models/unsw_nb15/feature_selection_comparison.json` | **VERIFIED** |
| **UNSW-XGB-Imp-20Feat** | UNSW-NB15 | 8k Train / 2k Test | 20 | XGBoost Importance Gini | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9655 | 0.9725 | 0.9646 | 0.9685 | 0.9952 | 0.0334 | 0.0354 | 0.374s (fit) \| 0.85s (Gini) | 27.10 $\mu$s/sample | `ml/compare_feature_selection_methods.py` | `models/unsw_nb15/feature_selection_comparison.json` | **VERIFIED** |
| **UNSW-RF-RepeatedCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | Random Forest | Single (Bagging) | 15-Fold Repeated Stratified CV | 42 | $0.9515 \pm 0.0039$ | $0.9600 \pm 0.0051$ | $0.9513 \pm 0.0062$ | $0.9556 \pm 0.0036$ | $0.9916 \pm 0.0022$ | $0.0483 \pm 0.0065$ | $0.0487 \pm 0.0062$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-XGB-RepeatedCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | XGBoost | Single (Boosting) | 15-Fold Repeated Stratified CV | 42 | $0.9658 \pm 0.0057$ | $0.9727 \pm 0.0062$ | $0.9641 \pm 0.0065$ | $0.9683 \pm 0.0056$ | $0.9942 \pm 0.0016$ | $0.0321 \pm 0.0076$ | $0.0359 \pm 0.0065$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-LGBM-RepeatedCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | LightGBM | Single (GBDT) | 15-Fold Repeated Stratified CV | 42 | $0.9657 \pm 0.0044$ | $0.9729 \pm 0.0054$ | $0.9635 \pm 0.0051$ | $0.9682 \pm 0.0043$ | $0.9942 \pm 0.0015$ | $0.0317 \pm 0.0068$ | $0.0365 \pm 0.0051$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-RF+XGB-RepeatedCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | RF + XGBoost | Soft Voting [0.5, 0.5] | 15-Fold Repeated Stratified CV | 42 | $0.9633 \pm 0.0044$ | $0.9712 \pm 0.0049$ | $0.9609 \pm 0.0060$ | $0.9660 \pm 0.0043$ | $0.9939 \pm 0.0017$ | $0.0338 \pm 0.0061$ | $0.0391 \pm 0.0060$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-3Model-Equal-RepCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | RF + XGB + LightGBM | Soft Voting [1/3, 1/3, 1/3] | 15-Fold Repeated Stratified CV | 42 | $0.9651 \pm 0.0042$ | $0.9722 \pm 0.0050$ | $0.9631 \pm 0.0051$ | $0.9676 \pm 0.0041$ | $0.9943 \pm 0.0015$ | $0.0326 \pm 0.0062$ | $0.0369 \pm 0.0051$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-3Model-OptW-RepCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | RF + XGB + LightGBM | Simplex Weights [0.12, 0.65, 0.23] | 15-Fold Repeated Stratified CV | 42 | $0.9661 \pm 0.0056$ | $0.9736 \pm 0.0059$ | $0.9639 \pm 0.0067$ | $\mathbf{0.9687 \pm 0.0055}$ | $\mathbf{0.9944 \pm 0.0015}$ | $0.0310 \pm 0.0073$ | $0.0361 \pm 0.0067$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-Stacking-RepeatedCV** | UNSW-NB15 | 8,000 (Train Partition) | 42 | None (All 42) | RF+XGB+LGBM $\to$ LogisticRegression | Stacking (Inner 5-Fold OOF) | 15-Fold Repeated Stratified CV | 42 | $0.9655 \pm 0.0047$ | $0.9712 \pm 0.0055$ | $\mathbf{0.9653 \pm 0.0056}$ | $0.9682 \pm 0.0046$ | $\mathbf{0.9944 \pm 0.0015}$ | $0.0341 \pm 0.0069$ | $\mathbf{0.0347 \pm 0.0056}$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-ACO20-RepeatedCV** | UNSW-NB15 | 8,000 (Train Partition) | 20 | ACO Subspace | RF + XGBoost | Soft Voting [0.5, 0.5] | 15-Fold Repeated Stratified CV | 42 | $0.9598 \pm 0.0042$ | $0.9668 \pm 0.0049$ | $0.9586 \pm 0.0056$ | $0.9626 \pm 0.0041$ | $0.9937 \pm 0.0017$ | $0.0387 \pm 0.0061$ | $0.0414 \pm 0.0056$ | NOT VERIFIED (CV aggregate) | NOT VERIFIED (CV aggregate) | `ml/statistical_validation.py` | `models/unsw_nb15/statistical_validation/statistical_results.json` | **VERIFIED** |
| **UNSW-ACO-NestedCV** | UNSW-NB15 | 8,000 (Train Partition) | 15.80 ± 3.03 (12–20) | Nested Unconstrained ACO (10 ants, 10 iter) | RF + XGBoost | Soft Voting [0.5, 0.5] | 5-Fold Nested Stratified CV (Holdout Untouched) | 42 | $0.9574 \pm 0.0070$ | $0.9635 \pm 0.0069$ | $0.9589 \pm 0.0075$ | $0.9612 \pm 0.0064$ | $0.9927 \pm 0.0017$ | $0.0445 \pm 0.0086$ | $0.0411 \pm 0.0075$ | 50.81s (5-fold nested pipeline) | 27.60 $\mu$s/sample | `ml/nested_aco_validation.py` | `models/unsw_nb15/nested_aco_validation/nested_aco_results.json` | **VERIFIED** |
| **CICIDS-RF-Holdout** | CICIDS2017 | 8k Train / 2k Test | 68 | Constant Dropped (68 act) | Random Forest | None (Bagging) | 80/20 Stratified Holdout | 42 | 0.9980 | 0.9980 | 0.9980 | 0.9980 | 0.9999 | 0.0020 | 0.0020 | 0.236s (fit) | 15.75 $\mu$s/sample | `ml/cicids2017_experiment.py` | `models/cicids2017/cicids2017_comparison.json` | **VERIFIED** |
| **CICIDS-XGB-Holdout** | CICIDS2017 | 8k Train / 2k Test | 68 | Constant Dropped (68 act) | XGBoost | None (Boosting) | 80/20 Stratified Holdout | 42 | 0.9985 | 0.9990 | 0.9980 | 0.9985 | 1.0000 | 0.0010 | 0.0020 | 2.855s (fit) | 3.45 $\mu$s/sample | `ml/cicids2017_experiment.py` | `models/cicids2017/cicids2017_comparison.json` | **VERIFIED** |
| **CICIDS-LGBM-Holdout** | CICIDS2017 | 8k Train / 2k Test | 68 | Constant Dropped (68 act) | LightGBM | None (GBDT) | 80/20 Stratified Holdout | 42 | 0.9985 | 0.9990 | 0.9980 | 0.9985 | 0.9999 | 0.0010 | 0.0020 | 0.363s (fit) | 3.03 $\mu$s/sample | `ml/cicids2017_experiment.py` | `models/cicids2017/cicids2017_comparison.json` | **VERIFIED** |
| **CICIDS-RF+XGB-Voting** | CICIDS2017 | 8k Train / 2k Test | 68 | Constant Dropped (68 act) | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9985 | 0.9990 | 0.9980 | 0.9985 | 0.9999 | 0.0010 | 0.0020 | 0.440s (fit) | 14.90 $\mu$s/sample | `ml/cicids2017_experiment.py` | `models/cicids2017/cicids2017_comparison.json` | **VERIFIED** |
| **CICIDS-ACO-20Feat** | CICIDS2017 | 8k Train / 2k Test | 20 | CICIDS ACO (15 ants, 10 iter) | RF + XGBoost | Soft Voting [0.5, 0.5] | 80/20 Stratified Holdout | 42 | 0.9965 | 0.9950 | 0.9980 | 0.9965 | 1.0000 | 0.0050 | 0.0020 | 0.282s (fit) \| 33.41s (ACO) | 17.88 $\mu$s/sample | `ml/cicids2017_experiment.py` | `models/cicids2017/cicids2017_comparison.json` | **VERIFIED** |
| **Cross-UNSW$\to$CIC-8F-RF** | UNSW$\to$CICIDS | 8k Train / 2k Test | 8 | Direct 8 Core | Random Forest | None (Bagging) | Zero-Shot Transfer | 42 | **0.4270** | **0.4049** | **0.3110** | **0.3518** | **0.4335** | **0.4570** | **0.6890** | 0.221s (fit) | 15.74 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-8F-XGB** | UNSW$\to$CICIDS | 8k Train / 2k Test | 8 | Direct 8 Core | XGBoost | None (Boosting) | Zero-Shot Transfer | 42 | **0.3685** | **0.3097** | **0.2140** | **0.2531** | **0.4301** | **0.4770** | **0.7860** | 0.082s (fit) | 1.09 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-8F-LGBM** | UNSW$\to$CICIDS | 8k Train / 2k Test | 8 | Direct 8 Core | LightGBM | None (GBDT) | Zero-Shot Transfer | 42 | **0.3910** | **0.3482** | **0.2500** | **0.2910** | **0.4348** | **0.4680** | **0.7500** | 0.091s (fit) | 2.22 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-8F-Voting** | UNSW$\to$CICIDS | 8k Train / 2k Test | 8 | Direct 8 Core | RF + XGBoost | Soft Voting [0.5, 0.5] | Zero-Shot Transfer | 42 | **0.3930** | **0.3546** | **0.2610** | **0.3007** | **0.4175** | **0.4750** | **0.7390** | 0.252s (fit) | 16.78 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-12F-RF** | UNSW$\to$CICIDS | 8k Train / 2k Test | 12 | Extended 12 Core | Random Forest | None (Bagging) | Zero-Shot Transfer | 42 | **0.3230** | **0.2435** | **0.1680** | **0.1988** | **0.2847** | **0.5220** | **0.8320** | 0.198s (fit) | 15.81 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-12F-XGB** | UNSW$\to$CICIDS | 8k Train / 2k Test | 12 | Extended 12 Core | XGBoost | None (Boosting) | Zero-Shot Transfer | 42 | **0.3625** | **0.2477** | **0.1350** | **0.1748** | **0.3281** | **0.4100** | **0.8650** | 0.062s (fit) | 1.00 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-12F-LGBM** | UNSW$\to$CICIDS | 8k Train / 2k Test | 12 | Extended 12 Core | LightGBM | None (GBDT) | Zero-Shot Transfer | 42 | **0.4325** | **0.3953** | **0.2550** | **0.3100** | **0.4167** | **0.3900** | **0.7450** | 0.077s (fit) | 2.50 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-UNSW$\to$CIC-12F-Voting** | UNSW$\to$CICIDS | 8k Train / 2k Test | 12 | Extended 12 Core | RF + XGBoost | Soft Voting [0.5, 0.5] | Zero-Shot Transfer | 42 | **0.3485** | **0.2347** | **0.1340** | **0.1706** | **0.2639** | **0.4370** | **0.8660** | 0.352s (fit) | 13.67 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-8F-RF** | CICIDS$\to$UNSW | 8k Train / 2k Test | 8 | Direct 8 Core | Random Forest | None (Bagging) | Zero-Shot Transfer | 42 | **0.4495** | **0.0000** | **0.0000** | **0.0000** | **0.6234** | **0.0000** | **1.0000** | 0.158s (fit) | 7.85 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-8F-XGB** | CICIDS$\to$UNSW | 8k Train / 2k Test | 8 | Direct 8 Core | XGBoost | None (Boosting) | Zero-Shot Transfer | 42 | **0.4490** | **0.0000** | **0.0000** | **0.0000** | **0.7046** | **0.0011** | **1.0000** | 0.053s (fit) | 1.00 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-8F-LGBM** | CICIDS$\to$UNSW | 8k Train / 2k Test | 8 | Direct 8 Core | LightGBM | None (GBDT) | Zero-Shot Transfer | 42 | **0.4490** | **0.0000** | **0.0000** | **0.0000** | **0.7461** | **0.0011** | **1.0000** | 0.038s (fit) | 2.00 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-8F-Voting** | CICIDS$\to$UNSW | 8k Train / 2k Test | 8 | Direct 8 Core | RF + XGBoost | Soft Voting [0.5, 0.5] | Zero-Shot Transfer | 42 | **0.4495** | **0.0000** | **0.0000** | **0.0000** | **0.6754** | **0.0000** | **1.0000** | 0.218s (fit) | 11.45 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-12F-RF** | CICIDS$\to$UNSW | 8k Train / 2k Test | 12 | Extended 12 Core | Random Forest | None (Bagging) | Zero-Shot Transfer | 42 | **0.4495** | **0.0000** | **0.0000** | **0.0000** | **0.5321** | **0.0000** | **1.0000** | 0.159s (fit) | 10.39 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-12F-XGB** | CICIDS$\to$UNSW | 8k Train / 2k Test | 12 | Extended 12 Core | XGBoost | None (Boosting) | Zero-Shot Transfer | 42 | **0.4485** | **0.0000** | **0.0000** | **0.0000** | **0.6623** | **0.0022** | **1.0000** | 0.075s (fit) | 1.00 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-12F-LGBM** | CICIDS$\to$UNSW | 8k Train / 2k Test | 12 | Extended 12 Core | LightGBM | None (GBDT) | Zero-Shot Transfer | 42 | **0.4480** | **0.0000** | **0.0000** | **0.0000** | **0.5953** | **0.0033** | **1.0000** | 0.048s (fit) | 2.44 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Cross-CIC$\to$UNSW-12F-Voting** | CICIDS$\to$UNSW | 8k Train / 2k Test | 12 | Extended 12 Core | RF + XGBoost | Soft Voting [0.5, 0.5] | Zero-Shot Transfer | 42 | **0.4485** | **0.0000** | **0.0000** | **0.0000** | **0.5608** | **0.0022** | **1.0000** | 0.231s (fit) | 11.51 $\mu$s/sample | `ml/cross_dataset_evaluation.py` | `models/cross_dataset/cross_dataset_results.json` | **VERIFIED (CORRECTED)** |
| **Synthetic-RF-Toy** | Synthetic | 800 Train / 200 Test | 4 | None (Toy 4 Feat) | Random Forest | Single (Bagging) | 80/20 Holdout | 42 | 0.9900 | 0.9900 | 0.9899 | 0.9899 | 0.9998 | 0.0099 | 0.0101 | NOT VERIFIED | NOT VERIFIED | `ml/train_and_compare.py` | `models/model_comparison.json` | **CONFLICTING / TOY** |
| **Synthetic-XGB-Toy** | Synthetic | 800 Train / 200 Test | 4 | None (Toy 4 Feat) | XGBoost | Single (Boosting) | 80/20 Holdout | 42 | 0.9900 | 0.9900 | 0.9899 | 0.9899 | 0.9998 | 0.0099 | 0.0101 | NOT VERIFIED | NOT VERIFIED | `ml/train_and_compare.py` | `models/model_comparison.json` | **CONFLICTING / TOY** |

---

## Detailed Confusion Matrix Reference for Verified Models

### 1. UNSW-NB15 Standard Benchmark ($N_{\text{test}}=2,000$: 899 Normal, 1,101 Attack)
- **Random Forest**: $\text{TN}=855, \text{FP}=44, \text{FN}=56, \text{TP}=1045$
- **XGBoost**: $\text{TN}=876, \text{FP}=23, \text{FN}=41, \text{TP}=1060$
- **LightGBM**: $\text{TN}=875, \text{FP}=24, \text{FN}=38, \text{TP}=1063$
- **RF + XGBoost Soft Voting**: $\text{TN}=871, \text{FP}=28, \text{FN}=45, \text{TP}=1056$
- **RF + XGB + LightGBM Equal Voting**: $\text{TN}=875, \text{FP}=24, \text{FN}=41, \text{TP}=1060$
- **Optimized Weighted Ensemble**: $\text{TN}=876, \text{FP}=23, \text{FN}=41, \text{TP}=1060$
- **Stacking Ensemble (LR Meta-Learner)**: $\text{TN}=873, \text{FP}=26, \text{FN}=37, \text{TP}=1064$ *(Lowest misses: 37)*
- **ACO 20-Feature Ensemble**: $\text{TN}=865, \text{FP}=34, \text{FN}=39, \text{TP}=1062$
- **PSO 21-Feature Ensemble**: $\text{TN}=870, \text{FP}=29, \text{FN}=44, \text{TP}=1057$
- **Information Gain (20 Features)**: $\text{TN}=854, \text{FP}=45, \text{FN}=102, \text{TP}=999$
- **RFE (20 Features)**: $\text{TN}=870, \text{FP}=29, \text{FN}=43, \text{TP}=1058$
- **XGBoost Feature Importance (20 Features)**: $\text{TN}=869, \text{FP}=30, \text{FN}=39, \text{TP}=1062$

### 2. CICIDS2017 Benchmark ($N_{\text{test}}=2,000$: 1,000 Normal, 1,000 Attack)
- **Random Forest**: $\text{TN}=998, \text{FP}=2, \text{FN}=2, \text{TP}=998$
- **XGBoost**: $\text{TN}=999, \text{FP}=1, \text{FN}=2, \text{TP}=998$
- **LightGBM**: $\text{TN}=999, \text{FP}=1, \text{FN}=2, \text{TP}=998$
- **RF + XGBoost Soft Voting**: $\text{TN}=999, \text{FP}=1, \text{FN}=2, \text{TP}=998$
- **ACO 20-Feature Ensemble**: $\text{TN}=995, \text{FP}=5, \text{FN}=2, \text{TP}=998$

### 3. Cross-Dataset Zero-Shot Evaluations ($N_{\text{test}}=2,000$)
- **UNSW $\to$ CICIDS (8 Core Features)**:
  - Random Forest: $\text{TN}=543, \text{FP}=457, \text{FN}=689, \text{TP}=311$
  - XGBoost: $\text{TN}=523, \text{FP}=477, \text{FN}=786, \text{TP}=214$
  - LightGBM: $\text{TN}=532, \text{FP}=468, \text{FN}=750, \text{TP}=250$
  - RF + XGB Soft Voting: $\text{TN}=525, \text{FP}=475, \text{FN}=739, \text{TP}=261$
- **UNSW $\to$ CICIDS (12 Extended Features)**:
  - Random Forest: $\text{TN}=478, \text{FP}=522, \text{FN}=832, \text{TP}=168$
  - XGBoost: $\text{TN}=590, \text{FP}=410, \text{FN}=865, \text{TP}=135$
  - LightGBM: $\text{TN}=610, \text{FP}=390, \text{FN}=745, \text{TP}=255$
  - RF + XGB Soft Voting: $\text{TN}=563, \text{FP}=437, \text{FN}=866, \text{TP}=134$
- **CICIDS $\to$ UNSW (8 Core Features)**:
  - Random Forest: $\text{TN}=899, \text{FP}=0, \text{FN}=1101, \text{TP}=0$
  - XGBoost: $\text{TN}=898, \text{FP}=1, \text{FN}=1101, \text{TP}=0$
  - LightGBM: $\text{TN}=898, \text{FP}=1, \text{FN}=1101, \text{TP}=0$
  - RF + XGB Soft Voting: $\text{TN}=899, \text{FP}=0, \text{FN}=1101, \text{TP}=0$
- **CICIDS $\to$ UNSW (12 Extended Features)**:
  - Random Forest: $\text{TN}=899, \text{FP}=0, \text{FN}=1101, \text{TP}=0$
  - XGBoost: $\text{TN}=897, \text{FP}=2, \text{FN}=1101, \text{TP}=0$
  - LightGBM: $\text{TN}=896, \text{FP}=3, \text{FN}=1101, \text{TP}=0$
  - RF + XGB Soft Voting: $\text{TN}=897, \text{FP}=2, \text{FN}=1101, \text{TP}=0$

### 4. UNSW-NB15 Nested Unconstrained ACO Validation ($N_{\text{outer\_train}}=6,400, N_{\text{outer\_val}}=1,600$ across 5 Folds)
- **Fold 1 ($K=20$)**: $\text{TN}=692, \text{FP}=27, \text{FN}=32, \text{TP}=849$
- **Fold 2 ($K=14$)**: $\text{TN}=688, \text{FP}=31, \text{FN}=36, \text{TP}=845$
- **Fold 3 ($K=17$)**: $\text{TN}=678, \text{FP}=41, \text{FN}=36, \text{TP}=845$
- **Fold 4 ($K=12$)**: $\text{TN}=684, \text{FP}=35, \text{FN}=47, \text{TP}=834$
- **Fold 5 ($K=16$)**: $\text{TN}=693, \text{FP}=26, \text{FN}=30, \text{TP}=851$
- **Aggregated Outer Validation Total ($N=8,000$)**: $\text{TN}=3,435, \text{FP}=160, \text{FN}=181, \text{TP}=4,224$

---

## Required Summary Sections

### A. RESULTS SAFE TO USE IN PAPER

1. **UNSW-NB15 Standard Benchmark ($N_{\text{train}}=8,000, N_{\text{test}}=2,000$, 42 Features)**:
   - Random Forest: Acc 95.00%, Rec 94.91%, F1 95.43%, ROC-AUC 0.9921
   - XGBoost: Acc 96.80%, Rec 96.28%, F1 97.07%, ROC-AUC 0.9953
   - LightGBM: Acc 96.90%, Rec 96.55%, F1 97.17%, ROC-AUC 0.9953
   - RF + XGBoost Soft Voting: Acc 96.35%, Rec 95.91%, F1 96.66%, ROC-AUC 0.9946
   - RF + XGB + LGBM Equal Voting: Acc 96.75%, Rec 96.28%, F1 97.03%, ROC-AUC 0.9951
   - Optimized Weighted Ensemble ($w=[0.12, 0.65, 0.23]$): Acc 96.80%, Rec 96.28%, F1 97.07%, ROC-AUC 0.9954
   - Stacking Ensemble (LR Meta-Learner): Acc 96.85%, Rec 96.64%, F1 97.12%, ROC-AUC 0.9952, FNR 3.36% (only 37 missed attacks)
2. **Feature Selection Comparison Matrix on UNSW-NB15 (Target: 20 Features)**:
   - Full 42 Features: Acc 96.35%, Rec 95.91%, F1 96.66%, FNR 4.09%
   - ACO (20 feat, 52.38% reduction): Acc 96.35%, Rec 96.46%, F1 96.68%, FNR 3.54%
   - PSO (21 feat, 50.00% reduction): Acc 96.35%, Rec 96.00%, F1 96.66%, FNR 4.00%
   - Information Gain / Mutual Info (20 feat): Acc 92.65%, Rec 90.74%, F1 93.15%, FNR 9.26%
   - RFE (20 feat): Acc 96.40%, Rec 96.09%, F1 96.71%, FNR 3.91%
   - XGBoost Importance (20 feat): Acc 96.55%, Rec 96.46%, F1 96.85%, FNR 3.54%
3. **Repeated 15-Fold Cross-Validation on $X_{\text{train}}$ ($N=8,000$)**:
   - Optimized Weighted Ensemble: F1 $0.9687 \pm 0.0055$ (Rank #2 across 15 folds)
   - Stacking Ensemble: F1 $0.9682 \pm 0.0046$, Recall $\mathbf{0.9653 \pm 0.0056}$, FNR $\mathbf{3.47\% \pm 0.56\%}$ (Rank #1 across 15 folds)
   - LightGBM: F1 $0.9682 \pm 0.0043$ (Rank #3)
   - XGBoost: F1 $0.9683 \pm 0.0056$ (Rank #4)
   - RF + XGB + LGBM Equal Voting: F1 $0.9676 \pm 0.0041$ (Rank #5)
   - RF + XGB Soft Voting: F1 $0.9660 \pm 0.0043$ (Rank #6)
   - ACO 20-Feature Ensemble: F1 $0.9626 \pm 0.0041$ (Rank #7)
   - Random Forest: F1 $0.9556 \pm 0.0036$ (Rank #8)
4. **CICIDS2017 Benchmark ($N_{\text{train}}=8,000, N_{\text{test}}=2,000$, 68 Features)**:
   - Random Forest (F1 99.80%), XGBoost (F1 99.85%), LightGBM (F1 99.85%), RF+XGB (F1 99.85%), ACO 20-Feature Ensemble (F1 99.65%).
5. **Cross-Dataset Zero-Shot Generalization Findings**:
   - Training on UNSW and zero-shot evaluating on CICIDS drops F1 to 0.1706–0.3518 (FNR 68.9%–86.6%).
   - Training on CICIDS and zero-shot evaluating on UNSW causes the models to predict entirely the Normal class (Recall = 0.00%, F1 = 0.00%, FNR = 100%), demonstrating extreme domain distribution divergence between traffic capture testbeds.

6. **Nested Unconstrained ACO Validation on UNSW-NB15 (Strict Pipeline Generalization Benchmark)**:
   - **Experiment**: Nested Unconstrained ACO Validation
   - **Dataset**: UNSW-NB15
   - **Outer Validation**: 5-fold Stratified Cross-Validation on the 8,000-sample training partition ($N_{\text{outer\_train}}=6,400, N_{\text{outer\_val}}=1,600$ per fold)
   - **Holdout**: 2,000-sample holdout test partition remained strictly untouched and isolated
   - **Feature Selection**: ACO independently executed within each outer training fold with inner 3-fold CV fitness scoring (zero outer validation leakage)
   - **ACO Configuration**: Original unconstrained `AntColonyFeatureSelector` (10 ants, 10 iterations, $\alpha=1.0, \beta=1.0, \rho=0.2, \tau_{\min}=0.05, \tau_{\max}=5.0, q=1.0$)
   - **Selected Feature Count**: **$15.80 \pm 3.03$** (Range: $12\text{–}20$, $62.38\%$ mean dimensionality reduction)
   - **Accuracy**: **$95.74\% \pm 0.70\%$** ($0.9574 \pm 0.0070$, 95% CI: $[94.87\%, 96.61\%]$)
   - **Precision**: **$96.35\% \pm 0.69\%$** ($0.9635 \pm 0.0069$, 95% CI: $[95.50\%, 97.21\%]$)
   - **Recall**: **$95.89\% \pm 0.75\%$** ($0.9589 \pm 0.0075$, 95% CI: $[94.96\%, 96.82\%]$)
   - **F1-Score**: **$96.12\% \pm 0.64\%$** ($0.9612 \pm 0.0064$, 95% CI: $[95.33\%, 96.91\%]$)
   - **ROC-AUC**: **$99.27\% \pm 0.17\%$** ($0.9927 \pm 0.0017$, 95% CI: $[99.05\%, 99.48\%]$)
   - **False Positive Rate (FPR)**: **$4.45\% \pm 0.86\%$** ($0.0445 \pm 0.0086$, 95% CI: $[3.39\%, 5.52\%]$)
   - **False Negative Rate (FNR)**: **$4.11\% \pm 0.75\%$** ($0.0411 \pm 0.0075$, 95% CI: $[3.18\%, 5.04\%]$)
   - **Feature Stability**: Core features `sttl`, `swin`, and `ct_dst_src_ltm` selected in **5/5 folds (100%)**; `dwin` and `ct_state_ttl` in **4/5 folds (80%)**
   - **Mean Pairwise Jaccard Similarity**: **$32.41\% \pm 8.20\%$** (Range: $20.83\%\text{–}50.00\%$, 95% CI: $[26.55\%, 38.28\%]$)
   - **Verification Status**: **VERIFIED**
   - **Methodological Role & Preservation Note**: This experiment is a separate, rigorous validation of the complete end-to-end ACO feature-selection pipeline under strict fold isolation (guaranteeing that dynamic feature discovery does not suffer from optimistic bias). It serves as an independent methodological validation and **should not replace** the original fixed 20-feature holdout benchmark ($N=2,000$, F1 96.68%) or the fixed-subspace 15-fold cross-validation experiment ($N=15$ folds, F1 $96.26\% \pm 0.41\%$).

---

### B. RESULTS REQUIRING VERIFICATION

1. **ACO Downstream Training Time**:
   - Distinguish pure single fit on $X_{\text{train}}$ ($3.197\text{s}$) versus full 5-fold CV evaluation benchmark time ($8.197\text{s}$).

---

### C. CONFLICTING RESULTS (CORRECTED)

1. **Information Gain / Mutual Information Feature Selection**:
   - **Previous Value in Draft**: Incorrectly drafted as 0.9613 F1.
   - **Corrected Authoritative Value from `models/unsw_nb15/feature_selection_comparison.json`**: Accuracy = 0.9265, Precision = 0.9569, Recall = 0.9074, F1 = 0.9315, ROC-AUC = 0.9836, FPR = 0.0501, FNR = 0.0926.
2. **Cross-Dataset Generalization Results**:
   - **Previous Value in Draft**: Generalized baseline estimations (~69%–71% F1).
   - **Corrected Authoritative Values from `models/cross_dataset/cross_dataset_results.json`**:
     - UNSW $\to$ CICIDS (8 Core): F1 ranges from 0.2531 to 0.3518 (Recall 21.4%–31.1%, FNR 68.9%–78.6%).
     - UNSW $\to$ CICIDS (12 Extended): F1 ranges from 0.1706 to 0.3100 (Recall 13.4%–25.5%, FNR 74.5%–86.6%).
     - CICIDS $\to$ UNSW (8 Core & 12 Extended): F1 = 0.0000 across all models (Recall = 0.00%, FNR = 100%, 0 true positives detected out of 1,101 test attacks).
3. **Synthetic Traffic Dataset**:
   - `models/model_comparison.json` (at workspace root) contains toy synthetic traffic results ($N=1,000$, 4 features). Must NOT be cited for real-world UNSW-NB15 metrics.

---

### D. RESULTS THAT SHOULD NOT BE USED

1. **Workspace Root `models/model_comparison.json` (Synthetic Traffic)**:
   - Preliminary development toy dataset (`synthetic_traffic.csv`). Exclude from research paper.
2. **Raw Uncorrected p-values for Statistical Superiority**:
   - Only Holm-Bonferroni corrected p-values from the 15-fold cross-validation experiment should be used.

---

### E. METHODOLOGICAL LIMITATIONS

1. **Controlled Resampling Size ($N=10,000$)**:
   - Benchmark partitions were standardized at 10,000 samples (8,000 train, 2,000 test) to ensure computationally feasible swarm intelligence search (ACO/PSO) and repeated 15-fold cross-validation.
2. **Decision Tree Proxy in ACO/PSO Swarm Search**:
   - Heuristic search utilized a `DecisionTreeClassifier(max_depth=6)` proxy evaluator to explore the $2^{42}$ feature subset space efficiently, followed by full ensemble training on the selected subset.
3. **Repeated CV Fixed Feature Subspace vs. Nested CV Pipeline Validation**:
   - In the initial statistical validation (15 folds), the 20 ACO features were evaluated across folds as a fixed candidate subspace (evaluating downstream classifier stability over a fixed feature set).
   - In the nested unconstrained ACO validation (5 outer folds), ACO was rerun de novo inside each outer training fold (evaluating end-to-end feature selection + classifier generalization). Both protocols are complementary and independently verified.
4. **Minority Attack Class Sample Support in UNSW-NB15**:
   - Rare attack subclasses in the 2,000-sample test partition (Backdoor: 9 flows, Shellcode: 12 flows, Worms: 0 flows) have higher variance due to low representation.
5. **Cross-Dataset Semantic Feature Harmonization**:
   - Feature mapping between UNSW-NB15 and CICIDS2017 was restricted to 8 direct and 12 expanded core flow features, excluding dataset-specific header flags and state metrics.

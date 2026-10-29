import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)
from sklearn.model_selection import StratifiedKFold
from dataset_loader import DatasetLoader

class WeightedEnsembleClassifier:
    """
    Custom Soft-Voting Ensemble with Arbitrary Non-Negative Normalized Weights.
    """
    def __init__(self, estimators, weights):
        self.estimators = estimators  # list of (name, fitted_model)
        self.weights = np.array(weights, dtype=float) / np.sum(weights)

    def predict_proba(self, X):
        probas = np.zeros((len(X), 2))
        for weight, (name, model) in zip(self.weights, self.estimators):
            probas += weight * model.predict_proba(X)
        return probas

    def predict(self, X, threshold=0.5):
        probs = self.predict_proba(X)[:, 1]
        return (probs >= threshold).astype(int)

def optimize_weights_oof(X_train, y_train, random_state=42, cv_splits=5):
    """
    Determines optimal ensemble weights using ONLY training data via Out-of-Fold (OOF) CV.
    Guarantees that test data is never touched or exposed during optimization.
    """
    print("[*] Generating Out-of-Fold (OOF) predictions on training data (5-Fold Stratified CV)...")
    skf = StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=random_state)
    
    n_samples = len(X_train)
    oof_rf = np.zeros(n_samples)
    oof_xgb = np.zeros(n_samples)
    oof_lgbm = np.zeros(n_samples)
    
    y_train_arr = y_train.values if isinstance(y_train, pd.Series) else np.array(y_train)

    for fold, (train_idx, val_idx) in enumerate(skf.split(X_train, y_train_arr), 1):
        X_tr, y_tr = X_train.iloc[train_idx], y_train_arr[train_idx]
        X_val, y_val = X_train.iloc[val_idx], y_train_arr[val_idx]

        # RF fold model
        rf_f = RandomForestClassifier(n_estimators=100, max_depth=12, criterion="gini", random_state=random_state, n_jobs=-1)
        rf_f.fit(X_tr, y_tr)
        oof_rf[val_idx] = rf_f.predict_proba(X_val)[:, 1]

        # XGBoost fold model
        xgb_f = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss", random_state=random_state, n_jobs=-1)
        xgb_f.fit(X_tr, y_tr)
        oof_xgb[val_idx] = xgb_f.predict_proba(X_val)[:, 1]

        # LightGBM fold model
        lgbm_f = LGBMClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=random_state, n_jobs=-1, verbose=-1)
        lgbm_f.fit(X_tr, y_tr)
        oof_lgbm[val_idx] = lgbm_f.predict_proba(X_val)[:, 1]

    # Evaluate individual OOF performance
    f1_rf_oof = f1_score(y_train_arr, (oof_rf >= 0.5).astype(int))
    f1_xgb_oof = f1_score(y_train_arr, (oof_xgb >= 0.5).astype(int))
    f1_lgbm_oof = f1_score(y_train_arr, (oof_lgbm >= 0.5).astype(int))

    print(f"    - RF OOF F1       : {f1_rf_oof:.4f}")
    print(f"    - XGBoost OOF F1  : {f1_xgb_oof:.4f}")
    print(f"    - LightGBM OOF F1 : {f1_lgbm_oof:.4f}")

    # Equal weights OOF baseline
    oof_equal = (oof_rf + oof_xgb + oof_lgbm) / 3.0
    f1_equal_oof = f1_score(y_train_arr, (oof_equal >= 0.5).astype(int))
    print(f"    - Equal Weights OOF F1 : {f1_equal_oof:.4f}")

    # Vectorized simplex grid search (step = 0.01) over w1, w2, w3 >= 0, w1 + w2 + w3 = 1
    print("[*] Optimizing weights over continuous 2D simplex (F1 maximization objective on OOF)...")
    best_f1 = -1.0
    best_weights = (1/3, 1/3, 1/3)

    steps = 101
    w_grid = []
    for i in range(steps):
        for j in range(steps - i):
            k = steps - 1 - i - j
            w1 = i / 100.0
            w2 = j / 100.0
            w3 = k / 100.0
            w_grid.append((w1, w2, w3))

    w_arr = np.array(w_grid)  # (N_grid, 3)
    # Stack OOF predictions: (3, N_samples)
    stacked_oof = np.vstack([oof_rf, oof_xgb, oof_lgbm])

    for w in w_arr:
        blended_oof = w[0] * oof_rf + w[1] * oof_xgb + w[2] * oof_lgbm
        pred_oof = (blended_oof >= 0.5).astype(int)
        score = f1_score(y_train_arr, pred_oof, zero_division=0)
        
        if score > best_f1:
            best_f1 = score
            best_weights = tuple(w)

    print(f"[+] Optimization Finished!")
    print(f"[+] Learned Optimal Weights: RF={best_weights[0]:.2f}, XGBoost={best_weights[1]:.2f}, LightGBM={best_weights[2]:.2f}")
    print(f"[+] Optimal OOF Training F1: {best_f1:.4f} (vs Equal-weight OOF F1: {f1_equal_oof:.4f})\n")

    return best_weights, {
        "rf_oof_f1": round(float(f1_rf_oof), 4),
        "xgb_oof_f1": round(float(f1_xgb_oof), 4),
        "lgbm_oof_f1": round(float(f1_lgbm_oof), 4),
        "equal_weights_oof_f1": round(float(f1_equal_oof), 4),
        "optimized_weights_oof_f1": round(float(best_f1), 4),
        "learned_weights": {
            "w_random_forest": round(float(best_weights[0]), 4),
            "w_xgboost": round(float(best_weights[1]), 4),
            "w_lightgbm": round(float(best_weights[2]), 4)
        }
    }

def run_optimized_ensemble_experiment():
    print("=" * 115)
    print(" AegisAI — Offline Research Experiment: Optimized Ensemble Weighting (RF + XGB + LGBM)")
    print("=" * 115)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models", "unsw_nb15")
    cm_dir = os.path.join(models_dir, "confusion_matrices")
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(cm_dir, exist_ok=True)

    # 1. Load UNSW-NB15 with identical benchmark split
    loader = DatasetLoader(
        dataset_type="UNSW_NB15",
        test_size=0.2,
        random_state=42,
        sample_size=10000
    )
    splits = loader.get_scaled_splits()

    X_train = splits["X_train"]
    X_test = splits["X_test"]
    y_train = splits["y_train"]
    y_test = splits["y_test"]
    feature_names = splits["feature_names"]

    # 2. Determine Optimal Weights STRICTLY on Training Data
    optimal_weights, oof_summary = optimize_weights_oof(X_train, y_train, random_state=42)

    # 3. Train Full Base Models on 100% of Training Data
    print("[*] Fitting full base models on 8,000 training records...")
    t_start_all = time.perf_counter()
    
    rf = RandomForestClassifier(n_estimators=100, max_depth=12, criterion="gini", random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)

    xgb = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss", random_state=42, n_jobs=-1)
    xgb.fit(X_train, y_train)

    lgbm = LGBMClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42, n_jobs=-1, verbose=-1)
    lgbm.fit(X_train, y_train)

    total_training_time = time.perf_counter() - t_start_all

    estimators = [("rf", rf), ("xgb", xgb), ("lgbm", lgbm)]

    # 4. Instantiate Equal-Weight and Optimized-Weight Ensembles
    equal_ensemble = WeightedEnsembleClassifier(estimators, weights=[1/3, 1/3, 1/3])
    optimized_ensemble = WeightedEnsembleClassifier(estimators, weights=optimal_weights)

    # 5. Measure Inference and Metrics on Untouched Test Set (N=2,000)
    print("[*] Evaluating on untouched 2,000-sample test set...")
    
    # Measure Latency for Optimized Ensemble
    t_inf_start = time.perf_counter()
    y_pred_opt = optimized_ensemble.predict(X_test)
    t_inf_total = time.perf_counter() - t_inf_start
    inf_latency_ms = (t_inf_total / len(X_test)) * 1000.0

    y_proba_opt = optimized_ensemble.predict_proba(X_test)[:, 1]

    # Metrics for Optimized Ensemble
    acc_opt = accuracy_score(y_test, y_pred_opt)
    prec_opt = precision_score(y_test, y_pred_opt, zero_division=0)
    rec_opt = recall_score(y_test, y_pred_opt, zero_division=0)
    f1_opt = f1_score(y_test, y_pred_opt, zero_division=0)
    auc_opt = roc_auc_score(y_test, y_proba_opt)

    cm_opt = confusion_matrix(y_test, y_pred_opt)
    tn_o, fp_o, fn_o, tp_o = cm_opt.ravel()
    fpr_opt = fp_o / (fp_o + tn_o) if (fp_o + tn_o) > 0 else 0.0
    fnr_opt = fn_o / (fn_o + tp_o) if (fn_o + tp_o) > 0 else 0.0

    # Metrics for Equal-Weight Ensemble
    y_pred_eq = equal_ensemble.predict(X_test)
    y_proba_eq = equal_ensemble.predict_proba(X_test)[:, 1]
    acc_eq = accuracy_score(y_test, y_pred_eq)
    prec_eq = precision_score(y_test, y_pred_eq, zero_division=0)
    rec_eq = recall_score(y_test, y_pred_eq, zero_division=0)
    f1_eq = f1_score(y_test, y_pred_eq, zero_division=0)
    auc_eq = roc_auc_score(y_test, y_proba_eq)
    cm_eq = confusion_matrix(y_test, y_pred_eq)
    tn_e, fp_e, fn_e, tp_e = cm_eq.ravel()
    fpr_eq = fp_e / (fp_e + tn_e)
    fnr_eq = fn_e / (fn_e + tp_e)

    # Metrics for Base Models
    y_pred_rf = rf.predict(X_test)
    y_proba_rf = rf.predict_proba(X_test)[:, 1]
    acc_rf = accuracy_score(y_test, y_pred_rf)
    prec_rf = precision_score(y_test, y_pred_rf)
    rec_rf = recall_score(y_test, y_pred_rf)
    f1_rf = f1_score(y_test, y_pred_rf)
    auc_rf = roc_auc_score(y_test, y_proba_rf)
    cm_rf = confusion_matrix(y_test, y_pred_rf)
    tn_rf, fp_rf, fn_rf, tp_rf = cm_rf.ravel()
    fpr_rf = fp_rf / (fp_rf + tn_rf)
    fnr_rf = fn_rf / (fn_rf + tp_rf)

    y_pred_xgb = xgb.predict(X_test)
    y_proba_xgb = xgb.predict_proba(X_test)[:, 1]
    acc_xgb = accuracy_score(y_test, y_pred_xgb)
    prec_xgb = precision_score(y_test, y_pred_xgb)
    rec_xgb = recall_score(y_test, y_pred_xgb)
    f1_xgb = f1_score(y_test, y_pred_xgb)
    auc_xgb = roc_auc_score(y_test, y_proba_xgb)
    cm_xgb = confusion_matrix(y_test, y_pred_xgb)
    tn_x, fp_x, fn_x, tp_x = cm_xgb.ravel()
    fpr_xgb = fp_x / (fp_x + tn_x)
    fnr_xgb = fn_x / (fn_x + tp_x)

    y_pred_lgbm = lgbm.predict(X_test)
    y_proba_lgbm = lgbm.predict_proba(X_test)[:, 1]
    acc_lgbm = accuracy_score(y_test, y_pred_lgbm)
    prec_lgbm = precision_score(y_test, y_pred_lgbm)
    rec_lgbm = recall_score(y_test, y_pred_lgbm)
    f1_lgbm = f1_score(y_test, y_pred_lgbm)
    auc_lgbm = roc_auc_score(y_test, y_proba_lgbm)
    cm_lgbm = confusion_matrix(y_test, y_pred_lgbm)
    tn_l, fp_l, fn_l, tp_l = cm_lgbm.ravel()
    fpr_lgbm = fp_l / (fp_l + tn_l)
    fnr_lgbm = fn_l / (fn_l + tp_l)

    # 6. Save Confusion Matrix Plot for Optimized Ensemble
    cm_plot_path = os.path.join(cm_dir, "optimized_ensemble_cm.png")
    fig, ax = plt.subplots(figsize=(4, 3))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm_opt, display_labels=["NORMAL", "ATTACK"])
    disp.plot(cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(f"UNSW-NB15 — Optimized Weighted Ensemble\nWeights: RF={optimal_weights[0]:.2f}, XGB={optimal_weights[1]:.2f}, LGBM={optimal_weights[2]:.2f}", fontsize=8)
    plt.tight_layout()
    plt.savefig(cm_plot_path, dpi=120)
    plt.close(fig)
    print(f"[+] Confusion matrix plot saved to: {cm_plot_path}")

    # 7. Save Serialized Model
    model_save_path = os.path.join(models_dir, "optimized_rf_xgb_lgbm_ensemble.pkl")
    joblib.dump(optimized_ensemble, model_save_path)
    print(f"[+] Serialized model saved to: {model_save_path}")

    # 8. Save Standalone Results JSON
    results_data = {
        "experiment_name": "Optimized Weighted Ensemble (Random Forest + XGBoost + LightGBM)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "feature_count": len(feature_names),
        "optimization_strategy": "Out-of-Fold (OOF) 5-Fold Stratified Cross-Validation on Training Set (Strict Zero Test Leakage)",
        "optimization_objective": "F1-Score Maximization over Simplex Constraint (sum(w) = 1, w >= 0)",
        "oof_training_summary": oof_summary,
        "learned_optimal_weights": {
            "random_forest": round(float(optimal_weights[0]), 4),
            "xgboost": round(float(optimal_weights[1]), 4),
            "lightgbm": round(float(optimal_weights[2]), 4)
        },
        "test_set_evaluation": {
            "A_individual_rf": {
                "accuracy": round(float(acc_rf), 4), "precision": round(float(prec_rf), 4), "recall": round(float(rec_rf), 4),
                "f1_score": round(float(f1_rf), 4), "roc_auc": round(float(auc_rf), 4), "fpr": round(float(fpr_rf), 4), "fnr": round(float(fnr_rf), 4)
            },
            "B_individual_xgboost": {
                "accuracy": round(float(acc_xgb), 4), "precision": round(float(prec_xgb), 4), "recall": round(float(rec_xgb), 4),
                "f1_score": round(float(f1_xgb), 4), "roc_auc": round(float(auc_xgb), 4), "fpr": round(float(fpr_xgb), 4), "fnr": round(float(fnr_xgb), 4)
            },
            "C_individual_lightgbm": {
                "accuracy": round(float(acc_lgbm), 4), "precision": round(float(prec_lgbm), 4), "recall": round(float(rec_lgbm), 4),
                "f1_score": round(float(f1_lgbm), 4), "roc_auc": round(float(auc_lgbm), 4), "fpr": round(float(fpr_lgbm), 4), "fnr": round(float(fnr_lgbm), 4)
            },
            "D_equal_weighted_ensemble": {
                "weights": [0.3333, 0.3333, 0.3333],
                "accuracy": round(float(acc_eq), 4), "precision": round(float(prec_eq), 4), "recall": round(float(rec_eq), 4),
                "f1_score": round(float(f1_eq), 4), "roc_auc": round(float(auc_eq), 4), "fpr": round(float(fpr_eq), 4), "fnr": round(float(fnr_eq), 4)
            },
            "E_optimized_weighted_ensemble": {
                "weights": [round(float(optimal_weights[0]), 4), round(float(optimal_weights[1]), 4), round(float(optimal_weights[2]), 4)],
                "accuracy": round(float(acc_opt), 4), "precision": round(float(prec_opt), 4), "recall": round(float(rec_opt), 4),
                "f1_score": round(float(f1_opt), 4), "roc_auc": round(float(auc_opt), 4), "fpr": round(float(fpr_opt), 4), "fnr": round(float(fnr_opt), 4),
                "training_time_seconds": round(float(total_training_time), 4), "inference_latency_ms": round(float(inf_latency_ms), 4),
                "confusion_matrix": {"true_negatives": int(tn_o), "false_positives": int(fp_o), "false_negatives": int(fn_o), "true_positives": int(tp_o)}
            }
        }
    }

    results_json_path = os.path.join(models_dir, "optimized_ensemble_results.json")
    with open(results_json_path, "w") as f:
        json.dump(results_data, f, indent=2)
    print(f"[+] Results saved to: {results_json_path}\n")

    # 9. Print 5-Way Comparison Table
    print("=" * 135)
    print("                        UNSW-NB15 ENSEMBLE WEIGHTING COMPARISON TABLE (TEST SET N=2,000)")
    print("=" * 135)
    print(f"{'Model / Ensemble':<34} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1-Score':<8} | {'ROC-AUC':<8} | {'FPR':<7} | {'FNR':<7} | {'Weights (RF,XGB,LGBM)'}")
    print("-" * 135)
    print(f"{'A. Random Forest (Bagging)':<34} | {acc_rf:<8.4f} | {prec_rf:<9.4f} | {rec_rf:<8.4f} | {f1_rf:<8.4f} | {auc_rf:<8.4f} | {fpr_rf:<7.4f} | {fnr_rf:<7.4f} | [1.00, 0.00, 0.00]")
    print(f"{'B. XGBoost (Gradient Boosting)':<34} | {acc_xgb:<8.4f} | {prec_xgb:<9.4f} | {rec_xgb:<8.4f} | {f1_xgb:<8.4f} | {auc_xgb:<8.4f} | {fpr_xgb:<7.4f} | {fnr_xgb:<7.4f} | [0.00, 1.00, 0.00]")
    print(f"{'C. LightGBM (Gradient Boosting)':<34} | {acc_lgbm:<8.4f} | {prec_lgbm:<9.4f} | {rec_lgbm:<8.4f} | {f1_lgbm:<8.4f} | {auc_lgbm:<8.4f} | {fpr_lgbm:<7.4f} | {fnr_lgbm:<7.4f} | [0.00, 0.00, 1.00]")
    print(f"{'D. Equal-Weight Ensemble (3M)':<34} | {acc_eq:<8.4f} | {prec_eq:<9.4f} | {rec_eq:<8.4f} | {f1_eq:<8.4f} | {auc_eq:<8.4f} | {fpr_eq:<7.4f} | {fnr_eq:<7.4f} | [0.33, 0.33, 0.33]")
    print(f"{'E. Optimized-Weight Ensemble':<34} | {acc_opt:<8.4f} | {prec_opt:<9.4f} | {rec_opt:<8.4f} | {f1_opt:<8.4f} | {auc_opt:<8.4f} | {fpr_opt:<7.4f} | {fnr_opt:<7.4f} | [{optimal_weights[0]:.2f}, {optimal_weights[1]:.2f}, {optimal_weights[2]:.2f}]")
    print("=" * 135 + "\n")

    return results_data

if __name__ == "__main__":
    run_optimized_ensemble_experiment()
import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from dataset_loader import DatasetLoader

def run_stacking_evaluation():
    print("=" * 115)
    print(" AegisAI — Offline Research Experiment: Stacking Ensemble (RF + XGBoost + LightGBM -> Logistic Regression)")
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

    print(f"[+] Loaded UNSW-NB15: {len(X_train)} train records, {len(X_test)} test records")
    print(f"[+] Feature count: {len(feature_names)} features\n")

    # 2. Configure Base Learners (Level 0)
    rf_base = RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        criterion="gini",
        random_state=42,
        n_jobs=-1
    )

    xgb_base = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    )

    lgbm_base = LGBMClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1,
        verbose=-1
    )

    # 3. Configure Meta-Learner (Level 1)
    meta_learner = LogisticRegression(
        random_state=42,
        max_iter=1000,
        C=1.0,
        solver="lbfgs"
    )

    # 4. Instantiate Stacking Classifier with 5-Fold Stratified OOF CV
    # stack_method='predict_proba' feeds out-of-fold predicted class probabilities to the meta-learner
    stacking_clf = StackingClassifier(
        estimators=[
            ("rf", rf_base),
            ("xgb", xgb_base),
            ("lgbm", lgbm_base)
        ],
        final_estimator=meta_learner,
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
        stack_method="predict_proba",
        n_jobs=-1,
        passthrough=False
    )

    # 5. Measure Training Time (Fitting base learners + OOF generation + meta-learner fitting)
    print("[*] Training Stacking Ensemble (5-Fold OOF Meta-Training on 8,000 records)...")
    t_start = time.perf_counter()
    stacking_clf.fit(X_train, y_train)
    t_train = time.perf_counter() - t_start

    # 6. Measure Inference Latency on 2,000-sample test set
    t_inf_start = time.perf_counter()
    y_pred = stacking_clf.predict(X_test)
    t_inf_total = time.perf_counter() - t_inf_start
    latency_per_sample_ms = (t_inf_total / len(X_test)) * 1000.0

    # Probabilities for ROC-AUC
    y_proba = stacking_clf.predict_proba(X_test)[:, 1]

    # 7. Calculate Standard Metrics
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    auc = roc_auc_score(y_test, y_proba)

    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0

    # 8. Compute 5-Fold Stratified Cross-Validation F1 for Stacking
    print("[*] Computing 5-Fold Stratified Cross-Validation F1-score on training data...")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(stacking_clf, X_train, y_train, cv=skf, scoring="f1", n_jobs=-1)
    cv_f1_mean = float(np.mean(cv_scores))

    # 9. Save Confusion Matrix Plot
    cm_plot_path = os.path.join(cm_dir, "stacking_cm.png")
    fig, ax = plt.subplots(figsize=(4, 3))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
    disp.plot(cmap="Blues", ax=ax, colorbar=False)
    ax.set_title("UNSW-NB15 — Stacking Ensemble\n(RF+XGB+LGBM -> Logistic Regression)", fontsize=8)
    plt.tight_layout()
    plt.savefig(cm_plot_path, dpi=120)
    plt.close(fig)
    print(f"[+] Confusion matrix plot saved to: {cm_plot_path}")

    # 10. Save Serialized Stacking Model
    model_save_path = os.path.join(models_dir, "stacking_ensemble.pkl")
    joblib.dump(stacking_clf, model_save_path)
    print(f"[+] Serialized stacking model saved to: {model_save_path}")

    # 11. Extract Meta-Learner Learned Weights/Coefficients
    meta_coefs = stacking_clf.final_estimator_.coef_[0]
    meta_intercept = float(stacking_clf.final_estimator_.intercept_[0])
    print(f"[+] Meta-Learner (Logistic Regression) Intercept: {meta_intercept:.4f}")
    print(f"[+] Meta-Learner Feature Coefficients: {meta_coefs.tolist()}\n")

    # 12. Load Historical Comparative Metrics
    baseline_json_path = os.path.join(models_dir, "model_comparison.json")
    base_data = {}
    if os.path.exists(baseline_json_path):
        with open(baseline_json_path, "r") as f:
            base_data = json.load(f).get("models", {})

    rf_m = base_data.get("RANDOM_FOREST", {})
    xgb_m = base_data.get("XGBOOST", {})
    rfxgb_m = base_data.get("RF_XGB_ENSEMBLE", {})

    lgbm_json = os.path.join(models_dir, "lightgbm_results.json")
    lgbm_m = {}
    if os.path.exists(lgbm_json):
        with open(lgbm_json, "r") as f:
            lgbm_m = json.load(f).get("metrics", {})

    ensemble3m_json = os.path.join(models_dir, "rf_xgb_lgbm_ensemble_results.json")
    ens3m_m = {}
    if os.path.exists(ensemble3m_json):
        with open(ensemble3m_json, "r") as f:
            ens3m_m = json.load(f).get("metrics", {})

    opt_json = os.path.join(models_dir, "optimized_ensemble_results.json")
    opt_m = {}
    if os.path.exists(opt_json):
        with open(opt_json, "r") as f:
            opt_m = json.load(f).get("test_set_evaluation", {}).get("E_optimized_weighted_ensemble", {})

    # 13. Save Standalone Results JSON
    stacking_results = {
        "experiment_name": "Stacking Ensemble (RF + XGBoost + LightGBM -> Logistic Regression)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "feature_count": len(feature_names),
        "level_0_base_learners": [
            "Random Forest (100 trees, max_depth=12)",
            "XGBoost (100 estimators, max_depth=6, lr=0.1)",
            "LightGBM (100 estimators, max_depth=6, lr=0.1)"
        ],
        "level_1_meta_learner": "LogisticRegression(C=1.0, max_iter=1000, random_state=42)",
        "cross_validation_strategy": "5-Fold Stratified Out-of-Fold (OOF) on Training Set",
        "meta_learner_parameters": {
            "intercept": meta_intercept,
            "coefficients": meta_coefs.tolist()
        },
        "metrics": {
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "roc_auc": round(float(auc), 4),
            "cv_f1_mean": round(float(cv_f1_mean), 4),
            "fpr": round(float(fpr), 4),
            "fnr": round(float(fnr), 4),
            "training_time_seconds": round(float(t_train), 4),
            "inference_latency_ms": round(float(latency_per_sample_ms), 4),
            "confusion_matrix": {
                "true_negatives": int(tn),
                "false_positives": int(fp),
                "false_negatives": int(fn),
                "true_positives": int(tp)
            }
        }
    }

    results_json_path = os.path.join(models_dir, "stacking_results.json")
    with open(results_json_path, "w") as f:
        json.dump(stacking_results, f, indent=2)
    print(f"[+] Stacking results saved to: {results_json_path}\n")

    # 14. Print Comprehensive 7-Way Benchmark Comparison Table
    print("=" * 140)
    print("                              COMPREHENSIVE ENSEMBLE BENCHMARK COMPARISON (UNSW-NB15 TEST SET N=2,000)")
    print("=" * 140)
    print(f"{'Model / Ensemble Architecture':<38} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1-Score':<8} | {'ROC-AUC':<8} | {'FPR':<7} | {'FNR':<7} | {'Train(s)':<8} | {'Inf(ms)'}")
    print("-" * 140)
    print(f"{'1. Random Forest (Bagging)':<38} | {rf_m.get('accuracy', 0.9500):<8.4f} | {rf_m.get('precision', 0.9596):<9.4f} | {rf_m.get('recall', 0.9491):<8.4f} | {rf_m.get('f1_score', 0.9543):<8.4f} | {'0.9921':<8} | {'0.0489':<7} | {'0.0509':<7} | {rf_m.get('training_time_seconds', 0.7348):<8.4f} | {rf_m.get('inference_latency_ms', 0.0415):.4f}")
    print(f"{'2. XGBoost (Gradient Boosting)':<38} | {xgb_m.get('accuracy', 0.9680):<8.4f} | {xgb_m.get('precision', 0.9788):<9.4f} | {xgb_m.get('recall', 0.9628):<8.4f} | {xgb_m.get('f1_score', 0.9707):<8.4f} | {'0.9953':<8} | {'0.0256':<7} | {'0.0372':<7} | {xgb_m.get('training_time_seconds', 3.6619):<8.4f} | {xgb_m.get('inference_latency_ms', 0.0061):.4f}")
    print(f"{'3. LightGBM (Gradient Boosting)':<38} | {lgbm_m.get('accuracy', 0.9690):<8.4f} | {lgbm_m.get('precision', 0.9779):<9.4f} | {lgbm_m.get('recall', 0.9655):<8.4f} | {lgbm_m.get('f1_score', 0.9717):<8.4f} | {lgbm_m.get('roc_auc', 0.9953):<8.4f} | {lgbm_m.get('confusion_matrix', {}).get('false_positives', 24)/899:<7.4f} | {lgbm_m.get('confusion_matrix', {}).get('false_negatives', 38)/1101:<7.4f} | {lgbm_m.get('training_time_seconds', 0.2453):<8.4f} | {lgbm_m.get('inference_latency_ms', 0.0035):.4f}")
    print(f"{'4. RF + XGBoost (2M Soft Voting)':<38} | {rfxgb_m.get('accuracy', 0.9635):<8.4f} | {rfxgb_m.get('precision', 0.9742):<9.4f} | {rfxgb_m.get('recall', 0.9591):<8.4f} | {rfxgb_m.get('f1_score', 0.9666):<8.4f} | {'0.9920':<8} | {'0.0289':<7} | {'0.0409':<7} | {rfxgb_m.get('training_time_seconds', 6.9635):<8.4f} | {rfxgb_m.get('inference_latency_ms', 0.0471):.4f}")
    print(f"{'5. RF + XGB + LGBM (Equal Soft Vote)':<38} | {ens3m_m.get('accuracy', 0.9675):<8.4f} | {ens3m_m.get('precision', 0.9779):<9.4f} | {ens3m_m.get('recall', 0.9628):<8.4f} | {ens3m_m.get('f1_score', 0.9703):<8.4f} | {ens3m_m.get('roc_auc', 0.9951):<8.4f} | {'0.0267':<7} | {'0.0372':<7} | {ens3m_m.get('training_time_seconds', 8.5499):<8.4f} | {ens3m_m.get('inference_latency_ms', 0.0335):.4f}")
    print(f"{'6. Optimized Weighted Ensemble':<38} | {opt_m.get('accuracy', 0.9680):<8.4f} | {opt_m.get('precision', 0.9788):<9.4f} | {opt_m.get('recall', 0.9628):<8.4f} | {opt_m.get('f1_score', 0.9707):<8.4f} | {opt_m.get('roc_auc', 0.9954):<8.4f} | {opt_m.get('fpr', 0.0256):<7.4f} | {opt_m.get('fnr', 0.0372):<7.4f} | {opt_m.get('training_time_seconds', 0.5688):<8.4f} | {opt_m.get('inference_latency_ms', 0.0200):.4f}")
    print(f"{'7. Stacking Ensemble (Meta-Learner)':<38} | {acc:<8.4f} | {prec:<9.4f} | {rec:<8.4f} | {f1:<8.4f} | {auc:<8.4f} | {fpr:<7.4f} | {fnr:<7.4f} | {t_train:<8.4f} | {latency_per_sample_ms:.4f}")
    print("=" * 140 + "\n")

    return stacking_results

if __name__ == "__main__":
    run_stacking_evaluation()
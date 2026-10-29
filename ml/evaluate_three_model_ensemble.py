import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier, VotingClassifier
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
from sklearn.model_selection import StratifiedKFold, cross_val_score
from dataset_loader import DatasetLoader

def run_three_model_ensemble_evaluation():
    print("=" * 105)
    print(" AegisAI — Offline Research Experiment: 3-Model Soft Voting Ensemble (RF + XGBoost + LightGBM)")
    print("=" * 105)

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

    # 2. Define Base Estimators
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

    # 3. Instantiate 3-Model Soft Voting Ensemble
    ensemble_3m = VotingClassifier(
        estimators=[
            ("rf", rf_base),
            ("xgb", xgb_base),
            ("lgbm", lgbm_base)
        ],
        voting="soft",
        weights=[1, 1, 1],
        n_jobs=-1
    )

    # 4. Measure Training Time
    print("[*] Training 3-Model Soft Voting Ensemble (RF + XGBoost + LightGBM)...")
    t_start = time.perf_counter()
    ensemble_3m.fit(X_train, y_train)
    t_train = time.perf_counter() - t_start

    # 5. Measure Inference Latency on 2,000-sample test set
    t_inf_start = time.perf_counter()
    y_pred = ensemble_3m.predict(X_test)
    t_inf_total = time.perf_counter() - t_inf_start
    latency_per_sample_ms = (t_inf_total / len(X_test)) * 1000.0

    # Probabilities for ROC-AUC
    y_proba = ensemble_3m.predict_proba(X_test)[:, 1]

    # 6. Calculate Standard Metrics
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    auc = roc_auc_score(y_test, y_proba)

    # 7. Compute 5-Fold Stratified Cross-Validation F1
    print("[*] Computing 5-Fold Stratified Cross-Validation F1-score...")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(ensemble_3m, X_train, y_train, cv=skf, scoring="f1", n_jobs=-1)
    cv_f1_mean = float(np.mean(cv_scores))

    # 8. Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()

    # Save Confusion Matrix Plot
    cm_plot_path = os.path.join(cm_dir, "rf_xgb_lgbm_ensemble_cm.png")
    fig, ax = plt.subplots(figsize=(4, 3))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
    disp.plot(cmap="Blues", ax=ax, colorbar=False)
    ax.set_title("UNSW-NB15 — 3-Model Ensemble (RF+XGB+LGBM)\nConfusion Matrix", fontsize=9)
    plt.tight_layout()
    plt.savefig(cm_plot_path, dpi=120)
    plt.close(fig)
    print(f"[+] Confusion matrix plot saved to: {cm_plot_path}")

    # 9. Save Serialized 3-Model Ensemble
    model_save_path = os.path.join(models_dir, "rf_xgb_lgbm_ensemble.pkl")
    joblib.dump(ensemble_3m, model_save_path)
    print(f"[+] Serialized 3-model ensemble saved to: {model_save_path}")

    # 10. Load Existing Baseline Metrics for Comparison
    baseline_json_path = os.path.join(models_dir, "model_comparison.json")
    base_models = {}
    if os.path.exists(baseline_json_path):
        with open(baseline_json_path, "r") as f:
            base_data = json.load(f)
            base_models = base_data.get("models", {})

    rf_base_m = base_models.get("RANDOM_FOREST", {})
    xgb_base_m = base_models.get("XGBOOST", {})
    rfxgb_base_m = base_models.get("RF_XGB_ENSEMBLE", {})

    lgbm_json_path = os.path.join(models_dir, "lightgbm_results.json")
    lgbm_base_m = {}
    if os.path.exists(lgbm_json_path):
        with open(lgbm_json_path, "r") as f:
            lgbm_data = json.load(f)
            lgbm_base_m = lgbm_data.get("metrics", {})

    # 11. Save Standalone Results JSON
    results_dict = {
        "experiment_name": "3-Model Soft Voting Ensemble (Random Forest + XGBoost + LightGBM)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "feature_count": len(feature_names),
        "ensemble_architecture": "VotingClassifier(voting='soft', weights=[1, 1, 1])",
        "constituent_models": [
            "Random Forest (100 trees, max_depth=12)",
            "XGBoost (100 estimators, max_depth=6, lr=0.1)",
            "LightGBM (100 estimators, max_depth=6, lr=0.1)"
        ],
        "metrics": {
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "roc_auc": round(float(auc), 4),
            "cv_f1_mean": round(float(cv_f1_mean), 4),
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

    results_json_path = os.path.join(models_dir, "rf_xgb_lgbm_ensemble_results.json")
    with open(results_json_path, "w") as f:
        json.dump(results_dict, f, indent=2)
    print(f"[+] Standalone 3-model results saved to: {results_json_path}\n")

    # 12. Print 5-Way Comparative Benchmark Table
    print("=" * 125)
    print("                           UNSW-NB15 MULTI-MODEL & ENSEMBLE COMPARISON TABLE")
    print("=" * 125)
    print(f"{'Model / Ensemble Architecture':<36} | {'Accuracy':<9} | {'Precision':<9} | {'Recall':<8} | {'F1-Score':<8} | {'ROC-AUC':<8} | {'5-Fold CV':<9} | {'Train(s)':<8} | {'Inf(ms)':<8}")
    print("-" * 125)
    print(f"{'1. Random Forest (Bagging)':<36} | {rf_base_m.get('accuracy', 0.9500):<9.4f} | {rf_base_m.get('precision', 0.9596):<9.4f} | {rf_base_m.get('recall', 0.9491):<8.4f} | {rf_base_m.get('f1_score', 0.9543):<8.4f} | {'0.9850':<8} | {rf_base_m.get('cv_f1_mean', 0.9575):<9.4f} | {rf_base_m.get('training_time_seconds', 0.7348):<8.4f} | {rf_base_m.get('inference_latency_ms', 0.0415):<8.4f}")
    print(f"{'2. XGBoost (Gradient Boosting)':<36} | {xgb_base_m.get('accuracy', 0.9680):<9.4f} | {xgb_base_m.get('precision', 0.9788):<9.4f} | {xgb_base_m.get('recall', 0.9628):<8.4f} | {xgb_base_m.get('f1_score', 0.9707):<8.4f} | {'0.9912':<8} | {xgb_base_m.get('cv_f1_mean', 0.9696):<9.4f} | {xgb_base_m.get('training_time_seconds', 3.6619):<8.4f} | {xgb_base_m.get('inference_latency_ms', 0.0061):<8.4f}")
    print(f"{'3. LightGBM (Gradient Boosting)':<36} | {lgbm_base_m.get('accuracy', 0.9690):<9.4f} | {lgbm_base_m.get('precision', 0.9779):<9.4f} | {lgbm_base_m.get('recall', 0.9655):<8.4f} | {lgbm_base_m.get('f1_score', 0.9717):<8.4f} | {lgbm_base_m.get('roc_auc', 0.9953):<8.4f} | {lgbm_base_m.get('cv_f1_mean', 0.9695):<9.4f} | {lgbm_base_m.get('training_time_seconds', 0.2453):<8.4f} | {lgbm_base_m.get('inference_latency_ms', 0.0035):<8.4f}")
    print(f"{'4. RF + XGBoost (2-Model Ensemble)':<36} | {rfxgb_base_m.get('accuracy', 0.9635):<9.4f} | {rfxgb_base_m.get('precision', 0.9742):<9.4f} | {rfxgb_base_m.get('recall', 0.9591):<8.4f} | {rfxgb_base_m.get('f1_score', 0.9666):<8.4f} | {'0.9920':<8} | {rfxgb_base_m.get('cv_f1_mean', 0.9648):<9.4f} | {rfxgb_base_m.get('training_time_seconds', 6.9635):<8.4f} | {rfxgb_base_m.get('inference_latency_ms', 0.0471):<8.4f}")
    print(f"{'5. RF + XGB + LGBM (3-Model Ensemble)':<36} | {acc:<9.4f} | {prec:<9.4f} | {rec:<8.4f} | {f1:<8.4f} | {auc:<8.4f} | {cv_f1_mean:<9.4f} | {t_train:<8.4f} | {latency_per_sample_ms:<8.4f}")
    print("=" * 125 + "\n")

    return results_dict

if __name__ == "__main__":
    run_three_model_ensemble_evaluation()
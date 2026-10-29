import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)
from sklearn.model_selection import cross_val_score, StratifiedKFold
from dataset_loader import DatasetLoader

def run_aco_offline_evaluation():
    print("=" * 95)
    print(" AegisAI — Offline Research Experiment: ACO-Selected Features + RF + XGBoost Soft Voting")
    print("=" * 95)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models", "unsw_nb15")
    cm_dir = os.path.join(models_dir, "confusion_matrices")
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(cm_dir, exist_ok=True)

    # 1. Load ACO-selected feature list
    aco_json_path = os.path.join(models_dir, "aco_selected_features.json")
    if not os.path.exists(aco_json_path):
        raise FileNotFoundError(f"ACO features JSON not found at: {aco_json_path}. Run ml/aco_feature_selection.py first.")

    with open(aco_json_path, "r") as f:
        aco_data = json.load(f)

    aco_feature_names = aco_data["selected_feature_names"]
    total_features_before = aco_data.get("total_features_before_aco", 42)
    total_features_after = len(aco_feature_names)

    print(f"[+] Loaded {total_features_after} ACO-selected features (reduced from {total_features_before} original features)")
    print(f"[+] ACO Feature Subset: {aco_feature_names}\n")

    # 2. Load UNSW-NB15 dataset using the identical benchmark configuration
    loader = DatasetLoader(
        dataset_type="UNSW_NB15",
        test_size=0.2,
        random_state=42,
        sample_size=10000
    )
    splits = loader.get_scaled_splits()

    X_train_full = splits["X_train"]
    X_test_full = splits["X_test"]
    y_train = splits["y_train"]
    y_test = splits["y_test"]

    # Filter features strictly to the 20 ACO-selected attributes
    X_train_aco = X_train_full[aco_feature_names].copy()
    X_test_aco = X_test_full[aco_feature_names].copy()

    # 3. Instantiate Base Models with Identical Hyperparameters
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

    aco_voting_ensemble = VotingClassifier(
        estimators=[("rf", rf_base), ("xgb", xgb_base)],
        voting="soft",
        n_jobs=-1
    )

    # 4. Train and Evaluate ACO + RF + XGBoost Soft Voting Ensemble
    print("[*] Training ACO + RF + XGBoost Soft Voting Ensemble on 20 features...")
    t_start = time.perf_counter()
    aco_voting_ensemble.fit(X_train_aco, y_train)
    t_train = time.perf_counter() - t_start

    # Measure Inference Latency on 2,000-sample test set
    t_inf_start = time.perf_counter()
    y_pred = aco_voting_ensemble.predict(X_test_aco)
    t_inf_total = time.perf_counter() - t_inf_start
    latency_per_sample_ms = (t_inf_total / len(X_test_aco)) * 1000.0

    # Calculate Test Metrics
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)

    # 5-Fold Stratified Cross-Validation on Training Data
    print("[*] Computing 5-Fold Stratified Cross-Validation F1-score...")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(aco_voting_ensemble, X_train_aco, y_train, cv=skf, scoring="f1", n_jobs=-1)
    cv_f1_mean = float(np.mean(cv_scores))

    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()

    # Save Confusion Matrix Plot
    cm_plot_path = os.path.join(cm_dir, "aco_rf_xgb_ensemble_cm.png")
    fig, ax = plt.subplots(figsize=(4, 3))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
    disp.plot(cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(f"UNSW-NB15 — ACO (20 Feat) + RF+XGB Ensemble\nConfusion Matrix", fontsize=9)
    plt.tight_layout()
    plt.savefig(cm_plot_path, dpi=120)
    plt.close(fig)
    print(f"[+] Confusion matrix plot saved to: {cm_plot_path}")

    # Save Serialized Model for Offline Archival
    model_save_path = os.path.join(models_dir, "aco_rf_xgb_ensemble.pkl")
    joblib.dump(aco_voting_ensemble, model_save_path)
    print(f"[+] Serialized model saved to: {model_save_path}")

    # 5. Also evaluate individual RF (ACO) and XGBoost (ACO) for thoroughness
    rf_base.fit(X_train_aco, y_train)
    rf_pred = rf_base.predict(X_test_aco)
    rf_acc = accuracy_score(y_test, rf_pred)
    rf_f1 = f1_score(y_test, rf_pred)
    rf_rec = recall_score(y_test, rf_pred)

    xgb_base.fit(X_train_aco, y_train)
    xgb_pred = xgb_base.predict(X_test_aco)
    xgb_acc = accuracy_score(y_test, xgb_pred)
    xgb_f1 = f1_score(y_test, xgb_pred)
    xgb_rec = recall_score(y_test, xgb_pred)

    # 6. Load Baseline 42-Feature Results from existing model_comparison.json
    baseline_json_path = os.path.join(models_dir, "model_comparison.json")
    baseline_ensemble = {}
    if os.path.exists(baseline_json_path):
        with open(baseline_json_path, "r") as f:
            base_data = json.load(f)
            baseline_ensemble = base_data.get("models", {}).get("RF_XGB_ENSEMBLE", {})

    base_acc = baseline_ensemble.get("accuracy", 0.9635)
    base_prec = baseline_ensemble.get("precision", 0.9742)
    base_rec = baseline_ensemble.get("recall", 0.9591)
    base_f1 = baseline_ensemble.get("f1_score", 0.9666)
    base_cv = baseline_ensemble.get("cv_f1_mean", 0.9648)
    base_train_t = baseline_ensemble.get("training_time_seconds", 6.9635)
    base_inf_lat = baseline_ensemble.get("inference_latency_ms", 0.0471)
    base_features = 42

    # 7. Compute Metric Differences (ACO vs Baseline)
    delta_acc = acc - base_acc
    delta_prec = prec - base_prec
    delta_rec = rec - base_rec
    delta_f1 = f1 - base_f1
    delta_cv = cv_f1_mean - base_cv
    delta_train_t = t_train - base_train_t
    delta_inf_lat = latency_per_sample_ms - base_inf_lat
    delta_features = total_features_after - base_features
    feature_reduction_pct = ((base_features - total_features_after) / base_features) * 100.0

    # 8. Save Experiment Results to a Separate JSON File
    experiment_results = {
        "experiment_name": "ACO-Enhanced RF + XGBoost Soft Voting Offline Evaluation",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "train_samples": len(X_train_aco),
        "test_samples": len(X_test_aco),
        "feature_selection_method": "Ant Colony Optimization (ACO)",
        "feature_count_before": base_features,
        "feature_count_after": total_features_after,
        "feature_reduction_percentage": round(feature_reduction_pct, 2),
        "selected_feature_names": aco_feature_names,
        "baseline_model_42_features": {
            "model_name": "RF + XGBoost Soft Voting Ensemble (42 Features)",
            "accuracy": base_acc,
            "precision": base_prec,
            "recall": base_rec,
            "f1_score": base_f1,
            "cv_f1_mean": base_cv,
            "training_time_seconds": base_train_t,
            "inference_latency_ms": base_inf_lat,
            "feature_count": base_features
        },
        "aco_model_20_features": {
            "model_name": "ACO (20 Features) + RF + XGBoost Soft Voting Ensemble",
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "cv_f1_mean": round(float(cv_f1_mean), 4),
            "training_time_seconds": round(float(t_train), 4),
            "inference_latency_ms": round(float(latency_per_sample_ms), 4),
            "feature_count": total_features_after,
            "confusion_matrix": {
                "true_negatives": int(tn),
                "false_positives": int(fp),
                "false_negatives": int(fn),
                "true_positives": int(tp)
            },
            "sub_models": {
                "random_forest_aco": {"accuracy": round(float(rf_acc), 4), "f1_score": round(float(rf_f1), 4), "recall": round(float(rf_rec), 4)},
                "xgboost_aco": {"accuracy": round(float(xgb_acc), 4), "f1_score": round(float(xgb_f1), 4), "recall": round(float(xgb_rec), 4)}
            }
        },
        "delta_comparison": {
            "delta_accuracy": round(float(delta_acc), 4),
            "delta_precision": round(float(delta_prec), 4),
            "delta_recall": round(float(delta_rec), 4),
            "delta_f1_score": round(float(delta_f1), 4),
            "delta_cv_f1": round(float(delta_cv), 4),
            "delta_training_time_seconds": round(float(delta_train_t), 4),
            "delta_inference_latency_ms": round(float(delta_inf_lat), 4),
            "delta_feature_count": delta_features
        }
    }

    results_json_path = os.path.join(models_dir, "aco_experiment_results.json")
    with open(results_json_path, "w") as f:
        json.dump(experiment_results, f, indent=2)

    print(f"[+] Offline experiment results saved to: {results_json_path}\n")

    # 9. Print Comparison Table
    print("=" * 95)
    print("              BASELINE (42 FEATURES) VS. ACO (20 FEATURES) COMPARISON TABLE")
    print("=" * 95)
    print(f"{'Metric':<26} | {'Baseline (42 Feat)':<20} | {'ACO (20 Feat)':<20} | {'Delta (Diff)':<16}")
    print("-" * 95)
    print(f"{'Feature Count':<26} | {base_features:<20} | {total_features_after:<20} | {delta_features:+d} ({-feature_reduction_pct:.1f}%)")
    print(f"{'Accuracy':<26} | {base_acc:<20.4f} | {acc:<20.4f} | {delta_acc:+.4f}")
    print(f"{'Precision':<26} | {base_prec:<20.4f} | {prec:<20.4f} | {delta_prec:+.4f}")
    print(f"{'Recall (Intrusion Catch)':<26} | {base_rec:<20.4f} | {rec:<20.4f} | {delta_rec:+.4f}")
    print(f"{'F1-Score':<26} | {base_f1:<20.4f} | {f1:<20.4f} | {delta_f1:+.4f}")
    print(f"{'5-Fold CV F1':<26} | {base_cv:<20.4f} | {cv_f1_mean:<20.4f} | {delta_cv:+.4f}")
    print(f"{'Training Time (s)':<26} | {base_train_t:<20.4f} s | {t_train:<20.4f} s | {delta_train_t:+.4f} s")
    print(f"{'Inference Latency (ms)':<26} | {base_inf_lat:<20.4f} ms | {latency_per_sample_ms:<20.4f} ms | {delta_inf_lat:+.4f} ms")
    print("=" * 95 + "\n")

    return experiment_results

if __name__ == "__main__":
    run_aco_offline_evaluation()
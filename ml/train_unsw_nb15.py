import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)
from sklearn.model_selection import cross_val_score

from dataset_loader import DatasetLoader

def run_unsw_nb15_training(sample_size=10000):
    print("=" * 95)
    print(" AegisAI — UNSW-NB15 Intrusion Detection Benchmark (Focus: Ensemble Learning & Combined Voting)")
    print("=" * 95)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models", "unsw_nb15")
    cm_dir = os.path.join(models_dir, "confusion_matrices")
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(cm_dir, exist_ok=True)

    # 1. Load UNSW-NB15 dataset (laptop-friendly representative stratified sample)
    loader = DatasetLoader(dataset_type="UNSW_NB15", test_size=0.2, random_state=42, sample_size=sample_size)
    splits = loader.get_scaled_splits()

    X_train = splits["X_train"]
    X_test = splits["X_test"]
    X_train_scaled = splits["X_train_scaled"]
    X_test_scaled = splits["X_test_scaled"]
    y_train = splits["y_train"]
    y_test = splits["y_test"]
    scaler = splits["scaler"]
    feature_names = splits["feature_names"]
    label_encoders = splits["label_encoders"]

    # Save fitted scaler and label encoders for UNSW-NB15
    joblib.dump(scaler, os.path.join(models_dir, "scaler.pkl"))
    joblib.dump(label_encoders, os.path.join(models_dir, "encoders.pkl"))
    joblib.dump(feature_names, os.path.join(models_dir, "feature_names.pkl"))
    print(f"[+] Saved UNSW-NB15 StandardScaler and LabelEncoders to {models_dir}\n")

    # 2. Base Model Instantiations for Individual and Ensemble Use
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

    combined_voting = VotingClassifier(
        estimators=[("rf", rf_base), ("xgb", xgb_base)],
        voting="soft",
        n_jobs=-1
    )

    # 3. Complete Benchmark Configuration
    models_config = {
        # --- Primary Focus: Ensemble Learning Models ---
        "XGBoost": {
            "model": xgb_base,
            "use_scaled": False,
            "filename": "xgboost.pkl",
            "type_key": "XGBOOST",
            "category": "Ensemble (Gradient Boosting)",
            "description": "Gradient Boosted Decision Trees with regularized learning objective",
            "hyperparameters": {
                "n_estimators": 100,
                "max_depth": 6,
                "learning_rate": 0.1,
                "eval_metric": "logloss",
                "random_state": 42
            }
        },
        "Random Forest": {
            "model": rf_base,
            "use_scaled": False,
            "filename": "random_forest.pkl",
            "type_key": "RANDOM_FOREST",
            "category": "Ensemble (Bagging)",
            "description": "100 Decision Trees with Bootstrap Aggregation and feature sub-sampling",
            "hyperparameters": {
                "n_estimators": 100,
                "max_depth": 12,
                "criterion": "gini",
                "random_state": 42
            }
        },
        "RF + XGBoost Ensemble": {
            "model": combined_voting,
            "use_scaled": False,
            "filename": "rf_xgb_ensemble.pkl",
            "type_key": "RF_XGB_ENSEMBLE",
            "category": "Combined Ensemble (Soft Voting)",
            "description": "Soft Voting probability fusion: P(y=1) = 0.5*P_RF + 0.5*P_XGB",
            "hyperparameters": {
                "voting": "soft",
                "weights": [1, 1],
                "base_estimators": ["Random Forest (100 trees)", "XGBoost (100 estimators)"]
            }
        },
        # --- Baseline Comparison Models ---
        "Decision Tree": {
            "model": DecisionTreeClassifier(max_depth=12, criterion="gini", random_state=42),
            "use_scaled": False,
            "filename": "decision_tree.pkl",
            "type_key": "DECISION_TREE",
            "category": "Baseline (Single Tree)",
            "description": "Single CART Decision Tree with Gini impurity splitting",
            "hyperparameters": {
                "max_depth": 12,
                "criterion": "gini",
                "random_state": 42
            }
        },
        "MLP Neural Network": {
            "model": MLPClassifier(
                hidden_layer_sizes=(64, 32),
                activation="relu",
                solver="adam",
                max_iter=500,
                random_state=42
            ),
            "use_scaled": True,
            "filename": "mlp.pkl",
            "type_key": "MLP",
            "category": "Baseline (Neural Network)",
            "description": "Multi-Layer Perceptron (2 Hidden Layers: 64 & 32 ReLU neurons)",
            "hyperparameters": {
                "hidden_layer_sizes": [64, 32],
                "activation": "relu",
                "solver": "adam",
                "max_iter": 500,
                "random_state": 42
            }
        },
        "Support Vector Machine (SVM)": {
            "model": SVC(kernel="rbf", C=1.0, probability=True, random_state=42, max_iter=3000),
            "use_scaled": True,
            "filename": "svm.pkl",
            "type_key": "SVM",
            "category": "Baseline (Kernel Method)",
            "description": "RBF Kernel Support Vector Machine with Standardized Features",
            "hyperparameters": {
                "kernel": "rbf",
                "C": 1.0,
                "probability": True,
                "max_iter": 3000,
                "random_state": 42
            }
        }
    }

    results = []
    comparison_dict = {
        "benchmark_dataset": "UNSW-NB15",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset_summary": loader.get_summary(),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "feature_count": len(feature_names),
        "models": {}
    }

    best_model_name = None
    best_type_key = None
    best_f1 = -1.0
    best_recall = -1.0

    print(f"{'Model Architecture':<32} | {'Category':<24} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1 Score':<8} | {'Train(s)':<8} | {'Inf(ms)':<8}")
    print("-" * 128)

    for name, cfg in models_config.items():
        clf = cfg["model"]
        use_scaled = cfg["use_scaled"]
        filename = cfg["filename"]
        type_key = cfg["type_key"]
        category = cfg["category"]

        X_tr = X_train_scaled if use_scaled else X_train
        X_te = X_test_scaled if use_scaled else X_test

        # 1. Measure Training Time
        t_start = time.perf_counter()
        clf.fit(X_tr, y_train)
        t_train = time.perf_counter() - t_start

        # 2. Measure Inference Latency per sample
        t_inf_start = time.perf_counter()
        y_pred = clf.predict(X_te)
        t_inf_total = time.perf_counter() - t_inf_start
        latency_per_sample_ms = (t_inf_total / len(X_te)) * 1000.0

        # 3. Calculate Standard Metrics
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)

        # 4. 5-Fold Stratified Cross-Validation
        try:
            cv_scores = cross_val_score(clf, X_tr, y_train, cv=5, scoring="f1")
            cv_mean = float(np.mean(cv_scores))
        except Exception:
            cv_mean = f1

        # 5. Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()

        # Save Confusion Matrix Plot
        try:
            fig, ax = plt.subplots(figsize=(4, 3))
            disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
            disp.plot(cmap="Blues", ax=ax, colorbar=False)
            ax.set_title(f"UNSW-NB15 — {name}\nConfusion Matrix", fontsize=10)
            plt.tight_layout()
            cm_img_path = os.path.join(cm_dir, f"{filename.replace('.pkl', '')}_cm.png")
            plt.savefig(cm_img_path, dpi=120)
            plt.close(fig)
        except Exception as e:
            print(f"[!] Warning: Plot error for {name}: {e}")

        # 6. Save Serialized Model
        model_save_path = os.path.join(models_dir, filename)
        joblib.dump(clf, model_save_path)

        model_result = {
            "model_name": name,
            "type_key": type_key,
            "category": category,
            "description": cfg["description"],
            "hyperparameters": cfg["hyperparameters"],
            "requires_scaling": use_scaled,
            "model_file": filename,
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "cv_f1_mean": round(float(cv_mean), 4),
            "training_time_seconds": round(float(t_train), 4),
            "inference_latency_ms": round(float(latency_per_sample_ms), 4),
            "confusion_matrix": {
                "true_negatives": int(tn),
                "false_positives": int(fp),
                "false_negatives": int(fn),
                "true_positives": int(tp)
            }
        }

        results.append(model_result)
        comparison_dict["models"][type_key] = model_result

        print(f"{name:<32} | {category:<24} | {acc:<8.4f} | {prec:<9.4f} | {rec:<8.4f} | {f1:<8.4f} | {t_train:<8.4f} | {latency_per_sample_ms:<8.4f}")

        # Best Model selection based on F1 and Recall (Intrusion Catch Rate)
        if f1 > best_f1 or (f1 == best_f1 and rec > best_recall):
            best_f1 = f1
            best_recall = rec
            best_model_name = name
            best_type_key = type_key

    print("-" * 128)

    comparison_dict["best_model"] = {
        "model_name": best_model_name,
        "type_key": best_type_key,
        "f1_score": round(float(best_f1), 4),
        "recall": round(float(best_recall), 4),
        "selection_rationale": "Ranked highest in F1-score and attack detection recall on UNSW-NB15 under the evaluated configuration."
    }

    json_path = os.path.join(models_dir, "model_comparison.json")
    with open(json_path, "w") as f:
        json.dump(comparison_dict, f, indent=2)

    print(f"\n[+] UNSW-NB15 Benchmark Comparison saved to {json_path}")
    print("\n" + "=" * 70)
    print(f"  HIGHEST PERFORMING MODEL : {best_model_name} ({best_type_key})")
    print(f"  F1 SCORE                 : {best_f1:.4f}")
    print(f"  RECALL (ATTACK CATCH)    : {best_recall:.4f}")
    print("=" * 70 + "\n")

    return comparison_dict

if __name__ == "__main__":
    run_unsw_nb15_training(sample_size=10000)
import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier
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

def run_multi_model_evaluation():
    print("=" * 80)
    print(" AegisAI Multi-Model Machine Learning Evaluation & Comparison Pipeline")
    print("=" * 80)

    # 1. Ensure models directory exists
    models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
    cm_dir = os.path.join(models_dir, "confusion_matrices")
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(cm_dir, exist_ok=True)

    # 2. Load dataset and generate splits
    loader = DatasetLoader(dataset_path="synthetic_traffic.csv", test_size=0.2, random_state=42)
    splits = loader.get_scaled_splits()

    X_train = splits["X_train"]
    X_test = splits["X_test"]
    X_train_scaled = splits["X_train_scaled"]
    X_test_scaled = splits["X_test_scaled"]
    y_train = splits["y_train"]
    y_test = splits["y_test"]
    scaler = splits["scaler"]

    # Save fitted scaler
    joblib.dump(scaler, os.path.join(models_dir, "scaler.pkl"))
    print(f"[+] Saved StandardScaler to {os.path.join(models_dir, 'scaler.pkl')}\n")

    # 3. Define the 5 Models to Evaluate
    models_config = {
        "Random Forest": {
            "model": RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
            "use_scaled": False,
            "filename": "random_forest.pkl",
            "type_key": "RANDOM_FOREST",
            "description": "Ensemble of 100 Decision Trees with bootstrap bagging (Baseline)"
        },
        "Decision Tree": {
            "model": DecisionTreeClassifier(max_depth=10, criterion="gini", random_state=42),
            "use_scaled": False,
            "filename": "decision_tree.pkl",
            "type_key": "DECISION_TREE",
            "description": "Single CART Decision Tree with Gini impurity splitting"
        },
        "Support Vector Machine (SVM)": {
            "model": SVC(kernel="rbf", C=1.0, probability=True, random_state=42),
            "use_scaled": True,
            "filename": "svm.pkl",
            "type_key": "SVM",
            "description": "Radial Basis Function (RBF) Kernel SVM with probability calibration"
        },
        "XGBoost": {
            "model": XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                eval_metric="logloss",
                random_state=42
            ),
            "use_scaled": False,
            "filename": "xgboost.pkl",
            "type_key": "XGBOOST",
            "description": "Extreme Gradient Boosted Trees with regularized objective"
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
            "description": "Multi-Layer Perceptron (2 Hidden Layers: 64 & 32 ReLU neurons)"
        }
    }

    results = []
    comparison_dict = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": loader.get_summary(),
        "models": {}
    }

    best_model_name = None
    best_f1 = -1.0
    best_recall = -1.0

    print(f"{'Model':<30} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1 Score':<8} | {'Train(s)':<8} | {'Inf(ms)':<8}")
    print("-" * 92)

    for name, cfg in models_config.items():
        clf = cfg["model"]
        use_scaled = cfg["use_scaled"]
        filename = cfg["filename"]
        type_key = cfg["type_key"]

        X_tr = X_train_scaled if use_scaled else X_train
        X_te = X_test_scaled if use_scaled else X_test

        # Measure training time
        t_start = time.perf_counter()
        clf.fit(X_tr, y_train)
        t_train = time.perf_counter() - t_start

        # Measure inference latency
        t_inf_start = time.perf_counter()
        y_pred = clf.predict(X_te)
        t_inf_total = time.perf_counter() - t_inf_start
        latency_per_sample_ms = (t_inf_total / len(X_te)) * 1000.0

        # Calculate standard evaluation metrics
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)

        # 5-fold cross-validation
        cv_scores = cross_val_score(clf, X_tr, y_train, cv=5, scoring="f1")
        cv_mean = float(np.mean(cv_scores))

        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()

        # Generate & save confusion matrix plot
        try:
            fig, ax = plt.subplots(figsize=(4, 3))
            disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
            disp.plot(cmap="Blues", ax=ax, colorbar=False)
            ax.set_title(f"{name}\nConfusion Matrix", fontsize=10)
            plt.tight_layout()
            cm_img_path = os.path.join(cm_dir, f"{filename.replace('.pkl', '')}_cm.png")
            plt.savefig(cm_img_path, dpi=120)
            plt.close(fig)
        except Exception as e:
            print(f"[!] Warning: Plot error for {name}: {e}")

        # Save model pickle
        model_save_path = os.path.join(models_dir, filename)
        joblib.dump(clf, model_save_path)

        # Record metrics
        model_result = {
            "model_name": name,
            "type_key": type_key,
            "description": cfg["description"],
            "requires_scaling": use_scaled,
            "model_file": filename,
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "cv_f1_mean": round(cv_mean, 4),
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

        print(f"{name:<30} | {acc:<8.4f} | {prec:<9.4f} | {rec:<8.4f} | {f1:<8.4f} | {t_train:<8.4f} | {latency_per_sample_ms:<8.4f}")

        # Best model determination based on F1 score and Recall
        # (High recall is vital to minimize undetected intrusions)
        if f1 > best_f1 or (f1 == best_f1 and rec > best_recall):
            best_f1 = f1
            best_recall = rec
            best_model_name = name
            best_type_key = type_key

    print("-" * 92)

    # 4. Save comparison JSON
    comparison_dict["best_model"] = {
        "model_name": best_model_name,
        "type_key": best_type_key,
        "f1_score": round(float(best_f1), 4),
        "recall": round(float(best_recall), 4),
        "selection_rationale": "Selected based on highest F1-score and maximum intrusion detection Recall."
    }

    json_path = os.path.join(models_dir, "model_comparison.json")
    with open(json_path, "w") as f:
        json.dump(comparison_dict, f, indent=2)

    print(f"\n[+] Multi-Model Evaluation Summary saved to {json_path}")
    print("\n" + "=" * 60)
    print(f"  BEST MODEL   : {best_model_name} ({best_type_key})")
    print(f"  F1 SCORE     : {best_f1:.4f}")
    print(f"  RECALL       : {best_recall:.4f}")
    print("=" * 60 + "\n")

    return comparison_dict

if __name__ == "__main__":
    run_multi_model_evaluation()
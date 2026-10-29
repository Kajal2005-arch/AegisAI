import os
import time
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.feature_selection import mutual_info_classif, RFE
from sklearn.tree import DecisionTreeClassifier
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

def run_feature_selection_comparison():
    print("=" * 125)
    print(" AegisAI — Offline Research Experiment: Feature Selection Methods Comparison (UNSW-NB15)")
    print("=" * 125)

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
    all_feature_names = splits["feature_names"]

    print(f"[+] Loaded UNSW-NB15: {len(X_train)} train records, {len(X_test)} test records")
    print(f"[+] Total original features: {len(all_feature_names)}\n")

    target_k = 20
    feature_sets = {}

    # Method 1: All 42 Features (Baseline)
    feature_sets["All 42 Features"] = {
        "method_name": "All Features (No Selection)",
        "features": all_feature_names,
        "count": len(all_feature_names)
    }

    # Method 2: ACO-Selected Features (Loaded from existing validated JSON)
    aco_json_path = os.path.join(models_dir, "aco_selected_features.json")
    if os.path.exists(aco_json_path):
        with open(aco_json_path, "r") as f:
            aco_data = json.load(f)
            aco_feats = aco_data["selected_feature_names"]
    else:
        # Fallback if file missing
        aco_feats = ['dur', 'service', 'spkts', 'sbytes', 'sttl', 'dttl', 'dload', 'sinpkt', 'dinpkt', 'swin', 'dwin', 'smean', 'dmean', 'ct_state_ttl', 'ct_src_dport_ltm', 'ct_dst_sport_ltm', 'ct_dst_src_ltm', 'ct_flw_http_mthd', 'ct_src_ltm', 'ct_srv_dst']

    feature_sets["ACO (Ant Colony Optimization)"] = {
        "method_name": "Ant Colony Optimization (ACO)",
        "features": aco_feats,
        "count": len(aco_feats)
    }

    # Method 3: Information Gain / Mutual Information (strictly on X_train)
    print(f"[*] Computing Information Gain (Mutual Information) on {len(X_train)} training records...")
    mi_scores = mutual_info_classif(X_train, y_train, random_state=42)
    top_mi_indices = np.argsort(mi_scores)[::-1][:target_k]
    mi_feats = [all_feature_names[i] for i in top_mi_indices]
    feature_sets["Information Gain (Mutual Info)"] = {
        "method_name": "Information Gain / Mutual Information",
        "features": mi_feats,
        "count": len(mi_feats)
    }

    # Method 4: Recursive Feature Elimination (RFE) (strictly on X_train)
    print(f"[*] Computing Recursive Feature Elimination (RFE) on training records...")
    rfe_estimator = RandomForestClassifier(n_estimators=50, max_depth=6, random_state=42, n_jobs=-1)
    rfe = RFE(estimator=rfe_estimator, n_features_to_select=target_k, step=2)
    rfe.fit(X_train, y_train)
    rfe_feats = [all_feature_names[i] for i in np.where(rfe.support_)[0]]
    feature_sets["RFE (Recursive Feature Elimination)"] = {
        "method_name": "Recursive Feature Elimination (RFE)",
        "features": rfe_feats,
        "count": len(rfe_feats)
    }

    # Method 5: XGBoost Feature Importance (Gini/Gain) (strictly on X_train)
    print(f"[*] Computing XGBoost Feature Importance on training records...")
    xgb_selector = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss", random_state=42, n_jobs=-1)
    xgb_selector.fit(X_train, y_train)
    xgb_importances = xgb_selector.feature_importances_
    top_xgb_indices = np.argsort(xgb_importances)[::-1][:target_k]
    xgb_fi_feats = [all_feature_names[i] for i in top_xgb_indices]
    feature_sets["XGBoost Feature Importance"] = {
        "method_name": "XGBoost Importance Ranking",
        "features": xgb_fi_feats,
        "count": len(xgb_fi_feats)
    }

    # 2. Evaluate All Feature Subsets using the Unified Classifier: RF + XGBoost Soft Voting
    print("\n[*] Evaluating each feature subset on the untouched 2,000-sample test set using RF + XGBoost Soft Voting...\n")

    results_table = []
    comparison_dict = {
        "experiment_name": "UNSW-NB15 Feature Selection Methods Comparison",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "total_original_features": len(all_feature_names),
        "target_reduced_features": target_k,
        "unified_classifier": "VotingClassifier([('rf', RF), ('xgb', XGB)], voting='soft', weights=[1, 1])",
        "methods": {}
    }

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    for name, f_info in feature_sets.items():
        selected_cols = f_info["features"]
        X_tr_sub = X_train[selected_cols]
        X_te_sub = X_test[selected_cols]

        rf_clf = RandomForestClassifier(n_estimators=100, max_depth=12, criterion="gini", random_state=42, n_jobs=-1)
        xgb_clf = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss", random_state=42, n_jobs=-1)
        ensemble = VotingClassifier(estimators=[("rf", rf_clf), ("xgb", xgb_clf)], voting="soft", n_jobs=-1)

        # Measure Training Time
        t_start = time.perf_counter()
        ensemble.fit(X_tr_sub, y_train)
        t_train = time.perf_counter() - t_start

        # Measure Inference Latency
        t_inf_start = time.perf_counter()
        y_pred = ensemble.predict(X_te_sub)
        t_inf_total = time.perf_counter() - t_inf_start
        latency_ms = (t_inf_total / len(X_te_sub)) * 1000.0

        y_proba = ensemble.predict_proba(X_te_sub)[:, 1]

        # Calculate Metrics
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc = roc_auc_score(y_test, y_proba)

        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0

        # 5-Fold Stratified CV F1
        cv_scores = cross_val_score(ensemble, X_tr_sub, y_train, cv=skf, scoring="f1", n_jobs=-1)
        cv_f1 = float(np.mean(cv_scores))

        method_res = {
            "method_name": f_info["method_name"],
            "feature_count": f_info["count"],
            "selected_features": selected_cols,
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "roc_auc": round(float(auc), 4),
            "cv_f1_mean": round(float(cv_f1), 4),
            "fpr": round(float(fpr), 4),
            "fnr": round(float(fnr), 4),
            "training_time_seconds": round(float(t_train), 4),
            "inference_latency_ms": round(float(latency_ms), 4),
            "confusion_matrix": {"true_negatives": int(tn), "false_positives": int(fp), "false_negatives": int(fn), "true_positives": int(tp)}
        }

        comparison_dict["methods"][name] = method_res
        results_table.append((name, f_info["count"], acc, prec, rec, f1, auc, cv_f1, fpr, fnr, t_train, latency_ms))

    # Save Comparison JSON
    output_json_path = os.path.join(models_dir, "feature_selection_comparison.json")
    with open(output_json_path, "w") as f:
        json.dump(comparison_dict, f, indent=2)
    print(f"[+] Feature selection comparison results saved to: {output_json_path}\n")

    # 3. Print Comparison Table
    print("=" * 145)
    print("                             UNSW-NB15 FEATURE SELECTION COMPARISON TABLE (TEST SET N=2,000)")
    print("=" * 145)
    print(f"{'Feature Selection Method':<36} | {'Features':<8} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1-Score':<8} | {'ROC-AUC':<8} | {'5-Fold CV':<9} | {'FPR':<7} | {'Train(s)'}")
    print("-" * 145)
    for row in results_table:
        name, count, acc, prec, rec, f1, auc, cv_f1, fpr, fnr, t_train, lat = row
        print(f"{name:<36} | {count:<8} | {acc:<8.4f} | {prec:<9.4f} | {rec:<8.4f} | {f1:<8.4f} | {auc:<8.4f} | {cv_f1:<9.4f} | {fpr:<7.4f} | {t_train:<8.4f}")
    print("=" * 145 + "\n")

    return comparison_dict

if __name__ == "__main__":
    run_feature_selection_comparison()
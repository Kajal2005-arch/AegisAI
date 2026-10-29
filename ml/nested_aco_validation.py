"""
AegisAI — Nested Unconstrained ACO Feature Selection Validation
===============================================================
Research Protocol & Methodological Rigor:
1. Exact Unconstrained ACO Pipeline (Option A):
   - Directly reuses the exact AntColonyFeatureSelector implementation from ml/aco_feature_selection.py.
   - Independent Bernoulli feature inclusion without artificial cardinality constraints.
   - Unconstrained feature subset exploration (emergent subset sizes).
   
2. Data Isolation & Anti-Leakage Protocol:
   - Outer Stratified 5-Fold Cross-Validation strictly on the 8,000-sample training partition.
   - Final 2,000-sample holdout test partition remains 100% untouched and isolated.
   - For each outer fold:
     * Outer training partition (N = 6,400 samples)
     * Outer validation partition (N = 1,600 samples - strictly isolated)
     * ANOVA F-values (heuristics) and ACO inner 3-fold CV are computed ONLY on the outer training partition.
     * Downstream classifiers (Random Forest & XGBoost) are fitted strictly on the outer training partition.
     * Soft voting ensemble evaluated strictly on the outer validation partition.

3. Verified Hyperparameters:
   - ACO: num_ants=10, max_iter=10, alpha=1.0, beta=1.0, evaporation_rate=0.2, tau_min=0.05, tau_max=5.0, q=1.0
   - Evaluator: DecisionTreeClassifier(max_depth=6, random_state=42), 3-fold Stratified CV
   - Downstream Random Forest: n_estimators=100, max_depth=12, criterion='gini', random_state=42, n_jobs=-1
   - Downstream XGBoost: n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric='logloss', random_state=42, n_jobs=-1
   - Soft Voting Fusion: P(Attack) = 0.5 * P(RF) + 0.5 * P(XGBoost), threshold = 0.5
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
import scipy.stats as stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import StratifiedKFold
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

# Add parent directory to import dataset loader and verified ACO selector
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(r"C:\Users\Kajol\AegisAI")
from ml.dataset_loader import DatasetLoader
from ml.aco_feature_selection import AntColonyFeatureSelector

# ---------------------------------------------------------------------------
# Setup Paths & Directories
# ---------------------------------------------------------------------------
BASE_DIR = r"C:\Users\Kajol\AegisAI"
OUTPUT_DIR = os.path.join(BASE_DIR, "models", "unsw_nb15", "nested_aco_validation")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Statistical Summary Computation Helper (Mean, Std, Min, Max, 95% CI)
# ---------------------------------------------------------------------------
def compute_summary_stats(values, confidence=0.95):
    arr = np.array(values, dtype=float)
    n = len(arr)
    mean_val = float(np.mean(arr))
    std_val = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    min_val = float(np.min(arr))
    max_val = float(np.max(arr))
    t_crit = float(stats.t.ppf((1 + confidence) / 2.0, df=n - 1)) if n > 1 else 0.0
    sem = std_val / np.sqrt(n) if n > 0 else 0.0
    ci_margin = float(t_crit * sem)
    return {
        "mean": round(mean_val, 6),
        "std": round(std_val, 6),
        "min": round(min_val, 6),
        "max": round(max_val, 6),
        "ci_95": [round(mean_val - ci_margin, 6), round(mean_val + ci_margin, 6)],
        "ci_margin": round(ci_margin, 6),
        "t_critical": round(t_crit, 4),
        "sample_size": n
    }


# ---------------------------------------------------------------------------
# Main Nested Cross-Validation Engine
# ---------------------------------------------------------------------------
def run_nested_unconstrained_aco_validation():
    print("=" * 105)
    print(" AegisAI - NESTED UNCONSTRAINED ACO FEATURE-SELECTION VALIDATION (UNSW-NB15 BENCHMARK)")
    print(" Protocol: Outer Stratified 5-Fold Cross-Validation with Independent Inner ACO Search")
    print("=" * 105)

    # 1. Load Dataset Splits
    print("\n[+] Loading benchmark dataset via DatasetLoader (UNSW-NB15, 10,000 samples, random_state=42)...")
    loader = DatasetLoader(
        dataset_type="UNSW_NB15",
        test_size=0.2,
        random_state=42,
        sample_size=10000
    )
    splits = loader.get_scaled_splits()

    X_train = splits["X_train"]  # pandas DataFrame, 8,000 samples, 42 features
    y_train = splits["y_train"]  # pandas Series, 8,000 samples
    X_test = splits["X_test"]    # strictly untouched holdout set (2,000 samples)
    y_test = splits["y_test"]
    feature_names = splits["feature_names"]

    print(f"    - Training partition (for nested CV): {len(X_train)} samples, {len(feature_names)} features")
    print(f"    - Holdout test partition (untouched): {len(X_test)} samples (VERIFIED: STRICTLY ISOLATED)")
    print(f"    - Class distribution in training: NORMAL={sum(y_train == 0)}, ATTACK={sum(y_train == 1)}")

    # 2. Setup Outer Stratified 5-Fold Cross-Validation
    n_splits = 5
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    y_train_arr = np.array(y_train)

    fold_metrics = []
    fold_selected_features_dict = {}

    print(f"\n[+] Initializing Outer Stratified 5-Fold Cross-Validation...")
    print("-" * 105)

    start_all = time.time()

    for fold_idx, (train_idx, val_idx) in enumerate(skf.split(X_train, y_train_arr)):
        fold_num = fold_idx + 1
        X_tr_df, y_tr = X_train.iloc[train_idx], y_train_arr[train_idx]
        X_val_df, y_val = X_train.iloc[val_idx], y_train_arr[val_idx]

        print(f"\n" + "=" * 85)
        print(f"[*] OUTER FOLD {fold_num}/{n_splits}")
        print(f"    - Outer Train Partition      : {len(X_tr_df)} samples")
        print(f"    - Outer Validation Partition : {len(X_val_df)} samples (STRICTLY ISOLATED)")
        print("=" * 85)

        # Step 1: Execute Exact Unconstrained AntColonyFeatureSelector strictly on outer training partition
        t_aco_start = time.perf_counter()
        aco = AntColonyFeatureSelector(
            num_ants=10,
            max_iter=10,
            alpha=1.0,
            beta=1.0,
            evaporation_rate=0.2,
            tau_min=0.05,
            tau_max=5.0,
            q=1.0,
            cv_folds=3,
            random_state=42 + fold_idx
        )
        selected_features = aco.fit(X_tr_df, y_tr, feature_names)
        t_aco = time.perf_counter() - t_aco_start
        best_fitness = aco.best_fitness

        fold_selected_features_dict[f"fold_{fold_num}"] = {
            "selected_features": selected_features,
            "selected_features_count": len(selected_features),
            "aco_best_fitness": round(float(best_fitness), 4),
            "aco_search_time_seconds": round(float(t_aco), 2)
        }

        print(f"\n[+] Fold {fold_num} ACO Feature Selection Summary:")
        print(f"    - Selected Feature Count : {len(selected_features)}/42")
        print(f"    - ACO Best Train CV F1   : {best_fitness:.4f}")
        print(f"    - ACO Search Duration    : {t_aco:.2f}s")
        print(f"    - Selected Feature Names : {selected_features}")

        # Step 2: Slice outer training and outer validation data strictly to the selected feature subset
        X_tr_sub = X_tr_df[selected_features]
        X_val_sub = X_val_df[selected_features]

        # Step 3: Train Random Forest and XGBoost strictly on outer training partition
        t_model_start = time.perf_counter()
        rf = RandomForestClassifier(
            n_estimators=100,
            max_depth=12,
            criterion="gini",
            random_state=42,
            n_jobs=-1
        )
        xgb = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            eval_metric="logloss",
            random_state=42,
            n_jobs=-1
        )
        rf.fit(X_tr_sub, y_tr)
        xgb.fit(X_tr_sub, y_tr)
        t_model = time.perf_counter() - t_model_start

        # Step 4: Soft Probability Averaging on Outer Validation Partition
        t_inf_start = time.perf_counter()
        p_rf_val = rf.predict_proba(X_val_sub)[:, 1]
        p_xgb_val = xgb.predict_proba(X_val_sub)[:, 1]
        p_ens_val = 0.5 * p_rf_val + 0.5 * p_xgb_val
        y_pred = (p_ens_val >= 0.5).astype(int)
        t_inf = time.perf_counter() - t_inf_start
        latency_us = (t_inf / len(X_val_sub)) * 1e6

        # Step 5: Calculate Validation Metrics
        acc = accuracy_score(y_val, y_pred)
        prec = precision_score(y_val, y_pred, zero_division=0)
        rec = recall_score(y_val, y_pred, zero_division=0)
        f1 = f1_score(y_val, y_pred, zero_division=0)
        try:
            auc = roc_auc_score(y_val, p_ens_val)
        except Exception:
            auc = 0.5

        tn, fp, fn, tp = confusion_matrix(y_val, y_pred).ravel()
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0

        fold_record = {
            "fold": fold_num,
            "outer_train_samples": len(X_tr_df),
            "outer_val_samples": len(X_val_df),
            "selected_feature_count": len(selected_features),
            "selected_features": selected_features,
            "aco_best_fitness": round(float(best_fitness), 4),
            "accuracy": round(float(acc), 6),
            "precision": round(float(prec), 6),
            "recall": round(float(rec), 6),
            "f1_score": round(float(f1), 6),
            "roc_auc": round(float(auc), 6),
            "fpr": round(float(fpr), 6),
            "fnr": round(float(fnr), 6),
            "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
            "aco_search_time_seconds": round(float(t_aco), 3),
            "downstream_train_time_seconds": round(float(t_model), 3),
            "inference_latency_microseconds": round(float(latency_us), 2)
        }
        fold_metrics.append(fold_record)

        print(f"\n[+] Fold {fold_num} Validation Performance:")
        print(f"    Accuracy  = {acc:.4f} ({acc*100:.2f}%)")
        print(f"    Precision = {prec:.4f} ({prec*100:.2f}%)")
        print(f"    Recall    = {rec:.4f} ({rec*100:.2f}%)")
        print(f"    F1-Score  = {f1:.4f} ({f1*100:.2f}%)")
        print(f"    ROC-AUC   = {auc:.4f}")
        print(f"    FPR       = {fpr:.4f} ({fpr*100:.2f}%)")
        print(f"    FNR       = {fnr:.4f} ({fnr*100:.2f}%)")
        print(f"    CM        = [TN={tn}, FP={fp}, FN={fn}, TP={tp}]")

    total_cv_duration = time.time() - start_all
    print("\n" + "=" * 105)
    print(f"[+] Nested Stratified 5-Fold Cross-Validation Completed in {total_cv_duration:.2f}s")
    print("=" * 105)

    # ---------------------------------------------------------------------------
    # 3. Compute Summary Statistics Across the 5 Outer Folds
    # ---------------------------------------------------------------------------
    eval_metrics = ["accuracy", "precision", "recall", "f1_score", "roc_auc", "fpr", "fnr", "selected_feature_count"]
    summary_stats = {m: compute_summary_stats([f[m] for f in fold_metrics], confidence=0.95) for m in eval_metrics}

    print("\n" + "=" * 105)
    print(" NESTED UNCONSTRAINED ACO VALIDATION SUMMARY STATISTICS (5 OUTER FOLDS)")
    print("=" * 105)
    print(f"{'Metric':<24} | {'Mean +- Std':<22} | {'95% Confidence Interval':<28} | {'Min / Max Range':<20}")
    print("-" * 105)
    for m in eval_metrics:
        st = summary_stats[m]
        mean_s = f"{st['mean']:.4f} +- {st['std']:.4f}"
        ci_s = f"[{st['ci_95'][0]:.4f}, {st['ci_95'][1]:.4f}]"
        rng_s = f"{st['min']:.4f} - {st['max']:.4f}"
        print(f"{m.upper():<24} | {mean_s:<22} | {ci_s:<28} | {rng_s:<20}")

    # ---------------------------------------------------------------------------
    # 4. Feature Selection Stability Analysis
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 105)
    print(" FEATURE SELECTION STABILITY ANALYSIS")
    print("=" * 105)

    # Feature selection frequency across folds
    feature_counts = {feat: 0 for feat in feature_names}
    for fold_k, info in fold_selected_features_dict.items():
        for f in info["selected_features"]:
            feature_counts[f] += 1

    stability_records = []
    for f in feature_names:
        cnt = feature_counts[f]
        pct = (cnt / n_splits) * 100.0
        stability_records.append({
            "feature_name": f,
            "fold_count": cnt,
            "total_folds": n_splits,
            "selection_frequency_percentage": round(pct, 2),
            "selection_fraction": f"{cnt}/{n_splits}"
        })

    stability_records.sort(key=lambda x: (x["fold_count"], x["feature_name"]), reverse=True)

    print(f"{'Feature Name':<25} | {'Fold Count':<12} | {'Selection Frequency (%)':<25}")
    print("-" * 70)
    for r in stability_records:
        if r["fold_count"] > 0:
            print(f"{r['feature_name']:<25} | {r['selection_fraction']:<12} | {r['selection_frequency_percentage']:<25.1f}%")

    # Complete 5x5 Pairwise Jaccard Similarity Matrix
    jaccard_matrix = np.zeros((n_splits, n_splits))
    fold_keys = [f"fold_{i+1}" for i in range(n_splits)]
    pairwise_jaccard_list = []
    pairwise_jaccard_values = []

    for i in range(n_splits):
        for j in range(n_splits):
            set_i = set(fold_selected_features_dict[fold_keys[i]]["selected_features"])
            set_j = set(fold_selected_features_dict[fold_keys[j]]["selected_features"])
            jaccard = len(set_i.intersection(set_j)) / len(set_i.union(set_j))
            jaccard_matrix[i, j] = jaccard
            if i < j:
                pairwise_jaccard_values.append(jaccard)
                pairwise_jaccard_list.append({
                    "fold_a": fold_keys[i],
                    "fold_b": fold_keys[j],
                    "features_a_count": len(set_i),
                    "features_b_count": len(set_j),
                    "intersection_count": len(set_i.intersection(set_j)),
                    "union_count": len(set_i.union(set_j)),
                    "jaccard_similarity": round(float(jaccard), 4)
                })

    jaccard_summary = compute_summary_stats(pairwise_jaccard_values, confidence=0.95)

    print(f"\n[+] Pairwise Jaccard Similarity Statistics across Fold Feature Subsets (N=10 pairs):")
    print(f"    - Mean Jaccard Similarity   : {jaccard_summary['mean']:.4f} ({jaccard_summary['mean']*100:.2f}%)")
    print(f"    - Std Dev of Jaccard        : {jaccard_summary['std']:.4f}")
    print(f"    - Min / Max Jaccard Range   : {jaccard_summary['min']:.4f} - {jaccard_summary['max']:.4f}")
    print(f"    - 95% Confidence Interval   : [{jaccard_summary['ci_95'][0]:.4f}, {jaccard_summary['ci_95'][1]:.4f}]")

    # ---------------------------------------------------------------------------
    # 5. Export Structured Result Files
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 105)
    print(" EXPORTING STRUCTURED RESULT ARTIFACTS")
    print("=" * 105)

    # 1. nested_aco_results.json
    results_json_path = os.path.join(OUTPUT_DIR, "nested_aco_results.json")
    results_payload = {
        "experiment_name": "Nested Unconstrained ACO Feature-Selection Cross-Validation (UNSW-NB15 Benchmark)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "protocol": "Nested Stratified 5-Fold Cross-Validation on Training Partition (N=8,000)",
        "holdout_test_partition_status": "Strictly Isolated and Untouched (N=2,000)",
        "aco_configuration": {
            "source_implementation": "ml/aco_feature_selection.py",
            "num_ants": 10,
            "max_iterations": 10,
            "alpha": 1.0,
            "beta": 1.0,
            "evaporation_rate": 0.2,
            "tau_min": 0.05,
            "tau_max": 5.0,
            "q": 1.0,
            "initial_pheromones": 1.0,
            "candidate_generation_mechanism": "Independent Bernoulli feature inclusion (unconstrained subset cardinality)",
            "heuristic_calculation": "ANOVA F-values (f_classif) on outer training partition",
            "fitness_evaluator": "Stratified 3-Fold CV F1 with DecisionTreeClassifier(max_depth=6, random_state=42)",
            "random_state": 42
        },
        "downstream_models": {
            "random_forest": "RandomForestClassifier(n_estimators=100, max_depth=12, criterion='gini', random_state=42, n_jobs=-1)",
            "xgboost": "XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric='logloss', random_state=42, n_jobs=-1)",
            "ensemble_fusion": "P(Attack) = 0.5 * P(RF) + 0.5 * P(XGBoost), threshold=0.5"
        },
        "summary_statistics": summary_stats,
        "fold_level_records": fold_metrics,
        "jaccard_similarity_summary": jaccard_summary
    }
    with open(results_json_path, "w") as f:
        json.dump(results_payload, f, indent=2)
    print(f"[+] Saved: {results_json_path}")

    # 2. fold_selected_features.json
    fold_feat_path = os.path.join(OUTPUT_DIR, "fold_selected_features.json")
    with open(fold_feat_path, "w") as f:
        json.dump(fold_selected_features_dict, f, indent=2)
    print(f"[+] Saved: {fold_feat_path}")

    # 3. feature_stability.json
    stability_json_path = os.path.join(OUTPUT_DIR, "feature_stability.json")
    stability_payload = {
        "total_features_candidate": len(feature_names),
        "total_outer_folds": n_splits,
        "selected_feature_count_summary": summary_stats["selected_feature_count"],
        "jaccard_similarity_summary": jaccard_summary,
        "feature_selection_frequency": stability_records,
        "pairwise_fold_jaccard_similarity": pairwise_jaccard_list,
        "jaccard_5x5_matrix": jaccard_matrix.tolist()
    }
    with open(stability_json_path, "w") as f:
        json.dump(stability_payload, f, indent=2)
    print(f"[+] Saved: {stability_json_path}")

    # 4. nested_aco_summary.csv
    csv_path = os.path.join(OUTPUT_DIR, "nested_aco_summary.csv")
    csv_rows = []
    for f in fold_metrics:
        csv_rows.append({
            "Fold": f"Fold {f['fold']}",
            "Number of Selected Features": f['selected_feature_count'],
            "Accuracy": f"{f['accuracy']:.4f}",
            "Precision": f"{f['precision']:.4f}",
            "Recall": f"{f['recall']:.4f}",
            "F1": f"{f['f1_score']:.4f}",
            "ROC-AUC": f"{f['roc_auc']:.4f}",
            "FPR": f"{f['fpr']:.4f}",
            "FNR": f"{f['fnr']:.4f}",
            "ACO Fitness": f"{f['aco_best_fitness']:.4f}"
        })
    csv_rows.append({
        "Fold": "Mean",
        "Number of Selected Features": f"{summary_stats['selected_feature_count']['mean']:.2f}",
        "Accuracy": f"{summary_stats['accuracy']['mean']:.4f}",
        "Precision": f"{summary_stats['precision']['mean']:.4f}",
        "Recall": f"{summary_stats['recall']['mean']:.4f}",
        "F1": f"{summary_stats['f1_score']['mean']:.4f}",
        "ROC-AUC": f"{summary_stats['roc_auc']['mean']:.4f}",
        "FPR": f"{summary_stats['fpr']['mean']:.4f}",
        "FNR": f"{summary_stats['fnr']['mean']:.4f}",
        "ACO Fitness": f"{np.mean([f['aco_best_fitness'] for f in fold_metrics]):.4f}"
    })
    csv_rows.append({
        "Fold": "Std Dev",
        "Number of Selected Features": f"{summary_stats['selected_feature_count']['std']:.2f}",
        "Accuracy": f"{summary_stats['accuracy']['std']:.4f}",
        "Precision": f"{summary_stats['precision']['std']:.4f}",
        "Recall": f"{summary_stats['recall']['std']:.4f}",
        "F1": f"{summary_stats['f1_score']['std']:.4f}",
        "ROC-AUC": f"{summary_stats['roc_auc']['std']:.4f}",
        "FPR": f"{summary_stats['fpr']['std']:.4f}",
        "FNR": f"{summary_stats['fnr']['std']:.4f}",
        "ACO Fitness": f"{np.std([f['aco_best_fitness'] for f in fold_metrics], ddof=1):.4f}"
    })
    df_csv = pd.DataFrame(csv_rows)
    df_csv.to_csv(csv_path, index=False)
    print(f"[+] Saved: {csv_path}")

    # ---------------------------------------------------------------------------
    # 6. Generate Publication Figures
    # ---------------------------------------------------------------------------
    print("\n" + "=" * 105)
    print(" GENERATING PUBLICATION-QUALITY FIGURES")
    print("=" * 105)

    # Figure 1: F1-Score Distribution across 5 Folds
    fig, ax = plt.subplots(figsize=(7, 5), dpi=300)
    f1_vals = [f["f1_score"] for f in fold_metrics]
    bp = ax.boxplot([f1_vals], patch_artist=True, labels=["Nested Unconstrained ACO\n(RF + XGBoost Ensemble)"],
                    medianprops=dict(color="black", linewidth=1.5), widths=0.35)
    bp['boxes'][0].set_facecolor("#4A90E2")
    bp['boxes'][0].set_alpha(0.75)

    x_jitter = np.random.normal(1, 0.025, size=len(f1_vals))
    ax.scatter(x_jitter, f1_vals, color="#D0021B", s=65, zorder=5, label="Individual Outer Folds")
    for i, (x, y) in enumerate(zip(x_jitter, f1_vals)):
        fc = fold_metrics[i]["selected_feature_count"]
        ax.annotate(f"Fold {i+1} ({y:.4f}, {fc} feats)", (x, y), xytext=(8, -2), textcoords="offset points", fontsize=8, fontweight="bold")

    ax.set_title("Nested Unconstrained ACO Cross-Validation: F1 Distribution (N=5 Folds)", fontsize=11, fontweight="bold", pad=12)
    ax.set_ylabel("F1-Score (Validation Partition)", fontsize=10, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_ylim(0.945, 0.975)
    ax.legend(loc="lower right")
    plt.tight_layout()
    fig1_path = os.path.join(OUTPUT_DIR, "nested_aco_f1_distribution.png")
    plt.savefig(fig1_path)
    plt.close()
    print(f"[+] Saved: {fig1_path}")

    # Figure 2: Feature Selection Frequency Bar Chart
    selected_only = [r for r in stability_records if r["fold_count"] > 0]
    fig, ax = plt.subplots(figsize=(9, 6.5), dpi=300)
    feat_labels = [r["feature_name"] for r in selected_only]
    feat_freqs = [r["selection_frequency_percentage"] for r in selected_only]
    y_pos = np.arange(len(feat_labels))

    bar_colors = ["#50E3C2" if freq == 100.0 else ("#4A90E2" if freq >= 60.0 else "#F5A623") for freq in feat_freqs]
    bars = ax.barh(y_pos, feat_freqs, color=bar_colors, edgecolor="black", linewidth=0.7, alpha=0.85)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(feat_labels, fontsize=9, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Selection Frequency Across 5 Folds (%)", fontsize=10, fontweight="bold")
    ax.set_xlim(0, 115)
    ax.set_title("Feature Selection Frequency Across 5 Nested Outer Folds (Unconstrained ACO)", fontsize=11, fontweight="bold", pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    for bar, freq in zip(bars, feat_freqs):
        width = bar.get_width()
        cnt_str = f"{int(round(freq/20))}/5 ({freq:.0f}%)"
        ax.annotate(cnt_str, xy=(width + 1.5, bar.get_y() + bar.get_height()/2),
                    va="center", fontsize=8, fontweight="bold")

    plt.tight_layout()
    fig2_path = os.path.join(OUTPUT_DIR, "nested_aco_feature_frequency.png")
    plt.savefig(fig2_path)
    plt.close()
    print(f"[+] Saved: {fig2_path}")

    # Figure 3: Complete 5x5 Pairwise Jaccard Similarity Heatmap
    fig, ax = plt.subplots(figsize=(7, 6), dpi=300)
    im = ax.imshow(jaccard_matrix * 100, cmap="YlGn", vmin=20.0, vmax=100.0)
    fold_tick_labels = [f"Fold {i+1}\n({fold_metrics[i]['selected_feature_count']} feats)" for i in range(n_splits)]
    ax.set_xticks(np.arange(n_splits))
    ax.set_yticks(np.arange(n_splits))
    ax.set_xticklabels(fold_tick_labels, fontsize=9, fontweight="bold")
    ax.set_yticklabels(fold_tick_labels, fontsize=9, fontweight="bold")

    for i in range(n_splits):
        for j in range(n_splits):
            val = jaccard_matrix[i, j] * 100
            ax.text(j, i, f"{val:.1f}%", ha="center", va="center", color="black" if val < 80 else "white", fontsize=9, fontweight="bold")

    cbar = ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.set_ylabel("Jaccard Similarity (%)", rotation=-90, va="bottom", fontsize=10, fontweight="bold")
    ax.set_title("Pairwise Jaccard Similarity Between Fold Feature Subsets (N=5)", fontsize=11, fontweight="bold", pad=12)
    plt.tight_layout()
    fig3_path = os.path.join(OUTPUT_DIR, "nested_aco_feature_stability.png")
    plt.savefig(fig3_path)
    plt.close()
    print(f"[+] Saved: {fig3_path}")

    print("\n" + "=" * 105)
    print(" NESTED UNCONSTRAINED ACO VALIDATION COMPLETED SUCCESSFULLY")
    print("=" * 105)

    return results_payload


if __name__ == "__main__":
    run_nested_unconstrained_aco_validation()

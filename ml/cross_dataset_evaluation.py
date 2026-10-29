"""
Cross-Dataset Generalization Experiment: UNSW-NB15 vs. CICIDS2017
==================================================================
This module executes a rigorous, leakage-free cross-dataset generalization
experiment across two feature representations and two transfer directions:

Feature Representations:
1. Strict 8-Feature Core (Exact semantic physical invariants)
2. Extended 12-Feature (8 core + 4 approximate semantic mappings)

Transfer Directions:
- Direction A: Train on UNSW-NB15 (8,000 train) -> Test on CICIDS2017 (2,000 test)
- Direction B: Train on CICIDS2017 (8,000 train) -> Test on UNSW-NB15 (2,000 test)

Models Evaluated:
- Random Forest
- XGBoost
- LightGBM
- RF + XGBoost Soft Voting

Anti-Leakage Protocol:
All imputations and transformations are fitted STRICTLY on the source training partition
and applied to the target test partition without target label access.
"""

import os
import time
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, ConfusionMatrixDisplay
)
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier


# ---------------------------------------------------------------------------
# Paths & Setup
# ---------------------------------------------------------------------------
RANDOM_STATE = 42
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")) if "ml" in __file__ else r"C:\Users\Kajol\AegisAI"
MODELS_DIR = os.path.join(BASE_DIR, "models", "cross_dataset")
CM_DIR = os.path.join(MODELS_DIR, "confusion_matrices")

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(CM_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Dataset Loaders & Canonical Feature Alignment
# ---------------------------------------------------------------------------
def load_and_align_unsw_nb15(sample_size=10000, random_state=42):
    """
    Loads UNSW-NB15 dataset and aligns it to canonical 8-core and 12-extended schemas.
    """
    path = os.path.join(BASE_DIR, "data", "UNSW_NB15_testing-set.csv")
    df = pd.read_csv(path)
    
    # Controlled Stratified Sample
    if sample_size and sample_size < len(df):
        df, _ = train_test_split(df, train_size=sample_size, stratify=df["label"], random_state=random_state)
        df = df.reset_index(drop=True)

    y = df["label"].values.astype(int)

    # Core 8 Features
    # Note: 'dur' in seconds -> converted to microseconds (* 1e6) to match CICIDS2017
    df_core_8 = pd.DataFrame({
        "duration": df["dur"] * 1e6,
        "fwd_pkts": df["spkts"].astype(float),
        "bwd_pkts": df["dpkts"].astype(float),
        "fwd_bytes": df["sbytes"].astype(float),
        "bwd_bytes": df["dbytes"].astype(float),
        "fwd_pkt_len_mean": df["smean"].astype(float),
        "bwd_pkt_len_mean": df["dmean"].astype(float),
        "pkt_rate": df["rate"].astype(float)
    })

    # Extended 12 Features
    # Note: 'sinpkt'/'dinpkt' in ms -> converted to microseconds (* 1000)
    df_extended_12 = df_core_8.copy()
    df_extended_12["fwd_iat_mean"] = df["sinpkt"] * 1000.0
    df_extended_12["bwd_iat_mean"] = df["dinpkt"] * 1000.0
    df_extended_12["init_win_fwd"] = df["swin"].astype(float)
    df_extended_12["init_win_bwd"] = df["dwin"].astype(float)

    return df_core_8, df_extended_12, y


def load_and_align_cicids2017(sample_size=10000, random_state=42):
    """
    Loads CICIDS2017 dataset and aligns it to canonical 8-core and 12-extended schemas.
    """
    data_dir = os.path.join(BASE_DIR, "data", "CICIDS2017")
    friday_file = os.path.join(data_dir, "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv")
    wed_file = os.path.join(data_dir, "Wednesday-workingHours.pcap_ISCX.csv")

    # Friday
    df_f = pd.read_csv(friday_file)
    df_f.columns = df_f.columns.str.strip()
    df_f["binary_label"] = (df_f["Label"] != "BENIGN").astype(int)
    f_benign = df_f[df_f["binary_label"] == 0].sample(n=2500, random_state=random_state)
    f_attack = df_f[df_f["binary_label"] == 1].sample(n=2500, random_state=random_state)
    sample_f = pd.concat([f_benign, f_attack])

    # Wednesday
    df_w = pd.read_csv(wed_file)
    df_w.columns = df_w.columns.str.strip()
    df_w["binary_label"] = (df_w["Label"] != "BENIGN").astype(int)
    w_benign = df_w[df_w["binary_label"] == 0].sample(n=2500, random_state=random_state)
    w_attacks = df_w[df_w["binary_label"] == 1]
    w_attack_sample = w_attacks.groupby("Label", group_keys=False).apply(
        lambda x: x.sample(max(1, int(np.round(len(x) / len(w_attacks) * 2500))), random_state=random_state),
        include_groups=False
    )
    if len(w_attack_sample) > 2500:
        w_attack_sample = w_attack_sample.sample(n=2500, random_state=random_state)
    elif len(w_attack_sample) < 2500:
        diff = 2500 - len(w_attack_sample)
        extra = w_attacks.drop(w_attack_sample.index).sample(n=diff, random_state=random_state)
        w_attack_sample = pd.concat([w_attack_sample, extra])

    # Ensure binary_label preserved
    if "binary_label" not in w_attack_sample.columns:
        w_attack_sample["binary_label"] = df_w.loc[w_attack_sample.index, "binary_label"]

    sample_w = pd.concat([w_benign, w_attack_sample])
    combined_cic = pd.concat([sample_f, sample_w], ignore_index=True)
    combined_cic = combined_cic.sample(frac=1.0, random_state=random_state).reset_index(drop=True)

    y = combined_cic["binary_label"].values.astype(int)

    # Core 8 Features
    df_core_8 = pd.DataFrame({
        "duration": pd.to_numeric(combined_cic["Flow Duration"], errors="coerce"),
        "fwd_pkts": pd.to_numeric(combined_cic["Total Fwd Packets"], errors="coerce"),
        "bwd_pkts": pd.to_numeric(combined_cic["Total Backward Packets"], errors="coerce"),
        "fwd_bytes": pd.to_numeric(combined_cic["Total Length of Fwd Packets"], errors="coerce"),
        "bwd_bytes": pd.to_numeric(combined_cic["Total Length of Bwd Packets"], errors="coerce"),
        "fwd_pkt_len_mean": pd.to_numeric(combined_cic["Fwd Packet Length Mean"], errors="coerce"),
        "bwd_pkt_len_mean": pd.to_numeric(combined_cic["Bwd Packet Length Mean"], errors="coerce"),
        "pkt_rate": pd.to_numeric(combined_cic["Flow Packets/s"], errors="coerce")
    })

    # Extended 12 Features
    df_extended_12 = df_core_8.copy()
    df_extended_12["fwd_iat_mean"] = pd.to_numeric(combined_cic["Flow IAT Mean"] if "Fwd IAT Mean" not in combined_cic.columns else combined_cic["Fwd IAT Mean"], errors="coerce")
    df_extended_12["bwd_iat_mean"] = pd.to_numeric(combined_cic["Bwd IAT Mean"], errors="coerce")
    df_extended_12["init_win_fwd"] = pd.to_numeric(combined_cic["Init_Win_bytes_forward"], errors="coerce")
    df_extended_12["init_win_bwd"] = pd.to_numeric(combined_cic["Init_Win_bytes_backward"], errors="coerce")

    return df_core_8, df_extended_12, y


# ---------------------------------------------------------------------------
# 2. Evaluation Runner
# ---------------------------------------------------------------------------
def run_single_experiment(X_train_raw, y_train, X_test_raw, y_test, exp_label, save_cm=True):
    """
    Fits models on X_train_raw and evaluates on X_test_raw.
    Imputation is fitted ONLY on X_train_raw.
    """
    # Replace inf with nan
    X_tr_clean = X_train_raw.replace([np.inf, -np.inf], np.nan)
    X_te_clean = X_test_raw.replace([np.inf, -np.inf], np.nan)

    # Impute missing values strictly using train medians
    imputer = SimpleImputer(strategy="median")
    X_train = imputer.fit_transform(X_tr_clean)
    X_test = imputer.transform(X_te_clean)

    # Models
    rf = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=RANDOM_STATE, n_jobs=-1)
    xgb = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss", random_state=RANDOM_STATE, n_jobs=-1)
    lgbm = LGBMClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=RANDOM_STATE, n_jobs=-1, verbose=-1)
    ensemble = VotingClassifier(estimators=[("rf", rf), ("xgb", xgb)], voting="soft", weights=[1, 1])

    models = {
        "Random Forest": rf,
        "XGBoost": xgb,
        "LightGBM": lgbm,
        "RF + XGBoost Soft Voting": ensemble
    }

    results = {}

    for name, clf in models.items():
        t0 = time.time()
        clf.fit(X_train, y_train)
        train_time = time.time() - t0

        t_inf_start = time.time()
        y_pred = clf.predict(X_test)
        inf_total = time.time() - t_inf_start
        latency_us = (inf_total / len(X_test)) * 1e6

        if hasattr(clf, "predict_proba"):
            try:
                y_prob = clf.predict_proba(X_test)[:, 1]
                roc_auc = float(roc_auc_score(y_test, y_prob))
            except Exception:
                roc_auc = float(roc_auc_score(y_test, y_pred))
        else:
            roc_auc = float(roc_auc_score(y_test, y_pred))

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))

        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()
        fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        fnr = float(fn / (fn + tp)) if (fn + tp) > 0 else 0.0

        if save_cm:
            safe_name = f"{exp_label}_{name.replace(' ', '_').replace('+', '').replace('__', '_')}"
            fig, ax = plt.subplots(figsize=(5, 4))
            disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
            disp.plot(cmap="Blues", ax=ax, values_format="d")
            ax.set_title(f"{exp_label}\n{name}\nF1: {f1:.4f} | Acc: {acc:.4f}", fontsize=10)
            plt.tight_layout()
            cm_path = os.path.join(CM_DIR, f"{safe_name}_cm.png")
            plt.savefig(cm_path, dpi=150)
            plt.close(fig)

        results[name] = {
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "roc_auc": roc_auc,
            "fpr": fpr,
            "fnr": fnr,
            "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
            "training_time_seconds": float(train_time),
            "inference_latency_us_per_sample": float(latency_us)
        }

    return results


# ---------------------------------------------------------------------------
# 3. Main Workflow
# ---------------------------------------------------------------------------
def main():
    print("=" * 85)
    print("AEGISAI OFFLINE RESEARCH: CROSS-DATASET GENERALIZATION EXPERIMENT")
    print("=" * 85)

    # 1. Load and Align Datasets
    print("\n>>> Loading and aligning UNSW-NB15...")
    unsw_8, unsw_12, y_unsw = load_and_align_unsw_nb15(sample_size=10000, random_state=RANDOM_STATE)
    
    print(">>> Loading and aligning CICIDS2017...")
    cic_8, cic_12, y_cic = load_and_align_cicids2017(sample_size=10000, random_state=RANDOM_STATE)

    # 2. Split into 8,000 Train / 2,000 Test partitions
    print("\n>>> Splitting partitions (80% Train, 20% Test, seed=42)...")
    unsw_tr_8, unsw_te_8, y_unsw_tr, y_unsw_te = train_test_split(unsw_8, y_unsw, test_size=0.2, stratify=y_unsw, random_state=RANDOM_STATE)
    unsw_tr_12, unsw_te_12, _, _ = train_test_split(unsw_12, y_unsw, test_size=0.2, stratify=y_unsw, random_state=RANDOM_STATE)

    cic_tr_8, cic_te_8, y_cic_tr, y_cic_te = train_test_split(cic_8, y_cic, test_size=0.2, stratify=y_cic, random_state=RANDOM_STATE)
    cic_tr_12, cic_te_12, _, _ = train_test_split(cic_12, y_cic, test_size=0.2, stratify=y_cic, random_state=RANDOM_STATE)

    print(f"UNSW-NB15 Train: {len(y_unsw_tr)} (Attack: {np.sum(y_unsw_tr)}), Test: {len(y_unsw_te)} (Attack: {np.sum(y_unsw_te)})")
    print(f"CICIDS2017 Train: {len(y_cic_tr)} (Attack: {np.sum(y_cic_tr)}), Test: {len(y_cic_te)} (Attack: {np.sum(y_cic_te)})")

    all_experiments = {}
    rows_for_csv = []

    # -----------------------------------------------------------------------
    # Baseline: Within-Dataset Evaluations on Common Feature Sets (for reference)
    # -----------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("BASELINE 1: Within-Dataset UNSW-NB15 (8-Feature & 12-Feature)")
    print("=" * 85)
    unsw_within_8 = run_single_experiment(unsw_tr_8, y_unsw_tr, unsw_te_8, y_unsw_te, "UNSW_Within_8Feat", save_cm=False)
    unsw_within_12 = run_single_experiment(unsw_tr_12, y_unsw_tr, unsw_te_12, y_unsw_te, "UNSW_Within_12Feat", save_cm=False)

    print("\n" + "=" * 85)
    print("BASELINE 2: Within-Dataset CICIDS2017 (8-Feature & 12-Feature)")
    print("=" * 85)
    cic_within_8 = run_single_experiment(cic_tr_8, y_cic_tr, cic_te_8, y_cic_te, "CICIDS_Within_8Feat", save_cm=False)
    cic_within_12 = run_single_experiment(cic_tr_12, y_cic_tr, cic_te_12, y_cic_te, "CICIDS_Within_12Feat", save_cm=False)

    # -----------------------------------------------------------------------
    # EXPERIMENT 1A: UNSW -> CICIDS (Strict 8-Feature Core)
    # -----------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("EXPERIMENT 1A: UNSW-NB15 (Train) -> CICIDS2017 (Test) | Strict 8-Feature Core")
    print("=" * 85)
    res_1a = run_single_experiment(unsw_tr_8, y_unsw_tr, cic_te_8, y_cic_te, "UNSW_to_CICIDS_8Feat")
    all_experiments["UNSW_to_CICIDS_8Feat"] = {
        "source": "UNSW-NB15", "target": "CICIDS2017", "feature_set": "Strict 8-Feature Core",
        "feature_count": 8, "source_train_samples": len(y_unsw_tr), "target_test_samples": len(y_cic_te),
        "source_class_dist": {"normal": int(np.sum(y_unsw_tr == 0)), "attack": int(np.sum(y_unsw_tr == 1))},
        "target_class_dist": {"normal": int(np.sum(y_cic_te == 0)), "attack": int(np.sum(y_cic_te == 1))},
        "models": res_1a
    }

    # -----------------------------------------------------------------------
    # EXPERIMENT 1B: UNSW -> CICIDS (Extended 12-Feature)
    # -----------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("EXPERIMENT 1B: UNSW-NB15 (Train) -> CICIDS2017 (Test) | Extended 12-Feature")
    print("=" * 85)
    res_1b = run_single_experiment(unsw_tr_12, y_unsw_tr, cic_te_12, y_cic_te, "UNSW_to_CICIDS_12Feat")
    all_experiments["UNSW_to_CICIDS_12Feat"] = {
        "source": "UNSW-NB15", "target": "CICIDS2017", "feature_set": "Extended 12-Feature",
        "feature_count": 12, "source_train_samples": len(y_unsw_tr), "target_test_samples": len(y_cic_te),
        "source_class_dist": {"normal": int(np.sum(y_unsw_tr == 0)), "attack": int(np.sum(y_unsw_tr == 1))},
        "target_class_dist": {"normal": int(np.sum(y_cic_te == 0)), "attack": int(np.sum(y_cic_te == 1))},
        "models": res_1b
    }

    # -----------------------------------------------------------------------
    # EXPERIMENT 2A: CICIDS -> UNSW (Strict 8-Feature Core)
    # -----------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("EXPERIMENT 2A: CICIDS2017 (Train) -> UNSW-NB15 (Test) | Strict 8-Feature Core")
    print("=" * 85)
    res_2a = run_single_experiment(cic_tr_8, y_cic_tr, unsw_te_8, y_unsw_te, "CICIDS_to_UNSW_8Feat")
    all_experiments["CICIDS_to_UNSW_8Feat"] = {
        "source": "CICIDS2017", "target": "UNSW-NB15", "feature_set": "Strict 8-Feature Core",
        "feature_count": 8, "source_train_samples": len(y_cic_tr), "target_test_samples": len(y_unsw_te),
        "source_class_dist": {"normal": int(np.sum(y_cic_tr == 0)), "attack": int(np.sum(y_cic_tr == 1))},
        "target_class_dist": {"normal": int(np.sum(y_unsw_te == 0)), "attack": int(np.sum(y_unsw_te == 1))},
        "models": res_2a
    }

    # -----------------------------------------------------------------------
    # EXPERIMENT 2B: CICIDS -> UNSW (Extended 12-Feature)
    # -----------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("EXPERIMENT 2B: CICIDS2017 (Train) -> UNSW-NB15 (Test) | Extended 12-Feature")
    print("=" * 85)
    res_2b = run_single_experiment(cic_tr_12, y_cic_tr, unsw_te_12, y_unsw_te, "CICIDS_to_UNSW_12Feat")
    all_experiments["CICIDS_to_UNSW_12Feat"] = {
        "source": "CICIDS2017", "target": "UNSW-NB15", "feature_set": "Extended 12-Feature",
        "feature_count": 12, "source_train_samples": len(y_cic_tr), "target_test_samples": len(y_unsw_te),
        "source_class_dist": {"normal": int(np.sum(y_cic_tr == 0)), "attack": int(np.sum(y_cic_tr == 1))},
        "target_class_dist": {"normal": int(np.sum(y_unsw_te == 0)), "attack": int(np.sum(y_unsw_te == 1))},
        "models": res_2b
    }

    # Store Baselines
    all_experiments["baselines"] = {
        "UNSW_Within_8Feat": unsw_within_8,
        "UNSW_Within_12Feat": unsw_within_12,
        "CICIDS_Within_8Feat": cic_within_8,
        "CICIDS_Within_12Feat": cic_within_12
    }

    # Build CSV Rows
    for exp_key, exp_data in all_experiments.items():
        if exp_key == "baselines":
            continue
        direction = f"{exp_data['source']} -> {exp_data['target']}"
        feat_set = exp_data["feature_set"]
        for m_name, m_res in exp_data["models"].items():
            # Find matching within-dataset baseline for degradation comparison
            if exp_data["source"] == "UNSW-NB15":
                base_dict = unsw_within_8 if exp_data["feature_count"] == 8 else unsw_within_12
            else:
                base_dict = cic_within_8 if exp_data["feature_count"] == 8 else cic_within_12
            within_f1 = base_dict[m_name]["f1_score"]
            f1_drop = within_f1 - m_res["f1_score"]

            rows_for_csv.append({
                "Experiment": exp_key,
                "Direction": direction,
                "Feature_Set": feat_set,
                "Feature_Count": exp_data["feature_count"],
                "Model": m_name,
                "Accuracy": round(m_res["accuracy"] * 100, 2),
                "Precision": round(m_res["precision"] * 100, 2),
                "Recall": round(m_res["recall"] * 100, 2),
                "F1_Score": round(m_res["f1_score"] * 100, 2),
                "ROC_AUC": round(m_res["roc_auc"], 4),
                "FPR": round(m_res["fpr"] * 100, 2),
                "FNR": round(m_res["fnr"] * 100, 2),
                "Within_Dataset_F1": round(within_f1 * 100, 2),
                "F1_Degradation_Delta": round(f1_drop * 100, 2),
                "TN": m_res["confusion_matrix"]["tn"],
                "FP": m_res["confusion_matrix"]["fp"],
                "FN": m_res["confusion_matrix"]["fn"],
                "TP": m_res["confusion_matrix"]["tp"],
                "Train_Time_s": round(m_res["training_time_seconds"], 3),
                "Latency_us": round(m_res["inference_latency_us_per_sample"], 2)
            })

    # Save Results JSON
    json_path = os.path.join(MODELS_DIR, "cross_dataset_results.json")
    with open(json_path, "w") as f:
        json.dump(all_experiments, f, indent=4)
    print(f"\n[Saved JSON Artifact] -> {json_path}")

    # Save Comparison CSV
    csv_path = os.path.join(MODELS_DIR, "cross_dataset_comparison.csv")
    df_results = pd.DataFrame(rows_for_csv)
    df_results.to_csv(csv_path, index=False)
    print(f"[Saved CSV Comparison] -> {csv_path}")

    # -----------------------------------------------------------------------
    # Generate Visualizations
    # -----------------------------------------------------------------------
    # Plot 1: F1 Comparison
    plt.figure(figsize=(10, 6))
    directions = ["UNSW -> CICIDS (8 Feat)", "UNSW -> CICIDS (12 Feat)", "CICIDS -> UNSW (8 Feat)", "CICIDS -> UNSW (12 Feat)"]
    models_list = ["Random Forest", "XGBoost", "LightGBM", "RF + XGBoost Soft Voting"]
    x = np.arange(len(directions))
    width = 0.2

    for i, m in enumerate(models_list):
        f1_vals = df_results[df_results["Model"] == m]["F1_Score"].values
        plt.bar(x + (i - 1.5) * width, f1_vals, width, label=m)

    plt.ylabel("Cross-Dataset F1-Score (%)")
    plt.title("AegisAI Cross-Dataset Generalization F1-Score Comparison")
    plt.xticks(x, directions, rotation=15, ha="right")
    plt.ylim(0, 105)
    plt.legend(loc="lower right")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    f1_plot_path = os.path.join(MODELS_DIR, "cross_dataset_f1_comparison.png")
    plt.savefig(f1_plot_path, dpi=150)
    plt.close()
    print(f"[Saved Plot] -> {f1_plot_path}")

    # Plot 2: Recall Comparison
    plt.figure(figsize=(10, 6))
    for i, m in enumerate(models_list):
        rec_vals = df_results[df_results["Model"] == m]["Recall"].values
        plt.bar(x + (i - 1.5) * width, rec_vals, width, label=m)

    plt.ylabel("Cross-Dataset Attack Recall (%)")
    plt.title("AegisAI Cross-Dataset Generalization Attack Recall Comparison")
    plt.xticks(x, directions, rotation=15, ha="right")
    plt.ylim(0, 105)
    plt.legend(loc="lower right")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    rec_plot_path = os.path.join(MODELS_DIR, "cross_dataset_recall_comparison.png")
    plt.savefig(rec_plot_path, dpi=150)
    plt.close()
    print(f"[Saved Plot] -> {rec_plot_path}")

    # -----------------------------------------------------------------------
    # Print Comprehensive Terminal Report
    # -----------------------------------------------------------------------
    print("\n" + "=" * 115)
    print(f"{'Direction':<22} | {'Features':<9} | {'Model':<24} | {'Acc (%)':<7} | {'Prec (%)':<8} | {'Rec (%)':<7} | {'F1 (%)':<7} | {'F1 Drop':<7} | {'FPR (%)':<7}")
    print("=" * 115)
    for row in rows_for_csv:
        print(f"{row['Direction']:<22} | {row['Feature_Count']} feats   | {row['Model']:<24} | {row['Accuracy']:<7.2f} | {row['Precision']:<8.2f} | {row['Recall']:<7.2f} | {row['F1_Score']:<7.2f} | {row['F1_Degradation_Delta']:<7.2f} | {row['FPR']:<7.2f}")
    print("=" * 115)


if __name__ == "__main__":
    main()

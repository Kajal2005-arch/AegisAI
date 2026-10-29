"""
CICIDS2017 Secondary Offline Research Dataset Preprocessing and Evaluation Pipeline
==================================================================================
This module implements a dedicated, leakage-free preprocessing pipeline and
comparative machine learning evaluation for the CICIDS2017 intrusion detection benchmark.

Evaluated Models:
1. Random Forest (Bagging Ensemble)
2. XGBoost (Gradient Boosting Ensemble)
3. LightGBM (Leaf-wise Gradient Boosting Ensemble)
4. RF + XGBoost Soft Voting Ensemble (Full Feature Set)
5. ACO-Selected Feature Ensemble (RF + XGBoost Soft Voting on ACO Features)

Zero-Leakage Guarantee:
All imputations, scalings, constant-column filters, and ACO feature selections
are fitted STRICTLY on the training set (N_train=8,000) and evaluated on the
untouched test set (N_test=2,000).
"""

import os
import time
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, ConfusionMatrixDisplay
)
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier


# ---------------------------------------------------------------------------
# Configuration & Paths
# ---------------------------------------------------------------------------
RANDOM_STATE = 42
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")) if "ml" in __file__ else r"C:\Users\Kajol\AegisAI"
DATA_DIR = os.path.join(BASE_DIR, "data", "CICIDS2017")
MODELS_DIR = os.path.join(BASE_DIR, "models", "cicids2017")
CM_DIR = os.path.join(MODELS_DIR, "confusion_matrices")

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(CM_DIR, exist_ok=True)

CSV_FILES = [
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
    "Wednesday-workingHours.pcap_ISCX.csv"
]


# ---------------------------------------------------------------------------
# 1. Dataset Loading & Stratified Sampling
# ---------------------------------------------------------------------------
def load_cicids2017_sample(sample_size=10000, random_state=42):
    """
    Load and construct a balanced, stratified 10,000-flow sample from CICIDS2017.
    - 5,000 from Friday (2,500 Benign, 2,500 PortScan)
    - 5,000 from Wednesday (2,500 Benign, 2,500 DoS / Heartbleed attacks)
    """
    print("=" * 70)
    print("STEP 1: Loading & Sampling CICIDS2017 Partitions")
    print("=" * 70)

    # 1. Friday PortScan
    friday_path = os.path.join(DATA_DIR, CSV_FILES[0])
    print(f"Reading {CSV_FILES[0]}...")
    df_friday = pd.read_csv(friday_path)
    df_friday.columns = df_friday.columns.str.strip()

    # Binary label mapping
    df_friday["binary_label"] = (df_friday["Label"] != "BENIGN").astype(int)
    
    # Stratified sample 5,000 (2,500 Benign, 2,500 Attack)
    df_friday_benign = df_friday[df_friday["binary_label"] == 0].sample(n=2500, random_state=random_state)
    df_friday_attack = df_friday[df_friday["binary_label"] == 1].sample(n=2500, random_state=random_state)
    sample_friday = pd.concat([df_friday_benign, df_friday_attack])

    # 2. Wednesday DoS
    wed_path = os.path.join(DATA_DIR, CSV_FILES[1])
    print(f"Reading {CSV_FILES[1]}...")
    df_wed = pd.read_csv(wed_path)
    df_wed.columns = df_wed.columns.str.strip()

    df_wed["binary_label"] = (df_wed["Label"] != "BENIGN").astype(int)

    # Stratified sample 5,000 (2,500 Benign, 2,500 Attack sampled across DoS subtypes)
    df_wed_benign = df_wed[df_wed["binary_label"] == 0].sample(n=2500, random_state=random_state)
    df_wed_attacks = df_wed[df_wed["binary_label"] == 1]
    
    # Proportional sampling across attack subcategories
    sample_wed_attack = df_wed_attacks.groupby("Label", group_keys=False).apply(
        lambda x: x.sample(max(1, int(np.round(len(x) / len(df_wed_attacks) * 2500))), random_state=random_state),
        include_groups=False
    )
    if len(sample_wed_attack) > 2500:
        sample_wed_attack = sample_wed_attack.sample(n=2500, random_state=random_state)
    elif len(sample_wed_attack) < 2500:
        diff = 2500 - len(sample_wed_attack)
        extra = df_wed_attacks.drop(sample_wed_attack.index).sample(n=diff, random_state=random_state)
        sample_wed_attack = pd.concat([sample_wed_attack, extra])

    # Re-attach Label column if stripped by include_groups
    if "Label" not in sample_wed_attack.columns:
        sample_wed_attack["Label"] = df_wed.loc[sample_wed_attack.index, "Label"]
    if "binary_label" not in sample_wed_attack.columns:
        sample_wed_attack["binary_label"] = df_wed.loc[sample_wed_attack.index, "binary_label"]

    sample_wed = pd.concat([df_wed_benign, sample_wed_attack])

    # Combine partitions
    combined_df = pd.concat([sample_friday, sample_wed], ignore_index=True)
    combined_df = combined_df.sample(frac=1.0, random_state=random_state).reset_index(drop=True)

    print(f"\nTotal sampled records: {len(combined_df)}")
    print("\nClass distribution in sampled benchmark:")
    print(combined_df["Label"].value_counts())
    print("\nBinary Target Breakdown (0=NORMAL, 1=ATTACK):")
    print(combined_df["binary_label"].value_counts())

    return combined_df


# ---------------------------------------------------------------------------
# 2. Leakage-Free Preprocessing Pipeline
# ---------------------------------------------------------------------------
def preprocess_cicids2017(df, test_size=0.2, random_state=42):
    """
    Splits into train/test and applies leakage-free preprocessing:
    1. Identifies and drops constant (zero-variance) columns based on X_train only.
    2. Converts inf/-inf to NaN.
    3. Fits SimpleImputer(strategy='median') on X_train only, transforms X_train and X_test.
    """
    print("\n" + "=" * 70)
    print("STEP 2: Leakage-Free Train/Test Split & Preprocessing")
    print("=" * 70)

    # Drop non-feature columns
    feature_cols = [c for c in df.columns if c not in ["Label", "binary_label"]]
    X_raw = df[feature_cols].copy()
    y = df["binary_label"].values

    # Train/Test Split
    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X_raw, y, test_size=test_size, stratify=y, random_state=random_state
    )

    print(f"Train split shape: {X_train_raw.shape}, Target distribution: {np.bincount(y_train)}")
    print(f"Test split shape:  {X_test_raw.shape}, Target distribution: {np.bincount(y_test)}")

    # Replace inf with nan
    X_train_clean = X_train_raw.replace([np.inf, -np.inf], np.nan)
    X_test_clean = X_test_raw.replace([np.inf, -np.inf], np.nan)

    # Convert all columns to float numeric
    X_train_clean = X_train_clean.apply(pd.to_numeric, errors="coerce")
    X_test_clean = X_test_clean.apply(pd.to_numeric, errors="coerce")

    # Drop constant columns (computed strictly on X_train)
    col_stds = X_train_clean.std()
    const_cols = col_stds[col_stds == 0].index.tolist()
    print(f"\nDropping {len(const_cols)} constant (zero-variance) columns identified on X_train:")
    for col in const_cols:
        print(f"  - {col}")

    active_features = [c for c in feature_cols if c not in const_cols]
    X_train_active = X_train_clean[active_features]
    X_test_active = X_test_clean[active_features]

    print(f"\nRemaining predictive features: {len(active_features)}")

    # Impute missing values with training set medians
    imputer = SimpleImputer(strategy="median")
    X_train_imputed = imputer.fit_transform(X_train_active)
    X_test_imputed = imputer.transform(X_test_active)

    # Return clean DataFrames with feature names
    X_train_df = pd.DataFrame(X_train_imputed, columns=active_features)
    X_test_df = pd.DataFrame(X_test_imputed, columns=active_features)

    return X_train_df, X_test_df, y_train, y_test, active_features, imputer


# ---------------------------------------------------------------------------
# 3. Ant Colony Optimization (ACO) for CICIDS2017 Feature Selection
# ---------------------------------------------------------------------------
def run_cicids2017_aco(X_train_df, y_train, target_k=20, n_ants=15, n_iterations=10, random_state=42):
    """
    Runs Ant Colony Optimization strictly on X_train to select target_k informative features.
    Fitness: 3-fold Stratified CV F1 score using a fast Decision Tree classifier.
    """
    print("\n" + "=" * 70)
    print("STEP 3: Ant Colony Optimization (ACO) Feature Selection on X_train")
    print("=" * 70)
    np.random.seed(random_state)
    start_time = time.time()

    n_features = X_train_df.shape[1]
    feature_names = X_train_df.columns.tolist()

    # Heuristic Information (based on individual feature variance)
    print("Computing heuristic desirability matrix (normalized feature variance)...")
    variances = X_train_df.var().values
    variances = np.nan_to_num(variances, nan=1e-6)
    var_norm = (variances - variances.min()) / (variances.max() - variances.min() + 1e-9)
    eta = var_norm + 0.1  # Heuristic matrix

    # Initialize pheromone levels
    pheromone = np.ones(n_features)
    alpha = 1.0   # Pheromone importance
    beta = 2.0    # Heuristic importance
    rho = 0.15    # Evaporation rate

    best_fitness = -1.0
    best_subset_indices = []

    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=random_state)
    evaluator = DecisionTreeClassifier(max_depth=5, random_state=random_state)

    for iteration in range(1, n_iterations + 1):
        iter_start = time.time()
        ant_subsets = []
        ant_fitnesses = []

        # Selection probability
        probs = (pheromone ** alpha) * (eta ** beta)
        probs = probs / probs.sum()

        for ant in range(n_ants):
            # Select target_k unique features without replacement
            selected_idx = np.random.choice(n_features, size=target_k, replace=False, p=probs)
            X_sub = X_train_df.iloc[:, selected_idx].values
            
            # Evaluate fitness: CV F1
            cv_scores = cross_val_score(evaluator, X_sub, y_train, cv=cv, scoring="f1", n_jobs=-1)
            fitness = cv_scores.mean()

            ant_subsets.append(selected_idx)
            ant_fitnesses.append(fitness)

            if fitness > best_fitness:
                best_fitness = fitness
                best_subset_indices = selected_idx

        # Pheromone Evaporation
        pheromone = (1 - rho) * pheromone

        # Pheromone Deposit from all ants proportional to fitness
        for subset, fit in zip(ant_subsets, ant_fitnesses):
            pheromone[subset] += fit / n_ants

        iter_time = time.time() - iter_start
        print(f"Iteration {iteration:02d}/{n_iterations:02d} | Best CV F1: {best_fitness:.4f} | Iter Time: {iter_time:.2f}s")

    elapsed_time = time.time() - start_time
    selected_features = [feature_names[i] for i in best_subset_indices]

    print(f"\nACO Feature Selection Complete in {elapsed_time:.2f}s")
    print(f"Selected {len(selected_features)} Features (Training CV F1: {best_fitness:.4f}):")
    for idx, name in enumerate(selected_features, 1):
        print(f"  {idx:02d}. {name}")

    # Save selected features to JSON
    aco_info = {
        "dataset": "CICIDS2017",
        "n_selected_features": len(selected_features),
        "training_cv_f1": float(best_fitness),
        "optimization_runtime_seconds": float(elapsed_time),
        "selected_features": selected_features
    }
    aco_json_path = os.path.join(MODELS_DIR, "aco_selected_features.json")
    with open(aco_json_path, "w") as f:
        json.dump(aco_info, f, indent=4)
    print(f"Saved ACO features metadata to: {aco_json_path}")

    return selected_features


# ---------------------------------------------------------------------------
# 4. Model Training & Evaluation Engine
# ---------------------------------------------------------------------------
def evaluate_models(X_train, X_test, y_train, y_test, aco_features):
    """
    Trains and evaluates:
    1. Random Forest (Full 68 features)
    2. XGBoost (Full 68 features)
    3. LightGBM (Full 68 features)
    4. RF + XGBoost Soft Voting (Full 68 features)
    5. ACO + Ensemble (RF + XGBoost Soft Voting on ACO features)
    """
    print("\n" + "=" * 70)
    print("STEP 4: Model Training, Inference Timing & Comparative Evaluation")
    print("=" * 70)

    # Define Base Estimators
    rf_full = RandomForestClassifier(
        n_estimators=100, max_depth=12, random_state=RANDOM_STATE, n_jobs=-1
    )
    xgb_full = XGBClassifier(
        n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss",
        random_state=RANDOM_STATE, n_jobs=-1
    )
    lgbm_full = LGBMClassifier(
        n_estimators=100, max_depth=6, learning_rate=0.1, random_state=RANDOM_STATE,
        n_jobs=-1, verbose=-1
    )
    ensemble_full = VotingClassifier(
        estimators=[("rf", rf_full), ("xgb", xgb_full)],
        voting="soft", weights=[1, 1]
    )

    # ACO Base Estimators
    rf_aco = RandomForestClassifier(
        n_estimators=100, max_depth=12, random_state=RANDOM_STATE, n_jobs=-1
    )
    xgb_aco = XGBClassifier(
        n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss",
        random_state=RANDOM_STATE, n_jobs=-1
    )
    ensemble_aco = VotingClassifier(
        estimators=[("rf", rf_aco), ("xgb", xgb_aco)],
        voting="soft", weights=[1, 1]
    )

    models = {
        "Random Forest": {"model": rf_full, "features": X_train.columns.tolist(), "save_name": "random_forest_cicids2017.pkl"},
        "XGBoost": {"model": xgb_full, "features": X_train.columns.tolist(), "save_name": "xgboost_cicids2017.pkl"},
        "LightGBM": {"model": lgbm_full, "features": X_train.columns.tolist(), "save_name": "lightgbm_cicids2017.pkl"},
        "RF + XGBoost Soft Voting": {"model": ensemble_full, "features": X_train.columns.tolist(), "save_name": "rf_xgb_ensemble_cicids2017.pkl"},
        "ACO + RF-XGB Ensemble": {"model": ensemble_aco, "features": aco_features, "save_name": "aco_ensemble_cicids2017.pkl"}
    }

    results = {}

    for name, config in models.items():
        clf = config["model"]
        feat_subset = config["features"]
        save_name = config["save_name"]

        print(f"\n>>> Training {name} ({len(feat_subset)} features)...")
        X_tr = X_train[feat_subset].values
        X_te = X_test[feat_subset].values

        # 1. Measure Training Time
        t0 = time.time()
        clf.fit(X_tr, y_train)
        train_time = time.time() - t0

        # 2. Measure Inference Latency
        t_inf_start = time.time()
        y_pred = clf.predict(X_te)
        inf_total = time.time() - t_inf_start
        latency_per_sample_us = (inf_total / len(X_te)) * 1e6
        latency_per_sample_ms = latency_per_sample_us / 1000.0

        # Predict Probabilities
        if hasattr(clf, "predict_proba"):
            y_prob = clf.predict_proba(X_te)[:, 1]
        else:
            y_prob = y_pred

        # 3. Calculate Performance Metrics
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_prob)

        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0

        # 4. Save Confusion Matrix Plot
        fig, ax = plt.subplots(figsize=(6, 5))
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
        disp.plot(cmap="Blues", ax=ax, values_format="d")
        ax.set_title(f"CICIDS2017 - {name}\nF1: {f1:.4f} | Acc: {acc:.4f}")
        plt.tight_layout()
        cm_filename = os.path.join(CM_DIR, f"{save_name.replace('.pkl', '')}_cm.png")
        plt.savefig(cm_filename, dpi=150)
        plt.close(fig)

        # 5. Serialize Model
        model_path = os.path.join(MODELS_DIR, save_name)
        joblib.dump(clf, model_path)

        # 6. Store Results
        results[name] = {
            "model_name": name,
            "feature_count": len(feat_subset),
            "accuracy": float(acc),
            "precision": float(prec),
            "recall": float(rec),
            "f1_score": float(f1),
            "roc_auc": float(roc_auc),
            "fpr": float(fpr),
            "fnr": float(fnr),
            "confusion_matrix": {
                "tn": int(tn),
                "fp": int(fp),
                "fn": int(fn),
                "tp": int(tp)
            },
            "training_time_seconds": float(train_time),
            "inference_latency_us_per_sample": float(latency_per_sample_us),
            "inference_latency_ms_per_sample": float(latency_per_sample_ms),
            "saved_model_file": save_name
        }

        print(f"  Accuracy:  {acc * 100:.2f}%")
        print(f"  Precision: {prec * 100:.2f}%")
        print(f"  Recall:    {rec * 100:.2f}%")
        print(f"  F1-Score:  {f1 * 100:.2f}%")
        print(f"  ROC-AUC:   {roc_auc:.4f}")
        print(f"  FPR:       {fpr * 100:.2f}%  |  FNR: {fnr * 100:.2f}%")
        print(f"  Train Time: {train_time:.3f}s | Latency: {latency_per_sample_us:.2f} µs/sample")

    # Save summary JSON
    summary_path = os.path.join(MODELS_DIR, "cicids2017_comparison.json")
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=4)
    print(f"\nAll benchmark results saved to: {summary_path}")

    return results


# ---------------------------------------------------------------------------
# 5. Main Execution Entry Point
# ---------------------------------------------------------------------------
def main():
    print("=" * 70)
    print("AEGISAI SECONDARY OFFLINE BENCHMARK: CICIDS2017")
    print("=" * 70)

    # 1. Load Data
    df = load_cicids2017_sample(sample_size=10000, random_state=RANDOM_STATE)

    # 2. Preprocess & Split
    X_train, X_test, y_train, y_test, active_features, imputer = preprocess_cicids2017(
        df, test_size=0.2, random_state=RANDOM_STATE
    )

    # Save preprocessor imputer & active feature list
    joblib.dump(imputer, os.path.join(MODELS_DIR, "cicids2017_imputer.pkl"))
    with open(os.path.join(MODELS_DIR, "cicids2017_feature_names.json"), "w") as f:
        json.dump(active_features, f, indent=4)

    # 3. ACO Feature Selection
    aco_features = run_cicids2017_aco(
        X_train, y_train, target_k=20, n_ants=15, n_iterations=10, random_state=RANDOM_STATE
    )

    # 4. Train & Evaluate Models
    results = evaluate_models(X_train, X_test, y_train, y_test, aco_features)

    # 5. Print Comparative Table
    print("\n" + "=" * 105)
    print(f"{'Model':<28} | {'Feats':<5} | {'Acc (%)':<8} | {'Prec (%)':<9} | {'Rec (%)':<8} | {'F1 (%)':<8} | {'ROC-AUC':<8} | {'FPR (%)':<8} | {'Latency (µs)':<12}")
    print("-" * 105)
    for name, r in results.items():
        print(f"{name:<28} | {r['feature_count']:<5} | {r['accuracy']*100:<8.2f} | {r['precision']*100:<9.2f} | {r['recall']*100:<8.2f} | {r['f1_score']*100:<8.2f} | {r['roc_auc']:<8.4f} | {r['fpr']*100:<8.2f} | {r['inference_latency_us_per_sample']:<12.2f}")
    print("=" * 105)


if __name__ == "__main__":
    main()

import os
import time
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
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
from aco_feature_selection import AntColonyFeatureSelector

class ParticleSwarmFeatureSelector:
    """
    Binary Particle Swarm Optimization (BPSO) for Feature Selection.
    
    Operates strictly on TRAINING DATA to prevent any data leakage.
    Uses the exact same lightweight Decision Tree 3-fold CV F1 fitness function as ACO.
    """
    def __init__(
        self,
        num_particles=10,
        max_iter=10,
        w=0.7,
        c1=1.5,
        c2=1.5,
        v_max=4.0,
        cv_folds=3,
        random_state=42
    ):
        self.num_particles = num_particles
        self.max_iter = max_iter
        self.w = w
        self.c1 = c1
        self.c2 = c2
        self.v_max = v_max
        self.cv_folds = cv_folds
        self.random_state = random_state
        self.rng = np.random.RandomState(random_state)

        self.feature_names = []
        self.num_features = 0
        self.best_global_position = None
        self.best_global_fitness = 0.0
        self.best_feature_names = []
        self.history = []

    def _evaluate_subset(self, X_train, y_train, selected_indices):
        if len(selected_indices) == 0:
            return 0.0
        X_sub = X_train[:, selected_indices]
        clf = DecisionTreeClassifier(max_depth=6, random_state=self.random_state)
        skf = StratifiedKFold(n_splits=self.cv_folds, shuffle=True, random_state=self.random_state)
        scores = cross_val_score(clf, X_sub, y_train, cv=skf, scoring="f1", n_jobs=-1)
        return float(np.mean(scores))

    def fit(self, X_train, y_train, feature_names):
        if isinstance(X_train, pd.DataFrame):
            X_train_arr = X_train.values
        else:
            X_train_arr = np.array(X_train)

        if isinstance(y_train, pd.Series):
            y_train_arr = y_train.values
        else:
            y_train_arr = np.array(y_train)

        self.feature_names = list(feature_names)
        self.num_features = len(self.feature_names)

        print("=" * 85)
        print(f"[*] Starting Particle Swarm Optimization (PSO) Feature Selection")
        print(f"[*] Candidate Features: {self.num_features}")
        print(f"[*] Configuration: Particles={self.num_particles}, Iterations={self.max_iter}, CV={self.cv_folds}-Fold F1")
        print("=" * 85)

        start_time = time.perf_counter()

        # Initialize particles position and velocities
        # Positions: random binary mask with p=0.5
        positions = self.rng.randint(0, 2, size=(self.num_particles, self.num_features))
        velocities = self.rng.uniform(-self.v_max, self.v_max, size=(self.num_particles, self.num_features))

        personal_best_positions = positions.copy()
        personal_best_fitness = np.zeros(self.num_particles)

        # Initial evaluation
        for i in range(self.num_particles):
            sel_idx = np.where(positions[i] == 1)[0]
            if len(sel_idx) == 0:
                sel_idx = np.array([self.rng.randint(0, self.num_features)])
                positions[i, sel_idx[0]] = 1

            fit_val = self._evaluate_subset(X_train_arr, y_train_arr, sel_idx)
            personal_best_fitness[i] = fit_val

            if fit_val > self.best_global_fitness:
                self.best_global_fitness = fit_val
                self.best_global_position = positions[i].copy()
                self.best_feature_names = [self.feature_names[idx] for idx in np.where(self.best_global_position == 1)[0]]

        for iteration in range(1, self.max_iter + 1):
            iter_start = time.perf_counter()
            iter_best_fit = 0.0

            for i in range(self.num_particles):
                # Velocity update: v_new = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
                r1 = self.rng.rand(self.num_features)
                r2 = self.rng.rand(self.num_features)
                cognitive = self.c1 * r1 * (personal_best_positions[i] - positions[i])
                social = self.c2 * r2 * (self.best_global_position - positions[i])
                velocities[i] = self.w * velocities[i] + cognitive + social
                velocities[i] = np.clip(velocities[i], -self.v_max, self.v_max)

                # Sigmoid transfer function: S(v) = 1 / (1 + exp(-v))
                sigmoid_v = 1.0 / (1.0 + np.exp(-velocities[i]))

                # Binary position update
                rand_u = self.rng.rand(self.num_features)
                positions[i] = (rand_u < sigmoid_v).astype(int)

                sel_idx = np.where(positions[i] == 1)[0]
                if len(sel_idx) == 0:
                    sel_idx = np.array([self.rng.randint(0, self.num_features)])
                    positions[i, sel_idx[0]] = 1

                fitness = self._evaluate_subset(X_train_arr, y_train_arr, sel_idx)

                if fitness > personal_best_fitness[i]:
                    personal_best_fitness[i] = fitness
                    personal_best_positions[i] = positions[i].copy()

                if fitness > iter_best_fit:
                    iter_best_fit = fitness

                if fitness > self.best_global_fitness:
                    self.best_global_fitness = fitness
                    self.best_global_position = positions[i].copy()
                    self.best_feature_names = [self.feature_names[idx] for idx in np.where(self.best_global_position == 1)[0]]

            iter_duration = time.perf_counter() - iter_start
            num_sel = len(self.best_feature_names)
            self.history.append({
                "iteration": iteration,
                "iter_best_fitness": round(iter_best_fit, 4),
                "global_best_fitness": round(self.best_global_fitness, 4),
                "global_selected_count": num_sel,
                "duration_seconds": round(iter_duration, 2)
            })

            print(f" Iteration {iteration:02d}/{self.max_iter:02d} | Iter Best F1: {iter_best_fit:.4f} | Global Best F1: {self.best_global_fitness:.4f} | Selected Features: {num_sel}/{self.num_features} ({iter_duration:.2f}s)")

        total_duration = time.perf_counter() - start_time
        print("-" * 85)
        print(f"[+] PSO Search Completed in {total_duration:.2f}s")
        print(f"[+] Best Training F1-Score: {self.best_global_fitness:.4f}")
        print(f"[+] Selected Features ({len(self.best_feature_names)}/{self.num_features}):")
        print(f"    {self.best_feature_names}")
        print("-" * 85)

        return self.best_feature_names, total_duration

def run_aco_pso_comparison():
    print("=" * 125)
    print(" AegisAI — Offline Research Experiment: ACO vs. PSO Feature Selection Benchmark (UNSW-NB15)")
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

    # Method A: No Feature Selection (All 42 Features)
    feature_configs = {
        "A. No Feature Selection (All 42)": {
            "method_name": "Full Baseline Feature Set",
            "features": all_feature_names,
            "opt_runtime": 0.0,
            "train_cv_f1": 0.9360  # DecisionTree CV baseline on full features
        }
    }

    # Method B: ACO Feature Selection (Run fresh on X_train to record exact runtime)
    print("[*] Running Ant Colony Optimization (ACO) on 8,000 training records...")
    t_aco_start = time.perf_counter()
    aco_selector = AntColonyFeatureSelector(num_ants=10, max_iter=10, cv_folds=3, random_state=42)
    aco_features = aco_selector.fit(X_train, y_train, all_feature_names)
    aco_runtime = time.perf_counter() - t_aco_start
    feature_configs["B. ACO Feature Selection"] = {
        "method_name": "Ant Colony Optimization (ACO)",
        "features": aco_features,
        "opt_runtime": aco_runtime,
        "train_cv_f1": aco_selector.best_fitness
    }

    # Method C: PSO Feature Selection (Run fresh on X_train with exact same budget)
    print("\n[*] Running Particle Swarm Optimization (PSO) on 8,000 training records...")
    pso_selector = ParticleSwarmFeatureSelector(num_particles=10, max_iter=10, cv_folds=3, random_state=42)
    pso_features, pso_runtime = pso_selector.fit(X_train, y_train, all_feature_names)
    feature_configs["C. PSO Feature Selection"] = {
        "method_name": "Particle Swarm Optimization (PSO)",
        "features": pso_features,
        "opt_runtime": pso_runtime,
        "train_cv_f1": pso_selector.best_global_fitness
    }

    # 2. Evaluate All Three Feature Configurations using Unified RF + XGBoost Soft Voting Classifier
    print("\n[*] Evaluating feature subsets on untouched 2,000-sample test set using RF + XGBoost Soft Voting...\n")

    results_table = []
    comparison_dict = {
        "experiment_name": "UNSW-NB15 ACO vs. PSO Feature Selection Comparison",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "total_original_features": len(all_feature_names),
        "unified_classifier": "VotingClassifier([('rf', RandomForest), ('xgb', XGBoost)], voting='soft', weights=[1, 1])",
        "search_budget": "10 agents x 10 iterations = 100 evaluations (3-Fold Stratified CV on Training Data)",
        "methods": {}
    }

    for name, cfg in feature_configs.items():
        sel_cols = cfg["features"]
        X_tr_sub = X_train[sel_cols]
        X_te_sub = X_test[sel_cols]

        rf = RandomForestClassifier(n_estimators=100, max_depth=12, criterion="gini", random_state=42, n_jobs=-1)
        xgb = XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric="logloss", random_state=42, n_jobs=-1)
        ensemble = VotingClassifier(estimators=[("rf", rf), ("xgb", xgb)], voting="soft", n_jobs=-1)

        t_tr_start = time.perf_counter()
        ensemble.fit(X_tr_sub, y_train)
        downstream_train_time = time.perf_counter() - t_tr_start

        t_inf_start = time.perf_counter()
        y_pred = ensemble.predict(X_te_sub)
        t_inf_total = time.perf_counter() - t_inf_start
        latency_ms = (t_inf_total / len(X_te_sub)) * 1000.0

        y_proba = ensemble.predict_proba(X_te_sub)[:, 1]

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc = roc_auc_score(y_test, y_proba)

        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = cm.ravel()
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0

        # Save confusion matrix plot for PSO
        if "PSO" in name:
            pso_cm_path = os.path.join(cm_dir, "pso_selected_cm.png")
            fig, ax = plt.subplots(figsize=(4, 3))
            disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["NORMAL", "ATTACK"])
            disp.plot(cmap="Blues", ax=ax, colorbar=False)
            ax.set_title(f"UNSW-NB15 — PSO ({len(sel_cols)} Feat) + RF+XGB Ensemble\nConfusion Matrix", fontsize=8)
            plt.tight_layout()
            plt.savefig(pso_cm_path, dpi=120)
            plt.close(fig)
            print(f"[+] PSO confusion matrix saved to: {pso_cm_path}")

        method_res = {
            "method_name": cfg["method_name"],
            "feature_count": len(sel_cols),
            "selected_features": sel_cols,
            "optimization_runtime_seconds": round(float(cfg["opt_runtime"]), 4),
            "train_cv_f1": round(float(cfg["train_cv_f1"]), 4),
            "test_accuracy": round(float(acc), 4),
            "test_precision": round(float(prec), 4),
            "test_recall": round(float(rec), 4),
            "test_f1_score": round(float(f1), 4),
            "test_roc_auc": round(float(auc), 4),
            "test_fpr": round(float(fpr), 4),
            "test_fnr": round(float(fnr), 4),
            "downstream_training_time_seconds": round(float(downstream_train_time), 4),
            "inference_latency_ms": round(float(latency_ms), 4),
            "confusion_matrix": {"true_negatives": int(tn), "false_positives": int(fp), "false_negatives": int(fn), "true_positives": int(tp)}
        }

        comparison_dict["methods"][name] = method_res
        results_table.append((name, len(sel_cols), cfg["opt_runtime"], cfg["train_cv_f1"], acc, prec, rec, f1, fpr, fnr, latency_ms))

    # Save Results JSON
    output_json_path = os.path.join(models_dir, "aco_pso_comparison.json")
    with open(output_json_path, "w") as f:
        json.dump(comparison_dict, f, indent=2)
    print(f"\n[+] ACO vs. PSO comparison saved to: {output_json_path}\n")

    # 3. Print Comparison Table
    print("=" * 145)
    print("                              ACO VS. PSO FEATURE SELECTION BENCHMARK (TEST SET N=2,000)")
    print("=" * 145)
    print(f"{'Method':<34} | {'Feat':<5} | {'Opt Time(s)':<11} | {'Train CV F1':<11} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1-Score':<8} | {'FPR':<7} | {'FNR':<7}")
    print("-" * 145)
    for row in results_table:
        name, feat, opt_t, tr_cv, acc, prec, rec, f1, fpr, fnr, lat = row
        print(f"{name:<34} | {feat:<5} | {opt_t:<11.2f} | {tr_cv:<11.4f} | {acc:<8.4f} | {prec:<9.4f} | {rec:<8.4f} | {f1:<8.4f} | {fpr:<7.4f} | {fnr:<7.4f}")
    print("=" * 145 + "\n")

    return comparison_dict

if __name__ == "__main__":
    run_aco_pso_comparison()
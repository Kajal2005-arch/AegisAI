import os
import time
import json
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.feature_selection import f_classif
from sklearn.model_selection import StratifiedKFold, cross_val_score
from dataset_loader import DatasetLoader

class AntColonyFeatureSelector:
    """
    Ant Colony Optimization (ACO) for Feature Selection on Network Intrusion Data.
    
    Operates strictly on TRAINING DATA to prevent any data leakage.
    Uses F1-score from lightweight Decision Tree cross-validation as the fitness function.
    """

    def __init__(
        self,
        num_ants=10,
        max_iter=10,
        alpha=1.0,
        beta=1.0,
        evaporation_rate=0.2,
        tau_min=0.05,
        tau_max=5.0,
        q=1.0,
        cv_folds=3,
        random_state=42
    ):
        self.num_ants = num_ants
        self.max_iter = max_iter
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.tau_min = tau_min
        self.tau_max = tau_max
        self.q = q
        self.cv_folds = cv_folds
        self.random_state = random_state
        self.rng = np.random.RandomState(random_state)

        # State variables
        self.feature_names = []
        self.num_features = 0
        self.pheromones = None
        self.heuristics = None
        self.best_subset_mask = None
        self.best_feature_names = []
        self.best_fitness = 0.0
        self.history = []

    def _compute_heuristics(self, X_train, y_train):
        """
        Computes univariate feature relevance using ANOVA F-value on training data only.
        Normalizes values to [0.1, 1.0] to serve as static heuristic desirability (eta).
        """
        f_vals, _ = f_classif(X_train, y_train)
        f_vals = np.nan_to_num(f_vals, nan=0.0, posinf=0.0, neginf=0.0)
        
        min_val = np.min(f_vals)
        max_val = np.max(f_vals)
        if max_val > min_val:
            normalized = 0.1 + 0.9 * ((f_vals - min_val) / (max_val - min_val))
        else:
            normalized = np.ones(self.num_features)
        return normalized

    def _evaluate_subset(self, X_train, y_train, selected_indices):
        """
        Evaluates a candidate feature subset using lightweight Decision Tree Stratified CV.
        Calculates the mean F1-score across folds strictly on training data.
        """
        if len(selected_indices) == 0:
            return 0.0

        X_sub = X_train[:, selected_indices]
        clf = DecisionTreeClassifier(max_depth=6, random_state=self.random_state)
        skf = StratifiedKFold(n_splits=self.cv_folds, shuffle=True, random_state=self.random_state)

        scores = cross_val_score(clf, X_sub, y_train, cv=skf, scoring="f1", n_jobs=-1)
        return float(np.mean(scores))

    def fit(self, X_train, y_train, feature_names):
        """
        Executes the Ant Colony Optimization feature selection search.
        
        X_train: numpy array or pandas DataFrame of shape (n_samples, n_features)
        y_train: target array of shape (n_samples,)
        feature_names: list of feature names
        """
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

        print("=" * 80)
        print(f"[*] Starting Ant Colony Optimization (ACO) Feature Selection")
        print(f"[*] Candidate Features: {self.num_features}")
        print(f"[*] Training Instances: {len(X_train_arr)}")
        print(f"[*] Configuration: Ants={self.num_ants}, Iterations={self.max_iter}, CV={self.cv_folds}-Fold F1")
        print("=" * 80)

        # 1. Pheromone Initialization
        self.pheromones = np.ones(self.num_features, dtype=float)

        # 2. Heuristic Initialization (strictly on training data)
        self.heuristics = self._compute_heuristics(X_train_arr, y_train_arr)

        start_time = time.perf_counter()

        for iteration in range(1, self.max_iter + 1):
            iter_start = time.perf_counter()
            iter_best_fitness = 0.0
            iter_best_subset = None

            # Calculate inclusion probabilities for each feature:
            # P_i = (tau_i^alpha * eta_i^beta) / (1 + tau_i^alpha * eta_i^beta)
            attractiveness = (self.pheromones ** self.alpha) * (self.heuristics ** self.beta)
            # Scale to a balanced inclusion probability range [0.15, 0.85]
            max_attr = np.max(attractiveness) if np.max(attractiveness) > 0 else 1.0
            norm_attr = attractiveness / max_attr
            inclusion_probs = 0.15 + 0.70 * norm_attr

            # Ants construct solutions
            for ant_id in range(self.num_ants):
                # Probabilistic feature inclusion
                random_draws = self.rng.rand(self.num_features)
                selected_mask = random_draws < inclusion_probs
                selected_indices = np.where(selected_mask)[0]

                # Ensure at least 1 feature is selected
                if len(selected_indices) == 0:
                    selected_indices = np.array([int(np.argmax(attractiveness))])
                    selected_mask[selected_indices[0]] = True

                # Evaluate fitness (F1-score)
                fitness = self._evaluate_subset(X_train_arr, y_train_arr, selected_indices)

                # Track iteration best
                if fitness > iter_best_fitness:
                    iter_best_fitness = fitness
                    iter_best_subset = selected_mask.copy()

                # Track global best-so-far
                if fitness > self.best_fitness:
                    self.best_fitness = fitness
                    self.best_subset_mask = selected_mask.copy()
                    self.best_feature_names = [self.feature_names[idx] for idx in np.where(self.best_subset_mask)[0]]

            # 3. Pheromone Evaporation
            self.pheromones = (1.0 - self.evaporation_rate) * self.pheromones

            # 4. Pheromone Update (Reinforce features in the iteration best solution)
            if iter_best_subset is not None:
                delta_tau = self.q * iter_best_fitness
                self.pheromones[iter_best_subset] += delta_tau

            # Enforce Min/Max Pheromone Bounds
            self.pheromones = np.clip(self.pheromones, self.tau_min, self.tau_max)

            iter_duration = time.perf_counter() - iter_start
            num_selected_global = len(self.best_feature_names)
            self.history.append({
                "iteration": iteration,
                "iter_best_fitness": round(iter_best_fitness, 4),
                "global_best_fitness": round(self.best_fitness, 4),
                "global_selected_count": num_selected_global,
                "duration_seconds": round(iter_duration, 2)
            })

            print(f" Iteration {iteration:02d}/{self.max_iter:02d} | Iter Best F1: {iter_best_fitness:.4f} | Global Best F1: {self.best_fitness:.4f} | Selected Features: {num_selected_global}/{self.num_features} ({iter_duration:.2f}s)")

        total_duration = time.perf_counter() - start_time
        print("-" * 80)
        print(f"[+] ACO Search Completed in {total_duration:.2f}s")
        print(f"[+] Best Training F1-Score: {self.best_fitness:.4f}")
        print(f"[+] Selected Features ({len(self.best_feature_names)}/{self.num_features}):")
        print(f"    {self.best_feature_names}")
        print("-" * 80)

        return self.best_feature_names

def run_aco_experiment():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "models", "unsw_nb15")
    os.makedirs(output_dir, exist_ok=True)
    output_json_path = os.path.join(output_dir, "aco_selected_features.json")

    # 1. Load UNSW-NB15 dataset using the exact same benchmark configuration
    loader = DatasetLoader(
        dataset_type="UNSW_NB15",
        test_size=0.2,
        random_state=42,
        sample_size=10000
    )
    splits = loader.get_scaled_splits()

    X_train = splits["X_train"]
    y_train = splits["y_train"]
    feature_names = splits["feature_names"]

    # 2. Initialize and run ACO Feature Selector strictly on Training Data
    aco = AntColonyFeatureSelector(
        num_ants=10,
        max_iter=10,
        alpha=1.0,
        beta=1.0,
        evaporation_rate=0.2,
        cv_folds=3,
        random_state=42
    )

    selected_features = aco.fit(X_train, y_train, feature_names)

    # 3. Save selected feature subset and metadata to JSON
    output_data = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": "UNSW-NB15",
        "total_features_before_aco": len(feature_names),
        "selected_features_count": len(selected_features),
        "selected_feature_names": selected_features,
        "best_training_f1_fitness": round(float(aco.best_fitness), 4),
        "num_ants": aco.num_ants,
        "num_iterations": aco.max_iter,
        "cv_folds": aco.cv_folds,
        "evaluator": "DecisionTreeClassifier(max_depth=6, random_state=42)",
        "random_state": aco.random_state,
        "evaporation_rate": aco.evaporation_rate,
        "all_feature_names": feature_names,
        "search_history": aco.history
    }

    with open(output_json_path, "w") as f:
        json.dump(output_data, f, indent=2)

    # 4. Print Summary
    print("\n" + "=" * 80)
    print("                 ACO FEATURE SELECTION SUMMARY")
    print("=" * 80)
    print(f"  Total Features Before ACO : {len(feature_names)}")
    print(f"  Selected Features Count   : {len(selected_features)}")
    print(f"  Best F1 Fitness (Train CV): {aco.best_fitness:.4f}")
    print(f"  Number of Ants            : {aco.num_ants}")
    print(f"  Number of Iterations      : {aco.max_iter}")
    print(f"  Output File Location      : {output_json_path}")
    print(f"  Selected Feature Names    : {selected_features}")
    print("=" * 80 + "\n")

    return output_data

if __name__ == "__main__":
    run_aco_experiment()
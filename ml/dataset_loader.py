import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder

# Synthetic traffic protocol mapping
PROTOCOL_MAP_SYNTHETIC = {
    "TCP": 6,
    "UDP": 17,
    "ICMP": 1
}

class DatasetLoader:
    """
    Modular dataset loading and preprocessing layer for AegisAI.
    Supports both synthetic development data (synthetic_traffic.csv) and
    the real-world UNSW-NB15 research benchmark dataset.
    """

    def __init__(self, dataset_type="UNSW_NB15", dataset_path=None, test_size=0.2, random_state=42, sample_size=None):
        self.dataset_type = dataset_type.upper()
        self.test_size = test_size
        self.random_state = random_state
        self.sample_size = sample_size
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.df = None
        self.feature_names = []
        self.target_name = "label"
        self.attack_cat_name = "attack_cat"
        self.attack_categories = []

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if dataset_path is None:
            if self.dataset_type == "UNSW_NB15":
                self.dataset_path = os.path.join(base_dir, "data", "UNSW_NB15_testing-set.csv")
            else:
                self.dataset_path = os.path.join(base_dir, "synthetic_traffic.csv")
        else:
            self.dataset_path = dataset_path

    def load_data(self):
        """Loads, cleans, encodes, and prepares features for training."""
        if not os.path.exists(self.dataset_path):
            raise FileNotFoundError(f"Dataset file not found at: {self.dataset_path}")

        print(f"[DatasetLoader] Loading dataset ({self.dataset_type}) from: {self.dataset_path}")
        raw_df = pd.read_csv(self.dataset_path)

        if self.dataset_type == "UNSW_NB15":
            return self._preprocess_unsw_nb15(raw_df)
        else:
            return self._preprocess_synthetic(raw_df)

    def _preprocess_synthetic(self, raw_df):
        self.feature_names = ["packet_size", "protocol", "duration", "frequency"]
        self.target_name = "label"
        df = raw_df.copy()

        if df["protocol"].dtype == object:
            df["protocol"] = df["protocol"].map(lambda p: PROTOCOL_MAP_SYNTHETIC.get(str(p).upper(), 0))

        df = df.dropna()
        self.df = df
        print(f"[DatasetLoader] Synthetic dataset loaded: {len(self.df)} records, 4 features.")
        return self.df

    def _preprocess_unsw_nb15(self, raw_df):
        df = raw_df.copy()

        # Drop non-predictive identifiers if present
        if "id" in df.columns:
            df = df.drop(columns=["id"])

        # Clean string whitespace in object columns
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].astype(str).str.strip()

        # Capture attack categories for multi-class analysis before encoding
        if "attack_cat" in df.columns:
            # Standardize attack_cat names (e.g. Backdoor vs Backdoors)
            df["attack_cat"] = df["attack_cat"].replace({"-": "Normal", "Backdoors": "Backdoor"})
            self.attack_categories = df["attack_cat"].value_counts().to_dict()

        # Identify categorical features to label encode
        categorical_cols = ["proto", "service", "state"]
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le

        # Handle missing or infinite numeric values
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

        # Ensure binary target label (0 = Normal, 1 = Attack)
        if "label" in df.columns:
            df["label"] = df["label"].astype(int)

        # Feature columns exclude target and attack_cat string column
        exclude_cols = ["label", "attack_cat"]
        self.feature_names = [c for c in df.columns if c not in exclude_cols]

        # Optional laptop-friendly stratified sampling for responsive training
        if self.sample_size and self.sample_size < len(df):
            print(f"[DatasetLoader] Applying stratified sampling ({self.sample_size} of {len(df)} records) for laptop-friendly training...")
            df, _ = train_test_split(
                df,
                train_size=self.sample_size,
                stratify=df["label"],
                random_state=self.random_state
            )

        self.df = df
        print(f"[DatasetLoader] UNSW-NB15 loaded: {len(self.df)} records, {len(self.feature_names)} features.")
        print(f"[DatasetLoader] Class distribution: {self.df['label'].value_counts().to_dict()}")
        return self.df

    def get_scaled_splits(self):
        """
        Splits data into stratified 80/20 train/test sets and fits StandardScaler strictly on training set.
        """
        if self.df is None:
            self.load_data()

        X = self.df[self.feature_names].copy()
        y = self.df[self.target_name].copy()

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=y
        )

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        return {
            "X_train": X_train,
            "X_test": X_test,
            "X_train_scaled": X_train_scaled,
            "X_test_scaled": X_test_scaled,
            "y_train": y_train,
            "y_test": y_test,
            "scaler": scaler,
            "feature_names": self.feature_names,
            "label_encoders": self.label_encoders,
            "attack_categories": self.attack_categories
        }

    def get_summary(self):
        """Returns structured metadata for benchmark reporting."""
        if self.df is None:
            self.load_data()

        counts = self.df[self.target_name].value_counts().to_dict()
        return {
            "dataset_type": self.dataset_type,
            "dataset_file": os.path.basename(self.dataset_path),
            "total_samples": len(self.df),
            "normal_samples": int(counts.get(0, 0)),
            "attack_samples": int(counts.get(1, 0)),
            "feature_count": len(self.feature_names),
            "feature_names": self.feature_names,
            "attack_categories": self.attack_categories,
            "test_split_ratio": self.test_size
        }
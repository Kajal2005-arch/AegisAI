# AegisAI — Machine Learning Architecture & Multi-Model Evaluation

---

## 1. Executive Summary

AegisAI incorporates an advanced Machine Learning subsystem for network anomaly classification and intrusion detection. The platform supports:
1. **Research Benchmark Engine**: Evaluates high-dimensional cybersecurity datasets (**UNSW-NB15**) across **Ensemble Learning Models** and baseline comparison classifiers.
2. **Live Kafka Telemetry Sniffer Engine**: Real-time 4-feature stream classifier integrating Kafka event processing with Spring Boot.

---

## 2. Model Architecture & Theoretical Comparison

| Model Name | Category | Primary Mechanism | Inductive Bias / Advantage |
| :--- | :--- | :--- | :--- |
| **XGBoost** | **Ensemble (Gradient Boosting)** | Sequential gradient tree boosting with $L_1$/$L_2$ regularization | Reduces both bias and variance; excels on structured tabular flow data. |
| **Random Forest** | **Ensemble (Bagging)** | Bootstrap aggregation across 100 decorrelated decision trees | Reduces variance; robust against noisy outliers and overfitting. |
| **RF + XGBoost Ensemble** | **Combined Ensemble (Soft Voting)** | Equal probability fusion: $P(y=1) = 0.5 \cdot P_{\text{RF}} + 0.5 \cdot P_{\text{XGB}}$ | Evaluates potential synergy between bagging and gradient boosting. |
| **Decision Tree** | Baseline (Single Tree) | CART with Gini impurity splitting | Low computational cost, interpretable rule boundaries. |
| **MLP Neural Network** | Baseline (Neural Network) | 2 Hidden Layers (64 & 32 ReLU neurons) with Adam optimizer | Models complex non-linear combinations of continuous attributes. |
| **Support Vector Machine** | Baseline (Kernel Method) | Radial Basis Function (RBF) kernel with slack penalty ($C=1.0$) | Finds maximal-margin decision boundary in high-dimensional kernel space. |

---

## 3. UNSW-NB15 Benchmark Experimental Results

* **Dataset**: UNSW-NB15 (82,332 total instances; 10,000 stratified benchmark split: 8,000 train / 2,000 test).
* **Target**: Binary classification (`0 = NORMAL`, `1 = ATTACK`).
* **Input Features**: 42 numeric/encoded flow attributes.

### Actual Measured Metrics:

| Model Architecture | Category | Accuracy | Precision | Recall | F1-Score | Training Time | Inference Latency | Requires Scaling |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ⚡ **XGBoost** | **Ensemble (Boosting)** | **0.9680** | **0.9788** | **0.9628** | **0.9707** | 3.6619 s | 0.0061 ms | No |
| 🤝 **RF + XGBoost Ensemble** | **Combined Ensemble** | 0.9635 | 0.9742 | 0.9591 | 0.9666 | 6.9635 s | 0.0471 ms | No |
| 🌿 **Decision Tree** | Baseline | 0.9560 | 0.9668 | 0.9528 | 0.9597 | 0.2096 s | 0.0042 ms | No |
| 🧠 **MLP Neural Network** | Baseline | 0.9540 | 0.9711 | 0.9446 | 0.9576 | 14.0429 s | 0.0063 ms | **Yes** |
| 🌲 **Random Forest** | **Ensemble (Bagging)** | 0.9500 | 0.9596 | 0.9491 | 0.9543 | 0.7348 s | 0.0415 ms | No |
| 🎯 **Support Vector Machine (SVM)** | Baseline | 0.8985 | 0.9196 | 0.8937 | 0.9065 | 18.3648 s | 0.5176 ms | **Yes** |

---

## 4. Hyperparameter Specifications (From Codebase)

* **Random Forest**: `RandomForestClassifier(n_estimators=100, max_depth=12, criterion='gini', random_state=42, n_jobs=-1)`
* **XGBoost**: `XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, eval_metric='logloss', random_state=42, n_jobs=-1)`
* **RF + XGBoost Ensemble**: `VotingClassifier(estimators=[('rf', rf_base), ('xgb', xgb_base)], voting='soft', n_jobs=-1)`
* **Decision Tree**: `DecisionTreeClassifier(max_depth=12, criterion='gini', random_state=42)`
* **MLP**: `MLPClassifier(hidden_layer_sizes=(64, 32), activation='relu', solver='adam', max_iter=500, random_state=42)`
* **SVM**: `SVC(kernel='rbf', C=1.0, probability=True, max_iter=3000, random_state=42)`

---

## 5. REST API & Dynamic Model Switching

* `GET /api/v1/ml/benchmark?dataset=UNSW_NB15`: Returns model comparison metrics, confusion matrices, and active model status.
* `GET /api/v1/ml/active`: Returns currently active model and dataset.
* `POST /api/v1/ml/select`: Dynamically hot-swaps active model (`XGBOOST`, `RANDOM_FOREST`, `RF_XGB_ENSEMBLE`, `DECISION_TREE`, `SVM`, `MLP`).
* `POST /api/v1/ml/predict`: Evaluates real-time packet flow payload.
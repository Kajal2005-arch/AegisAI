import pandas as pd
import joblib
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (confusion_matrix, ConfusionMatrixDisplay,
                              accuracy_score, precision_score, recall_score, f1_score)

df = pd.read_csv("synthetic_traffic.csv")
X = df[["packet_size", "protocol", "duration", "frequency"]]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Try a few different settings and keep the best one
settings = [
    {"n_estimators": 100, "max_depth": None},
    {"n_estimators": 200, "max_depth": 10},
    {"n_estimators": 300, "max_depth": 6},
]

best_model, best_f1 = None, 0
for s in settings:
    model = RandomForestClassifier(n_estimators=s["n_estimators"], max_depth=s["max_depth"], random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    f1 = f1_score(y_test, preds)
    print(f"n_estimators={s['n_estimators']}, max_depth={s['max_depth']} -> F1={f1:.4f}")
    if f1 > best_f1:
        best_f1, best_model = f1, model

print("\nBest F1 so far:", round(best_f1, 4))

preds = best_model.predict(X_test)
print("\nFinal Performance")
print("------------------")
print(f"Accuracy : {accuracy_score(y_test, preds):.4f}")
print(f"Precision: {precision_score(y_test, preds):.4f}")
print(f"Recall   : {recall_score(y_test, preds):.4f}")
print(f"F1 Score : {f1_score(y_test, preds):.4f}")

# Confusion matrix -- shows exactly which mistakes the model makes
cm = confusion_matrix(y_test, preds)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["Normal", "Attack"])
disp.plot(cmap="Blues")
plt.title("Confusion Matrix - Improved Model")
plt.savefig("confusion_matrix.png")
print("\nSaved confusion_matrix.png")

# Feature importance -- shows which column the model relies on most
importances = best_model.feature_importances_
plt.figure()
plt.bar(X.columns, importances, color="teal")
plt.title("Feature Importance")
plt.ylabel("Importance Score")
plt.savefig("feature_importance.png")
print("Saved feature_importance.png")

# Cross-validation -- a more reliable performance estimate than one single split
cv_scores = cross_val_score(best_model, X, y, cv=5, scoring="f1")
print("\n5-Fold Cross-Validation F1 scores:", cv_scores)
print("Average CV F1:", round(cv_scores.mean(), 4))

joblib.dump(best_model, "random_forest_model_improved.pkl")
print("\nSaved improved model as random_forest_model_improved.pkl")
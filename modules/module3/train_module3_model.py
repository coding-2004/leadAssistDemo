"""
LeadAssist Module 3 - Random Forest conversion prediction
Demo training script. Uses synthetic data only.
"""
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
)

DATA_PATH = "leadassist_module3_dummy_dataset.csv"
MODEL_PATH = "leadassist_module3_random_forest.joblib"

FEATURES = ['feasibility_score', 'budget_fit_score', 'timeline_fit_score', 'resource_fit_score', 'client_relationship_score', 'historical_projects', 'response_time_days', 'profit_margin_pct', 'project_risk_score', 'business_value_score', 'required_team_size', 'duration_months', 'integrations_count']
TARGET = "converted"

df = pd.read_csv(DATA_PATH)
X = df[FEATURES]
y = df[TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=250,
    max_depth=6,
    min_samples_split=5,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42
)
model.fit(X_train, y_train)

pred = model.predict(X_test)
prob = model.predict_proba(X_test)[:, 1]

print("Accuracy:", round(accuracy_score(y_test, pred), 4))
print("Precision:", round(precision_score(y_test, pred, zero_division=0), 4))
print("Recall:", round(recall_score(y_test, pred, zero_division=0), 4))
print("F1:", round(f1_score(y_test, pred, zero_division=0), 4))
print("ROC-AUC:", round(roc_auc_score(y_test, prob), 4))

joblib.dump({"model": model, "features": FEATURES}, MODEL_PATH)
print("Saved model to", MODEL_PATH)

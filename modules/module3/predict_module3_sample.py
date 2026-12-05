import joblib
import pandas as pd

bundle = joblib.load("leadassist_module3_random_forest.joblib")
model = bundle["model"]
features = bundle["features"]

sample = pd.DataFrame([{
    "feasibility_score": 90,
    "budget_fit_score": 80,
    "timeline_fit_score": 85,
    "resource_fit_score": 88,
    "client_relationship_score": 85,
    "historical_projects": 3,
    "response_time_days": 2,
    "profit_margin_pct": 33.33,
    "project_risk_score": 20,
    "business_value_score": 80,
    "required_team_size": 5,
    "duration_months": 3,
    "integrations_count": 2
}])[features]

probability = model.predict_proba(sample)[0, 1] * 100
print(f"Predicted conversion probability: {probability:.2f}%")

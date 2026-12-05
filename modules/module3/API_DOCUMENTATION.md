# Module 3 API

Base URL in development: `http://127.0.0.1:8000`

Interactive OpenAPI documentation is available at `/docs`.

All data examples below use the included **synthetic demo dataset**. Returned
metrics and predictions are not validated against real-world data.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Service links |
| `GET` | `/health` | API, model, and CSV availability |
| `POST` | `/api/module3/decision` | Predict, score, recommend, and explain one lead |
| `POST` | `/api/module3/explain` | Return SHAP feature contributions |
| `GET` | `/api/module3/sample-leads` | Score the CSV demo leads for the dashboard |
| `GET` | `/api/module3/metrics` | Read supplied synthetic holdout metrics |

JSON request validation errors return HTTP `422`. Missing sample data or
evaluation metrics produce explicit service errors. The API enables CORS for
`http://localhost:5173` and `http://127.0.0.1:5173` by default.

## Lead request body

Both POST endpoints accept the same JSON object. Every field is required.
`lead_id` and `client_id` are non-empty strings. Score fields are finite numbers
from 0 through 100. Count/duration/cost/revenue fields are finite, non-negative
numbers. Extra fields are rejected.

```json
{
  "lead_id": "LD0001",
  "client_id": "CL0001",
  "feasibility_score": 75,
  "budget_fit_score": 54,
  "timeline_fit_score": 82,
  "resource_fit_score": 85,
  "client_relationship_score": 22,
  "historical_projects": 3,
  "response_time_days": 1,
  "profit_margin_pct": 23.77,
  "project_risk_score": 38,
  "business_value_score": 29,
  "required_team_size": 12,
  "duration_months": 6,
  "integrations_count": 2,
  "estimated_cost_inr": 178737,
  "expected_revenue_inr": 234482
}
```

The example is the first row of the supplied demo CSV. `profit_margin_pct` is a
model input from that row; the API separately derives margin for the
profitability result from revenue and expected profit.

## `GET /`

Example response:

```json
{
  "service": "LeadAssist Module 3 API",
  "health": "/health",
  "documentation": "/docs"
}
```

## `GET /health`

Example response:

```json
{
  "status": "ok",
  "model": {
    "loaded": true,
    "model_type": "RandomForestClassifier",
    "feature_count": 13,
    "features": [
      "feasibility_score",
      "budget_fit_score",
      "timeline_fit_score",
      "resource_fit_score",
      "client_relationship_score",
      "historical_projects",
      "response_time_days",
      "profit_margin_pct",
      "project_risk_score",
      "business_value_score",
      "required_team_size",
      "duration_months",
      "integrations_count"
    ],
    "path": "backend/models/conversion_model.joblib"
  },
  "dataset_available": true,
  "data_source": "synthetic_demo"
}
```

## `POST /api/module3/decision`

Send the lead request body above. The response includes the decision, action,
input factors, and SHAP explanation. `explainability.contributions` contains the
feature values and contribution signs for the positive class (`converted = 1`).

Example response (all 13 contribution values shown):

```json
{
  "lead_id": "LD0001",
  "client_id": "CL0001",
  "conversion_probability": 95.91,
  "expected_profit_inr": 55745.0,
  "profit_margin_pct": 23.77,
  "profitability_score": 47.55,
  "business_value_score": 29.0,
  "feasibility_score": 75.0,
  "project_risk_score": 38.0,
  "overall_decision_score": 58.59,
  "priority": "Medium Priority",
  "recommendation": {
    "action": "Proceed with proposal",
    "reason": "Conversion potential is high and the project has a positive profit with a healthy margin."
  },
  "explainability": {
    "available": true,
    "method": "SHAP TreeExplainer (converted = 1)",
    "positive_factors": [
      {
        "feature": "feasibility_score",
        "value": 75.0,
        "contribution": 0.12010604485405056,
        "direction": "positive"
      },
      {
        "feature": "required_team_size",
        "value": 12.0,
        "contribution": 0.08002642500993573,
        "direction": "positive"
      }
    ],
    "negative_factors": [
      {
        "feature": "client_relationship_score",
        "value": 22.0,
        "contribution": -0.017288582570276493,
        "direction": "negative"
      },
      {
        "feature": "budget_fit_score",
        "value": 54.0,
        "contribution": -0.005002029448475309,
        "direction": "negative"
      }
    ],
    "contributions": [
      {
        "feature": "feasibility_score",
        "value": 75.0,
        "contribution": 0.12010604485405056,
        "direction": "positive"
      },
      {
        "feature": "required_team_size",
        "value": 12.0,
        "contribution": 0.08002642500993573,
        "direction": "positive"
      },
      {
        "feature": "project_risk_score",
        "value": 38.0,
        "contribution": 0.07200540814876363,
        "direction": "positive"
      },
      {
        "feature": "resource_fit_score",
        "value": 85.0,
        "contribution": 0.046339413699655586,
        "direction": "positive"
      },
      {
        "feature": "timeline_fit_score",
        "value": 82.0,
        "contribution": 0.04364759839047873,
        "direction": "positive"
      },
      {
        "feature": "response_time_days",
        "value": 1.0,
        "contribution": 0.03230383609812664,
        "direction": "positive"
      },
      {
        "feature": "business_value_score",
        "value": 29.0,
        "contribution": 0.028187294454221808,
        "direction": "positive"
      },
      {
        "feature": "profit_margin_pct",
        "value": 23.77,
        "contribution": 0.021125414575393762,
        "direction": "positive"
      },
      {
        "feature": "client_relationship_score",
        "value": 22.0,
        "contribution": -0.017288582570276493,
        "direction": "negative"
      },
      {
        "feature": "historical_projects",
        "value": 3.0,
        "contribution": 0.015668530592056244,
        "direction": "positive"
      },
      {
        "feature": "integrations_count",
        "value": 2.0,
        "contribution": 0.011600505817987813,
        "direction": "positive"
      },
      {
        "feature": "duration_months",
        "value": 6.0,
        "contribution": 0.005590328955970583,
        "direction": "positive"
      },
      {
        "feature": "budget_fit_score",
        "value": 54.0,
        "contribution": -0.005002029448475309,
        "direction": "negative"
      }
    ],
    "explanation": "Positive values push the model output toward conversion; negative values push it away.",
    "error": null
  },
  "input_factors": {
    "feasibility_score": 75,
    "budget_fit_score": 54,
    "timeline_fit_score": 82,
    "resource_fit_score": 85,
    "client_relationship_score": 22,
    "historical_projects": 3,
    "response_time_days": 1,
    "profit_margin_pct": 23.77,
    "project_risk_score": 38,
    "business_value_score": 29,
    "required_team_size": 12,
    "duration_months": 6,
    "integrations_count": 2
  },
  "data_source": "synthetic_demo"
}
```

## `POST /api/module3/explain`

Request: the same lead body as `/api/module3/decision`.

Example response:

```json
{
  "available": true,
  "method": "SHAP TreeExplainer (converted = 1)",
  "positive_factors": [
    {
      "feature": "feasibility_score",
      "value": 75.0,
      "contribution": 0.12010604485405056,
      "direction": "positive"
    }
  ],
  "negative_factors": [
    {
      "feature": "client_relationship_score",
      "value": 22.0,
      "contribution": -0.017288582570276493,
      "direction": "negative"
    }
  ],
  "contributions": ["All feature contributions are returned as FeatureContribution objects"],
  "explanation": "Positive values push the model output toward conversion; negative values push it away.",
  "error": null
}
```

If SHAP calculation fails, `available` is false, factor arrays are empty, and
the response includes a human-readable fallback and an error string. SHAP
contributions explain the model output; they are not causal effects.

## `GET /api/module3/sample-leads`

Returns all scored demo leads; the response is abbreviated here.

```json
{
  "count": 300,
  "data_source": "synthetic_demo",
  "synthetic_data_notice": "Synthetic demo data from the supplied dummy dataset. It is not real business data and its evaluation metrics do not represent real-world accuracy.",
  "leads": [
    {
      "lead_id": "LD0001",
      "client_id": "CL0001",
      "estimated_cost_inr": 178737,
      "expected_revenue_inr": 234482,
      "input_factors": {
        "feasibility_score": 75,
        "budget_fit_score": 54,
        "timeline_fit_score": 82,
        "resource_fit_score": 85,
        "client_relationship_score": 22,
        "historical_projects": 3,
        "response_time_days": 1,
        "profit_margin_pct": 23.77,
        "project_risk_score": 38,
        "business_value_score": 29,
        "required_team_size": 12,
        "duration_months": 6,
        "integrations_count": 2
      },
      "conversion_probability": 95.91,
      "expected_profit_inr": 55745.0,
      "profit_margin_pct": 23.77,
      "project_risk_score": 38.0,
      "overall_decision_score": 58.59,
      "priority": "Medium Priority",
      "data_source": "synthetic_demo"
    }
  ]
}
```

## `GET /api/module3/metrics`

Returns the supplied holdout evaluation plus a synthetic-data notice. The
current supplied metrics include `records: 300`, `features: 13`,
`train_records: 225`, `test_records: 75`, accuracy `0.8667`, precision
`0.8889`, recall `0.9697`, F1 `0.9275`, ROC-AUC `0.766`, and the confusion
matrix. Treat these strictly as synthetic demo evaluation metrics, not
real-world validation.

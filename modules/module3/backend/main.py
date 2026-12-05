import json
import os
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.module3.decision_engine import score_decision
from backend.module3.explainability import explain_prediction
from backend.module3.prediction import (
    FEATURES,
    PROJECT_ROOT,
    conversion_probability,
    model_status,
)
from backend.module3.profitability import (
    analyze_profitability,
    business_value_score,
)
from backend.module3.recommendation import recommend_action
from backend.module3.schemas.decision_schema import (
    DecisionResponse,
    ExplainabilityResult,
    LeadInput,
    RecommendationResult,
    SampleLead,
    SampleLeadsResponse,
)


DATASET_PATH = PROJECT_ROOT / "leadassist_module3_dummy_dataset.csv"
METRICS_PATH = PROJECT_ROOT / "module3_model_evaluation.json"
SYNTHETIC_NOTICE = (
    "Synthetic demo data from the supplied dummy dataset. It is not real business data "
    "and its evaluation metrics do not represent real-world accuracy."
)

app = FastAPI(
    title="LeadAssist Module 3 API",
    description="Multi-factor lead decision and recommendation engine.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in (
        os.getenv(
                "MODULE3_CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173",
            )
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def model_features(lead: LeadInput) -> dict[str, float]:
    return {
        name: float(getattr(lead, name))
        for name in (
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
            "integrations_count",
        )
    }


def _build_decision(lead: LeadInput, with_explanation: bool) -> dict[str, Any]:
    factors = model_features(lead)
    try:
        conversion = conversion_probability(factors)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    profitability = analyze_profitability(
        lead.estimated_cost_inr, lead.expected_revenue_inr
    )
    value = business_value_score(lead.business_value_score)
    decision = score_decision(
        conversion_probability=conversion,
        profitability_score=profitability["profitability_score"],
        business_value=value,
        client_relationship=lead.client_relationship_score,
        feasibility=lead.feasibility_score,
        project_risk=lead.project_risk_score,
    )
    action = recommend_action(
        conversion_probability=conversion,
        expected_profit_inr=profitability["expected_profit_inr"],
        profit_margin_pct=profitability["profit_margin_pct"],
        feasibility_score=lead.feasibility_score,
        project_risk_score=lead.project_risk_score,
        priority=str(decision["priority"]),
    )
    explainability = (
        explain_prediction(factors)
        if with_explanation
        else {
            "available": False,
            "method": "Not calculated for sample overview",
            "positive_factors": [],
            "negative_factors": [],
            "contributions": [],
            "explanation": "Open this lead to calculate a SHAP explanation.",
            "error": None,
        }
    )
    return {
        "lead_id": lead.lead_id,
        "client_id": lead.client_id,
        "conversion_probability": round(conversion, 2),
        **profitability,
        "business_value_score": round(value, 2),
        "feasibility_score": lead.feasibility_score,
        "project_risk_score": lead.project_risk_score,
        **decision,
        "recommendation": action,
        "explainability": explainability,
        "input_factors": factors,
        "data_source": "synthetic_demo",
    }


@app.get("/health")
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "model": model_status(),
        "dataset_available": DATASET_PATH.is_file(),
        "data_source": "synthetic_demo",
    }


@app.get("/")
def root() -> dict[str, str]:
    return {
        "service": "LeadAssist Module 3 API",
        "health": "/health",
        "documentation": "/docs",
    }


@app.post("/api/module3/decision", response_model=DecisionResponse)
def create_decision(lead: LeadInput) -> dict[str, Any]:
    return _build_decision(lead, with_explanation=True)


@app.post("/api/module3/explain", response_model=ExplainabilityResult)
def explain_lead(lead: LeadInput) -> dict[str, object]:
    return explain_prediction(model_features(lead))


@app.get("/api/module3/sample-leads", response_model=SampleLeadsResponse)
def sample_leads() -> SampleLeadsResponse:
    if not DATASET_PATH.is_file():
        raise HTTPException(
            status_code=503, detail="The synthetic sample dataset is unavailable."
        )
    try:
        dataset = pd.read_csv(DATASET_PATH)
        required = {
            "lead_id",
            "client_id",
            "estimated_cost_inr",
            "expected_revenue_inr",
            *FEATURES,
        }
        missing = sorted(required.difference(dataset.columns))
        if missing:
            raise HTTPException(
                status_code=500,
                detail=f"Sample dataset is missing required columns: {', '.join(missing)}",
            )
        leads = []
        for row in dataset.to_dict(orient="records"):
            lead = LeadInput(
                lead_id=str(row["lead_id"]),
                client_id=str(row["client_id"]),
                estimated_cost_inr=float(row["estimated_cost_inr"]),
                expected_revenue_inr=float(row["expected_revenue_inr"]),
                **{feature: float(row[feature]) for feature in FEATURES},
            )
            result = _build_decision(lead, with_explanation=False)
            leads.append(
                SampleLead(
                    lead_id=result["lead_id"],
                    client_id=result["client_id"],
                    estimated_cost_inr=float(row["estimated_cost_inr"]),
                    expected_revenue_inr=float(row["expected_revenue_inr"]),
                    input_factors=result["input_factors"],
                    conversion_probability=result["conversion_probability"],
                    expected_profit_inr=result["expected_profit_inr"],
                    profit_margin_pct=result["profit_margin_pct"],
                    project_risk_score=result["project_risk_score"],
                    overall_decision_score=result["overall_decision_score"],
                    priority=result["priority"],
                )
            )
        return SampleLeadsResponse(
            count=len(leads),
            data_source="synthetic_demo",
            synthetic_data_notice=SYNTHETIC_NOTICE,
            leads=leads,
        )
    except HTTPException:
        raise
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise HTTPException(
            status_code=500, detail=f"Could not read sample leads: {exc}"
        ) from exc


@app.get("/api/module3/metrics")
def metrics() -> dict[str, object]:
    if not METRICS_PATH.is_file():
        raise HTTPException(
            status_code=503, detail="The supplied evaluation metrics are unavailable."
        )
    try:
        with METRICS_PATH.open(encoding="utf-8") as metrics_file:
            evaluation = json.load(metrics_file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500, detail=f"Could not read evaluation metrics: {exc}"
        ) from exc
    return {
        **evaluation,
        "data_source": "synthetic_demo",
        "notice": SYNTHETIC_NOTICE,
    }

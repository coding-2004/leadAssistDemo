from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


Score = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]
NonNegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]


class LeadInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lead_id: str = Field(min_length=1, max_length=80)
    client_id: str = Field(min_length=1, max_length=80)
    feasibility_score: Score
    budget_fit_score: Score
    timeline_fit_score: Score
    resource_fit_score: Score
    client_relationship_score: Score
    historical_projects: NonNegative
    response_time_days: NonNegative
    profit_margin_pct: Annotated[float, Field(allow_inf_nan=False)]
    project_risk_score: Score
    business_value_score: Score
    required_team_size: NonNegative
    duration_months: NonNegative
    integrations_count: NonNegative
    estimated_cost_inr: NonNegative
    expected_revenue_inr: NonNegative


class FeatureContribution(BaseModel):
    feature: str
    value: float
    contribution: float
    direction: Literal["positive", "negative", "neutral"]


class ExplainabilityResult(BaseModel):
    available: bool
    method: str
    positive_factors: list[FeatureContribution]
    negative_factors: list[FeatureContribution]
    contributions: list[FeatureContribution]
    explanation: str
    error: str | None = None


class RecommendationResult(BaseModel):
    action: str
    reason: str


class DecisionResponse(BaseModel):
    lead_id: str
    client_id: str
    conversion_probability: float
    expected_profit_inr: float
    profit_margin_pct: float
    profitability_score: float
    business_value_score: float
    feasibility_score: float
    project_risk_score: float
    overall_decision_score: float
    priority: str
    recommendation: RecommendationResult
    explainability: ExplainabilityResult
    input_factors: dict[str, float]
    data_source: str = "synthetic_demo"


class SampleLead(BaseModel):
    lead_id: str
    client_id: str
    estimated_cost_inr: float
    expected_revenue_inr: float
    input_factors: dict[str, float]
    conversion_probability: float
    expected_profit_inr: float
    profit_margin_pct: float
    project_risk_score: float
    overall_decision_score: float
    priority: str
    data_source: str = "synthetic_demo"


class SampleLeadsResponse(BaseModel):
    count: int
    data_source: str
    synthetic_data_notice: str
    leads: list[SampleLead]


class ManagerDecision(BaseModel):
    lead_id: str = Field(min_length=1, max_length=80)
    decision: Literal["approve", "modify", "reject"]
    notes: str | None = Field(default=None, max_length=1000)

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class DecisionConfig:
    conversion_weight: float = 0.25
    profitability_weight: float = 0.20
    business_value_weight: float = 0.15
    client_relationship_weight: float = 0.15
    feasibility_weight: float = 0.15
    risk_weight: float = 0.10
    high_priority_threshold: float = 75.0
    medium_priority_threshold: float = 50.0

    @classmethod
    def from_environment(cls) -> "DecisionConfig":
        config = cls(
            conversion_weight=float(os.getenv("MODULE3_WEIGHT_CONVERSION", "0.25")),
            profitability_weight=float(os.getenv("MODULE3_WEIGHT_PROFITABILITY", "0.20")),
            business_value_weight=float(os.getenv("MODULE3_WEIGHT_BUSINESS_VALUE", "0.15")),
            client_relationship_weight=float(os.getenv("MODULE3_WEIGHT_CLIENT_RELATIONSHIP", "0.15")),
            feasibility_weight=float(os.getenv("MODULE3_WEIGHT_FEASIBILITY", "0.15")),
            risk_weight=float(os.getenv("MODULE3_WEIGHT_RISK", "0.10")),
            high_priority_threshold=float(os.getenv("MODULE3_HIGH_PRIORITY_THRESHOLD", "75")),
            medium_priority_threshold=float(os.getenv("MODULE3_MEDIUM_PRIORITY_THRESHOLD", "50")),
        )
        weights = config.weights
        if any(weight < 0 for weight in weights.values()):
            raise ValueError("Decision weights must be non-negative.")
        if abs(sum(weights.values()) - 1.0) > 1e-9:
            raise ValueError("Decision weights must sum to 1.")
        if not 0 <= config.medium_priority_threshold < config.high_priority_threshold <= 100:
            raise ValueError("Priority thresholds must satisfy 0 <= medium < high <= 100.")
        return config

    @property
    def weights(self) -> dict[str, float]:
        return {
            "conversion": self.conversion_weight,
            "profitability": self.profitability_weight,
            "business_value": self.business_value_weight,
            "client_relationship": self.client_relationship_weight,
            "feasibility": self.feasibility_weight,
            "risk": self.risk_weight,
        }


CONFIG = DecisionConfig.from_environment()


def score_decision(
    conversion_probability: float,
    profitability_score: float,
    business_value: float,
    client_relationship: float,
    feasibility: float,
    project_risk: float,
) -> dict[str, float | str]:
    score = (
        CONFIG.conversion_weight * conversion_probability
        + CONFIG.profitability_weight * profitability_score
        + CONFIG.business_value_weight * business_value
        + CONFIG.client_relationship_weight * client_relationship
        + CONFIG.feasibility_weight * feasibility
        + CONFIG.risk_weight * (100 - project_risk)
    )
    bounded_score = max(0.0, min(100.0, score))
    if bounded_score >= CONFIG.high_priority_threshold:
        priority = "High Priority"
    elif bounded_score >= CONFIG.medium_priority_threshold:
        priority = "Medium Priority"
    else:
        priority = "Low Priority"
    return {
        "overall_decision_score": round(bounded_score, 2),
        "priority": priority,
    }

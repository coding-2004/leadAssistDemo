def recommend_action(
    conversion_probability: float,
    expected_profit_inr: float,
    profit_margin_pct: float,
    feasibility_score: float,
    project_risk_score: float,
    priority: str,
) -> dict[str, str]:
    if feasibility_score < 50:
        return {
            "action": "Request requirement clarification",
            "reason": "Low feasibility may indicate unclear scope, constraints, or delivery requirements.",
        }
    if project_risk_score >= 70:
        return {
            "action": "Conduct risk assessment",
            "reason": "The project risk score is high; review delivery, budget, and dependency risks before committing.",
        }
    if conversion_probability >= 70 and expected_profit_inr > 0 and profit_margin_pct >= 20:
        return {
            "action": "Proceed with proposal",
            "reason": "Conversion potential is high and the project has a positive profit with a healthy margin.",
        }
    if conversion_probability >= 70:
        return {
            "action": "Review pricing",
            "reason": "Conversion potential is high, but the expected profit or margin needs improvement.",
        }
    if priority == "Medium Priority":
        return {
            "action": "Schedule client follow-up",
            "reason": "A timely follow-up can clarify interest and improve the lead assessment.",
        }
    if priority == "Low Priority":
        return {
            "action": "De-prioritize lead",
            "reason": "The combined decision score is low relative to the configured priorities.",
        }
    return {
        "action": "Schedule strategic client follow-up",
        "reason": "The lead has high overall priority; validate remaining uncertainties with the client.",
    }

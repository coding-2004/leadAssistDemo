def analyze_profitability(
    estimated_cost_inr: float, expected_revenue_inr: float
) -> dict[str, float]:
    expected_profit = expected_revenue_inr - estimated_cost_inr
    profit_margin = (
        expected_profit / expected_revenue_inr * 100
        if expected_revenue_inr > 0
        else 0.0
    )
    profitability_score = max(0.0, min(100.0, profit_margin * 2))
    return {
        "expected_profit_inr": round(expected_profit, 2),
        "profit_margin_pct": round(profit_margin, 2),
        "profitability_score": round(profitability_score, 2),
    }


def business_value_score(raw_score: float) -> float:
    return max(0.0, min(100.0, float(raw_score)))

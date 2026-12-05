import unittest

import pandas as pd

from backend.main import create_decision, health, root
from backend.module3.decision_engine import score_decision
from backend.module3.explainability import explain_prediction
from backend.module3.prediction import FEATURES, conversion_probability, model_status
from backend.module3.profitability import analyze_profitability
from backend.module3.recommendation import recommend_action
from backend.module3.schemas.decision_schema import LeadInput


class Module3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = pd.read_csv("leadassist_module3_dummy_dataset.csv")
        cls.row = cls.dataset.iloc[0].to_dict()
        cls.features = {name: float(cls.row[name]) for name in FEATURES}

    def lead_from_row(self, row=None):
        row = row or self.row
        return LeadInput(
            lead_id=str(row["lead_id"]),
            client_id=str(row["client_id"]),
            estimated_cost_inr=float(row["estimated_cost_inr"]),
            expected_revenue_inr=float(row["expected_revenue_inr"]),
            **{name: float(row[name]) for name in FEATURES},
        )

    def test_existing_model_loads_and_predicts_positive_class_probability(self):
        status = model_status()
        probability = conversion_probability(self.features)
        self.assertTrue(status["loaded"])
        self.assertEqual(status["feature_count"], 13)
        self.assertGreaterEqual(probability, 0)
        self.assertLessEqual(probability, 100)

    def test_profitability_handles_zero_revenue_and_loss(self):
        zero_revenue = analyze_profitability(10_000, 0)
        loss = analyze_profitability(120, 100)
        self.assertEqual(zero_revenue["expected_profit_inr"], -10_000)
        self.assertEqual(zero_revenue["profit_margin_pct"], 0)
        self.assertEqual(loss["profit_margin_pct"], -20)
        self.assertEqual(loss["profitability_score"], 0)

    def test_decision_formula_and_priority_threshold(self):
        result = score_decision(80, 60, 70, 80, 90, 20)
        self.assertEqual(result["overall_decision_score"], 76)
        self.assertEqual(result["priority"], "High Priority")

    def test_recommendation_rules(self):
        cases = [
            (
                dict(conversion_probability=80, expected_profit_inr=200, profit_margin_pct=25,
                     feasibility_score=80, project_risk_score=20, priority="High Priority"),
                "Proceed with proposal",
            ),
            (
                dict(conversion_probability=80, expected_profit_inr=10, profit_margin_pct=5,
                     feasibility_score=80, project_risk_score=20, priority="High Priority"),
                "Review pricing",
            ),
            (
                dict(conversion_probability=55, expected_profit_inr=10, profit_margin_pct=5,
                     feasibility_score=30, project_risk_score=20, priority="Medium Priority"),
                "Request requirement clarification",
            ),
            (
                dict(conversion_probability=55, expected_profit_inr=10, profit_margin_pct=5,
                     feasibility_score=80, project_risk_score=80, priority="Medium Priority"),
                "Conduct risk assessment",
            ),
            (
                dict(conversion_probability=40, expected_profit_inr=10, profit_margin_pct=5,
                     feasibility_score=80, project_risk_score=20, priority="Medium Priority"),
                "Schedule client follow-up",
            ),
            (
                dict(conversion_probability=20, expected_profit_inr=10, profit_margin_pct=5,
                     feasibility_score=80, project_risk_score=20, priority="Low Priority"),
                "De-prioritize lead",
            ),
        ]
        for inputs, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(recommend_action(**inputs)["action"], expected)

    def test_shap_explains_positive_class_without_invented_values(self):
        result = explain_prediction(self.features)
        self.assertTrue(result["available"], result["error"])
        self.assertTrue(result["contributions"])
        self.assertEqual(
            {item["feature"] for item in result["contributions"]}, set(FEATURES)
        )
        self.assertTrue(all(item["contribution"] > 0 for item in result["positive_factors"]))
        self.assertTrue(all(item["contribution"] < 0 for item in result["negative_factors"]))

    def test_decision_api_response_contains_engine_and_explanation_results(self):
        result = create_decision(self.lead_from_row())
        self.assertEqual(result["lead_id"], str(self.row["lead_id"]))
        self.assertIn(result["priority"], {"High Priority", "Medium Priority", "Low Priority"})
        self.assertIn("expected_profit_inr", result)
        self.assertIn("recommendation", result)
        self.assertTrue(result["explainability"]["available"])

    def test_health_reports_model_and_synthetic_fallback(self):
        result = health()
        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["model"]["loaded"])
        self.assertEqual(result["data_source"], "synthetic_demo")

    def test_api_root_exposes_service_and_docs_links(self):
        result = root()
        self.assertEqual(result["service"], "LeadAssist Module 3 API")
        self.assertEqual(result["documentation"], "/docs")


if __name__ == "__main__":
    unittest.main()

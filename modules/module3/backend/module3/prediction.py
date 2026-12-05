from pathlib import Path
from typing import Mapping

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "backend" / "models" / "conversion_model.joblib"
EXPECTED_FEATURES = (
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


def _load_model() -> tuple[object, tuple[str, ...]]:
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Conversion model not found: {MODEL_PATH}")
    bundle = joblib.load(MODEL_PATH)
    if not isinstance(bundle, dict) or "model" not in bundle or "features" not in bundle:
        raise ValueError("The saved model bundle must contain 'model' and 'features'.")
    features = tuple(bundle["features"])
    if features != EXPECTED_FEATURES:
        raise ValueError(
            "Saved model features do not match the expected 13-feature contract."
        )
    model = bundle["model"]
    if not hasattr(model, "predict_proba") or 1 not in model.classes_:
        raise ValueError("The saved model must support probabilities for class 1.")
    return model, features


MODEL, FEATURES = _load_model()


def feature_frame(values: Mapping[str, float]) -> pd.DataFrame:
    missing = [feature for feature in FEATURES if feature not in values]
    if missing:
        raise ValueError(f"Missing model features: {', '.join(missing)}")
    return pd.DataFrame([{feature: values[feature] for feature in FEATURES}])


def conversion_probability(values: Mapping[str, float]) -> float:
    frame = feature_frame(values)
    positive_index = list(MODEL.classes_).index(1)
    return float(MODEL.predict_proba(frame)[0, positive_index] * 100)


def model_status() -> dict[str, object]:
    return {
        "loaded": True,
        "model_type": type(MODEL).__name__,
        "feature_count": len(FEATURES),
        "features": list(FEATURES),
        "path": str(MODEL_PATH),
    }

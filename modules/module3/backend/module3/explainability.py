from typing import Any, Mapping

import numpy as np

from backend.module3.prediction import FEATURES, MODEL, feature_frame


def _positive_class_values(shap_values: Any, positive_index: int) -> np.ndarray:
    if hasattr(shap_values, "values"):
        shap_values = shap_values.values
    if isinstance(shap_values, list):
        if positive_index >= len(shap_values):
            raise ValueError("SHAP output does not contain the positive class.")
        values = np.asarray(shap_values[positive_index])
        return values[0] if values.ndim == 2 else values
    values = np.asarray(shap_values)
    if values.ndim == 3:
        if values.shape[-1] == len(MODEL.classes_):
            return values[0, :, positive_index]
        if values.shape[1] == len(MODEL.classes_):
            return values[0, positive_index, :]
        raise ValueError(f"Unsupported SHAP output shape: {values.shape}")
    if values.ndim == 2:
        return values[0]
    if values.ndim == 1:
        return values
    raise ValueError(f"Unsupported SHAP output shape: {values.shape}")


def explain_prediction(values: Mapping[str, float]) -> dict[str, object]:
    try:
        import shap

        frame = feature_frame(values)
        explainer = shap.TreeExplainer(MODEL)
        shap_values = explainer.shap_values(frame, check_additivity=False)
        contributions = _positive_class_values(
            shap_values, list(MODEL.classes_).index(1)
        )
        if len(contributions) != len(FEATURES):
            raise ValueError(
                f"Expected {len(FEATURES)} SHAP values, received {len(contributions)}."
            )
        items = []
        for feature, contribution in zip(FEATURES, contributions, strict=True):
            amount = float(contribution)
            items.append(
                {
                    "feature": feature,
                    "value": float(frame.iloc[0][feature]),
                    "contribution": amount,
                    "direction": (
                        "positive" if amount > 0 else "negative" if amount < 0 else "neutral"
                    ),
                }
            )
        items.sort(key=lambda item: abs(item["contribution"]), reverse=True)
        positive = [item for item in items if item["contribution"] > 0]
        negative = [item for item in items if item["contribution"] < 0]
        top_effects = [
            f"{item['feature'].replace('_', ' ')} ({item['contribution']:+.4f})"
            for item in items[:3]
        ]
        explanation = (
            "For the converted (class 1) prediction, the largest feature contributions are "
            + ", ".join(top_effects)
            + ". Positive values push the model output toward conversion; negative values push it away."
            if top_effects
            else "SHAP returned no non-zero feature contributions for this lead."
        )
        return {
            "available": True,
            "method": "SHAP TreeExplainer (converted = 1)",
            "positive_factors": positive,
            "negative_factors": negative,
            "contributions": items,
            "explanation": explanation,
            "error": None,
        }
    except Exception as exc:
        return {
            "available": False,
            "method": "SHAP TreeExplainer",
            "positive_factors": [],
            "negative_factors": [],
            "contributions": [],
            "explanation": (
                "A SHAP explanation could not be calculated for this lead. "
                "No contribution values are shown; the model prediction is not a feature-level explanation."
            ),
            "error": f"{type(exc).__name__}: {exc}",
        }

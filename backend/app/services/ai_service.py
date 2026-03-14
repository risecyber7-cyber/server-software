from pathlib import Path

import joblib


SEVERITY_ORDER = ["Low", "Medium", "High", "Critical"]
MODEL_PATH = Path(__file__).resolve().parents[2] / "ai_engine" / "models" / "risk_model.joblib"


class RiskClassifier:
    def __init__(self) -> None:
        self.model = None
        if MODEL_PATH.exists():
            self.model = joblib.load(MODEL_PATH)

    def predict(self, finding_type: str, status_code: int, response_length: int, indicator: float) -> tuple[str, float]:
        if self.model is None:
            score = min(0.99, max(0.2, indicator))
            if "sql" in finding_type.lower() or "injection" in finding_type.lower():
                return "High", max(score, 0.7)
            if "xss" in finding_type.lower():
                return "Medium", max(score, 0.6)
            if "tls" in finding_type.lower() or "headers" in finding_type.lower():
                return "Low", max(score, 0.55)
            return "Medium", score

        pred = self.model.predict([[status_code, response_length, indicator]])[0]
        probs = self.model.predict_proba([[status_code, response_length, indicator]])[0]
        confidence = max(probs)
        return str(pred), float(confidence)


risk_classifier = RiskClassifier()

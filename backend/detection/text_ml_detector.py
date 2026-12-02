
from pathlib import Path

import joblib


class TextMLDetector:
    """ML classifier for SMS/text content. Supporting signal only."""

    def __init__(self, model_path=None):
        self.model_path = Path(
            model_path or "backend/models/text_classifier/text_classifier.joblib"
        )
        self.model = None
        self.enabled = False
        self.load_error = None

        try:
            if self.model_path.exists():
                self.model = joblib.load(self.model_path)
                self.enabled = True
        except Exception as exc:
            self.load_error = str(exc)

    def predict(self, text):
        if not self.enabled or not text or not text.strip():
            return None

        try:
            prediction = int(self.model.predict([text])[0])

            score = None
            if hasattr(self.model, "decision_function"):
                score = float(self.model.decision_function([text])[0])

            return {
                "predicted_label": prediction,
                "predicted_class": "SCAM" if prediction == 1 else "LEGIT",
                "decision_score": score,
            }
        except Exception:
            return None

    def get_status(self):
        return {
            "enabled": self.enabled,
            "model_path": str(self.model_path),
            "load_error": self.load_error,
        }

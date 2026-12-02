
from pathlib import Path

import joblib
from sentence_transformers import SentenceTransformer


class SemanticDetector:
    """Semantic embedding classifier. Supporting signal only."""

    def __init__(self, model_dir=None):
        self.model_dir = Path(
            model_dir or "backend/models/semantic_classifier"
        )
        self.encoder = None
        self.classifier = None
        self.enabled = False
        self.load_error = None

        try:
            encoder_path = self.model_dir / "embedding_model"
            classifier_path = self.model_dir / "semantic_classifier.joblib"

            if encoder_path.exists() and classifier_path.exists():
                self.encoder = SentenceTransformer(
                    str(encoder_path),
                    device="cpu",
                    local_files_only=True,
                )
                self.classifier = joblib.load(classifier_path)
                self.enabled = True

        except Exception as exc:
            self.load_error = str(exc)
            self.encoder = None
            self.classifier = None

    def predict(self, text):
        if not self.enabled or not text or not text.strip():
            return None

        try:
            embedding = self.encoder.encode(
                [text],
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )

            prediction = int(self.classifier.predict(embedding)[0])

            score = None
            if hasattr(self.classifier, "decision_function"):
                score = float(
                    self.classifier.decision_function(embedding)[0]
                )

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
            "model_dir": str(self.model_dir),
            "load_error": self.load_error,
        }

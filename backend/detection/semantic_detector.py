# from pathlib import Path

# import joblib


# class SemanticDetector:
#     """Semantic embedding classifier. Supporting signal only."""

#     def __init__(self, model_dir=None):
#         self.model_dir = Path(
#             model_dir or "backend/models/semantic_classifier"
#         )
#         self.encoder = None
#         self.classifier = None
#         self.enabled = False
#         self.load_error = None

#         try:
#             encoder_path = self.model_dir / "embedding_model"
#             classifier_path = self.model_dir / "semantic_classifier.joblib"

#             if not encoder_path.exists() or not classifier_path.exists():
#                 return

#             from sentence_transformers import SentenceTransformer

#             self.encoder = SentenceTransformer(
#                 str(encoder_path),
#                 device="cpu",
#                 local_files_only=True,
#             )
#             self.classifier = joblib.load(classifier_path)
#             self.enabled = True

#         except Exception as exc:
#             self.load_error = str(exc)
#             self.encoder = None
#             self.classifier = None

#     def predict(self, text):
#         if not self.enabled or not text or not text.strip():
#             return None

#         try:
#             embedding = self.encoder.encode(
#                 [text],
#                 convert_to_numpy=True,
#                 normalize_embeddings=True,
#                 show_progress_bar=False,
#             )

#             prediction = int(self.classifier.predict(embedding)[0])

#             score = None
#             if hasattr(self.classifier, "decision_function"):
#                 score = float(
#                     self.classifier.decision_function(embedding)[0]
#                 )

#             return {
#                 "predicted_label": prediction,
#                 "predicted_class": "SCAM" if prediction == 1 else "LEGIT",
#                 "decision_score": score,
#             }

#         except Exception:
#             return None

#     def get_status(self):
#         return {
#             "enabled": self.enabled,
#             "model_dir": str(self.model_dir),
#             "load_error": self.load_error,
#         }

from pathlib import Path
from threading import Lock

import joblib


class SemanticDetector:
    """Semantic embedding classifier with lazy model loading."""

    def __init__(self, model_dir=None):
        self.model_dir = Path(
            model_dir or "backend/models/semantic_classifier"
        )
        self.encoder = None
        self.classifier = None
        self.enabled = False
        self.load_error = None

        self._load_attempted = False
        self._load_lock = Lock()

    def _ensure_loaded(self):
        """Load the local embedding model once, on first actual use."""
        if self.enabled:
            return True

        if self._load_attempted:
            return False

        with self._load_lock:
            if self.enabled:
                return True

            if self._load_attempted:
                return False

            self._load_attempted = True

            encoder_path = self.model_dir / "embedding_model"
            classifier_path = (
                self.model_dir / "semantic_classifier.joblib"
            )

            if not encoder_path.exists() or not classifier_path.exists():
                self.load_error = "Required semantic model files not found."
                return False

            try:
                from sentence_transformers import SentenceTransformer

                self.encoder = SentenceTransformer(
                    str(encoder_path),
                    device="cpu",
                    local_files_only=True,
                )
                self.classifier = joblib.load(classifier_path)
                self.enabled = True
                self.load_error = None
                return True

            except Exception as exc:
                self.load_error = str(exc)
                self.encoder = None
                self.classifier = None
                self.enabled = False
                return False

    def get_encoder(self):
        """Return the shared encoder, loading it only when needed."""
        if not self._ensure_loaded():
            return None
        return self.encoder

    def predict(self, text):
        if not text or not text.strip():
            return None

        if not self._ensure_loaded():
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
            "loaded": self.encoder is not None,
            "model_dir": str(self.model_dir),
            "load_error": self.load_error,
        }
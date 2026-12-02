
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib


class URLMLDetector:
    """
    ML-based URL classifier.

    ML predictions are supporting metadata only.
    They do not determine the final risk assessment.
    """

    URL_PATTERN = re.compile(
        r"""(?i)\b(?:https?://|www\.)[^\s<>"']+"""
    )

    def __init__(self, model_path: Optional[str] = None):
        self.model_path = Path(
            model_path
            or "backend/models/url_classifier/url_classifier.joblib"
        )

        self.model = None
        self.enabled = False
        self.load_error = None

        self._load_model()

    def _load_model(self) -> None:
        try:
            if not self.model_path.exists():
                self.load_error = (
                    f"Model file not found: {self.model_path}"
                )
                return

            self.model = joblib.load(self.model_path)

            if not hasattr(self.model, "predict"):
                self.load_error = (
                    "Loaded model has no predict() method."
                )
                self.model = None
                return

            self.enabled = True

        except Exception as exc:
            self.model = None
            self.enabled = False
            self.load_error = str(exc)

    def extract_urls(self, content: str) -> List[str]:
        """Extract URLs from text without opening or resolving them."""

        if not isinstance(content, str) or not content.strip():
            return []

        urls = []
        seen = set()

        for match in self.URL_PATTERN.findall(content):
            # Remove common trailing punctuation from messages.
            url = match.rstrip(".,;:!?)]}")

            if url and url.lower() not in seen:
                urls.append(url)
                seen.add(url.lower())

        return urls

    def predict(self, urls: List[str]) -> List[Dict[str, Any]]:
        """
        Return predictions and decision scores.

        Decision scores are not probabilities.
        """

        if not self.enabled or self.model is None:
            return []

        valid_urls = [
            url.strip()
            for url in urls
            if isinstance(url, str) and url.strip()
        ]

        if not valid_urls:
            return []

        try:
            predictions = self.model.predict(valid_urls)

            scores = None
            if hasattr(self.model, "decision_function"):
                try:
                    raw_scores = self.model.decision_function(valid_urls)
                    scores = raw_scores.tolist()

                    if not isinstance(scores, list):
                        scores = [scores]

                except Exception:
                    scores = None

            results = []

            for index, (url, prediction) in enumerate(
                zip(valid_urls, predictions)
            ):
                label = int(prediction)

                results.append({
                    "url": url,
                    "predicted_label": label,
                    "predicted_class": (
                        "SCAM" if label == 1 else "LEGIT"
                    ),
                    "decision_score": (
                        float(scores[index])
                        if scores is not None
                        else None
                    ),
                })

            return results

        except Exception:
            # ML failure must never interrupt rule-based analysis.
            return []

    def get_status(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "model_path": str(self.model_path),
            "load_error": self.load_error,
        }

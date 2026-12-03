
import os
from typing import List

from backend.detection.text_detector import TextDetector
from backend.detection.identity_detector import IdentityDetector
from backend.detection.payment_detector import PaymentDetector
from backend.detection.impersonation_detector import ImpersonationDetector
from backend.detection.url_detector import URLDetector
from backend.detection.qr_detector import QRDetector
from backend.detection.url_ml_detector import URLMLDetector
from backend.detection.text_ml_detector import TextMLDetector
from backend.schemas.common import DetectionResult
from backend.schemas.response import AnalyzeResponse
from backend.services.risk_engine import RiskEngine
from backend.services.gemini_service import GeminiService
from backend.services.qr_decoder import QRDecoder
from backend.services.rag_service import RAGService
from backend.services.ocr_service import OCRService
class AnalysisService:
    """
    Orchestrate detection modules, risk assessment,
    and optional Gemini explanation.

    Supported public input types:
        - text
        - url
        - image (Base64 QR decoding and OCR)
    """

    def __init__(self):
        # Text-based detectors
        self.text_detector = TextDetector()
        self.identity_detector = IdentityDetector()
        self.payment_detector = PaymentDetector()
        self.impersonation_detector = ImpersonationDetector()

        # URL and QR detectors
        self.url_detector = URLDetector()
        self.url_ml_detector = URLMLDetector()
        self.text_ml_detector = TextMLDetector()
        self.enable_semantic = (
            os.getenv("ENABLE_SEMANTIC_CLASSIFIER", "true").lower()
            == "true"
        )

        if self.enable_semantic:
            from backend.detection.semantic_detector import SemanticDetector
            self.semantic_detector = SemanticDetector()
        else:
            self.semantic_detector = None

        self.rag_service = RAGService(self.semantic_detector)
        self.qr_detector = QRDetector()
        self.qr_decoder = QRDecoder()

        # AI explanation and OCR
        self.gemini_service = GeminiService()
        self.enable_ocr = (
            os.getenv("ENABLE_OCR", "true").lower() == "true"
        )
        self.ocr_service = OCRService()

    def analyze(
        self,
        content: str,
        input_type: str,
    ) -> AnalyzeResponse:
        """
        Analyze user input and return the risk assessment
        with an optional Gemini explanation.
        """

        if input_type not in ("text", "url", "image"):
            raise ValueError(
                "input_type must be 'text', 'url', or 'image'."
            )

        if not isinstance(content, str):
            raise TypeError("content must be a string.")

        if not content.strip():
            raise ValueError("content must not be empty.")

        detection_results: List[DetectionResult] = []

        if input_type == "text":
            detection_results.extend(
                self._analyze_text(content)
            )

        elif input_type == "url":
            detection_results.extend(
                self._analyze_url(content)
            )

        elif input_type == "image":
            # Step 1: Decode Base64 into an OpenCV image once.
            image = self.qr_decoder.decode_image(content)

            # Step 2: Try QR decoding first.
            qr_payload = self.qr_decoder.try_decode_image(image)

            if qr_payload:
                normalized_payload = qr_payload.lower()

                if normalized_payload.startswith(
                    ("https://", "http://", "www.")
                ):
                    # URL QR: rule-based + ML supporting metadata.
                    url_result = self.url_detector.detect(
                        qr_payload, "url"
                    )
                    self._attach_url_ml_metadata(
                        qr_payload, url_result
                    )
                    detection_results.append(url_result)

                elif qr_payload.startswith("000201"):
                    # EMVCo / VietQR payment QR.
                    detection_results.append(
                        self.qr_detector.detect(qr_payload, "url")
                    )

                else:
                    # Ordinary text QR.
                    detection_results.extend(
                        self._analyze_text(qr_payload)
                    )

            else:
                # Step 3: No readable QR -> fallback to OCR.
                if not self.enable_ocr:
                    raise ValueError(
                        "OCR is disabled on this deployment."
                    )

                extracted_text = self.ocr_service.extract_text(image)

                if not extracted_text.strip():
                    raise ValueError(
                        "No readable QR code or text found in image."
                    )

                # Step 4: Analyze extracted text.
                detection_results.extend(
                    self._analyze_text(extracted_text)
                )

        # RiskEngine remains the only component determining risk.
        risk_assessment = RiskEngine.assess(
            detection_results=detection_results,
            input_type=input_type,
        )

        # Retrieve similar community cases after risk assessment.
        if input_type == "image":
            rag_query = " ".join(
                item.description
                for result in detection_results
                for item in result.evidence
            )
            if not rag_query:
                rag_query = " ".join(risk_assessment.reasons)
        else:
            rag_query = content

        retrieved_knowledge = self.rag_service.retrieve(rag_query)

        # Gemini only explains the existing assessment.
        explanation = self.gemini_service.explain(
            risk_assessment=risk_assessment,
            detection_results=detection_results,
            retrieved_knowledge=retrieved_knowledge,
        )

        risk_assessment.explanation = explanation

        return risk_assessment

    def _attach_url_ml_metadata(
        self,
        content: str,
        url_result: DetectionResult,
    ) -> None:
        """
        Attach ML predictions as metadata only.

        This method deliberately does not modify:
        - is_suspicious
        - confidence
        - fraud_type
        - evidence
        """

        urls = self.url_ml_detector.extract_urls(content)
        predictions = self.url_ml_detector.predict(urls)

        url_result.metadata["url_ml"] = {
            "enabled": self.url_ml_detector.enabled,
            "predictions": predictions,
            "role": "supporting_signal_only",
        }
    def _attach_text_ml_metadata(
        self,
        content: str,
        detection_results: List[DetectionResult],
    ) -> None:
        """Attach SMS ML prediction as supporting metadata only."""

        prediction = self.text_ml_detector.predict(content)

        for result in detection_results:
            if result.detector_name == "text_detector":
                result.metadata["text_ml"] = {
                    "enabled": self.text_ml_detector.enabled,
                    "prediction": prediction,
                    "role": "supporting_signal_only",
                }
                break
    def _attach_semantic_metadata(
        self,
        content: str,
        detection_results: List[DetectionResult],
    ) -> None:
        """Attach semantic prediction as supporting metadata only."""

        if self.semantic_detector is None:
            return

        prediction = self.semantic_detector.predict(content)

        for result in detection_results:
            if result.detector_name == "text_detector":
                result.metadata["semantic"] = {
                    "enabled": self.semantic_detector.enabled,
                    "prediction": prediction,
                    "role": "supporting_signal_only",
                }
                break

    def _analyze_text(
        self,
        content: str,
    ) -> List[DetectionResult]:
        """Run detectors that support text input."""

        url_result = self.url_detector.detect(content, "text")

        self._attach_url_ml_metadata(content, url_result)

        results = [
            self.text_detector.detect(content, "text"),
            self.identity_detector.detect(content, "text"),
            self.payment_detector.detect(content, "text"),
            self.impersonation_detector.detect(content, "text"),
            url_result,
        ]

        self._attach_text_ml_metadata(content, results)
        self._attach_semantic_metadata(content, results)

        return results

    def _analyze_url(
        self,
        content: str,
    ) -> List[DetectionResult]:
        """Analyze a URL or decoded QR payload."""

        url_result = self.url_detector.detect(content, "url")

        self._attach_url_ml_metadata(
            content, url_result
        )

        results = [
            url_result,
            self.qr_detector.detect(content, "url"),
        ]

        return results

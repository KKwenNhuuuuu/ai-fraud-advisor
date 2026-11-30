
# from typing import List

# from backend.detection.text_detector import TextDetector
# from backend.detection.identity_detector import IdentityDetector
# from backend.detection.payment_detector import PaymentDetector
# from backend.detection.impersonation_detector import ImpersonationDetector
# from backend.detection.url_detector import URLDetector
# from backend.detection.qr_detector import QRDetector

# from backend.schemas.common import DetectionResult
# from backend.schemas.response import AnalyzeResponse
# from backend.services.risk_engine import RiskEngine


# class AnalysisService:
#     """
#     Orchestrate detection modules and aggregate their results.

#     Supported public input types:
#         - text
#         - url
#         - image (not implemented yet)
#     """

#     def __init__(self):
#         # Text-based detectors
#         self.text_detector = TextDetector()
#         self.identity_detector = IdentityDetector()
#         self.payment_detector = PaymentDetector()
#         self.impersonation_detector = ImpersonationDetector()

#         # URL and QR detectors
#         self.url_detector = URLDetector()
#         self.qr_detector = QRDetector()

#     def analyze(
#         self,
#         content: str,
#         input_type: str,
#     ) -> AnalyzeResponse:
#         """
#         Analyze user input and return the aggregated risk assessment.
#         """

#         # Validate input type
#         if input_type not in ("text", "url", "image"):
#             raise ValueError(
#                 "input_type must be 'text', 'url', or 'image'."
#             )

#         # Image decoding has not been implemented.
#         if input_type == "image":
#             raise NotImplementedError(
#                 "Image analysis is not available yet. "
#                 "Image decoding and OCR must be implemented first."
#             )

#         # Validate content
#         if not isinstance(content, str):
#             raise TypeError("content must be a string.")

#         if not content.strip():
#             raise ValueError("content must not be empty.")

#         # Collect standardized detector results.
#         detection_results: List[DetectionResult] = []

#         if input_type == "text":
#             detection_results.extend(
#                 self._analyze_text(content)
#             )

#         elif input_type == "url":
#             detection_results.extend(
#                 self._analyze_url(content)
#             )

#         # Aggregate all detector outputs.
#         return RiskEngine.assess(
#             detection_results=detection_results,
#             input_type=input_type,
#         )

#     def _analyze_text(
#         self,
#         content: str,
#     ) -> List[DetectionResult]:
#         """
#         Run detectors that support text input.
#         """

#         results = [
#             self.text_detector.detect(content, "text"),
#             self.identity_detector.detect(content, "text"),
#             self.payment_detector.detect(content, "text"),
#             self.impersonation_detector.detect(content, "text"),
#             self.url_detector.detect(content, "text"),
#         ]

#         return results

#     def _analyze_url(
#         self,
#         content: str,
#     ) -> List[DetectionResult]:
#         """
#         Analyze a URL or a decoded QR payload.

#         URLDetector checks URL-related risks.
#         QRDetector checks VietQR payload structure and suspicious
#         payment information.
#         """

#         results = [
#             self.url_detector.detect(content, "url"),
#             self.qr_detector.detect(content, "url"),
#         ]

#         return results

from typing import List

from backend.detection.text_detector import TextDetector
from backend.detection.identity_detector import IdentityDetector
from backend.detection.payment_detector import PaymentDetector
from backend.detection.impersonation_detector import ImpersonationDetector
from backend.detection.url_detector import URLDetector
from backend.detection.qr_detector import QRDetector

from backend.schemas.common import DetectionResult
from backend.schemas.response import AnalyzeResponse
from backend.services.risk_engine import RiskEngine
from backend.services.gemini_service import GeminiService


class AnalysisService:
    """
    Orchestrate detection modules, risk assessment,
    and optional Gemini explanation.

    Supported public input types:
        - text
        - url
        - image (not implemented yet)
    """

    def __init__(self):
        # Text-based detectors
        self.text_detector = TextDetector()
        self.identity_detector = IdentityDetector()
        self.payment_detector = PaymentDetector()
        self.impersonation_detector = ImpersonationDetector()

        # URL and QR detectors
        self.url_detector = URLDetector()
        self.qr_detector = QRDetector()

        # AI explanation layer
        self.gemini_service = GeminiService()

    def analyze(
        self,
        content: str,
        input_type: str,
    ) -> AnalyzeResponse:
        """
        Analyze user input and return the risk assessment
        with an optional Gemini explanation.
        """

        # Validate input type
        if input_type not in ("text", "url", "image"):
            raise ValueError(
                "input_type must be 'text', 'url', or 'image'."
            )

        # Image decoding has not been implemented.
        if input_type == "image":
            raise NotImplementedError(
                "Image analysis is not available yet. "
                "Image decoding and OCR must be implemented first."
            )

        # Validate content
        if not isinstance(content, str):
            raise TypeError("content must be a string.")

        if not content.strip():
            raise ValueError("content must not be empty.")

        # Collect standardized detector results.
        detection_results: List[DetectionResult] = []

        if input_type == "text":
            detection_results.extend(
                self._analyze_text(content)
            )

        elif input_type == "url":
            detection_results.extend(
                self._analyze_url(content)
            )

        # Risk Engine is the only component that determines risk.
        risk_assessment = RiskEngine.assess(
            detection_results=detection_results,
            input_type=input_type,
        )

        # Gemini only explains the existing assessment.
        # It must never change the Risk Engine decision.
        explanation = self.gemini_service.explain(
            risk_assessment=risk_assessment,
            detection_results=detection_results,
        )

        risk_assessment.explanation = explanation

        return risk_assessment

    def _analyze_text(
        self,
        content: str,
    ) -> List[DetectionResult]:
        """
        Run detectors that support text input.
        """

        results = [
            self.text_detector.detect(content, "text"),
            self.identity_detector.detect(content, "text"),
            self.payment_detector.detect(content, "text"),
            self.impersonation_detector.detect(content, "text"),
            self.url_detector.detect(content, "text"),
        ]

        return results

    def _analyze_url(
        self,
        content: str,
    ) -> List[DetectionResult]:
        """
        Analyze a URL or a decoded QR payload.
        """

        results = [
            self.url_detector.detect(content, "url"),
            self.qr_detector.detect(content, "url"),
        ]

        return results


import pytest

from unittest.mock import MagicMock

from backend.schemas.common import (
    DetectionResult,
    InternalFraudType,
)
from backend.services.analysis_service import AnalysisService


def make_result(
    detector_name="test_detector",
    fraud_type=InternalFraudType.OTHER,
    is_suspicious=False,
    confidence=0.0,
):
    return DetectionResult(
        detector_name=detector_name,
        fraud_type=fraud_type,
        is_suspicious=is_suspicious,
        confidence=confidence,
        evidence=[],
    )


class TestAnalysisService:

    def setup_method(self):
        self.service = AnalysisService()

    def test_text_calls_five_detectors(self):
        detectors = [
            self.service.text_detector,
            self.service.identity_detector,
            self.service.payment_detector,
            self.service.impersonation_detector,
            self.service.url_detector,
        ]

        for detector in detectors:
            detector.detect = MagicMock(
                return_value=make_result()
            )

        self.service.analyze(
            "Hello, this is a test message.",
            "text",
        )

        for detector in detectors:
            detector.detect.assert_called_once()

    def test_text_detectors_receive_correct_input(self):
        content = "Please check this message."

        detectors = [
            self.service.text_detector,
            self.service.identity_detector,
            self.service.payment_detector,
            self.service.impersonation_detector,
            self.service.url_detector,
        ]

        for detector in detectors:
            detector.detect = MagicMock(
                return_value=make_result()
            )

        self.service.analyze(content, "text")

        for detector in detectors:
            detector.detect.assert_called_once_with(
                content,
                "text",
            )

    def test_url_calls_two_detectors(self):
        self.service.url_detector.detect = MagicMock(
            return_value=make_result()
        )

        self.service.qr_detector.detect = MagicMock(
            return_value=make_result()
        )

        self.service.analyze(
            "https://example.com",
            "url",
        )

        self.service.url_detector.detect.assert_called_once_with(
            "https://example.com",
            "url",
        )

        self.service.qr_detector.detect.assert_called_once_with(
            "https://example.com",
            "url",
        )

    def test_url_does_not_call_text_detectors(self):
        detectors = [
            self.service.text_detector,
            self.service.identity_detector,
            self.service.payment_detector,
            self.service.impersonation_detector,
        ]

        for detector in detectors:
            detector.detect = MagicMock(
                return_value=make_result()
            )

        self.service.url_detector.detect = MagicMock(
            return_value=make_result()
        )

        self.service.qr_detector.detect = MagicMock(
            return_value=make_result()
        )

        self.service.analyze(
            "https://example.com",
            "url",
        )

        for detector in detectors:
            detector.detect.assert_not_called()

    def test_image_input_is_not_supported(self):
        with pytest.raises(NotImplementedError):
            self.service.analyze(
                "image_payload",
                "image",
            )

    def test_invalid_input_type_raises_error(self):
        with pytest.raises(ValueError):
            self.service.analyze(
                "test",
                "qr",
            )

    def test_empty_content_raises_error(self):
        with pytest.raises(ValueError):
            self.service.analyze("", "text")

    def test_whitespace_content_raises_error(self):
        with pytest.raises(ValueError):
            self.service.analyze("   ", "text")

    def test_non_string_content_raises_error(self):
        with pytest.raises(TypeError):
            self.service.analyze(123, "text")

    def test_detector_error_is_not_silently_ignored(self):
        self.service.text_detector.detect = MagicMock(
            side_effect=RuntimeError("Detector failure")
        )

        with pytest.raises(
            RuntimeError,
            match="Detector failure",
        ):
            self.service.analyze(
                "Test message",
                "text",
            )

    def test_gemini_success_returns_explanation(self):
        detectors = [
            self.service.text_detector,
            self.service.identity_detector,
            self.service.payment_detector,
            self.service.impersonation_detector,
            self.service.url_detector,
        ]

        for detector in detectors:
            detector.detect = MagicMock(
                return_value=make_result()
            )

        self.service.gemini_service.explain = MagicMock(
            return_value="Tin nhắn chưa phát hiện dấu hiệu lừa đảo."
        )

        result = self.service.analyze(
            "Hello, this is a test message.",
            "text",
        )

        assert result.explanation == (
            "Tin nhắn chưa phát hiện dấu hiệu lừa đảo."
        )

        self.service.gemini_service.explain.assert_called_once()

    def test_gemini_unavailable_preserves_risk_assessment(self):
        detectors = [
            self.service.text_detector,
            self.service.identity_detector,
            self.service.payment_detector,
            self.service.impersonation_detector,
            self.service.url_detector,
        ]

        for detector in detectors:
            detector.detect = MagicMock(
                return_value=make_result()
            )

        self.service.gemini_service.explain = MagicMock(
            return_value=None
        )

        result = self.service.analyze(
            "Hello, this is a test message.",
            "text",
        )

        assert result.explanation is None
        assert result.riskLevel == "LOW"
        assert result.fraudType == "OTHER"
        assert result.identityTheftRisk is False
        assert isinstance(result.reasons, list)
        assert isinstance(result.actionSteps, list)

    def test_gemini_receives_risk_assessment_and_evidence(self):
        detectors = [
            self.service.text_detector,
            self.service.identity_detector,
            self.service.payment_detector,
            self.service.impersonation_detector,
            self.service.url_detector,
        ]

        for detector in detectors:
            detector.detect = MagicMock(
                return_value=make_result()
            )

        self.service.gemini_service.explain = MagicMock(
            return_value="Test explanation"
        )

        self.service.analyze(
            "Hello, this is a test message.",
            "text",
        )

        args = self.service.gemini_service.explain.call_args

        assert args is not None
        assert "risk_assessment" in args.kwargs
        assert "detection_results" in args.kwargs
        assert args.kwargs["risk_assessment"].riskLevel == "LOW"
        assert len(args.kwargs["detection_results"]) == 5

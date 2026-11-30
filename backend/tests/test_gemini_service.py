
import json
from unittest.mock import MagicMock, patch

import pytest

from backend.services.gemini_service import GeminiService
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
    RiskLevel,
    FraudType,
)
from backend.schemas.response import AnalyzeResponse


@pytest.fixture
def risk_assessment():
    return AnalyzeResponse(
        riskLevel=RiskLevel.HIGH,
        fraudType=FraudType.SMS_PHISHING,
        identityTheftRisk=False,
        reasons=["Tin nhắn yêu cầu cung cấp mã OTP."],
        actionSteps=["Không cung cấp OTP cho bất kỳ ai."],
    )


@pytest.fixture
def detection_results():
    return [
        DetectionResult(
            detector_name="TextDetector",
            fraud_type=InternalFraudType.SMS_PHISHING,
            is_suspicious=True,
            confidence=0.95,
            evidence=[
                DetectionEvidence(
                    description="Phát hiện yêu cầu cung cấp mã OTP.",
                    matched_text="Cung cấp mã OTP",
                    source="text_rule",
                )
            ],
        )
    ]


@pytest.fixture
def service():
    instance = GeminiService()
    instance.client = MagicMock()
    instance.enabled = True
    return instance


def mock_response(payload):
    response = MagicMock()
    response.text = json.dumps(payload, ensure_ascii=False)
    return response


def test_explain_returns_valid_explanation(
    service,
    risk_assessment,
    detection_results,
):
    service.client.models.generate_content.return_value = mock_response({
        "explanation": "Tin nhắn có dấu hiệu lừa đảo vì yêu cầu cung cấp mã OTP."
    })

    result = service.explain(risk_assessment, detection_results)

    assert isinstance(result, str)
    assert "OTP" in result
    service.client.models.generate_content.assert_called_once()


def test_explain_returns_none_when_gemini_disabled(
    service,
    risk_assessment,
    detection_results,
):
    service.enabled = False
    service.client = None

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_returns_none_when_response_is_empty(
    service,
    risk_assessment,
    detection_results,
):
    response = MagicMock()
    response.text = ""

    service.client.models.generate_content.return_value = response

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_returns_none_for_invalid_json(
    service,
    risk_assessment,
    detection_results,
):
    response = MagicMock()
    response.text = "This is not JSON"

    service.client.models.generate_content.return_value = response

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_returns_none_when_explanation_missing(
    service,
    risk_assessment,
    detection_results,
):
    service.client.models.generate_content.return_value = mock_response({
        "message": "Some response"
    })

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_returns_none_for_empty_explanation(
    service,
    risk_assessment,
    detection_results,
):
    service.client.models.generate_content.return_value = mock_response({
        "explanation": "   "
    })

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_returns_none_for_oversized_explanation(
    service,
    risk_assessment,
    detection_results,
):
    service.client.models.generate_content.return_value = mock_response({
        "explanation": "A" * 1501
    })

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_returns_none_when_api_raises_exception(
    service,
    risk_assessment,
    detection_results,
):
    service.client.models.generate_content.side_effect = RuntimeError(
        "Gemini API unavailable"
    )

    result = service.explain(risk_assessment, detection_results)

    assert result is None


def test_explain_does_not_change_risk_assessment(
    service,
    risk_assessment,
    detection_results,
):
    original_risk = risk_assessment.riskLevel
    original_fraud_type = risk_assessment.fraudType
    original_identity_risk = risk_assessment.identityTheftRisk

    service.client.models.generate_content.return_value = mock_response({
        "explanation": "Đây là nội dung giải thích."
    })

    service.explain(risk_assessment, detection_results)

    assert risk_assessment.riskLevel == original_risk
    assert risk_assessment.fraudType == original_fraud_type
    assert risk_assessment.identityTheftRisk == original_identity_risk


def test_build_evidence_excludes_non_suspicious_results(
    detection_results,
):
    benign_result = DetectionResult(
        detector_name="PaymentDetector",
        fraud_type=InternalFraudType.PAYMENT_SCAM,
        is_suspicious=False,
        confidence=0.1,
        evidence=[],
    )

    evidence = GeminiService._build_evidence(
        detection_results + [benign_result]
    )

    assert len(evidence) == 1
    assert evidence[0]["detector"] == "TextDetector"


def test_build_evidence_does_not_include_matched_text(
    detection_results,
):
    evidence = GeminiService._build_evidence(detection_results)

    serialized = json.dumps(evidence, ensure_ascii=False)

    assert "Cung cấp mã OTP" not in serialized
    assert "matched_text" not in serialized


def test_build_prompt_contains_risk_assessment(
    risk_assessment,
    detection_results,
):
    evidence = GeminiService._build_evidence(detection_results)

    prompt = GeminiService._build_prompt(
        risk_assessment,
        evidence,
    )

    assert "HIGH" in prompt
    assert "SMS_PHISHING" in prompt
    assert "OTP" in prompt

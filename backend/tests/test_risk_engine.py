
import pytest

from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    FraudType,
    InternalFraudType,
    RiskLevel,
)
from backend.services.risk_engine import RiskEngine


def make_result(
    detector_name="text_detector",
    fraud_type=InternalFraudType.SMS_PHISHING,
    is_suspicious=True,
    confidence=0.80,
    evidence=None,
):
    return DetectionResult(
        detector_name=detector_name,
        fraud_type=fraud_type,
        is_suspicious=is_suspicious,
        confidence=confidence,
        evidence=evidence or [],
    )


class TestRiskEngine:

    def test_no_suspicious_results_returns_low(self):
        results = [
            make_result(is_suspicious=False),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.riskLevel == RiskLevel.LOW
        assert response.fraudType == FraudType.OTHER
        assert response.identityTheftRisk is False
        assert response.reasons == []
        assert len(response.actionSteps) > 0

    def test_empty_results_returns_low(self):
        response = RiskEngine.assess([], "text")

        assert response.riskLevel == RiskLevel.LOW
        assert response.fraudType == FraudType.OTHER
        assert response.identityTheftRisk is False

    def test_normal_phishing_returns_medium(self):
        results = [
            make_result(confidence=0.80),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.riskLevel == RiskLevel.MEDIUM
        assert response.fraudType == FraudType.SMS_PHISHING

    def test_high_confidence_phishing_returns_high(self):
        results = [
            make_result(confidence=0.95),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.riskLevel == RiskLevel.HIGH
        assert response.fraudType == FraudType.SMS_PHISHING

    def test_identity_theft_returns_high(self):
        results = [
            make_result(
                fraud_type=InternalFraudType.IDENTITY_THEFT,
                confidence=0.82,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.riskLevel == RiskLevel.HIGH
        assert response.fraudType == FraudType.IDENTITY_THEFT
        assert response.identityTheftRisk is True

    def test_high_confidence_identity_theft_returns_critical(self):
        results = [
            make_result(
                fraud_type=InternalFraudType.IDENTITY_THEFT,
                confidence=0.95,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.riskLevel == RiskLevel.CRITICAL
        assert response.identityTheftRisk is True

    def test_multiple_detectors_increase_risk_level(self):
        results = [
            make_result(
                detector_name="text_detector",
                confidence=0.80,
            ),
            make_result(
                detector_name="payment_detector",
                fraud_type=InternalFraudType.PAYMENT_SCAM,
                confidence=0.80,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.riskLevel == RiskLevel.HIGH

    def test_payment_scam_maps_to_other(self):
        results = [
            make_result(
                fraud_type=InternalFraudType.PAYMENT_SCAM,
                confidence=0.95,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.fraudType == FraudType.OTHER

    def test_impersonation_maps_to_other(self):
        results = [
            make_result(
                fraud_type=InternalFraudType.IMPERSONATION,
                confidence=0.90,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.fraudType == FraudType.OTHER

    def test_qr_scam_maps_to_qr_scam(self):
        results = [
            make_result(
                detector_name="qr_detector",
                fraud_type=InternalFraudType.QR_SCAM,
                confidence=0.95,
            ),
        ]

        response = RiskEngine.assess(results, "url")

        assert response.fraudType == FraudType.QR_SCAM

    def test_identity_theft_has_priority_in_fraud_type(self):
        results = [
            make_result(
                detector_name="qr_detector",
                fraud_type=InternalFraudType.QR_SCAM,
                confidence=0.95,
            ),
            make_result(
                detector_name="identity_detector",
                fraud_type=InternalFraudType.IDENTITY_THEFT,
                confidence=0.95,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.fraudType == FraudType.IDENTITY_THEFT
        assert response.identityTheftRisk is True

    def test_collects_unique_evidence(self):
        evidence = DetectionEvidence(
            description="Yeu cau cung cap OTP.",
            matched_text="gui ma OTP",
            source="SMS",
        )

        results = [
            make_result(evidence=[evidence]),
            make_result(
                detector_name="payment_detector",
                fraud_type=InternalFraudType.PAYMENT_SCAM,
                evidence=[evidence],
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert response.reasons.count(
            "Yeu cau cung cap OTP."
        ) == 1

    def test_suspicious_result_without_evidence_has_fallback_reason(self):
        results = [
            make_result(evidence=[]),
        ]

        response = RiskEngine.assess(results, "text")

        assert len(response.reasons) == 1
        assert "đáng ngờ" in response.reasons[0]

    def test_identity_theft_generates_protection_steps(self):
        results = [
            make_result(
                fraud_type=InternalFraudType.IDENTITY_THEFT,
                confidence=0.95,
            ),
        ]

        response = RiskEngine.assess(results, "text")

        assert any(
            "OTP" in step or "CCCD" in step
            for step in response.actionSteps
        )

    def test_invalid_input_type_raises_error(self):
        with pytest.raises(TypeError):
            RiskEngine.assess("invalid", "text")

    def test_invalid_result_item_raises_error(self):
        with pytest.raises(TypeError):
            RiskEngine.assess(["invalid"], "text")

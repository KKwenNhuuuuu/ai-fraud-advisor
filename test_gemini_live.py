
from backend.services.gemini_service import GeminiService
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
    RiskLevel,
    FraudType,
)
from backend.schemas.response import AnalyzeResponse


def main():
    service = GeminiService()

    assessment = AnalyzeResponse(
        riskLevel=RiskLevel.HIGH,
        fraudType=FraudType.SMS_PHISHING,
        identityTheftRisk=False,
        reasons=[
            "Tin nhắn yêu cầu cung cấp mã OTP."
        ],
        actionSteps=[
            "Không cung cấp OTP cho bất kỳ ai."
        ],
    )

    detections = [
        DetectionResult(
            detector_name="TextDetector",
            fraud_type=InternalFraudType.SMS_PHISHING,
            is_suspicious=True,
            confidence=0.95,
            evidence=[
                DetectionEvidence(
                    description=(
                        "Phát hiện yêu cầu cung cấp mã OTP."
                    ),
                    matched_text="Cung cấp mã OTP",
                    source="text_rule",
                )
            ],
        )
    ]

    print("Calling Gemini API...")

    explanation = service.explain(
        risk_assessment=assessment,
        detection_results=detections,
    )

    if explanation is None:
        print("GEMINI LIVE TEST FAILED")
        print("Check API key, quota, network, and logs.")
        return

    print("\nGEMINI EXPLANATION:")
    print(explanation)

    print("\nRISK LEVEL:", assessment.riskLevel)
    print("FRAUD TYPE:", assessment.fraudType)

    print("\nGEMINI LIVE TEST PASSED")


if __name__ == "__main__":
    main()

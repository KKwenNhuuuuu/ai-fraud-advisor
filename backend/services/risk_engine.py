
from typing import List, Optional

from backend.schemas.common import (
    DetectionResult,
    FraudType,
    InternalFraudType,
    RiskLevel,
)
from backend.schemas.response import AnalyzeResponse


class RiskEngine:
    """
    Aggregate detector outputs into a public risk assessment.

    This engine uses deterministic policy rules.
    Detector confidence is treated as a supporting signal,
    not as a calibrated probability of fraud.
    """

    # Severity ordering used for risk aggregation.
    RISK_ORDER = {
        RiskLevel.LOW: 0,
        RiskLevel.MEDIUM: 1,
        RiskLevel.HIGH: 2,
        RiskLevel.CRITICAL: 3,
    }

    # Policy thresholds, not statistical probabilities.
    HIGH_CONFIDENCE_THRESHOLD = 0.90
    CORROBORATION_THRESHOLD = 0.70

    @classmethod
    def assess(
        cls,
        detection_results: List[DetectionResult],
        input_type: Optional[str] = None,
    ) -> AnalyzeResponse:
        """
        Aggregate detector results and return the public API response.
        """

        if not isinstance(detection_results, list):
            raise TypeError("detection_results must be a list.")

        for result in detection_results:
            if not isinstance(result, DetectionResult):
                raise TypeError(
                    "Every item must be a DetectionResult instance."
                )

        suspicious_results = [
            result
            for result in detection_results
            if result.is_suspicious
        ]

        identity_theft_risk = any(
            result.fraud_type == InternalFraudType.IDENTITY_THEFT
            for result in suspicious_results
        )

        risk_level = cls._calculate_risk_level(
            suspicious_results
        )

        fraud_type = cls._determine_fraud_type(
            suspicious_results,
            input_type,
        )

        reasons = cls._collect_reasons(
            suspicious_results
        )

        action_steps = cls._generate_action_steps(
            suspicious_results,
            fraud_type,
            risk_level,
        )

        return AnalyzeResponse(
            riskLevel=risk_level,
            fraudType=fraud_type,
            identityTheftRisk=identity_theft_risk,
            reasons=reasons,
            actionSteps=action_steps,
        )

    @classmethod
    def _calculate_risk_level(
        cls,
        results: List[DetectionResult],
    ) -> RiskLevel:
        """
        Determine overall severity from suspicious detector results.
        """

        if not results:
            return RiskLevel.LOW

        individual_levels = []

        for result in results:
            level = cls._get_individual_risk_level(result)
            individual_levels.append(level)

        # Start with the strongest individual detector result.
        highest_level = max(
            individual_levels,
            key=lambda level: cls.RISK_ORDER[level],
        )

        # Multiple independent detectors can strengthen the assessment.
        corroborating_results = [
            result
            for result in results
            if result.confidence >= cls.CORROBORATION_THRESHOLD
        ]

        unique_detectors = {
            result.detector_name
            for result in corroborating_results
        }

        if len(unique_detectors) >= 2:
            highest_level = cls._increase_risk_level(highest_level)

        return highest_level

    @classmethod
    def _get_individual_risk_level(
        cls,
        result: DetectionResult,
    ) -> RiskLevel:
        """
        Determine severity for one suspicious detector result.
        """

        fraud_type = result.fraud_type
        confidence = result.confidence

        # Identity theft can expose credentials or personal information.
        if fraud_type == InternalFraudType.IDENTITY_THEFT:
            if confidence >= cls.HIGH_CONFIDENCE_THRESHOLD:
                return RiskLevel.CRITICAL

            return RiskLevel.HIGH

        # Other fraud categories use HIGH or MEDIUM.
        if confidence >= cls.HIGH_CONFIDENCE_THRESHOLD:
            return RiskLevel.HIGH

        return RiskLevel.MEDIUM

    @classmethod
    def _increase_risk_level(
        cls,
        current_level: RiskLevel,
    ) -> RiskLevel:
        """
        Increase severity by one level, without exceeding CRITICAL.
        """

        current_index = cls.RISK_ORDER[current_level]

        for level, index in cls.RISK_ORDER.items():
            if index == min(current_index + 1, 3):
                return level

        return RiskLevel.CRITICAL

    @staticmethod
    def _determine_fraud_type(
        results: List[DetectionResult],
        input_type: Optional[str],
    ) -> FraudType:
        """
        Map internal fraud categories to frontend-supported categories.
        """

        if not results:
            return FraudType.OTHER

        fraud_types = {
            result.fraud_type
            for result in results
        }

        # Identity theft takes priority because of its severity.
        if InternalFraudType.IDENTITY_THEFT in fraud_types:
            return FraudType.IDENTITY_THEFT

        # QR scams are explicitly supported by the frontend.
        if InternalFraudType.QR_SCAM in fraud_types:
            return FraudType.QR_SCAM

        # Text phishing is mapped to the existing SMS phishing category.
        if InternalFraudType.SMS_PHISHING in fraud_types:
            return FraudType.SMS_PHISHING

        # Do not mislabel generic payment scams or impersonation
        # as QR scams or SMS phishing without sufficient context.
        return FraudType.OTHER

    @staticmethod
    def _collect_reasons(
        results: List[DetectionResult],
    ) -> List[str]:
        """
        Collect unique explanations from detector evidence.
        """

        reasons = []
        seen = set()

        for result in results:
            for evidence in result.evidence:
                description = evidence.description.strip()

                if description and description not in seen:
                    reasons.append(description)
                    seen.add(description)

        # Provide a fallback if a detector reports suspicious
        # without supplying evidence.
        if not reasons and results:
            reasons.append(
                "Phát hiện dấu hiệu đáng ngờ cần được kiểm tra thêm."
            )

        return reasons

    @staticmethod
    def _generate_action_steps(
        results: List[DetectionResult],
        fraud_type: FraudType,
        risk_level: RiskLevel,
    ) -> List[str]:
        """
        Generate practical user protection recommendations.
        """

        if not results:
            return [
                "Tiếp tục cảnh giác với tin nhắn, đường dẫn và yêu cầu chuyển tiền.",
                "Không chia sẻ OTP, mật khẩu hoặc thông tin cá nhân cho người khác.",
            ]

        action_steps = []

        fraud_types = {
            result.fraud_type
            for result in results
        }

        if InternalFraudType.IDENTITY_THEFT in fraud_types:
            action_steps.extend([
                "Không cung cấp OTP, mật khẩu, CCCD hoặc dữ liệu sinh trắc học.",
                "Nếu đã chia sẻ thông tin, hãy liên hệ ngân hàng hoặc đơn vị liên quan để bảo vệ tài khoản.",
            ])

        if InternalFraudType.PAYMENT_SCAM in fraud_types:
            action_steps.extend([
                "Không chuyển tiền vào tài khoản được yêu cầu để xác minh hoặc bảo mật.",
                "Liên hệ đơn vị cung cấp dịch vụ qua kênh chính thức để xác minh yêu cầu.",
            ])

        if InternalFraudType.IMPERSONATION in fraud_types:
            action_steps.extend([
                "Không làm theo yêu cầu chỉ dựa trên danh tính người gửi tự khai báo.",
                "Chủ động gọi lại số điện thoại chính thức của tổ chức hoặc người liên quan.",
            ])

        if InternalFraudType.QR_SCAM in fraud_types:
            action_steps.extend([
                "Không thanh toán hoặc chuyển tiền qua mã QR đáng ngờ.",
                "Kiểm tra tên người nhận và thông tin giao dịch trước khi xác nhận.",
            ])

        if (
            InternalFraudType.SMS_PHISHING in fraud_types
            or any(
                result.detector_name == "url_detector"
                for result in results
            )
        ):
            action_steps.extend([
                "Không mở đường dẫn đáng ngờ hoặc nhập thông tin đăng nhập.",
                "Không tải ứng dụng từ đường dẫn không đáng tin cậy.",
            ])

        if risk_level == RiskLevel.CRITICAL:
            action_steps.append(
                "Ưu tiên bảo vệ tài khoản ngay lập tức và liên hệ ngân hàng hoặc đơn vị liên quan."
            )

        if not action_steps:
            action_steps.append(
                "Không thực hiện giao dịch hoặc cung cấp thông tin cho đến khi xác minh được nguồn gửi."
            )

        # Remove duplicated recommendations while preserving order.
        return list(dict.fromkeys(action_steps))


import re
from typing import Dict, List, Tuple

from backend.detection.base import BaseDetector, DetectionInputType
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
)
from backend.utils.vietqr_parser import (
    VietQRParseError,
    parse_vietqr,
)
from backend.utils.text_preprocessing import normalize_vietnamese_text


class QRDetector(BaseDetector):
    """
    Rule-based detector for suspicious VietQR payment payloads.

    Responsibilities:
    - Parse QR payloads using the VietQR parser.
    - Validate QR structure and CRC.
    - Inspect bank/account information.
    - Inspect payment descriptions for suspicious language.

    This detector does not verify account ownership or determine
    whether a bank account is genuinely fraudulent.
    """

    @property
    def name(self) -> str:
        return "qr_detector"

    @property
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        # The current implementation accepts decoded QR payload strings.
        # Image decoding/OCR is not implemented yet.
        return ("text", "url")

    # --------------------------------------------------------
    # SUSPICIOUS PAYMENT DESCRIPTION PATTERNS
    # --------------------------------------------------------

    SUSPICIOUS_DESCRIPTION_PATTERNS = (
        r"\btai khoan an toan\b",
        r"\btai khoan tam giu\b",
        r"\btai khoan bao mat\b",
        r"\btai khoan xac minh\b",
        r"\btai khoan trung gian\b",
        r"\bxac minh giao dich\b",
        r"\bxac minh tai khoan\b",
        r"\bmo khoa tai khoan\b",
        r"\bphong toa tai khoan\b",
        r"\bcong an yeu cau\b",
        r"\bco quan dieu tra yeu cau\b",
        r"\bchuyen tien de xac minh\b",
        r"\bchuyen tien de bao mat\b",
    )

    PRESSURE_PATTERNS = (
        r"\bngay lap tuc\b",
        r"\btrong vong \d+",
        r"\btruoc \d+ gio\b",
        r"\bneu khong\b",
        r"\bse bi khoa\b",
        r"\bse bi phong toa\b",
    )

    PROTECTIVE_PATTERNS = (
        r"\bkhong chuyen tien\b",
        r"\bkhong thanh toan\b",
        r"\bdung chuyen tien\b",
        r"\bdung thanh toan\b",
        r"\bcanh giac\b",
        r"\bcan than\b",
        r"\blua dao\b",
        r"\bkhong lam theo\b",
    )

    # --------------------------------------------------------
    # HELPER METHODS
    # --------------------------------------------------------

    @staticmethod
    def _find_matches(
        text: str,
        patterns: Tuple[str, ...],
    ) -> List[str]:
        """Return patterns that match normalized text."""
        return [
            pattern
            for pattern in patterns
            if re.search(pattern, text)
        ]

    @staticmethod
    def _is_protective_text(text: str) -> bool:
        """Check whether the description is a protective warning."""
        return any(
            re.search(pattern, text)
            for pattern in QRDetector.PROTECTIVE_PATTERNS
        )
    @staticmethod
    def _get_unprotected_text(text: str) -> str:
        """
        Remove protective warning sentences while preserving
        other sentences for suspicious-pattern analysis.
        """
        sentences = [
            sentence.strip()
            for sentence in re.split(r"[.!?;\n]+", text)
            if sentence.strip()
        ]

        unprotected_sentences = [
            sentence
            for sentence in sentences
            if not QRDetector._is_protective_text(sentence)
        ]

        return " ".join(unprotected_sentences)
    @staticmethod
    def _get_payment_description(parsed: Dict) -> str:
        """Collect available payment description fields."""
        additional_data = parsed.get("additional_data", {})

        values = [
            str(value)
            for value in additional_data.values()
            if value
        ]

        return " ".join(values)

    @staticmethod
    def _base_result(
        detector_name: str,
        suspicious: bool,
        confidence: float,
        evidence: List[DetectionEvidence],
        metadata: Dict,
    ) -> DetectionResult:
        """Build a standardized QR detection result."""
        return DetectionResult(
            detector_name=detector_name,
            fraud_type=(
                InternalFraudType.QR_SCAM
                if suspicious
                else InternalFraudType.OTHER
            ),
            is_suspicious=suspicious,
            confidence=confidence,
            evidence=evidence,
            metadata=metadata,
        )

    # --------------------------------------------------------
    # MAIN DETECTION
    # --------------------------------------------------------

    def detect(
        self,
        content: str,
        input_type: DetectionInputType,
    ) -> DetectionResult:

        if not self.supports_input_type(input_type):
            raise ValueError(
                f"{self.name} does not support input type: {input_type}"
            )

        if not isinstance(content, str):
            raise TypeError("Content must be a string.")

        payload = content.strip()

        if not payload:
            return self._base_result(
                detector_name=self.name,
                suspicious=False,
                confidence=0.0,
                evidence=[],
                metadata={"reason": "empty_input"},
            )

        # A normal message or URL should not automatically be treated
        # as a malformed QR payload.
        if not payload.startswith("000201"):
            return self._base_result(
                detector_name=self.name,
                suspicious=False,
                confidence=0.0,
                evidence=[],
                metadata={"reason": "no_qr_payload_found"},
            )

        # ----------------------------------------------------
        # PARSE QR PAYLOAD
        # ----------------------------------------------------

        try:
            parsed = parse_vietqr(payload)

        except VietQRParseError as exc:
            evidence = [
                DetectionEvidence(
                    description=(
                        "Dữ liệu có cấu trúc giống QR thanh toán "
                        "nhưng không thể phân tích hợp lệ."
                    ),
                    matched_text=payload[:200],
                    source="QR",
                )
            ]

            return self._base_result(
                detector_name=self.name,
                suspicious=True,
                confidence=0.85,
                evidence=evidence,
                metadata={
                    "reason": "malformed_qr_payload",
                    "error": str(exc),
                    "matched_rules": ["MALFORMED_QR_PAYLOAD"],
                    "method": "rule_based",
                },
            )

        # ----------------------------------------------------
        # CHECK QR FORMAT
        # ----------------------------------------------------

        if not parsed["vietqr"]["is_vietqr"]:
            return self._base_result(
                detector_name=self.name,
                suspicious=False,
                confidence=0.0,
                evidence=[],
                metadata={
                    "reason": "unsupported_qr_provider",
                    "crc_valid": parsed["crc_valid"],
                    "method": "rule_based",
                },
            )

        suspicious = False
        confidence = 0.10

        evidence: List[DetectionEvidence] = []
        matched_rules: List[str] = []

        # ----------------------------------------------------
        # RULE 1: INVALID CRC
        # ----------------------------------------------------

        if parsed["crc_valid"] is False:
            suspicious = True
            confidence = max(confidence, 0.98)

            matched_rules.append("INVALID_CRC")

            evidence.append(
                DetectionEvidence(
                    description=(
                        "Mã QR có trường CRC không hợp lệ. "
                        "Dữ liệu QR có thể đã bị thay đổi hoặc bị lỗi."
                    ),
                    matched_text=parsed["raw_fields"].get("63"),
                    source="QR",
                )
            )

        # ----------------------------------------------------
        # RULE 2: MISSING CRC
        # ----------------------------------------------------

        elif parsed["crc_valid"] is None:
            suspicious = True
            confidence = max(confidence, 0.75)

            matched_rules.append("MISSING_CRC")

            evidence.append(
                DetectionEvidence(
                    description=(
                        "Mã QR không có trường CRC để kiểm tra "
                        "tính toàn vẹn dữ liệu."
                    ),
                    source="QR",
                )
            )

        # ----------------------------------------------------
        # RULE 3: INCOMPLETE VIETQR ACCOUNT INFORMATION
        # ----------------------------------------------------

        vietqr_info = parsed["vietqr"]

        missing_account_fields = []

        if not vietqr_info.get("acquirer_id"):
            missing_account_fields.append("acquirer_id")

        if not vietqr_info.get("account_id"):
            missing_account_fields.append("account_id")

        if missing_account_fields:
            suspicious = True
            confidence = max(confidence, 0.85)

            matched_rules.append("INCOMPLETE_ACCOUNT_INFORMATION")

            evidence.append(
                DetectionEvidence(
                    description=(
                        "Mã VietQR thiếu thông tin ngân hàng "
                        "hoặc tài khoản nhận tiền cần thiết."
                    ),
                    matched_text=", ".join(missing_account_fields),
                    source="QR",
                )
            )

        # ----------------------------------------------------
        # RULE 4: SUSPICIOUS PAYMENT DESCRIPTION
        # ----------------------------------------------------

        description = self._get_payment_description(parsed)

        normalized_description = normalize_vietnamese_text(description)

        # Analyze each sentence independently.
        # Protective sentences must not suppress suspicious sentences.
        analysis_description = self._get_unprotected_text(
            normalized_description
        )

        if analysis_description:
            suspicious_matches = self._find_matches(
                analysis_description,
                self.SUSPICIOUS_DESCRIPTION_PATTERNS,
            )

            pressure_matches = self._find_matches(
                analysis_description,
                self.PRESSURE_PATTERNS,
            )

            if suspicious_matches:
                suspicious = True
                confidence = max(confidence, 0.90)

                matched_rules.append("SUSPICIOUS_PAYMENT_DESCRIPTION")

                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Nội dung thanh toán chứa cụm từ thường "
                            "được sử dụng trong các yêu cầu chuyển tiền "
                            "để xác minh hoặc bảo mật tài khoản."
                        ),
                        matched_text=description[:200],
                        source="QR",
                    )
                )

            if suspicious_matches and pressure_matches:
                confidence = max(confidence, 0.95)

                matched_rules.append("PRESSURE_PAYMENT_DESCRIPTION")

                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Nội dung thanh toán kết hợp dấu hiệu "
                            "đáng ngờ với ngôn ngữ gây áp lực thời gian."
                        ),
                        matched_text=", ".join(pressure_matches),
                        source="QR",
                    )
                )           

        # ----------------------------------------------------
        # FINAL RESULT
        # ----------------------------------------------------

        matched_rules = list(dict.fromkeys(matched_rules))

        return self._base_result(
            detector_name=self.name,
            suspicious=suspicious,
            confidence=confidence if suspicious else 0.10,
            evidence=evidence,
            metadata={
                "is_vietqr": True,
                "crc_valid": parsed["crc_valid"],
                "transaction_amount": parsed["transaction_amount"],
                "merchant_name": parsed["merchant_name"],
                "merchant_city": parsed["merchant_city"],
                "bank_code": vietqr_info.get("acquirer_id"),
                "account_id_present": bool(
                    vietqr_info.get("account_id")
                ),
                "description": description,
                "matched_rules": matched_rules,
                "method": "rule_based",
                "image_decoding_enabled": False,
                "account_ownership_verified": False,
            },
        )


import re
from typing import Dict, List, Tuple

from backend.detection.base import BaseDetector, DetectionInputType
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
)
from backend.utils.text_preprocessing import normalize_vietnamese_text


class PaymentDetector(BaseDetector):
    """
    Rule-based detector for suspicious payment and money-transfer scams.

    Focuses on:
    - Requests to transfer or deposit money.
    - Fake safe/verification/temporary-holding accounts.
    - Fraudulent transaction verification claims.
    - Threats and time pressure related to money transfers.

    A transfer-related keyword alone is not sufficient
    to classify a message as suspicious.
    """

    # --------------------------------------------------------
    # DETECTOR INFORMATION
    # --------------------------------------------------------

    @property
    def name(self) -> str:
        return "payment_detector"

    @property
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        return ("text",)

    # --------------------------------------------------------
    # PAYMENT ACTION PATTERNS
    # --------------------------------------------------------

    TRANSFER_PATTERNS = (
        r"\bchuyen tien\b",
        r"\bchuyen khoan\b",
        r"\bgui tien\b",
        r"\bnop tien\b",
        r"\bnap tien\b",
        r"\bthanh toan\b",
        r"\bchuyen\s+\d[\d.,]*\s*(?:dong|vnd)\b",
        r"\bchuyen\s+truoc\s+\d[\d.,]*\s*(?:dong|vnd)\b",

        # Informal transfer requests
        r"\bchuyen giup\b",
        r"\bchuyen ho\b",
        r"\bchuyen cho toi\b",
        r"\bchuyen cho anh\b",
        r"\bchuyen cho chi\b",
        r"\bchuyen\s+\d[\d.,]*\s*(?:tr|trieu|k|nghin)\b",
        r"\bchuyen\s+[0-9o]{2,}\s*(?:tr|trieu)\b",
    )

    REQUEST_PATTERNS = (
    r"\bhay chuyen\b",
    r"\bvui long chuyen\b",
    r"\bde nghi chuyen\b",
    r"\bye[u]?u cau chuyen\b",
    r"\bye[u]?u cau ban chuyen\b",
    r"\bnhan vien ngan hang yeu cau\b",
    r"\bnhan vien ho tro yeu cau\b",
    r"\bcan ban chuyen\b",
    r"\bphai chuyen\b",
    r"\bhay gui tien\b",
    r"\bvui long gui tien\b",
    r"\bhay nop tien\b",
    r"\bvui long thanh toan\b",
    r"\bchuyen ngay\b",
    r"\bchuyen ngay lap tuc\b",
    r"\bvui long chuyen truoc\b",
    r"\bnho ban chuyen\b",
    r"\bnho anh chuyen\b",
    r"\bnho chi chuyen\b",
    r"\bchuyen giup toi\b",
    r"\bchuyen giup anh\b",
    r"\bchuyen giup chi\b",
    r"\bban giup toi chuyen\b",
    r"\btoi se chuyen lai\b",
    )
    # --------------------------------------------------------
    # SUSPICIOUS DESTINATION PATTERNS
    # --------------------------------------------------------

    SUSPICIOUS_DESTINATION_PATTERNS = (
        r"\btai khoan tam giu\b",
        r"\btai khoan an toan\b",
        r"\btai khoan bao mat\b",
        r"\btai khoan xac minh\b",
        r"\btai khoan trung gian\b",
        r"\btai khoan tam\b",
        r"\btai khoan cua co quan dieu tra\b",
        r"\btai khoan cua cong an\b",
    )
    # --------------------------------------------------------
    # SUSPICIOUS PAYMENT REASON PATTERNS
    # --------------------------------------------------------

    SUSPICIOUS_REASON_PATTERNS = (
        r"\bxac minh giao dich\b",
        r"\bxac minh tai khoan\b",
        r"\bgiao dich bat thuong\b",
        r"\btai khoan bi loi\b",
        r"\btai khoan gap van de\b",
        r"\bbao mat tai khoan\b",
        r"\bmo khoa tai khoan\b",
        r"\bhoan tien\b",
        r"\bphong toa tai khoan\b",
        r"\bphi xac minh\b",
        r"\bphi nhan thuong\b",
        r"\bphi nhan qua\b",
        r"\bphi xu ly nhan thuong\b",
        r"\bchuyen tien ho\b",
        r"\bchuyen tien giup\b",
    )

    # --------------------------------------------------------
    # PRESSURE / THREAT PATTERNS
    # --------------------------------------------------------

    PRESSURE_PATTERNS = (
        r"\bneu khong\b",
        r"\bse bi khoa\b",
        r"\bbi tam khoa\b",
        r"\bse bi phong toa\b",
        r"\bmat tien\b",
        r"\bngay lap tuc\b",
        r"\btrong vong \d+",
        r"\btruoc \d+ gio\b",
        r"\bchuyen ngay\b",
        r"\bkhong se\b",
        r"\bviec rat gap\b",
        r"\bxu ly ngay\b",
        r"\blap tuc xu ly\b",
        r"\bgui anh chup man hinh\b",
        r"\bgui anh chup giao dich\b",
    )

    # --------------------------------------------------------
    # PROTECTIVE / WARNING CONTEXT
    # --------------------------------------------------------

    PROTECTIVE_PATTERNS = (
        r"\bkhong chuyen tien\b",
        r"\bkhong chuyen khoan\b",
        r"\bkhong gui tien\b",
        r"\bkhong nop tien\b",
        r"\bdung chuyen tien\b",
        r"\bdung chuyen khoan\b",
        r"\bcanh giac\b",
        r"\bcan than\b",
        r"\blua dao\b",
        r"\bkhong lam theo\b",
        r"\bkhong thuc hien\b",
        r"\bkhong tin\b",
    )                                                                                                           
    # --------------------------------------------------------
    # IMPERSONATION CONTEXT
    # --------------------------------------------------------

    AUTHORITY_PATTERNS = (
        r"\bnhan vien ngan hang\b",
        r"\bbo phan ho tro\b",
        r"\bnhan vien ho tro\b",
        r"\bco quan cong an\b",
        r"\bco quan dieu tra\b",
        r"\bcan bo cong an\b",
        r"\bnhan vien xac minh\b",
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
    def _is_protective_sentence(text: str) -> bool:
        """Check whether a sentence is a protective warning."""

        return any(
            re.search(pattern, text)
            for pattern in PaymentDetector.PROTECTIVE_PATTERNS
        )
    def _extract_signals(self, text: str) -> Dict[str, List[str]]:
        """Extract payment-related signal groups."""

        return {
            "transfer": self._find_matches(
                text, self.TRANSFER_PATTERNS
            ),
            "request": self._find_matches(
                text, self.REQUEST_PATTERNS
            ),
            "destination": self._find_matches(
                text, self.SUSPICIOUS_DESTINATION_PATTERNS
            ),
            "reason": self._find_matches(
                text, self.SUSPICIOUS_REASON_PATTERNS
            ),
            "pressure": self._find_matches(
                text, self.PRESSURE_PATTERNS
            ),
            "authority": self._find_matches(
                text, self.AUTHORITY_PATTERNS
            ),
        }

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
                f"{self.name} does not support input type: "
                f"{input_type}"
            )

        if not isinstance(content, str):
            raise TypeError("Content must be a string.")

        if not content.strip():
            return DetectionResult(
                detector_name=self.name,
                fraud_type=InternalFraudType.OTHER,
                is_suspicious=False,
                confidence=0.0,
                evidence=[],
                metadata={"reason": "empty_input"},
            )

        normalized = normalize_vietnamese_text(content)

        # ----------------------------------------------------
        # SENTENCE-LEVEL CONTEXT ANALYSIS
        # ----------------------------------------------------


        sentences = [
            sentence.strip()
            for sentence in re.split(
                r"(?<!\d)\.(?!\d)|(?<=\d)\.(?=\s|$)|[!?]+|\n+",
                normalized,
            )
            if sentence.strip()
        ]

        # Keep standalone warning prefixes with the sentence they introduce.
        warning_prefixes = {
            "canh giac",
            "canh bao",
            "luu y",
            "chu y",
            "khuyen cao",
        }

        if len(sentences) >= 2 and sentences[0] in warning_prefixes:
            sentences[1] = f"{sentences[0]} {sentences[1]}"
            sentences.pop(0)

        suspicious_sentences = []
        protected_sentences = []
        matched_rules = []

        confidence = 0.10

        # Only aggregate signals from suspicious sentences.
        # This prevents warning sentences from contaminating
        # the evidence of an actual suspicious request.
        signals = {
            "transfer": [],
            "request": [],
            "destination": [],
            "reason": [],
            "pressure": [],
            "authority": [],
        }

        for sentence in sentences:

            sentence_is_protective = (
                self._is_protective_sentence(sentence)
            )

            if sentence_is_protective:
                protected_sentences.append(sentence)
                continue

            sentence_signals = self._extract_signals(sentence)

            has_transfer = bool(sentence_signals["transfer"])
            has_request = bool(sentence_signals["request"])
            has_destination = bool(sentence_signals["destination"])
            has_reason = bool(sentence_signals["reason"])
            has_pressure = bool(sentence_signals["pressure"])
            has_authority = bool(sentence_signals["authority"])

            sentence_rules = []
            sentence_confidence = 0.10

            # Rule 1: Transfer to a suspicious account.
            if has_transfer and has_destination:
                sentence_confidence = max(
                    sentence_confidence, 0.95
                )
                sentence_rules.append(
                    "TRANSFER_TO_SUSPICIOUS_ACCOUNT"
                )

            # Rule 2: Transfer request for suspicious verification.
            if has_transfer and has_request and has_reason:
                sentence_confidence = max(
                    sentence_confidence, 0.90
                )
                sentence_rules.append(
                    "FRAUDULENT_PAYMENT_VERIFICATION"
                )

            # Rule 3: Transfer request with threats or pressure.
            if has_transfer and has_request and has_pressure:
                sentence_confidence = max(
                    sentence_confidence, 0.92
                )
                sentence_rules.append(
                    "THREATENING_TRANSFER_REQUEST"
                )

            # Rule 4: Authority impersonation and suspicious payment.
            if (
                has_transfer
                and has_request
                and has_reason
                and has_authority
            ):
                sentence_confidence = max(
                    sentence_confidence, 0.97
                )
                sentence_rules.append(
                    "AUTHORITY_PAYMENT_IMPERSONATION"
                )

            # Record only sentences that trigger at least one rule.
            if sentence_rules:

                suspicious_sentences.append({
                    "text": sentence,
                    "rules": sentence_rules,
                })

                confidence = max(
                    confidence,
                    sentence_confidence
                )

                matched_rules.extend(sentence_rules)

                for group, matches in sentence_signals.items():
                    signals[group].extend(matches)
            # Rule 5: Informal transfer request with urgency
            # and bank/account transaction context.
            informal_request = any(
                re.search(pattern, sentence)
                for pattern in (
                    r"\bnho ban\b",
                    r"\bnho anh\b",
                    r"\bnho chi\b",
                    r"\bchuyen giup toi\b",
                    r"\bban giup toi chuyen\b",
                )
            )

            bank_context = bool(
                re.search(
                    r"\btai khoan\b|\bngan hang\b|"
                    r"\bso tk\b|\btechcombank\b|"
                    r"\bchup man hinh\b",
                    sentence,
                )
            )

            if (
                has_transfer
                and informal_request
                and (has_pressure or bank_context)
            ):
                sentence_confidence = max(
                    sentence_confidence, 0.93
                )
                sentence_rules.append(
                    "URGENT_INFORMAL_TRANSFER_REQUEST"
                )
                # ----------------------------------------------------
        # MESSAGE-LEVEL INFORMAL TRANSFER ANALYSIS
        # ----------------------------------------------------

        # Combine non-protective sentences because OCR may split
        # transfer requests, bank details and urgency into lines.
        active_text = " ".join(
            sentence
            for sentence in sentences
            if not self._is_protective_sentence(sentence)
        )

        message_signals = self._extract_signals(active_text)

        informal_request = bool(
            re.search(
                r"\bnho (?:ban|anh|chi)\b|"
                r"\bban giup toi chuyen\b|"
                r"\bchuyen giup toi\b|"
                r"\bchuyen giup anh\b|"
                r"\bchuyen giup chi\b",
                active_text,
            )
        )

        bank_context = bool(
            re.search(
                r"\btai khoan\b|\bngan hang\b|"
                r"\bso tk\b|\btechcombank\b|"
                r"\bchi nhanh\b",
                active_text,
            )
        )

        screenshot_request = bool(
            re.search(
                r"\bchup anh\b|\bgui anh chup\b|"
                r"\bchup man hinh\b",
                active_text,
            )
        )

        message_urgency = bool(message_signals["pressure"])

        if (
            message_signals["transfer"]
            and informal_request
            and (bank_context or screenshot_request)
            and message_urgency
        ):
            suspicious_sentences.append({
                "text": active_text,
                "rules": ["URGENT_INFORMAL_TRANSFER_REQUEST"],
            })

            confidence = max(confidence, 0.93)
            matched_rules.append(
                "URGENT_INFORMAL_TRANSFER_REQUEST"
            )

            for group, matches in message_signals.items():
                if group in signals:
                    signals[group].extend(matches)
        # ----------------------------------------------------
        # FINAL DECISION
        # ----------------------------------------------------

        suspicious = bool(suspicious_sentences)

        # Remove duplicated matched rules while preserving order.
        matched_rules = list(dict.fromkeys(matched_rules))

        has_transfer = bool(signals["transfer"])
        has_request = bool(signals["request"])
        has_destination = bool(signals["destination"])
        has_reason = bool(signals["reason"])
        has_pressure = bool(signals["pressure"])
        has_authority = bool(signals["authority"])

        # ----------------------------------------------------
        # BUILD EVIDENCE
        # ----------------------------------------------------

        evidence = []

        if suspicious:

            evidence.append(
                DetectionEvidence(
                    description=(
                        "Phát hiện yêu cầu chuyển tiền có dấu hiệu "
                        "liên quan đến hành vi lừa đảo thanh toán."
                    ),
                    matched_text=content,
                    source="SMS",
                )
            )

            if has_destination:
                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Tin nhắn đề cập đến tài khoản nhận tiền "
                            "có dấu hiệu bất thường."
                        ),
                        matched_text=", ".join(signals["destination"]),
                        source="SMS",
                    )
                )

            if has_reason:
                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Tin nhắn sử dụng lý do xác minh hoặc "
                            "xử lý giao dịch đáng ngờ để yêu cầu tiền."
                        ),
                        matched_text=", ".join(signals["reason"]),
                        source="SMS",
                    )
                )

            if has_pressure:
                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Tin nhắn sử dụng lời đe dọa hoặc "
                            "áp lực thời gian liên quan đến chuyển tiền."
                        ),
                        matched_text=", ".join(signals["pressure"]),
                        source="SMS",
                    )
                )

            if has_authority:
                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Tin nhắn đề cập đến tổ chức hoặc nhân viên "
                            "có thể được sử dụng để tạo lòng tin."
                        ),
                        matched_text=", ".join(signals["authority"]),
                        source="SMS",
                    )
                )

        # ----------------------------------------------------
        # RETURN STRUCTURED RESULT
        # ----------------------------------------------------

        return DetectionResult(
            detector_name=self.name,
            fraud_type=(
                InternalFraudType.PAYMENT_SCAM
                if suspicious
                else InternalFraudType.OTHER
            ),
            is_suspicious=suspicious,
            confidence=confidence,
            evidence=evidence,
            metadata={
                "signal_groups": {
                    "transfer": has_transfer,
                    "request": has_request,
                    "suspicious_destination": has_destination,
                    "suspicious_reason": has_reason,
                    "pressure": has_pressure,
                    "authority": has_authority,
                },
                "matched_patterns": signals,
                "matched_rules": matched_rules,
                "suspicious_sentences": suspicious_sentences,
                "protected_sentences": protected_sentences,
                "method": "rule_based_sentence_context",
            },
        )

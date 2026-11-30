
import re
from typing import Dict, List, Tuple

from backend.detection.base import BaseDetector, DetectionInputType
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
)
from backend.utils.text_preprocessing import normalize_vietnamese_text


class IdentityDetector(BaseDetector):
    """
    Rule-based detector for identity theft and credential harvesting.

    Detects suspicious requests involving:
    - Citizen ID (CCCD)
    - OTP and verification codes
    - Passwords and banking credentials
    - Selfies and facial biometrics
    - Remote access and screen sharing

    This detector distinguishes malicious requests from
    security warnings that tell users NOT to share information.
    """

    # --------------------------------------------------------
    # DETECTOR INFORMATION
    # --------------------------------------------------------

    @property
    def name(self) -> str:
        return "identity_detector"

    @property
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        return ("text",)

    # --------------------------------------------------------
    # IDENTITY INFORMATION PATTERNS
    # --------------------------------------------------------

    IDENTITY_PATTERNS = {
        "cccd": (
            r"cccd",
            r"can cuoc cong dan",
            r"the can cuoc",
            r"chung minh nhan dan",
            r"cmnd",
            r"giay to tuy than",
        ),

        "otp": (
            r"\botp\b",
            r"ma xac thuc",
            r"ma xac minh",
            r"ma bao mat",
            r"one time password",
        ),

        "password": (
            r"mat khau",
            r"password",
            r"ma pin",
            r"pin ngan hang",
            r"thong tin dang nhap",
            r"ten dang nhap",
            r"tai khoan internet banking",
        ),

        "biometrics": (
            r"selfie",
            r"chup anh khuon mat",
            r"quay video khuon mat",
            r"quet khuon mat",
            r"xac thuc khuon mat",
            r"nhan dien khuon mat",
            r"sinh trac hoc",
            r"van tay",
        ),

        "remote_access": (
            r"chia se man hinh",
            r"cho phep dieu khien dien thoai",
            r"dieu khien tu xa",
            r"cai dat ung dung dieu khien",
            r"cap quyen truy cap thiet bi",
            r"anydesk",
            r"teamviewer",
            r"ultraview",
        ),
    }

    # --------------------------------------------------------
    # REQUEST / ACTION PATTERNS
    # --------------------------------------------------------

    REQUEST_PATTERNS = (
        r"gui",
        r"cung cap",
        r"nhap",
        r"dien",
        r"doc",
        r"gui lai",
        r"chup",
        r"quay",
        r"gui anh",
        r"xac minh",
        r"xac thuc",
        r"nhan vien yeu cau",
        r"yeu cau ban",
        r"vui long cung cap",
        r"vui long gui",
        r"vui long nhap",
        r"ket noi",
        r"tai va cai dat",
    )

    # --------------------------------------------------------
    # NEGATIVE / PROTECTIVE CONTEXT
    # --------------------------------------------------------

    PROTECTIVE_PATTERNS = (
        r"khong cung cap",
        r"khong chia se",
        r"khong tiet lo",
        r"tuyet doi khong",
        r"khong gui",
        r"khong doc",
        r"khong nhap",
        r"khong cho phep",
        r"khong cai dat",
        r"khong lam theo",
        r"canh giac",
        r"can than voi",
        r"bao ve thong tin",
        r"bao mat tai khoan",
        r"lua dao",
        r"ke gian",
        r"khong yeu cau",
    )

    # --------------------------------------------------------
    # HELPER METHODS
    # --------------------------------------------------------

    @staticmethod
    def _find_matches(
        text: str,
        patterns: Tuple[str, ...],
    ) -> List[str]:

        return [
            pattern
            for pattern in patterns
            if re.search(pattern, text)
        ]

    def _extract_identity_signals(
        self,
        text: str,
    ) -> Dict[str, List[str]]:

        return {
            category: self._find_matches(text, patterns)
            for category, patterns in self.IDENTITY_PATTERNS.items()
        }

    @staticmethod
    def _has_protective_context(text: str) -> bool:
        """
        Detect clear security warnings.

        This is a conservative first version. More advanced
        sentence-level negation handling will be added later.
        """

        return any(
            re.search(pattern, text)
            for pattern in IdentityDetector.PROTECTIVE_PATTERNS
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

        identity_signals = self._extract_identity_signals(
            normalized
        )

        detected_categories = [
            category
            for category, matches in identity_signals.items()
            if matches
        ]

        # ----------------------------------------------------
        # SENTENCE-LEVEL CONTEXT ANALYSIS
        # ----------------------------------------------------

        # Split message into individual sentences.
        sentences = [
            sentence.strip()
            for sentence in re.split(r"[.!?\n]+", normalized)
            if sentence.strip()
        ]

        suspicious_sentences = []
        protected_sentences = []

        for sentence in sentences:

            sentence_signals = self._extract_identity_signals(
                sentence
            )

            sentence_categories = [
                category
                for category, matches in sentence_signals.items()
                if matches
            ]

            sentence_has_identity = bool(sentence_categories)

            sentence_has_request = bool(
                self._find_matches(
                    sentence,
                    self.REQUEST_PATTERNS,
                )
            )

            sentence_is_protective = (
                self._has_protective_context(sentence)
            )

            # Record protective context for auditing.
            if sentence_is_protective:
                protected_sentences.append(sentence)

            # A request is suspicious when it asks for
            # sensitive information without a protective
            # context in the same sentence.
            if (
                sentence_has_identity
                and sentence_has_request
                and not sentence_is_protective
            ):
                suspicious_sentences.append({
                    "text": sentence,
                    "categories": sentence_categories,
                })

        # ----------------------------------------------------
        # DECISION LOGIC
        # ----------------------------------------------------

        suspicious = bool(suspicious_sentences)
        confidence = 0.10
        reasons = []

        if suspicious:

            confidence = 0.82

            reasons.append(
                "Tin nhắn có câu yêu cầu cung cấp hoặc thao tác "
                "với thông tin định danh, thông tin xác thực."
            )

            # Multiple sensitive categories increase risk.
            suspicious_categories = {
                category
                for item in suspicious_sentences
                for category in item["categories"]
            }

            if len(suspicious_categories) >= 2:
                confidence = 0.94

                reasons.append(
                    "Tin nhắn yêu cầu nhiều loại thông tin "
                    "nhạy cảm khác nhau."
                )

            if (
                "remote_access" in suspicious_categories
                and len(suspicious_categories) >= 2
            ):
                confidence = 0.97

                reasons.append(
                    "Tin nhắn yêu cầu quyền điều khiển thiết bị "
                    "kết hợp với thông tin nhạy cảm."
                )

            detected_categories = sorted(
                suspicious_categories
            )

        # ----------------------------------------------------
        # BUILD EVIDENCE
        # ----------------------------------------------------

        evidence = []

        if suspicious:

            for item in suspicious_sentences:

                for category in item["categories"]:

                    evidence.append(
                        DetectionEvidence(
                            description=(
                                "Phát hiện yêu cầu liên quan đến "
                                f"thông tin nhạy cảm: {category}."
                            ),
                            matched_text=item["text"],
                            source="SMS",
                        )
                    )

            evidence.append(
                DetectionEvidence(
                    description=(
                        "Phát hiện câu yêu cầu cung cấp hoặc "
                        "thao tác với thông tin định danh."
                    ),
                    matched_text=" ".join(
                        item["text"]
                        for item in suspicious_sentences
                    ),
                    source="SMS",
                )
            )


        # ----------------------------------------------------
        # RETURN STRUCTURED RESULT
        # ----------------------------------------------------

        return DetectionResult(
            detector_name=self.name,
            fraud_type=(
                InternalFraudType.IDENTITY_THEFT
                if suspicious
                else InternalFraudType.OTHER
            ),
            is_suspicious=suspicious,
            confidence=confidence,
            evidence=evidence,
            metadata={
                "detected_categories": detected_categories,
                "identity_signals": identity_signals,
                "suspicious_sentences": suspicious_sentences,
                "protected_sentences": protected_sentences,
                "method": "rule_based_sentence_context",
            },
        )

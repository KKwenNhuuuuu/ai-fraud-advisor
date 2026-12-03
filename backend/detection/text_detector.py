import re
from typing import Dict, List, Tuple

from backend.detection.base import BaseDetector, DetectionInputType
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
)
from backend.utils.text_preprocessing import normalize_vietnamese_text


class TextDetector(BaseDetector):
    """
    Rule-based detector for suspicious SMS messages.

    This detector focuses on SMS phishing and smishing signals.
    It does not replace the specialized identity, payment,
    impersonation, or URL detectors.
    """

    # --------------------------------------------------------
    # DETECTOR INFORMATION
    # --------------------------------------------------------

    @property
    def name(self) -> str:
        return "text_detector"

    @property
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        return ("text",)

    # --------------------------------------------------------
    # DETECTION PATTERNS
    # All patterns are matched against normalized text.
    # --------------------------------------------------------

    URL_PATTERN = re.compile(
        r"(?:https?://|www\.)[^\s]+"
        r"|(?:[a-z0-9-]+\.)+"
        r"(?:com|vn|net|org|info|xyz|top|site|online|app)"
        r"(?:/[^\s]*)?",
        re.IGNORECASE,
    )

    ACTION_PATTERNS = (
        r"bam vao link",
        r"nhan vao link",
        r"truy cap link",
        r"click vao",
        r"dang nhap",
        r"dang nhap ngay",
        r"xac minh tai day",
        r"cap nhat thong tin",
        r"truy cap ngay",
        r"lam theo huong dan",
        r"login url",
        r"login at",
        r"sign in",
    )

    URGENCY_PATTERNS = (
        r"khan cap",
        r"ngay lap tuc",
        r"trong vong \d+",
        r"se bi khoa",
        r"bi khoa",
        r"tam khoa",
        r"ngung hoat dong",
        r"het han",
        r"giao dich bat thuong",
    )

    CREDENTIAL_PATTERNS = (
        r"ma otp",
        r"otp",
        r"ma xac thuc",
        r"mat khau",
        r"thong tin dang nhap",
        r"tai khoan ngan hang",
        r"ma pin",
        r"\bpassword\b",
        r"\bpasscode\b",

    )
    ACCOUNT_PATTERNS = (
    r"\baccount\b",
    r"\btai khoan\b",
    )

    LOGIN_URL_PATTERNS = (
        r"\blogin\s*url\b",
        r"\blogin\s+at\b",
        r"\bsign\s*in\b",
    )
    PRIZE_PATTERNS = (
        r"trung thuong",
        r"nhan thuong",
        r"nhan qua mien phi",
        r"qua tang dac biet",
        r"ban da trung",
        r"giai thuong",
        r"khuyen mai dac biet",
    )
    # Threats to expose private information for payment/extortion.
    DISSEMINATION_PATTERNS = (
        r"phat tan",
        r"gui den",
        r"gui cho",
        r"se duoc gui",
        r"se gui",
        r"cong khai",
        r"dang tai",
        r"chia se",
        r"phat tan thong tin",
    )

    PRIVATE_INFO_PATTERNS = (
        r"hinh anh",
        r"anh ca nhan",
        r"anh rieng tu",
        r"thong tin ca nhan",
        r"thong tin di vay",
        r"ho so vay",
        r"du lieu ca nhan",
    )

    EXPOSURE_TARGET_PATTERNS = (
        r"nguoi than",
        r"ban be",
        r"dong nghiep",
        r"cong ty",
        r"gia dinh",
        r"\bzalo\b",
        r"\bfacebook\b",
        r"danh du",
        r"uy tin",
        r"mat viec",
    )

    PAYMENT_DEMAND_PATTERNS = (
        r"tra no",
        r"thanh toan",
        r"chuyen tien",
        r"nop tien",
        r"nhan du",
        r"so tien",
        r"\d[\d,.]*\s*(d|dong|vnd)\b",
    )

    EXTORTION_DEADLINE_PATTERNS = (
        r"dung\s+\d{1,2}\s*(gio|h)\b",
        r"truoc\s+\d{1,2}\s*(gio|h)\b",
        r"trong vong\s+\d+",
        r"han cuoi",
        r"ngay hom nay",
    )
    # --------------------------------------------------------
    # HELPER METHODS
    # --------------------------------------------------------

    @staticmethod
    def _find_matches(
        text: str,
        patterns: Tuple[str, ...],
    ) -> List[str]:
        """Return all matching patterns."""

        return [
            pattern
            for pattern in patterns
            if re.search(pattern, text)
        ]

    def _extract_signals(self, text: str) -> Dict[str, object]:
        """Extract suspicious signal groups from normalized text."""

        url_match = self.URL_PATTERN.search(text)

        return {
            "has_url": url_match is not None,
            "url": url_match.group(0) if url_match else None,
            "actions": self._find_matches(
                text, self.ACTION_PATTERNS
            ),
            "urgency": self._find_matches(
                text, self.URGENCY_PATTERNS
            ),
            "credentials": self._find_matches(
                text, self.CREDENTIAL_PATTERNS
            ),
            "prize": self._find_matches(
                text, self.PRIZE_PATTERNS
            ),
            "account": self._find_matches(
                text, self.ACCOUNT_PATTERNS
            ),
            "login_url": self._find_matches(
                text, self.LOGIN_URL_PATTERNS
            ),
        }

    # --------------------------------------------------------
    # MAIN DETECTION LOGIC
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

        # Keep original content for evidence.
        normalized = normalize_vietnamese_text(content)

        signals = self._extract_signals(normalized)

        has_url = bool(signals["has_url"])
        has_action = bool(signals["actions"])
        has_urgency = bool(signals["urgency"])
        has_credentials = bool(signals["credentials"])
        has_prize = bool(signals["prize"])
        has_account = bool(signals["account"])
        has_login_url = bool(signals["login_url"])
        dissemination_matches = self._find_matches(
            normalized, self.DISSEMINATION_PATTERNS
        )
        private_info_matches = self._find_matches(
            normalized, self.PRIVATE_INFO_PATTERNS
        )
        exposure_target_matches = self._find_matches(
            normalized, self.EXPOSURE_TARGET_PATTERNS
        )
        payment_matches = self._find_matches(
            normalized, self.PAYMENT_DEMAND_PATTERNS
        )
        deadline_matches = self._find_matches(
            normalized, self.EXTORTION_DEADLINE_PATTERNS
        )
        # ----------------------------------------------------
        # COMBINATION-BASED RULES
        # ----------------------------------------------------

        suspicious = False
        confidence = 0.15
        reasons: List[str] = []

        # Rule 1: URL combined with pressure or a call to action.
        if has_url and (has_action or has_urgency or has_credentials):
            suspicious = True
            confidence = max(confidence, 0.90)
            reasons.append(
                "Tin nhắn chứa đường dẫn kèm dấu hiệu thúc giục, "
                "yêu cầu thao tác hoặc thông tin đăng nhập."
            )

        # Rule 2: Credential request combined with urgency and action.
        if has_credentials and has_urgency and has_action:
            suspicious = True
            confidence = max(confidence, 0.92)
            reasons.append(
                "Tin nhắn kết hợp yêu cầu thông tin xác thực "
                "với áp lực thời gian và lời kêu gọi thao tác."
            )

        # Rule 3: Unusual prize notification with a call to action.
        if has_prize and (has_url or has_action):
            suspicious = True
            confidence = max(confidence, 0.82)
            reasons.append(
                "Tin nhắn thông báo trúng thưởng hoặc nhận quà "
                "kèm yêu cầu truy cập hoặc thao tác."
            )
        # Rule 4: Account credentials exposed through a login URL.
        if has_account and has_credentials and has_login_url:
            suspicious = True
            confidence = max(confidence, 0.94)
            reasons.append(
                "Tin nhắn chứa thông tin tài khoản, mật khẩu "
                "và đường dẫn đăng nhập, có dấu hiệu phishing "
                "hoặc đánh cắp thông tin xác thực."
            )
        # Rule 5: Threatening to expose private information
        # to pressure the recipient into paying.
        if (
            dissemination_matches
            and private_info_matches
            and exposure_target_matches
            and (payment_matches or deadline_matches)
        ):
            suspicious = True
            confidence = max(confidence, 0.96)
            reasons.append(
                "Tin nhắn có dấu hiệu đe dọa phát tán hình ảnh "
                "hoặc thông tin cá nhân đến người thân, bạn bè, "
                "đồng nghiệp nhằm gây áp lực thanh toán."
            )        
        # ----------------------------------------------------
        # BUILD EVIDENCE
        # ----------------------------------------------------

        evidence = []
        if (
            dissemination_matches
            and private_info_matches
            and exposure_target_matches
            and (payment_matches or deadline_matches)
        ):
            evidence.append(
                DetectionEvidence(
                    description=(
                        "Phát hiện dấu hiệu đe dọa phát tán "
                        "thông tin cá nhân để cưỡng ép thanh toán."
                    ),
                    matched_text=content,
                    source="SMS",
                )
            )
        if suspicious:
            evidence.append(
                DetectionEvidence(
                    description="Phát hiện tổ hợp dấu hiệu SMS phishing.",
                    matched_text=content,
                    source="SMS",
                )
            )

            if signals["url"]:
                evidence.append(
                    DetectionEvidence(
                        description="Tin nhắn chứa đường dẫn.",
                        matched_text=str(signals["url"]),
                        source="SMS",
                    )
                )

            if has_credentials:
                evidence.append(
                    DetectionEvidence(
                        description="Tin nhắn đề cập đến thông tin xác thực.",
                        matched_text=content,
                        source="SMS",
                    )
                )

            if has_urgency:
                evidence.append(
                    DetectionEvidence(
                        description="Tin nhắn sử dụng ngôn ngữ gây áp lực thời gian.",
                        matched_text=content,
                        source="SMS",
                    )
                )

            if has_prize:
                evidence.append(
                    DetectionEvidence(
                        description="Tin nhắn có nội dung thông báo trúng thưởng hoặc nhận quà.",
                        matched_text=content,
                        source="SMS",
                    )
                )

        return DetectionResult(
            detector_name=self.name,
            fraud_type=(
                InternalFraudType.SMS_PHISHING
                if suspicious
                else InternalFraudType.OTHER
            ),
            is_suspicious=suspicious,
            confidence=confidence,
            evidence=evidence,
            metadata={
                "signal_groups": {
                    "url": has_url,
                    "action": has_action,
                    "urgency": has_urgency,
                    "credentials": has_credentials,
                    "prize": has_prize,
                    "account": has_account,
                    "login_url": has_login_url,
                    "extortion": bool(
                        dissemination_matches
                        and private_info_matches
                        and exposure_target_matches
                        and (payment_matches or deadline_matches)
                    ),
                },
                "matched_patterns": {
                    "actions": signals["actions"],
                    "urgency": signals["urgency"],
                    "credentials": signals["credentials"],
                    "prize": signals["prize"],
                    "account": signals["account"],
                    "login_url": signals["login_url"],
                    "dissemination": dissemination_matches,
                    "private_info": private_info_matches,
                    "exposure_target": exposure_target_matches,
                    "payment_demand": payment_matches,
                    "deadline": deadline_matches,
                },
                "method": "rule_based",
            },
        )

import re
from typing import Dict, List, Tuple

from backend.detection.base import BaseDetector, DetectionInputType
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
)
from backend.utils.text_preprocessing import normalize_vietnamese_text


class ImpersonationDetector(BaseDetector):
    """
    Rule-based detector for impersonation and social engineering.

    Detects suspicious impersonation involving:
    - Police and investigation authorities
    - Banks and financial institutions
    - Delivery and logistics services
    - Tax and social insurance agencies
    - Technical support and customer service
    - Family members and friends

    A claimed identity alone is not sufficient.
    Suspicious requests or manipulation signals are also required.
    """

    # --------------------------------------------------------
    # DETECTOR INFORMATION
    # --------------------------------------------------------

    @property
    def name(self) -> str:
        return "impersonation_detector"

    @property
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        return ("text",)

    # --------------------------------------------------------
    # IMPERSONATED IDENTITY PATTERNS
    # --------------------------------------------------------

    IDENTITY_PATTERNS = {
        "police": (
            r"\bcong an\b",
            r"\bcanh sat\b",
            r"\bco quan dieu tra\b",
            r"\bcan bo cong an\b",
            r"\bcong an phuong\b",
            r"\bcong an quan\b",
            r"\bcong an thanh pho\b",
            r"\bbo cong an\b",
        ),

        "bank": (
            r"\bnhan vien ngan hang\b",
            r"\bnhan vien ngan hang nha nuoc\b",
            r"\bbo phan ho tro ngan hang\b",
            r"\bbo phan bao mat\b",
            r"\bnhan vien xac minh\b",
            r"\btong dai ngan hang\b",
            r"\bchuyen vien ngan hang\b",
        ),

        "delivery": (
            r"\bshipper\b",
            r"\bnhan vien giao hang\b",
            r"\bnhan vien van chuyen\b",
            r"\bdon vi van chuyen\b",
            r"\bnhan vien giao nhan\b",
            r"\bnhan vien buu dien\b",
        ),

        "government": (
            r"\bco quan thue\b",
            r"\bcan bo thue\b",
            r"\bnhan vien thue\b",
            r"\bbao hiem xa hoi\b",
            r"\bco quan bao hiem\b",
            r"\bcan bo nha nuoc\b",
            r"\bco quan chinh phu\b",
        ),

        "technical_support": (
            r"\bnhan vien ky thuat\b",
            r"\bbo phan ky thuat\b",
            r"\bbo phan ho tro\b",
            r"\btong dai vien\b",
            r"\bnhan vien ho tro\b",
            r"\btrung tam ho tro\b",
            r"\bchuyen vien ho tro\b",
        ),

        "family_friend": (
            r"\bcon cua ban\b",
            r"\bcon trai\b",
            r"\bcon gai\b",
            r"\bbo cua ban\b",
            r"\bme cua ban\b",
            r"\bnguoi than\b",
            r"\bban than\b",
            r"\bbam oi\b",
            r"\bme oi\b",
            r"\bbo oi\b",
            r"\banh oi\b",
            r"\bchi oi\b",
            r"\bem oi\b",
            r"\bcon dang gap nan\b",
            r"\bcon dang cap cuu\b",
            r"\bban toi\b",
            r"\bnguoi quen\b",
            r"\bdong nghiep\b",
        ),                               
    }

    # --------------------------------------------------------
    # CLAIMED IDENTITY / IMPERSONATION PATTERNS
    # --------------------------------------------------------

    CLAIM_PATTERNS = (
        r"\btoi la\b",
        r"\bchung toi la\b",
        r"\btoi den tu\b",
        r"\btoi thuoc\b",
        r"\bdai dien cho\b",
        r"\bnhan danh\b",
        r"\btu xung la\b",
        r"\bnhan vien cua\b",
        r"\bcan bo cua\b",
        r"\bduoc phan cong\b",
        r"\bco quan chung toi\b",
        r"\bben toi\b",
        r"\bnho anh giup\b",
        r"\bnho chi giup\b",
        r"\bnho ban toi\b",
        r"\bban giup toi\b",
    )

    # --------------------------------------------------------
    # SUSPICIOUS ACTION PATTERNS
    # --------------------------------------------------------

    ACTION_PATTERNS = (
        # Direct money transfer
        r"\bchuyen tien\b",
        r"\bchuyen khoan\b",
        r"\bgui tien\b",
        r"\bnop tien\b",

        # Sensitive credentials and identity information
        r"\bma otp\b",
        r"\botp\b",
        r"\bmat khau\b",
        r"\bma xac minh\b",
        r"\bcccd\b",
        r"\bcan cuoc cong dan\b",

        # Explicit requests to disclose sensitive information
        r"\b(cung cap|gui|doc|nhap)\s+(ma otp|otp|mat khau|ma xac minh|cccd|can cuoc cong dan)\b",

        # Suspicious links
        r"\bduong link\b",
        r"\btruy cap duong link\b",
        r"\bnhan vao duong link\b",

        # Remote access and suspicious applications
        r"\bcai dat ung dung\b",
        r"\btai ung dung\b",
        r"\bchia se man hinh\b",
        r"\bdieu khien tu xa\b",

        # QR-related requests
        r"\bquet ma qr\b",
                # Suspicious phone contact requests
        r"\bgoi ngay\b",
        r"\bgoi den so\b",
        r"\blien he ngay\b",
        r"\bgoi vao so\b",

        # Suspicious account and transaction claims
        r"\bgiao dich bat thuong\b",
        r"\btai khoan.*giao dich bat thuong\b",
        r"\bxac minh tai khoan\b",
        r"\bxu ly tai khoan\b",
        # Informal money-transfer requests
        r"\bchuyen giup\b",
        r"\bchuyen ho\b",
        r"\bban giup toi chuyen\b",
        r"\bchuyen\s+[0-9o]{2,}\s*(?:tr|trieu)\b",
    )

    # --------------------------------------------------------
    # MANIPULATION / PRESSURE PATTERNS
    # --------------------------------------------------------

    PRESSURE_PATTERNS = (
        r"\bngay lap tuc\b",
        r"\bkhong se bi\b",
        r"\bse bi khoa\b",
        r"\bse bi phong toa\b",
        r"\bse bi bat\b",
        r"\bse bi khoi to\b",
        r"\blien quan den vu an\b",
        r"\bvi pham phap luat\b",
        r"\bkhong duoc tiet lo\b",
        r"\bgiu bi mat\b",
        r"\bkhong noi voi ai\b",
        r"\bkhong duoc bao cho ai\b",
        r"\bdang gap nan\b",
        r"\bdang cap cuu\b",
        r"\bchuyen gap\b",
        r"\bkhong con thoi gian\b",
        r"\btrong vong \d+\b",
        # Account suspension threats
        r"\bco the bi tam khoa\b",
        r"\btai khoan.*bi tam khoa\b",
        r"\btam khoa tai khoan\b",
        r"\bnguy co bi khoa\b",
        r"\bse tam khoa\b",
        r"\bviec rat gap\b",
        r"\blap tuc xu ly\b",
        r"\bxu ly ngay\b",
    )

    # --------------------------------------------------------
    # PROTECTIVE / EDUCATIONAL CONTEXT
    # --------------------------------------------------------

    PROTECTIVE_PATTERNS = (
        r"\bcanh giac\b",
        r"\bcan than\b",
        r"\bkhong tin\b",
        r"\bdung tin\b",
        r"\blua dao\b",
        r"\bke gian\b",
        r"\bma mao\b",
        r"\bgia danh\b",
        r"\bkhong cung cap\b",
        r"\bkhong chuyen tien\b",
        r"\bkhong gui tien\b",
        r"\bkhong tiet lo\b",
        r"\bkhong lam theo\b",
        r"\bkhong truy cap\b",
        r"\bkhong nhan vao\b",
        r"\bkhong cai dat\b",
        r"\btuyet doi khong\b",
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

    def _extract_signals(self, text: str) -> Dict[str, List[str]]:

        return {
            "identity": [
                category
                for category, patterns in self.IDENTITY_PATTERNS.items()
                if self._find_matches(text, patterns)
            ],
            "claim": self._find_matches(
                text, self.CLAIM_PATTERNS
            ),
            "action": self._find_matches(
                text, self.ACTION_PATTERNS
            ),
            "pressure": self._find_matches(
                text, self.PRESSURE_PATTERNS
            ),
        }

    @staticmethod
    def _is_protective_sentence(text: str) -> bool:

        return any(
            re.search(pattern, text)
            for pattern in ImpersonationDetector.PROTECTIVE_PATTERNS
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

        sentences = [
            sentence.strip()
            for sentence in re.split(r"[.!?\n]+", normalized)
            if sentence.strip()
        ]

        
        suspicious_sentences = []
        protected_sentences = []
        matched_rules = []

        confidence = 0.10

        # Aggregate signals from non-protective sentences.
        claimed_identity_types = set()
        all_identity_types = set()

        claim_signals = []
        action_signals = []
        pressure_signals = []

        suspicious_context_sentences = []

        for sentence in sentences:

            # Protective sentences must not contribute
            # suspicious signals to the final decision.
            if self._is_protective_sentence(sentence):
                protected_sentences.append(sentence)
                continue

            signals = self._extract_signals(sentence)

            identity_types = signals["identity"]
            has_identity = bool(identity_types)
            has_claim = bool(signals["claim"])
            has_action = bool(signals["action"])
            has_pressure = bool(signals["pressure"])

            if has_identity:
                all_identity_types.update(identity_types)

            # The identity and impersonation claim should
            # appear together in at least one sentence.
            if has_identity and has_claim:
                claimed_identity_types.update(identity_types)
                claim_signals.extend(signals["claim"])
                suspicious_context_sentences.append(sentence)

            if has_action:
                action_signals.extend(signals["action"])
                suspicious_context_sentences.append(sentence)

            if has_pressure:
                pressure_signals.extend(signals["pressure"])
                suspicious_context_sentences.append(sentence)

        # ----------------------------------------------------
        # MESSAGE-LEVEL CONTEXT ANALYSIS
        # ----------------------------------------------------

        sentence_rules = []

        has_claimed_identity = bool(claimed_identity_types)
        has_suspicious_action = bool(action_signals)
        has_pressure = bool(pressure_signals)

        # Rule 1:
        # A claimed identity combined with a suspicious action,
        # even when the two signals appear in separate sentences.
        if has_claimed_identity and has_suspicious_action:
            sentence_rules.append(
                "IMPERSONATION_WITH_SUSPICIOUS_ACTION"
            )
            confidence = max(confidence, 0.90)

        # Rule 2:
        # Identity + pressure + suspicious action.
        if (
            all_identity_types
            and has_pressure
            and has_suspicious_action
        ):
            sentence_rules.append(
                "AUTHORITY_IMPERSONATION_WITH_PRESSURE"
            )
            confidence = max(confidence, 0.95)

        # Rule 3:
        # Family impersonation + emergency pressure + action.
        if (
            "family_friend" in all_identity_types
            and has_pressure
            and has_suspicious_action
        ):
            sentence_rules.append(
                "EMERGENCY_FAMILY_IMPERSONATION"
            )
            confidence = max(confidence, 0.94)

        # ----------------------------------------------------
        # FINAL DECISION
        # ----------------------------------------------------

        suspicious = bool(sentence_rules)

        matched_rules = list(dict.fromkeys(sentence_rules))

        if suspicious:
            suspicious_sentences.append({
                "text": " ".join(
                    dict.fromkeys(suspicious_context_sentences)
                ),
                "identity_types": sorted(
                    claimed_identity_types or all_identity_types
                ),
                "matched_rules": matched_rules,
                "claim_signals": list(dict.fromkeys(claim_signals)),
                "action_signals": list(dict.fromkeys(action_signals)),
                "pressure_signals": list(dict.fromkeys(pressure_signals)),
            })


        # ----------------------------------------------------
        # BUILD EVIDENCE
        # ----------------------------------------------------

        evidence = []

        if suspicious:

            for item in suspicious_sentences:

                evidence.append(
                    DetectionEvidence(
                        description=(
                            "Phat hien dau hieu mao danh hoac tu nhan "
                            "dai dien cho mot ca nhan/to chuc."
                        ),
                        matched_text=item["text"],
                        source="SMS",
                    )
                )

                if item["action_signals"]:
                    evidence.append(
                        DetectionEvidence(
                            description=(
                                "Tin nhan co yeu cau hanh dong nhay cam "
                                "nhu chuyen tien, cung cap thong tin "
                                "hoac truy cap he thong."
                            ),
                            matched_text=", ".join(
                                item["action_signals"]
                            ),
                            source="SMS",
                        )
                    )

                if item["pressure_signals"]:
                    evidence.append(
                        DetectionEvidence(
                            description=(
                                "Phat hien ngon ngu tao ap luc, de doa "
                                "hoac thao tung tam ly."
                            ),
                            matched_text=", ".join(
                                item["pressure_signals"]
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
                InternalFraudType.IMPERSONATION
                if suspicious
                else InternalFraudType.OTHER
            ),
            is_suspicious=suspicious,
            confidence=confidence,
            evidence=evidence,
            metadata={
                "suspicious_sentences": suspicious_sentences,
                "protected_sentences": protected_sentences,
                "matched_rules": matched_rules,
                "method": "rule_based_sentence_context",
            },
        )

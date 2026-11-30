
import ipaddress
import re
from typing import List, Tuple
from urllib.parse import urlsplit
import unicodedata

from backend.detection.base import BaseDetector, DetectionInputType
from backend.schemas.common import (
    DetectionEvidence,
    DetectionResult,
    InternalFraudType,
)
from backend.utils.url_features import (
    extract_url_features,
    normalize_url,
)


class URLDetector(BaseDetector):
    """
    Rule-based URL phishing detector.

    This detector analyzes URL structure without visiting the website.
    LightGBM integration will be added when a trained model is available.
    """

    @property
    def name(self) -> str:
        return "url_detector"

    @property
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        return ("url", "text")

    # --------------------------------------------------------
    # SUSPICIOUS URL PATTERNS
    # --------------------------------------------------------

    SUSPICIOUS_KEYWORDS = (
        "login",
        "signin",
        "verify",
        "verification",
        "confirm",
        "update",
        "secure",
        "account",
        "password",
        "banking",
        "wallet",
        "otp",
        "credential",
    )

    SENSITIVE_BRANDS = (
        "vietcombank",
        "techcombank",
        "bidv",
        "agribank",
        "vietinbank",
        "mbbank",
        "acb",
        "sacombank",
        "tpbank",
        "vpbank",
        "momo",
        "zalopay",
    )

    HOMOGLYPH_BRANDS = (
        "paypal",
        "apple",
        "google",
        "microsoft",
        "facebook",
        "amazon",
        "netflix",
        "vietcombank",
        "techcombank",
        "bidv",
        "agribank",
        "vietinbank",
        "mbbank",
        "acb",
        "sacombank",
        "tpbank",
        "vpbank",
        "momo",
        "zalopay",
    )

    SHORTENER_DOMAINS = (
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "is.gd",
        "cutt.ly",
        "rb.gy",
    )

    # --------------------------------------------------------
    # HELPER METHODS
    # --------------------------------------------------------

    @staticmethod
    def _extract_url(content: str) -> str:
        """
        Extract one URL from input.

        If the input itself is a URL, use it directly.
        Otherwise, find the first URL in the text.
        """
        content = content.strip()

        if re.match(
            r"^(https?://|www\.)",
            content,
            re.IGNORECASE,
        ):
            return content

        match = re.search(
            r"(?:https?://|www\.)[^\s<>\"']+",
            content,
            re.IGNORECASE,
        )

        if match:
            return match.group(0).rstrip(".,;!?)]}")

        return ""

    @staticmethod
    def _extract_urls(content: str) -> List[str]:
        """
        Extract all URLs from input text.

        Supports multiple URLs in one message.
        Does not access extracted URLs.
        """
        content = content.strip()

        if not content:
            return []

        pattern = r"(?:https?://|www\.)[^\s<>\"']+"

        matches = re.findall(
            pattern,
            content,
            re.IGNORECASE,
        )

        urls = [
            match.rstrip(".,;!?)]}")
            for match in matches
        ]

        # Remove duplicate URLs while preserving order.
        unique_urls = list(dict.fromkeys(urls))

        return unique_urls

    @staticmethod
    def _is_ip_address(hostname: str) -> bool:
        try:
            ipaddress.ip_address(hostname)
            return True
        except ValueError:
            return False

    @staticmethod
    def _is_local_or_private_ip(hostname: str) -> bool:
        try:
            address = ipaddress.ip_address(hostname)
            return (
                address.is_private
                or address.is_loopback
                or address.is_link_local
            )
        except ValueError:
            return False
    @staticmethod
    def _is_local_hostname(hostname: str) -> bool:
        """
        Detect localhost and local-only hostnames.
        """
        hostname = hostname.lower().rstrip(".")

        return (
            hostname == "localhost"
            or hostname.endswith(".localhost")
            or hostname.endswith(".local")
        )
    
    @staticmethod
    def _get_registered_domain(hostname: str) -> str:
        """
        Lightweight domain extraction.

        This is not a Public Suffix List implementation.
        """
        labels = hostname.lower().split(".")

        if len(labels) >= 3 and labels[-2] in {
            "com", "net", "org", "co"
        } and labels[-1] in {"vn", "uk", "jp", "au"}:
            return ".".join(labels[-3:])

        if len(labels) >= 2:
            return ".".join(labels[-2:])

        return hostname.lower()

    @staticmethod
    def _contains_brand_impersonation(
        hostname: str,
        registered_domain: str,
    ) -> List[str]:
        matched = []

        for brand in URLDetector.SENSITIVE_BRANDS:
            if brand in hostname and brand not in registered_domain:
                matched.append(brand)

        return matched

    @staticmethod
    def _is_shortened_domain(hostname: str) -> bool:
        return hostname.lower() in URLDetector.SHORTENER_DOMAINS

    @staticmethod
    def _to_ascii_hostname(hostname: str) -> str:
        """
        Convert a hostname to ASCII/Punycode.
        Return an empty string if IDNA conversion fails.
        """
        try:
            return hostname.encode("idna").decode("ascii").lower()
        except (UnicodeError, ValueError):
            return ""

    @staticmethod
    def _has_invalid_punycode(hostname: str) -> bool:
        """
        Detect invalid xn-- labels in a hostname.
        Valid Punycode labels are not considered suspicious by this rule.
        """
        for label in hostname.lower().rstrip(".").split("."):
            if not label.startswith("xn--"):
                continue

            try:
                decoded = label.encode("ascii").decode("idna")
                encoded = decoded.encode("idna").decode("ascii").lower()

                if encoded != label:
                    return True

            except (UnicodeError, ValueError):
                return True

        return False

    @staticmethod
    def _contains_homoglyph_brand_impersonation(
        hostname: str,
    ) -> List[str]:
        """
        Detect Unicode hostnames that visually imitate protected brands.

        This is a conservative heuristic, not a complete Unicode
        confusable-detection implementation.
        """
        hostname = hostname.lower().rstrip(".")

        if not hostname:
            return []

        try:
            ascii_hostname = hostname.encode("idna").decode("ascii").lower()
        except (UnicodeError, ValueError):
            return []

        # Only inspect IDN/Punycode hostnames.
        if "xn--" not in ascii_hostname:
            return []

        # Map common Cyrillic and Greek homoglyphs to Latin characters.
        confusable_map = {
            "а": "a",
            "е": "e",
            "о": "o",
            "р": "p",
            "с": "c",
            "х": "x",
            "у": "y",
            "і": "i",
            "ј": "j",
            "к": "k",
            "м": "m",
            "т": "t",
            "в": "b",
            "н": "h",
            "ѕ": "s",
            "ӏ": "l",
            "ⅼ": "l",
            "α": "a",
            "ο": "o",
            "ρ": "p",
            "ι": "i",
        }

        decoded_labels = []

        for label in ascii_hostname.split("."):
            try:
                decoded = (
                    label.encode("ascii")
                    .decode("idna")
                    .lower()
                )
            except (UnicodeError, ValueError):
                decoded = label.lower()

            decoded_labels.append(decoded)

        unicode_hostname = ".".join(decoded_labels)

        skeleton = "".join(
            confusable_map.get(char, char)
            for char in unicodedata.normalize(
                "NFKC",
                unicode_hostname,
            )
        )

        matches = []

        for brand in URLDetector.HOMOGLYPH_BRANDS:
            if brand in skeleton:
                matches.append(brand)

        return matches

    # --------------------------------------------------------
    # MAIN DETECTION
    # --------------------------------------------------------

    def _analyze_url(self, url: str) -> DetectionResult:
        """
        Analyze one URL using the existing rule-based detection logic.
        """
        try:
            normalized = normalize_url(url)
            parsed = urlsplit(normalized)

            hostname = (parsed.hostname or "").lower()

            if not hostname:
                raise ValueError("Missing hostname.")

            features = extract_url_features(normalized)

        except (ValueError, TypeError):
            return DetectionResult(
                detector_name=self.name,
                fraud_type=InternalFraudType.OTHER,
                is_suspicious=True,
                confidence=0.90,
                evidence=[
                    DetectionEvidence(
                        description="URL co cau truc khong hop le.",
                        matched_text=url,
                        source="URL",
                    )
                ],
                metadata={
                    "url": url,
                    "reason": "malformed_url",
                    "matched_rules": ["MALFORMED_URL"],
                },
            )

        signals = []
        evidence = []
        confidence = 0.10

        def add_signal(
            name: str,
            description: str,
            matched_text: str,
            score: float,
        ):
            nonlocal confidence

            signals.append(name)
            confidence = max(confidence, score)

            evidence.append(
                DetectionEvidence(
                    description=description,
                    matched_text=matched_text,
                    source="URL",
                )
            )

        # RULE 1: IP ADDRESS
        if self._is_ip_address(hostname):
            add_signal(
                "IP_ADDRESS_HOST",
                "URL su dung dia chi IP thay vi ten mien.",
                hostname,
                0.75,
            )

        # RULE 2: USER INFORMATION (@)
        if "@" in normalized:
            add_signal(
                "AT_SYMBOL",
                "URL chua ky tu @ co the gay nham lan ve dia chi dich.",
                normalized,
                0.85,
            )

        # RULE 3: BRAND IMPERSONATION
        registered_domain = self._get_registered_domain(hostname)

        brand_matches = self._contains_brand_impersonation(
            hostname,
            registered_domain,
        )

        if brand_matches:
            add_signal(
                "BRAND_IMPERSONATION",
                "Hostname co dau hieu su dung ten thuong hieu ngan hang "
                "hoac vi dien tu trong ten mien khong chinh thuc.",
                ", ".join(brand_matches),
                0.95,
            )

        # RULE 4: SUSPICIOUS KEYWORDS
        keyword_matches = [
            keyword
            for keyword in self.SUSPICIOUS_KEYWORDS
            if keyword in normalized.lower()
        ]

        if len(keyword_matches) >= 2:
            add_signal(
                "MULTIPLE_SUSPICIOUS_KEYWORDS",
                "URL chua nhieu tu khoa lien quan den dang nhap "
                "hoac xac minh tai khoan.",
                ", ".join(keyword_matches),
                0.70,
            )

        # RULE 5: SHORTENED URL
        if self._is_shortened_domain(hostname):
            add_signal(
                "URL_SHORTENER",
                "URL su dung dich vu rut gon lien ket, "
                "khong the xac dinh dich den chi tu URL nay.",
                hostname,
                0.60,
            )

        # RULE 6: SUSPICIOUS PORT
        try:
            port = parsed.port
        except ValueError:
            port = -1

        if port == -1:
            add_signal(
                "INVALID_PORT",
                "URL chua cong ket noi khong hop le.",
                normalized,
                0.85,
            )
        elif port is not None and port not in {80, 443}:
            add_signal(
                "UNUSUAL_PORT",
                "URL su dung cong ket noi khong pho bien.",
                str(port),
                0.65,
            )

        # RULE 7: ENCODED CHARACTERS
        if features["has_encoded_characters"]:
            add_signal(
                "ENCODED_CHARACTERS",
                "URL chua ky tu ma hoa percent-encoding.",
                normalized,
                0.50,
            )

        # RULE 8: PRIVATE OR LOCAL IP
        if self._is_local_or_private_ip(hostname):
            signals.append("PRIVATE_OR_LOCAL_IP")

        # RULE 9: LOCAL HOSTNAME
        if self._is_local_hostname(hostname):
            add_signal(
                "LOCAL_HOSTNAME",
                "URL su dung hostname noi bo, khong phai ten mien "
                "cong khai thong thuong.",
                hostname,
                0.85,
            )

        # RULE 10: UNICODE HOMOGLYPH BRAND IMPERSONATION
        homoglyph_matches = self._contains_homoglyph_brand_impersonation(
            hostname
        )

        if homoglyph_matches:
            add_signal(
                "HOMOGLYPH_BRAND_IMPERSONATION",
                "Ten mien Unicode co dau hieu gia mao thuong hieu "
                "thong qua cac ky tu dong hinh.",
                ", ".join(homoglyph_matches),
                0.98,
            )

        # RULE 11: INVALID PUNYCODE / IDN
        if self._has_invalid_punycode(hostname):
            add_signal(
                "INVALID_IDN",
                "Hostname chua nhan Punycode khong hop le.",
                hostname,
                0.90,
            )

        suspicious = bool(
            any(
                signal in signals
                for signal in {
                    "IP_ADDRESS_HOST",
                    "AT_SYMBOL",
                    "BRAND_IMPERSONATION",
                    "MULTIPLE_SUSPICIOUS_KEYWORDS",
                    "INVALID_PORT",
                    "LOCAL_HOSTNAME",
                    "HOMOGLYPH_BRAND_IMPERSONATION",
                    "INVALID_IDN",
                }
            )
            or (
                "UNUSUAL_PORT" in signals
                and "ENCODED_CHARACTERS" in signals
            )
        )

        if not suspicious:
            confidence = 0.10
            evidence = []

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
                "url": normalized,
                "hostname": hostname,
                "features": features,
                "matched_rules": signals,
                "method": "rule_based",
                "ml_enabled": False,
            },
        )

    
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

        urls = self._extract_urls(content)

        if not urls:
            return DetectionResult(
                detector_name=self.name,
                fraud_type=InternalFraudType.OTHER,
                is_suspicious=False,
                confidence=0.0,
                evidence=[],
                metadata={"reason": "no_url_found"},
            )

        # Analyze every extracted URL independently.
        results = [
            self._analyze_url(url)
            for url in urls
        ]

        suspicious_results = [
            result
            for result in results
            if result.is_suspicious
        ]

        suspicious = bool(suspicious_results)

        # Keep evidence only from suspicious URLs.
        evidence = []

        for result in suspicious_results:
            evidence.extend(result.evidence)

        confidence = (
            max(result.confidence for result in suspicious_results)
            if suspicious_results
            else 0.10
        )

        # Collect rules from all analyzed URLs.
        matched_rules = list(
            dict.fromkeys(
                rule
                for result in results
                for rule in result.metadata.get("matched_rules", [])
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
                "urls": [
                    result.metadata.get("url", url)
                    for url, result in zip(urls, results)
                ],
                "url_count": len(urls),
                "analyzed_url_count": len(results),
                "suspicious_url_count": len(suspicious_results),
                "matched_rules": matched_rules,
                "url_results": [
                    {
                        "url": result.metadata.get("url", url),
                        "hostname": result.metadata.get("hostname"),
                        "is_suspicious": result.is_suspicious,
                        "confidence": result.confidence,
                        "matched_rules": result.metadata.get(
                            "matched_rules", []
                        ),
                    }
                    for url, result in zip(urls, results)
                ],
                "method": "rule_based",
                "ml_enabled": False,
            },
        )

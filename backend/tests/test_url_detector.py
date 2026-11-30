
import pytest

from backend.detection.url_detector import URLDetector
from backend.schemas.common import InternalFraudType
from backend.utils.url_features import (
    normalize_url,
    extract_url_features,
)


@pytest.fixture
def detector():
    return URLDetector()


# ============================================================
# 1. BASIC DETECTOR TESTS
# ============================================================

def test_detector_name(detector):
    assert detector.name == "url_detector"


@pytest.mark.parametrize("input_type", ["url", "text"])
def test_supported_input_types(detector, input_type):
    assert detector.supports_input_type(input_type)


def test_unsupported_input_type(detector):
    with pytest.raises(ValueError):
        detector.detect("https://example.com", "image")


def test_non_string_content(detector):
    with pytest.raises(TypeError):
        detector.detect(None, "url")


def test_no_url_found(detector):
    result = detector.detect(
        "This is a normal message without any link.",
        "text",
    )

    assert result.is_suspicious is False
    assert result.confidence == 0.0
    assert result.metadata["reason"] == "no_url_found"


# ============================================================
# 2. URL EXTRACTION
# ============================================================

def test_extract_single_url(detector):
    urls = detector._extract_urls(
        "Visit https://example.com/login"
    )

    assert urls == ["https://example.com/login"]


def test_extract_multiple_urls(detector):
    content = (
        "First https://example.com "
        "then https://evil.example/login"
    )

    urls = detector._extract_urls(content)

    assert len(urls) == 2
    assert urls[0] == "https://example.com"
    assert urls[1] == "https://evil.example/login"


def test_extract_urls_removes_duplicates(detector):
    content = (
        "https://example.com "
        "https://example.com "
        "https://evil.example/login"
    )

    urls = detector._extract_urls(content)

    assert len(urls) == 2


def test_extract_url_removes_trailing_punctuation(detector):
    urls = detector._extract_urls(
        "Please visit https://example.com/login."
    )

    assert urls == ["https://example.com/login"]


def test_empty_content_returns_no_urls(detector):
    assert detector._extract_urls("") == []
    assert detector._extract_urls("   ") == []


# ============================================================
# 3. NORMALIZATION AND URL FEATURES
# ============================================================

def test_normalize_url_adds_http_scheme():
    assert normalize_url("example.com") == "http://example.com"


def test_normalize_url_preserves_https():
    assert normalize_url("https://example.com") == (
        "https://example.com"
    )


def test_normalize_url_strips_whitespace():
    assert normalize_url("  example.com  ") == (
        "http://example.com"
    )


def test_normalize_url_rejects_non_string():
    with pytest.raises(TypeError):
        normalize_url(None)


def test_extract_url_features_empty_url():
    with pytest.raises(ValueError):
        extract_url_features("")


def test_extract_url_features_https():
    features = extract_url_features(
        "https://example.com/login"
    )

    assert features["has_https"] == 1
    assert features["has_http"] == 0
    assert features["hostname_length"] == len("example.com")
    assert features["path_length"] == len("/login")


def test_extract_url_features_ip_address():
    features = extract_url_features(
        "http://192.168.1.1/login"
    )

    assert features["has_ip_address"] == 1
    assert features["num_subdomains"] == 0


def test_extract_url_features_query_and_fragment():
    features = extract_url_features(
        "https://example.com/login?id=123#section"
    )

    assert features["has_query"] == 1
    assert features["has_fragment"] == 1
    assert features["query_length"] > 0


def test_extract_url_features_encoded_characters():
    features = extract_url_features(
        "https://example.com/%2Flogin"
    )

    assert features["has_encoded_characters"] == 1


# ============================================================
# 4. IP ADDRESS AND LOCAL HOSTNAME
# ============================================================

@pytest.mark.parametrize(
    "url",
    [
        "http://192.168.1.1/login",
        "http://8.8.8.8/login",
        "http://[2001:4860:4860::8888]/login",
    ],
)
def test_ip_address_detection(detector, url):
    result = detector.detect(url, "url")

    assert result.is_suspicious is True
    assert "IP_ADDRESS_HOST" in result.metadata["matched_rules"]


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost/login",
        "http://api.localhost/login",
        "http://printer.local/status",
    ],
)
def test_local_hostname_detection(detector, url):
    result = detector.detect(url, "url")

    assert result.is_suspicious is True
    assert "LOCAL_HOSTNAME" in result.metadata["matched_rules"]


# ============================================================
# 5. BRAND IMPERSONATION
# ============================================================

def test_bank_brand_impersonation(detector):
    result = detector.detect(
        "https://vietcombank-support.example.com/login",
        "url",
    )

    assert result.is_suspicious is True
    assert "BRAND_IMPERSONATION" in (
        result.metadata["matched_rules"]
    )


def test_official_bank_domain_not_flagged(detector):
    result = detector.detect(
        "https://vietcombank.com.vn/login",
        "url",
    )

    assert result.is_suspicious is False


def test_normal_paypal_domain_not_flagged(detector):
    result = detector.detect(
        "https://paypal.com/login",
        "url",
    )

    assert result.is_suspicious is False


# ============================================================
# 6. SUSPICIOUS KEYWORDS
# ============================================================

def test_multiple_suspicious_keywords(detector):
    result = detector.detect(
        "https://example.com/login/verify",
        "url",
    )

    assert result.is_suspicious is True
    assert "MULTIPLE_SUSPICIOUS_KEYWORDS" in (
        result.metadata["matched_rules"]
    )


def test_single_suspicious_keyword_not_enough(detector):
    result = detector.detect(
        "https://example.com/login",
        "url",
    )

    assert result.is_suspicious is False


# ============================================================
# 7. URL SHORTENER
# ============================================================

def test_shortener_is_recorded_as_signal(detector):
    result = detector.detect(
        "https://bit.ly/abc123",
        "url",
    )

    assert "URL_SHORTENER" in result.metadata["matched_rules"]


def test_shortener_alone_is_not_automatically_suspicious(detector):
    result = detector.detect(
        "https://bit.ly/abc123",
        "url",
    )

    assert result.is_suspicious is False


# ============================================================
# 8. URL STRUCTURE AND ENCODING
# ============================================================

def test_at_symbol_detection(detector):
    result = detector.detect(
        "https://trusted.com@evil.example/login",
        "url",
    )

    assert result.is_suspicious is True
    assert "AT_SYMBOL" in result.metadata["matched_rules"]


def test_malformed_port_detection(detector):
    result = detector.detect(
        "https://example.com:99999/login",
        "url",
    )

    assert result.is_suspicious is True
    assert "MALFORMED_URL" in result.metadata["matched_rules"]


def test_unusual_port_and_encoded_characters(detector):
    result = detector.detect(
        "https://example.com:8080/%2Flogin",
        "url",
    )

    assert result.is_suspicious is True
    assert "UNUSUAL_PORT" in result.metadata["matched_rules"]
    assert "ENCODED_CHARACTERS" in result.metadata["matched_rules"]


def test_encoded_characters_alone_not_suspicious(detector):
    result = detector.detect(
        "https://example.com/%2F",
        "url",
    )

    assert result.is_suspicious is False


# ============================================================
# 9. HOMOGLYPH AND PUNYCODE
# ============================================================

@pytest.mark.parametrize(
    "url",
    [
        "https://раураl.com/login",
        "https://xn--l-7sba6dbr.com/login",
        "https://аррӏе.com/login",
        "https://xn--80ak6aa92e.com/login",
    ],
)
def test_homoglyph_brand_impersonation(detector, url):
    result = detector.detect(url, "url")

    assert result.is_suspicious is True
    assert "HOMOGLYPH_BRAND_IMPERSONATION" in (
        result.metadata["matched_rules"]
    )


def test_invalid_punycode_detection(detector):
    result = detector.detect(
        "https://xn--.../login",
        "url",
    )

    assert result.is_suspicious is True
    assert "INVALID_IDN" in result.metadata["matched_rules"]


def test_benign_idn_not_flagged(detector):
    result = detector.detect(
        "https://xn--bcher-kva.example/login",
        "url",
    )

    assert result.is_suspicious is False


# ============================================================
# 10. MULTIPLE URL AGGREGATION
# ============================================================

def test_multiple_urls_one_malicious(detector):
    content = (
        "Safe link: https://example.com "
        "Suspicious link: https://vietcombank-support.example.com/login"
    )

    result = detector.detect(content, "text")

    assert result.is_suspicious is True
    assert result.metadata["url_count"] == 2
    assert result.metadata["analyzed_url_count"] == 2
    assert result.metadata["suspicious_url_count"] == 1


def test_multiple_benign_urls(detector):
    content = (
        "https://example.com "
        "https://paypal.com/login"
    )

    result = detector.detect(content, "text")

    assert result.is_suspicious is False
    assert result.metadata["url_count"] == 2
    assert result.metadata["suspicious_url_count"] == 0


def test_multiple_malicious_urls(detector):
    content = (
        "https://vietcombank-support.example.com/login "
        "https://раураl.com/login"
    )

    result = detector.detect(content, "text")

    assert result.is_suspicious is True
    assert result.metadata["suspicious_url_count"] == 2


def test_duplicate_urls_are_analyzed_once(detector):
    content = (
        "https://example.com "
        "https://example.com "
        "https://example.com"
    )

    result = detector.detect(content, "text")

    assert result.metadata["url_count"] == 1
    assert result.metadata["analyzed_url_count"] == 1


# ============================================================
# 11. RESULT STRUCTURE
# ============================================================

def test_suspicious_result_structure(detector):
    result = detector.detect(
        "https://vietcombank-support.example.com/login",
        "url",
    )

    assert result.detector_name == "url_detector"
    assert result.fraud_type == InternalFraudType.SMS_PHISHING
    assert result.is_suspicious is True
    assert 0 <= result.confidence <= 1
    assert len(result.evidence) > 0
    assert result.metadata["method"] == "rule_based"
    assert result.metadata["ml_enabled"] is False


def test_benign_result_structure(detector):
    result = detector.detect(
        "https://example.com",
        "url",
    )

    assert result.detector_name == "url_detector"
    assert result.fraud_type == InternalFraudType.OTHER
    assert result.is_suspicious is False
    assert result.confidence == 0.10
    assert result.evidence == []

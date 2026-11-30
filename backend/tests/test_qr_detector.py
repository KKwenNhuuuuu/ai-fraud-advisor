
import pytest

from backend.detection.qr_detector import QRDetector
from backend.schemas.common import InternalFraudType
from backend.utils.vietqr_parser import calculate_crc16


@pytest.fixture
def detector():
    return QRDetector()


def _tlv(tag: str, value: str) -> str:
    """Build one EMVCo TLV field."""
    return f"{tag}{len(value):02d}{value}"


def _build_vietqr_payload(
    description: str = "",
    account_id: str = "1234567890",
    acquirer_id: str = "970436",
    gui: str = "A000000727",
    include_crc: bool = True,
) -> str:
    """Build a synthetic VietQR payload for detector tests."""

    merchant_account = (
        _tlv("00", gui)
        + _tlv("01", acquirer_id)
        + _tlv("02", account_id)
        + _tlv("03", "QRIBFTTA")
    )

    payload = (
        _tlv("00", "01")
        + _tlv("38", merchant_account)
        + _tlv("52", "0000")
        + _tlv("53", "704")
        + _tlv("58", "VN")
        + _tlv("59", "NGUYEN VAN A")
        + _tlv("60", "HO CHI MINH")
    )

    if description:
        additional_data = _tlv("08", description)
        payload += _tlv("62", additional_data)

    if include_crc:
        crc_input = payload + "6304"
        payload += "6304" + calculate_crc16(crc_input)

    return payload


# ============================================================
# 1. INPUT VALIDATION
# ============================================================

def test_detector_name(detector):
    assert detector.name == "qr_detector"


def test_supported_input_types(detector):
    assert detector.supported_input_types == ("text", "url")


def test_empty_input(detector):
    result = detector.detect("", "text")

    assert result.is_suspicious is False
    assert result.confidence == 0.0
    assert result.metadata["reason"] == "empty_input"


def test_whitespace_input(detector):
    result = detector.detect("   ", "text")

    assert result.is_suspicious is False
    assert result.metadata["reason"] == "empty_input"


def test_normal_text_without_qr(detector):
    result = detector.detect(
        "Xin chao, ban co khoe khong?",
        "text",
    )

    assert result.is_suspicious is False
    assert result.metadata["reason"] == "no_qr_payload_found"


def test_unsupported_input_type(detector):
    with pytest.raises(ValueError):
        detector.detect("000201", "image")


def test_non_string_content(detector):
    with pytest.raises(TypeError):
        detector.detect(None, "text")


# ============================================================
# 2. QR PAYLOAD PARSING
# ============================================================

def test_valid_vietqr_payload(detector):
    payload = _build_vietqr_payload()

    result = detector.detect(payload, "text")

    assert result.detector_name == "qr_detector"
    assert result.is_suspicious is False
    assert result.fraud_type == InternalFraudType.OTHER
    assert result.metadata["is_vietqr"] is True
    assert result.metadata["crc_valid"] is True
    assert result.metadata["bank_code"] == "970436"
    assert result.metadata["account_id_present"] is True


def test_valid_vietqr_with_url_input_type(detector):
    payload = _build_vietqr_payload()

    result = detector.detect(payload, "url")

    assert result.is_suspicious is False
    assert result.metadata["is_vietqr"] is True


def test_malformed_qr_payload(detector):
    result = detector.detect("000201INVALID", "text")

    assert result.is_suspicious is True
    assert result.confidence == 0.85
    assert result.fraud_type == InternalFraudType.QR_SCAM
    assert result.metadata["reason"] == "malformed_qr_payload"
    assert "MALFORMED_QR_PAYLOAD" in result.metadata["matched_rules"]


def test_unsupported_qr_provider(detector):
    payload = _build_vietqr_payload(gui="OTHER.PROVIDER")

    result = detector.detect(payload, "text")

    assert result.is_suspicious is False
    assert result.metadata["reason"] == "unsupported_qr_provider"


# ============================================================
# 3. CRC VALIDATION
# ============================================================

def test_valid_crc(detector):
    payload = _build_vietqr_payload()

    result = detector.detect(payload, "text")

    assert result.metadata["crc_valid"] is True
    assert "INVALID_CRC" not in result.metadata["matched_rules"]


def test_invalid_crc(detector):
    payload = _build_vietqr_payload()

    # Replace the final CRC value with an incorrect value.
    payload = payload[:-4] + "0000"

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert result.confidence == 0.98
    assert result.metadata["crc_valid"] is False
    assert "INVALID_CRC" in result.metadata["matched_rules"]


def test_missing_crc(detector):
    payload = _build_vietqr_payload(include_crc=False)

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert result.confidence >= 0.75
    assert result.metadata["crc_valid"] is None
    assert "MISSING_CRC" in result.metadata["matched_rules"]


# ============================================================
# 4. BANK AND ACCOUNT INFORMATION
# ============================================================

def test_missing_bank_code(detector):
    payload = _build_vietqr_payload(acquirer_id="")

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert "INCOMPLETE_ACCOUNT_INFORMATION" in (
        result.metadata["matched_rules"]
    )


def test_missing_account_id(detector):
    payload = _build_vietqr_payload(account_id="")

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert result.metadata["account_id_present"] is False
    assert "INCOMPLETE_ACCOUNT_INFORMATION" in (
        result.metadata["matched_rules"]
    )


# ============================================================
# 5. SUSPICIOUS PAYMENT DESCRIPTIONS
# ============================================================

@pytest.mark.parametrize(
    "description",
    [
        "Chuyen tien vao tai khoan an toan",
        "Chuyen tien vao tai khoan tam giu",
        "Xac minh giao dich",
        "Xac minh tai khoan",
        "Chuyen tien de bao mat",
        "Cong an yeu cau chuyen tien",
        "Mo khoa tai khoan",
        "Phong toa tai khoan",
    ],
)
def test_suspicious_payment_description(detector, description):
    payload = _build_vietqr_payload(description=description)

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert result.fraud_type == InternalFraudType.QR_SCAM
    assert result.confidence >= 0.90
    assert "SUSPICIOUS_PAYMENT_DESCRIPTION" in (
        result.metadata["matched_rules"]
    )


def test_payment_description_with_urgent_pressure(detector):
    description = (
        "Chuyen tien vao tai khoan an toan ngay lap tuc"
    )

    payload = _build_vietqr_payload(description=description)

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert result.confidence >= 0.95
    assert "PRESSURE_PAYMENT_DESCRIPTION" in (
        result.metadata["matched_rules"]
    )


# ============================================================
# 6. PROTECTIVE WARNINGS
# ============================================================

@pytest.mark.parametrize(
    "description",
    [
        "Canh giac lua dao, khong chuyen tien",
        "Khong thanh toan vao tai khoan la",
        "Dung chuyen tien khi chua xac minh",
        "Khong lam theo yeu cau cua ke gian",
    ],
)
def test_protective_warning(detector, description):
    payload = _build_vietqr_payload(description=description)

    result = detector.detect(payload, "text")

    assert result.is_suspicious is False
    assert result.fraud_type == InternalFraudType.OTHER


# ============================================================
# 7. RESULT STRUCTURE AND METADATA
# ============================================================

def test_result_contains_evidence_for_invalid_crc(detector):
    payload = _build_vietqr_payload()
    payload = payload[:-4] + "0000"

    result = detector.detect(payload, "text")

    assert len(result.evidence) > 0

    for evidence in result.evidence:
        assert evidence.description
        assert evidence.source == "QR"


def test_benign_result_metadata(detector):
    payload = _build_vietqr_payload()

    result = detector.detect(payload, "text")

    assert result.metadata["method"] == "rule_based"
    assert result.metadata["image_decoding_enabled"] is False
    assert result.metadata["account_ownership_verified"] is False


def test_suspicious_result_has_matched_rules(detector):
    payload = _build_vietqr_payload(
        description="Chuyen tien vao tai khoan an toan"
    )

    result = detector.detect(payload, "text")

    assert result.metadata["matched_rules"]
    assert len(result.evidence) > 0
# ============================================================
# 8. MIXED PROTECTIVE AND SUSPICIOUS CONTEXT
# ============================================================

@pytest.mark.parametrize(
    "description",
    [
        (
            "Canh giac lua dao. "
            "Chuyen tien vao tai khoan an toan ngay lap tuc."
        ),
        (
            "Khong chuyen tien cho ke gian. "
            "Chuyen tien vao tai khoan tam giu de xac minh."
        ),
        (
            "Can than voi cac yeu cau gia mao. "
            "Xac minh giao dich bang cach chuyen tien."
        ),
    ],
)
def test_mixed_protective_and_suspicious_context(
    detector,
    description,
):
    payload = _build_vietqr_payload(description=description)

    result = detector.detect(payload, "text")

    assert result.is_suspicious is True
    assert result.fraud_type == InternalFraudType.QR_SCAM
    assert "SUSPICIOUS_PAYMENT_DESCRIPTION" in (
        result.metadata["matched_rules"]
    )
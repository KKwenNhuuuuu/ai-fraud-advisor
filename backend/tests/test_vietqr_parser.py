
import pytest

from backend.utils.vietqr_parser import (
    VietQRParseError,
    calculate_crc16,
    parse_tlv,
    parse_vietqr,
    validate_crc,
)


def make_tlv(tag: str, value: str) -> str:
    """Build one EMVCo TLV field."""
    return f"{tag}{len(value):02d}{value}"


def make_vietqr_payload(
    amount: str = "150000",
    include_crc: bool = True,
) -> str:
    """Build a small synthetic VietQR-like payload for parser tests."""
    merchant_account = (
        make_tlv("00", "A000000727")
        + make_tlv("01", "970436")
        + make_tlv("02", "0123456789")
        + make_tlv("03", "QRIBFTTA")
    )

    additional_data = (
        make_tlv("01", "ORDER123")
        + make_tlv("08", "PAYMENT")
    )

    payload = (
        make_tlv("00", "01")
        + make_tlv("01", "12")
        + make_tlv("38", merchant_account)
        + make_tlv("52", "0000")
        + make_tlv("53", "704")
        + make_tlv("54", amount)
        + make_tlv("58", "VN")
        + make_tlv("59", "TEST MERCHANT")
        + make_tlv("60", "HO CHI MINH")
        + make_tlv("62", additional_data)
    )

    if include_crc:
        crc_input = payload + "6304"
        payload = crc_input + calculate_crc16(crc_input)

    return payload


# ---------------------------------------------------------
# TLV parser tests
# ---------------------------------------------------------

def test_parse_tlv_single_field():
    assert parse_tlv("000201") == {"00": "01"}


def test_parse_tlv_multiple_fields():
    data = make_tlv("00", "01") + make_tlv("01", "12")

    assert parse_tlv(data) == {
        "00": "01",
        "01": "12",
    }


def test_parse_tlv_empty_string():
    assert parse_tlv("") == {}


def test_parse_tlv_rejects_non_string():
    with pytest.raises(TypeError):
        parse_tlv(123)


def test_parse_tlv_rejects_incomplete_header():
    with pytest.raises(VietQRParseError):
        parse_tlv("000")


def test_parse_tlv_rejects_non_numeric_tag():
    with pytest.raises(VietQRParseError):
        parse_tlv("AA010")


def test_parse_tlv_rejects_non_numeric_length():
    with pytest.raises(VietQRParseError):
        parse_tlv("00AB1")


def test_parse_tlv_rejects_value_longer_than_available_data():
    with pytest.raises(VietQRParseError):
        parse_tlv("0005ABC")


def test_parse_tlv_rejects_duplicate_tags():
    data = make_tlv("00", "01") + make_tlv("00", "02")

    with pytest.raises(VietQRParseError):
        parse_tlv(data)


# ---------------------------------------------------------
# CRC tests
# ---------------------------------------------------------

def test_crc16_known_reference_value():
    assert calculate_crc16("123456789") == "29B1"


def test_calculate_crc16_rejects_non_string():
    with pytest.raises(TypeError):
        calculate_crc16(123)


def test_calculate_crc16_rejects_non_ascii():
    with pytest.raises(VietQRParseError):
        calculate_crc16("Tiếng Việt")


def test_validate_crc_returns_true_for_valid_payload():
    payload = make_vietqr_payload()

    assert validate_crc(payload) is True


def test_validate_crc_returns_false_for_modified_payload():
    payload = make_vietqr_payload()
    modified_payload = payload.replace("TEST MERCHANT", "FAKE MERCHANT")

    assert validate_crc(modified_payload) is False


def test_validate_crc_returns_none_when_crc_is_missing():
    payload = make_vietqr_payload(include_crc=False)

    assert validate_crc(payload) is None


def test_validate_crc_rejects_wrong_crc_length():
    payload = make_vietqr_payload(include_crc=False)
    payload += make_tlv("63", "ABC")

    with pytest.raises(VietQRParseError):
        validate_crc(payload)


def test_validate_crc_rejects_crc_that_is_not_last():
    payload = make_vietqr_payload(include_crc=False)
    payload += make_tlv("63", "0000")
    payload += make_tlv("64", "EXTRA")

    with pytest.raises(VietQRParseError):
        validate_crc(payload)


# ---------------------------------------------------------
# VietQR parser tests
# ---------------------------------------------------------

def test_parse_vietqr_extracts_payment_information():
    payload = make_vietqr_payload()
    result = parse_vietqr(payload)

    assert result["payload_format"] == "01"
    assert result["point_of_initiation_method"] == "12"
    assert result["transaction_currency"] == "704"
    assert result["transaction_amount"] == 150000.0
    assert result["country_code"] == "VN"
    assert result["merchant_name"] == "TEST MERCHANT"
    assert result["merchant_city"] == "HO CHI MINH"


def test_parse_vietqr_extracts_vietqr_account_information():
    result = parse_vietqr(make_vietqr_payload())

    assert result["vietqr"]["is_vietqr"] is True
    assert result["vietqr"]["gui"] == "A000000727"
    assert result["vietqr"]["acquirer_id"] == "970436"
    assert result["vietqr"]["account_id"] == "0123456789"
    assert result["vietqr"]["service_code"] == "QRIBFTTA"


def test_parse_vietqr_extracts_additional_data():
    result = parse_vietqr(make_vietqr_payload())

    assert result["additional_data"]["01"] == "ORDER123"
    assert result["additional_data"]["08"] == "PAYMENT"


def test_parse_vietqr_reports_valid_crc():
    result = parse_vietqr(make_vietqr_payload())

    assert result["crc_valid"] is True


def test_parse_vietqr_reports_missing_crc():
    result = parse_vietqr(
        make_vietqr_payload(include_crc=False)
    )

    assert result["crc_valid"] is None


def test_parse_vietqr_reports_invalid_crc():
    payload = make_vietqr_payload()
    modified_payload = payload.replace("TEST MERCHANT", "FAKE MERCHANT")

    result = parse_vietqr(modified_payload)

    assert result["crc_valid"] is False


def test_parse_vietqr_accepts_missing_optional_amount():
    merchant_account = make_tlv("00", "A000000727")

    payload = (
        make_tlv("00", "01")
        + make_tlv("38", merchant_account)
        + make_tlv("53", "704")
    )

    result = parse_vietqr(payload)

    assert result["transaction_amount"] is None


def test_parse_vietqr_rejects_empty_payload():
    with pytest.raises(VietQRParseError):
        parse_vietqr("")


def test_parse_vietqr_rejects_non_string():
    with pytest.raises(TypeError):
        parse_vietqr(123)


def test_parse_vietqr_rejects_unsupported_payload_format():
    payload = make_tlv("00", "02")

    with pytest.raises(VietQRParseError):
        parse_vietqr(payload)


def test_parse_vietqr_rejects_invalid_amount():
    payload = (
        make_tlv("00", "01")
        + make_tlv("54", "INVALID")
    )

    with pytest.raises(VietQRParseError):
        parse_vietqr(payload)


def test_parse_vietqr_rejects_negative_amount():
    payload = (
        make_tlv("00", "01")
        + make_tlv("54", "-100")
    )

    with pytest.raises(VietQRParseError):
        parse_vietqr(payload)

def test_parse_vietqr_rejects_malformed_nested_account_info():
    from backend.utils.vietqr_parser import (
        VietQRParseError,
        calculate_crc16,
        parse_vietqr,
    )
    import pytest

    def make_tlv(tag, value):
        return f"{tag}{len(value):02d}{value}"

    # Nested tag 01 is malformed:
    # Tag 00 declares length 06, but only contains "97".
    malformed_nested = "000697"

    merchant_account = (
        make_tlv("00", "A000000727")
        + make_tlv("01", malformed_nested)
        + make_tlv("02", "QRIBFTTA")
    )

    payload = (
        make_tlv("00", "01")
        + make_tlv("01", "11")
        + make_tlv("38", merchant_account)
    )

    crc_input = payload + "6304"
    payload = crc_input + calculate_crc16(crc_input)

    with pytest.raises(VietQRParseError):
        parse_vietqr(payload)

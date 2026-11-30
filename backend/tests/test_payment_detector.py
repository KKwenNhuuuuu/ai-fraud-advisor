
import pytest

from backend.detection.payment_detector import PaymentDetector
from backend.schemas.common import InternalFraudType


@pytest.fixture
def detector():
    return PaymentDetector()


def test_prize_fee_verification_scam(detector):
    """Detect a fake prize requiring an upfront verification fee."""

    message = (
        "Bạn đã trúng thưởng chương trình tri ân khách hàng trị giá "
        "50 triệu đồng. Để nhận thưởng, vui lòng chuyển trước "
        "500.000 đồng phí xác minh vào tài khoản 123456789. "
        "Nếu không hoàn tất trong hôm nay, phần thưởng sẽ bị hủy."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is True
    assert result.fraud_type == InternalFraudType.PAYMENT_SCAM
    assert result.confidence == 0.90
    assert "FRAUDULENT_PAYMENT_VERIFICATION" in result.metadata["matched_rules"]
    assert result.metadata["signal_groups"]["transfer"] is True
    assert result.metadata["signal_groups"]["request"] is True
    assert result.metadata["signal_groups"]["suspicious_reason"] is True
    assert result.metadata["signal_groups"]["suspicious_destination"] is False


def test_prize_fee_scam_with_thousands_separator(detector):
    """Handle monetary amounts containing thousands separators."""

    message = (
        "Vui lòng chuyển trước 1.500.000 đồng phí nhận thưởng "
        "để hoàn tất thủ tục."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is True
    assert result.fraud_type == InternalFraudType.PAYMENT_SCAM
    assert result.confidence == 0.90
    assert "FRAUDULENT_PAYMENT_VERIFICATION" in result.metadata["matched_rules"]


def test_transfer_to_suspicious_account(detector):
    """Detect a request to transfer money to a fake safe account."""

    message = (
        "Vui lòng chuyển tiền vào tài khoản an toàn "
        "để bảo vệ tài sản của bạn."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is True
    assert result.confidence == 0.95
    assert "TRANSFER_TO_SUSPICIOUS_ACCOUNT" in result.metadata["matched_rules"]
    assert result.metadata["signal_groups"]["suspicious_destination"] is True


def test_legitimate_transfer_statement(detector):
    """A statement describing a completed transfer is not automatically suspicious."""

    message = (
        "Tôi đã chuyển khoản 500.000 đồng cho cửa hàng "
        "để thanh toán đơn hàng hôm nay."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is False
    assert result.fraud_type == InternalFraudType.OTHER
    assert result.evidence == []


def test_protective_warning_about_payment_scam(detector):
    """Do not flag a message warning users against transferring money."""

    message = (
        "Cảnh giác với tin nhắn lừa đảo yêu cầu đóng phí nhận thưởng. "
        "Không chuyển tiền hoặc làm theo hướng dẫn của người gửi."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is False
    assert result.fraud_type == InternalFraudType.OTHER
    assert result.evidence == []


def test_verification_fee_is_not_suspicious_destination(detector):
    """A verification fee is a suspicious reason, not an account destination."""

    message = (
        "Vui lòng chuyển trước 500.000 đồng phí xác minh "
        "vào tài khoản 123456789."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is True
    assert result.metadata["signal_groups"]["suspicious_reason"] is True
    assert result.metadata["signal_groups"]["suspicious_destination"] is False
    assert "FRAUDULENT_PAYMENT_VERIFICATION" in result.metadata["matched_rules"]
    assert "TRANSFER_TO_SUSPICIOUS_ACCOUNT" not in result.metadata["matched_rules"]


def test_temporary_holding_account_with_threat(detector):
    """Detect a transfer request to a temporary account with threats."""

    message = (
        "Tai khoan cua ban co giao dich bat thuong. "
        "Hay chuyen 500000 dong vao tai khoan tam giu de xac minh, "
        "neu khong tai khoan se bi khoa."
    )

    result = detector.detect(message, "text")

    assert result.is_suspicious is True
    assert result.fraud_type == InternalFraudType.PAYMENT_SCAM
    assert result.confidence == 0.95

    assert "TRANSFER_TO_SUSPICIOUS_ACCOUNT" in result.metadata["matched_rules"]
    assert "THREATENING_TRANSFER_REQUEST" in result.metadata["matched_rules"]

    assert result.metadata["signal_groups"]["transfer"] is True
    assert result.metadata["signal_groups"]["request"] is True
    assert result.metadata["signal_groups"]["suspicious_destination"] is True
    assert result.metadata["signal_groups"]["pressure"] is True
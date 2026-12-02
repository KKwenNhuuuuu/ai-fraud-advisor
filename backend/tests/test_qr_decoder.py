
# import base64

# import cv2
# import numpy as np
# import pytest

# from backend.services.qr_decoder import QRDecoder


# @pytest.fixture
# def decoder():
#     return QRDecoder()


# @pytest.fixture
# def valid_image_base64():
#     image = np.ones((200, 300, 3), dtype=np.uint8) * 255

#     success, encoded = cv2.imencode(".png", image)
#     assert success

#     return base64.b64encode(encoded.tobytes()).decode("utf-8")


# def test_decode_image_from_raw_base64(decoder, valid_image_base64):
#     image = decoder.decode_image(valid_image_base64)

#     assert isinstance(image, np.ndarray)
#     assert image.shape == (200, 300, 3)


# def test_decode_image_from_data_url(decoder, valid_image_base64):
#     content = f"data:image/png;base64,{valid_image_base64}"

#     image = decoder.decode_image(content)

#     assert isinstance(image, np.ndarray)
#     assert image.shape == (200, 300, 3)


# def test_decode_valid_qr_payload(decoder, valid_image_base64):
#     decoder.detector.detectAndDecode = lambda image: (
#         "000201010211",
#         None,
#         None,
#     )

#     payload = decoder.decode(valid_image_base64)

#     assert payload == "000201010211"


# def test_decode_rejects_image_without_qr(decoder, valid_image_base64):
#     decoder.detector.detectAndDecode = lambda image: (
#         "",
#         None,
#         None,
#     )

#     with pytest.raises(ValueError, match="No readable QR code"):
#         decoder.decode(valid_image_base64)


# def test_decode_rejects_invalid_base64(decoder):
#     with pytest.raises(ValueError, match="Invalid Base64"):
#         decoder.decode("not-valid-base64!!!")


# def test_decode_rejects_invalid_image(decoder):
#     invalid_image = base64.b64encode(
#         b"this is not an image"
#     ).decode("utf-8")

#     with pytest.raises(ValueError, match="Invalid or unsupported image"):
#         decoder.decode_image(invalid_image)


# def test_decode_rejects_empty_input(decoder):
#     with pytest.raises(ValueError, match="cannot be empty"):
#         decoder.decode_image("")

import base64
from unittest.mock import MagicMock

import cv2
import numpy as np
import pytest

from backend.services.qr_decoder import QRDecoder


@pytest.fixture
def decoder():
    return QRDecoder()


@pytest.fixture
def valid_image_base64():
    image = np.ones((200, 300, 3), dtype=np.uint8) * 255

    success, encoded = cv2.imencode(".png", image)
    assert success

    return base64.b64encode(encoded.tobytes()).decode("utf-8")


def test_decode_image_from_raw_base64(decoder, valid_image_base64):
    image = decoder.decode_image(valid_image_base64)

    assert isinstance(image, np.ndarray)
    assert image.shape == (200, 300, 3)


def test_decode_image_from_data_url(decoder, valid_image_base64):
    content = f"data:image/png;base64,{valid_image_base64}"

    image = decoder.decode_image(content)

    assert isinstance(image, np.ndarray)
    assert image.shape == (200, 300, 3)


def test_decode_valid_qr_payload(decoder, valid_image_base64):
    mock_detector = MagicMock()
    mock_detector.detectAndDecode.return_value = (
        "000201010211",
        None,
        None,
    )
    decoder.detector = mock_detector

    payload = decoder.decode(valid_image_base64)

    assert payload == "000201010211"
    mock_detector.detectAndDecode.assert_called_once()


def test_decode_rejects_image_without_qr(decoder, valid_image_base64):
    mock_detector = MagicMock()
    mock_detector.detectAndDecode.return_value = (
        "",
        None,
        None,
    )
    decoder.detector = mock_detector

    with pytest.raises(ValueError, match="No readable QR code"):
        decoder.decode(valid_image_base64)


def test_decode_rejects_invalid_base64(decoder):
    with pytest.raises(ValueError, match="Invalid Base64"):
        decoder.decode("not-valid-base64!!!")


def test_decode_rejects_invalid_image(decoder):
    invalid_image = base64.b64encode(
        b"this is not an image"
    ).decode("utf-8")

    with pytest.raises(ValueError, match="Invalid or unsupported image"):
        decoder.decode_image(invalid_image)


def test_decode_rejects_empty_input(decoder):
    with pytest.raises(ValueError, match="empty"):
        decoder.decode_image("")

def test_decode_real_qr_generated_by_opencv(decoder):
    payload = (
        "00020101021238570010A000000727"
        "0127000697042201131234567890123"
        "520453037045802VN6304ABCD"
    )

    # Generate a real QR code using OpenCV
    encoder = cv2.QRCodeEncoder_create()
    qr_image = encoder.encode(payload)

    # Add white border and enlarge the QR code
    qr_image = cv2.copyMakeBorder(
        qr_image,
        40, 40, 40, 40,
        cv2.BORDER_CONSTANT,
        value=(255, 255, 255),
    )

    qr_image = cv2.resize(
        qr_image,
        None,
        fx=4,
        fy=4,
        interpolation=cv2.INTER_NEAREST,
    )

    success, buffer = cv2.imencode(".png", qr_image)
    assert success

    image_base64 = base64.b64encode(
        buffer.tobytes()
    ).decode("utf-8")

    decoded_payload = decoder.decode(image_base64)

    assert decoded_payload == payload

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from backend.services.ocr_service import OCRService


@pytest.fixture
def ocr_service():
    return OCRService()


@pytest.fixture
def sample_image():
    return np.ones((180, 900, 3), dtype=np.uint8) * 255


def test_initialization_is_lazy(ocr_service):
    assert ocr_service.reader is None
    assert ocr_service.languages == ["vi", "en"]
    assert ocr_service.gpu is False


@patch("backend.services.ocr_service.easyocr.Reader")
def test_extract_text_success(mock_reader_class, ocr_service, sample_image):
    mock_reader = MagicMock()
    mock_reader.readtext.return_value = [
        "Tai khoan cua ban",
        "Da nhan duoc tien",
    ]
    mock_reader_class.return_value = mock_reader

    result = ocr_service.extract_text(sample_image)

    assert result == "Tai khoan cua ban\nDa nhan duoc tien"
    mock_reader_class.assert_called_once_with(
        ["vi", "en"],
        gpu=False,
        model_storage_directory=str(ocr_service.model_storage_directory),
        download_enabled=False,
        verbose=False,
    )                                                 
    mock_reader.readtext.assert_called_once()


@patch("backend.services.ocr_service.easyocr.Reader")
def test_reader_is_reused(mock_reader_class, ocr_service, sample_image):
    mock_reader = MagicMock()
    mock_reader.readtext.return_value = ["Test"]
    mock_reader_class.return_value = mock_reader

    ocr_service.extract_text(sample_image)
    ocr_service.extract_text(sample_image)

    mock_reader_class.assert_called_once()
    assert mock_reader.readtext.call_count == 2


def test_rejects_non_numpy_image(ocr_service):
    with pytest.raises(TypeError, match="numpy.ndarray"):
        ocr_service.extract_text("not an image")


def test_rejects_empty_image(ocr_service):
    empty_image = np.array([], dtype=np.uint8)

    with pytest.raises(ValueError, match="empty"):
        ocr_service.extract_text(empty_image)


def test_rejects_unsupported_image_dimensions(ocr_service):
    invalid_image = np.ones((10, 10, 10, 3), dtype=np.uint8)

    with pytest.raises(ValueError, match="dimensions"):
        ocr_service.extract_text(invalid_image)


@patch("backend.services.ocr_service.easyocr.Reader")
def test_reader_initialization_error(mock_reader_class, ocr_service, sample_image):
    mock_reader_class.side_effect = Exception("Model loading failed")

    with pytest.raises(RuntimeError, match="initialize OCR"):
        ocr_service.extract_text(sample_image)


@patch("backend.services.ocr_service.easyocr.Reader")
def test_ocr_extraction_error(mock_reader_class, ocr_service, sample_image):
    mock_reader = MagicMock()
    mock_reader.readtext.side_effect = Exception("OCR failed")
    mock_reader_class.return_value = mock_reader

    with pytest.raises(RuntimeError, match="extract text"):
        ocr_service.extract_text(sample_image)


@patch("backend.services.ocr_service.easyocr.Reader")
def test_empty_ocr_result(mock_reader_class, ocr_service, sample_image):
    mock_reader = MagicMock()
    mock_reader.readtext.return_value = []
    mock_reader_class.return_value = mock_reader

    result = ocr_service.extract_text(sample_image)

    assert result == ""

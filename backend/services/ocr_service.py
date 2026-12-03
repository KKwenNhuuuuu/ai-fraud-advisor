import logging
from pathlib import Path
from threading import Lock
from typing import List

import numpy as np


class _EasyOCRProxy:
    @staticmethod
    def Reader(*args, **kwargs):
        import easyocr as _easyocr
        return _easyocr.Reader(*args, **kwargs)


easyocr = _EasyOCRProxy()
logger = logging.getLogger(__name__)


class OCRService:
    """Extract Vietnamese and English text using bundled EasyOCR models."""

    def __init__(self, languages=None, gpu=False, model_storage_directory=None):
        self.languages = languages or ["vi", "en"]
        self.gpu = gpu
        self.reader = None

        self.model_storage_directory = Path(
            model_storage_directory
            or Path(__file__).resolve().parents[1] / "models" / "ocr"
        )

        self._reader_lock = Lock()

    def _get_reader(self):
        """Lazy-load and reuse the local OCR models."""
        if self.reader is not None:
            return self.reader

        with self._reader_lock:
            if self.reader is not None:
                return self.reader

            required_models = [
                "craft_mlt_25k.pth",
                "latin_g2.pth",
            ]

            missing = [
                name for name in required_models
                if not (self.model_storage_directory / name).is_file()
            ]

            if missing:
                raise RuntimeError(
                    "Required OCR model files are missing: "
                    + ", ".join(missing)
                )

            try:
                self.reader = easyocr.Reader(
                    self.languages,
                    gpu=self.gpu,
                    model_storage_directory=str(
                        self.model_storage_directory
                    ),
                    download_enabled=False,
                    verbose=False,
                )
            except Exception as exc:
                logger.exception("Failed to initialize EasyOCR")
                raise RuntimeError(
                    "Unable to initialize OCR engine using bundled models."
                ) from exc

        return self.reader

    def extract_text(self, image: np.ndarray) -> str:
        """Extract readable text from an OpenCV image."""
        if not isinstance(image, np.ndarray):
            raise TypeError("image must be a numpy.ndarray.")

        if image.size == 0:
            raise ValueError("image must not be empty.")

        if image.ndim not in (2, 3):
            raise ValueError("Unsupported image dimensions.")

        reader = self._get_reader()

        try:
            results = reader.readtext(
                image,
                detail=0,
                paragraph=True,
            )
        except Exception as exc:
            logger.exception("OCR extraction failed")
            raise RuntimeError(
                "Unable to extract text from image."
            ) from exc

        extracted_text: List[str] = [
            str(item).strip()
            for item in results
            if str(item).strip()
        ]

        return "\n".join(extracted_text)
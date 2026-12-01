
import logging
from typing import List

import easyocr
import numpy as np


logger = logging.getLogger(__name__)


class OCRService:
    """
    Extract text from images using EasyOCR.

    This service only performs OCR.
    It does not determine fraud risk.
    """

    def __init__(self, languages=None, gpu=False):
        self.languages = languages or ["vi", "en"]
        self.gpu = gpu
        self.reader = None

    def _get_reader(self):
        """
        Lazy-load EasyOCR models only when OCR is requested.
        """
        if self.reader is None:
            try:
                self.reader = easyocr.Reader(
                    self.languages,
                    gpu=self.gpu,
                )
            except Exception as exc:
                logger.exception("Failed to initialize EasyOCR")
                raise RuntimeError(
                    "Unable to initialize OCR engine."
                ) from exc

        return self.reader

    def extract_text(self, image: np.ndarray) -> str:
        """
        Extract readable text from an OpenCV image.
        """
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

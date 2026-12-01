
# import base64
# import binascii
# import re

# import cv2
# import numpy as np


# class QRDecoder:
#     """
#     Decode QR payloads from Base64-encoded images.

#     Supported inputs:
#     - Base64 data URL: data:image/png;base64,...
#     - Raw Base64 image content

#     This module only extracts QR payloads.
#     It does not determine whether a QR code is fraudulent.
#     """

#     MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB

#     def __init__(self):
#         self.detector = cv2.QRCodeDetector()

#     # def decode(self, content: str) -> str:
#     #     if not isinstance(content, str):
#     #         raise TypeError("Image content must be a string.")

#     #     content = content.strip()

#     #     if not content:
#     #         raise ValueError("Image content cannot be empty.")

#     #     image_bytes = self._decode_base64(content)

#     #     image_array = np.frombuffer(
#     #         image_bytes,
#     #         dtype=np.uint8,
#     #     )

#     #     image = cv2.imdecode(
#     #         image_array,
#     #         cv2.IMREAD_COLOR,
#     #     )

#     #     if image is None:
#     #         raise ValueError(
#     #             "Invalid or unsupported image format."
#     #         )

#     #     try:
#     #         payload, points, _ = self.detector.detectAndDecode(image)
#     #     except cv2.error as exc:
#     #         raise ValueError(
#     #             "Unable to decode QR code from image."
#     #         ) from exc

#     #     if not payload:
#     #         raise ValueError(
#     #             "No readable QR code found in image."
#     #         )

#     #     return payload.strip()

#     def decode_image(self, content: str) -> np.ndarray:
#         """
#         Decode a Base64 image into an OpenCV image.
#         Shared by QR and OCR services.
#         """
#         image_bytes = self._decode_base64(content)

#         image_array = np.frombuffer(
#             image_bytes,
#             dtype=np.uint8,
#         )

#         image = cv2.imdecode(
#             image_array,
#             cv2.IMREAD_COLOR,
#         )

#         if image is None:
#             raise ValueError(
#                 "Invalid or unsupported image format."
#             )

#         return image

#     def decode(self, content: str) -> str:
#         """
#         Extract QR payload from a Base64 image.
#         """
#         image = self.decode_image(content)

#         try:
#             payload, points, _ = self.detector.detectAndDecode(image)
#         except cv2.error as exc:
#             raise ValueError(
#                 "Unable to decode QR code from image."
#             ) from exc

#         if not payload:
#             raise ValueError(
#                 "No readable QR code found in image."
#             )

#         return payload.strip()

#     def _decode_base64(self, content: str) -> bytes:
#         """
#         Extract and decode Base64 content.
#         """

#         if content.startswith("data:"):
#             match = re.fullmatch(
#                 r"data:image/[a-zA-Z0-9.+-]+;base64,(.*)",
#                 content,
#                 flags=re.DOTALL,
#             )

#             if not match:
#                 raise ValueError(
#                     "Invalid image data URL. "
#                     "Expected data:image/...;base64,..."
#                 )

#             content = match.group(1)

#         elif content.startswith(("http://", "https://", "file://")):
#             raise ValueError(
#                 "Image URL is not supported. "
#                 "Please provide a Base64-encoded image."
#             )

#         content = re.sub(r"\s+", "", content)

#         try:
#             image_bytes = base64.b64decode(
#                 content,
#                 validate=True,
#             )
#         except (binascii.Error, ValueError) as exc:
#             raise ValueError(
#                 "Invalid Base64 image content."
#             ) from exc

#         if not image_bytes:
#             raise ValueError("Decoded image is empty.")

#         if len(image_bytes) > self.MAX_IMAGE_SIZE:
#             raise ValueError(
#                 "Image size exceeds the 10 MB limit."
#             )

#         return image_bytes




import base64
import binascii
import re
from typing import Optional

import cv2
import numpy as np


class QRDecoder:
    """
    Decode QR payloads from Base64-encoded images.

    This module only extracts QR payloads.
    It does not determine whether a QR code is fraudulent.
    """

    MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB

    def __init__(self):
        self.detector = cv2.QRCodeDetector()

    def decode_image(self, content: str) -> np.ndarray:
        """
        Decode a Base64 image into an OpenCV image.
        Shared by QR and OCR services.
        """
        if not isinstance(content, str):
            raise TypeError("Image content must be a string.")

        content = content.strip()

        if not content:
            raise ValueError("Image content cannot be empty.")

        image_bytes = self._decode_base64(content)

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8,
        )

        image = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR,
        )

        if image is None:
            raise ValueError(
                "Invalid or unsupported image format."
            )

        return image

    def try_decode_image(
        self,
        image: np.ndarray,
    ) -> Optional[str]:
        """
        Try extracting a QR payload from an OpenCV image.

        Returns:
            QR payload if found.
            None if no readable QR code exists.

        Raises:
            ValueError if QR decoding encounters an OpenCV error.
        """
        if not isinstance(image, np.ndarray):
            raise TypeError("image must be a numpy.ndarray.")

        if image.size == 0:
            raise ValueError("image must not be empty.")

        try:
            payload, _, _ = self.detector.detectAndDecode(image)
        except cv2.error as exc:
            raise ValueError(
                "Unable to decode QR code from image."
            ) from exc

        if not payload:
            return None

        return payload.strip() or None

    def decode(self, content: str) -> str:
        """
        Extract QR payload from a Base64 image.

        Preserves the original behavior:
        raises ValueError if no readable QR code is found.
        """
        image = self.decode_image(content)
        payload = self.try_decode_image(image)

        if payload is None:
            raise ValueError(
                "No readable QR code found in image."
            )

        return payload

    def _decode_base64(self, content: str) -> bytes:
        """
        Extract and decode Base64 content.
        """
        if content.startswith("data:"):
            match = re.fullmatch(
                r"data:image/[a-zA-Z0-9.+-]+;base64,(.*)",
                content,
                flags=re.DOTALL,
            )

            if not match:
                raise ValueError(
                    "Invalid image data URL. "
                    "Expected data:image/...;base64,..."
                )

            content = match.group(1)

        elif content.startswith(
            ("http://", "https://", "file://")
        ):
            raise ValueError(
                "Image URL is not supported. "
                "Please provide a Base64-encoded image."
            )

        content = re.sub(r"\s+", "", content)

        try:
            image_bytes = base64.b64decode(
                content,
                validate=True,
            )
        except (binascii.Error, ValueError) as exc:
            raise ValueError(
                "Invalid Base64 image content."
            ) from exc

        if not image_bytes:
            raise ValueError("Decoded image is empty.")

        if len(image_bytes) > self.MAX_IMAGE_SIZE:
            raise ValueError(
                "Image size exceeds the 10 MB limit."
            )

        return image_bytes

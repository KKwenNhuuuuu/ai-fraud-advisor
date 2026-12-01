
import base64
import cv2
import numpy as np

from backend.services.qr_decoder import QRDecoder


def main():
    payload = (
        "00020101021238570010A000000727"
        "0127000697042201131234567890123"
        "520453037045802VN6304ABCD"
    )

    encoder = cv2.QRCodeEncoder_create()
    qr_image = encoder.encode(payload)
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

    decoder = QRDecoder()

    no_qr_image = np.zeros(
        (300, 300, 3),
        dtype=np.uint8,
    )
    _, no_qr_buffer = cv2.imencode(".png", no_qr_image)

    no_qr_base64 = base64.b64encode(
        no_qr_buffer.tobytes()
    ).decode("utf-8")

    tests = [
        ("Base64 QR", lambda: decoder.decode(image_base64), payload),
        (
            "Data URL QR",
            lambda: decoder.decode(
                "data:image/png;base64," + image_base64
            ),
            payload,
        ),
    ]

    failed = 0

    for name, function, expected in tests:
        try:
            assert function() == expected
            print(f"PASS: {name}")
        except Exception as exc:
            failed += 1
            print(f"FAIL: {name} - {exc}")

    rejection_tests = [
        ("No QR", no_qr_base64),
        ("Invalid Base64", "not-valid-base64!!!"),
        ("Empty input", ""),
        ("Image URL", "https://example.com/image.png"),
    ]

    for name, content in rejection_tests:
        try:
            decoder.decode(content)
            failed += 1
            print(f"FAIL: {name} - Expected ValueError")
        except ValueError:
            print(f"PASS: {name} - Correctly rejected")
        except Exception as exc:
            failed += 1
            print(f"FAIL: {name} - Unexpected error: {exc}")

    print(f"\nTotal failed: {failed}/{len(tests) + len(rejection_tests)}")


if __name__ == "__main__":
    main()

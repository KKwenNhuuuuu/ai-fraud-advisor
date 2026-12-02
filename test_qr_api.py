
# import base64
# import json
# import urllib.request
# import urllib.error

# from pathlib import Path


# API_URL = "http://127.0.0.1:8000/api/analyze"
# IMAGE_DIR = Path("image")


# def analyze_image(image_path: Path):
#     print("\n" + "=" * 60)
#     print(f"Testing: {image_path.name}")
#     print("=" * 60)

#     image_bytes = image_path.read_bytes()

#     image_base64 = base64.b64encode(
#         image_bytes
#     ).decode("utf-8")

#     request_data = {
#         "input_type": "image",
#         "content": f"data:image/jpeg;base64,{image_base64}",
#     }

#     body = json.dumps(request_data).encode("utf-8")

#     request = urllib.request.Request(
#         API_URL,
#         data=body,
#         headers={"Content-Type": "application/json"},
#         method="POST",
#     )

#     try:
#         with urllib.request.urlopen(request, timeout=60) as response:
#             result = json.loads(
#                 response.read().decode("utf-8")
#             )

#             print("HTTP Status:", response.status)
#             print("Risk Level:", result.get("riskLevel"))
#             print("Fraud Type:", result.get("fraudType"))
#             print("Identity Theft Risk:", result.get("identityTheftRisk"))

#             print("\nReasons:")
#             for reason in result.get("reasons", []):
#                 print("-", reason)

#             print("\nAction Steps:")
#             for step in result.get("actionSteps", []):
#                 print("-", step)

#             print("\nExplanation:")
#             print(result.get("explanation"))

#     except urllib.error.HTTPError as exc:
#         print("HTTP Error:", exc.code)
#         print(exc.read().decode("utf-8"))

#     except Exception as exc:
#         print("Request failed:", repr(exc))


# def main():
#     image_files = sorted(
#         IMAGE_DIR.glob("qr_*.jpg"),
#         key=lambda path: int(path.stem.split("_")[1]),
#     )

#     if not image_files:
#         print("No QR images found in image/ folder.")
#         return

#     print(f"Found {len(image_files)} image(s).")

#     for image_path in image_files:
#         analyze_image(image_path)


# if __name__ == "__main__":
#     main()


import base64
import json
import urllib.request
import urllib.error

from pathlib import Path


API_URL = "http://127.0.0.1:8000/api/analyze"
IMAGE_DIR = Path("image")
OCR_TEST_IMAGE = Path("ocr_test.png")


def analyze_image(image_path: Path):
    print("\n" + "=" * 60)
    print(f"Testing: {image_path}")
    print("=" * 60)

    image_bytes = image_path.read_bytes()
    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    suffix = image_path.suffix.lower()
    mime_type = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
    }.get(suffix, "application/octet-stream")

    request_data = {
        "input_type": "image",
        "content": f"data:{mime_type};base64,{image_base64}",
    }

    body = json.dumps(request_data).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

            print("HTTP Status:", response.status)
            print("Risk Level:", result.get("riskLevel"))
            print("Fraud Type:", result.get("fraudType"))
            print("Identity Theft Risk:", result.get("identityTheftRisk"))

            print("\nReasons:")
            for reason in result.get("reasons", []):
                print("-", reason)

            print("\nAction Steps:")
            for step in result.get("actionSteps", []):
                print("-", step)

            print("\nExplanation:")
            print(result.get("explanation"))

    except urllib.error.HTTPError as exc:
        print("HTTP Error:", exc.code)
        print(exc.read().decode("utf-8"))

    except Exception as exc:
        print("Request failed:", repr(exc))


def main():
    image_files = sorted(
        IMAGE_DIR.glob("qr_*.jpg"),
        key=lambda path: int(path.stem.split("_")[1]),
    )

    if OCR_TEST_IMAGE.exists():
        image_files.append(OCR_TEST_IMAGE)

    if not image_files:
        print("No test images found.")
        return

    print(f"Found {len(image_files)} image(s).")

    for image_path in image_files:
        analyze_image(image_path)


if __name__ == "__main__":
    main()

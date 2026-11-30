import sys
import subprocess
import importlib
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent


def print_result(name, success, detail=""):
    status = "PASS" if success else "FAIL"
    print(f"[{status}] {name}")

    if detail:
        print(f"       {detail}")


def main():
    print("=" * 55)
    print("MOMO50M BACKEND - SELF CHECK")
    print("=" * 55)

    failed = False

    # 1. Python version
    version_ok = sys.version_info >= (3, 10)
    print_result(
        "Python version",
        version_ok,
        sys.version.split()[0]
    )
    failed |= not version_ok

    # 2. Required package imports
    packages = [
        "fastapi",
        "uvicorn",
        "requests",
        "pydantic",
        "dotenv",
        "google.genai",
        "pytest",
    ]

    for package in packages:
        try:
            importlib.import_module(package)
            print_result(f"Package: {package}", True)
        except Exception as exc:
            print_result(f"Package: {package}", False, str(exc))
            failed = True

    # 3. Backend imports
    try:
        importlib.import_module("backend.main")
        print_result("Backend application import", True)
    except Exception as exc:
        print_result("Backend application import", False, str(exc))
        failed = True

    # 4. Environment configuration
    try:
        from backend.config import settings

        api_key_configured = bool(
            getattr(settings, "GEMINI_API_KEY", "")
        )

        if api_key_configured:
            print_result("Gemini API key", True, "Configured (value hidden)")
        else:
            print_result(
                "Gemini API key",
                True,
                "WARNING: Not configured; Gemini explanations may be unavailable"
            )
    except Exception as exc:
        print_result("Environment configuration", False, str(exc))
        failed = True

    # 5. Run automated tests
    print("\n" + "=" * 55)
    print("RUNNING BACKEND TESTS")
    print("=" * 55)

    test_result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "backend/tests",
            "-q",
        ],
        cwd=ROOT_DIR,
    )

    tests_ok = test_result.returncode == 0
    print_result("Backend automated tests", tests_ok)
    failed |= not tests_ok

    # Final result
    print("\n" + "=" * 55)

    if failed:
        print("SELF CHECK FAILED")
        print("Please review the failed checks above.")
        return 1

    print("SELF CHECK PASSED")
    print("Backend environment and automated tests are ready.")
    print("=" * 55)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
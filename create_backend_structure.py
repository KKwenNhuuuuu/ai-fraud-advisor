
from pathlib import Path

# ==================================================
# MOMO50 - CREATE NEW PROJECT STRUCTURE
# ==================================================

ROOT = Path(__file__).resolve().parent

# Folders and files to create
structure = {
    "backend": {
        "api": {
            "routes": [
                "__init__.py",
                "analyze.py",
                "health.py",
            ],
            "files": [
                "__init__.py",
            ],
        },

        "schemas": [
            "__init__.py",
            "request.py",
            "response.py",
            "common.py",
        ],

        "detection": [
            "__init__.py",
            "base.py",
            "text_detector.py",
            "url_detector.py",
            "identity_detector.py",
            "qr_detector.py",
        ],

        "services": [
            "__init__.py",
            "analysis_service.py",
            "risk_engine.py",
            "gemini_service.py",
        ],

        "models": {
            "text_classifier": [
                ".gitkeep",
            ],
            "url_classifier": [
                ".gitkeep",
            ],
        },

        "utils": [
            "__init__.py",
            "text_preprocessing.py",
            "url_features.py",
            "vietqr_parser.py",
        ],

        "config": [
            "__init__.py",
            "settings.py",
        ],

        "tests": [
            "__init__.py",
            "test_api.py",
            "test_detection.py",
            "test_risk_engine.py",
        ],
    },

    "ai_training": {
        "datasets": {
            "raw": [
                ".gitkeep",
            ],
            "processed": [
                ".gitkeep",
            ],
        },

        "notebooks": [
            ".gitkeep",
        ],

        "scripts": [
            "train_url.py",
            "evaluate_models.py",
        ],
    },
}


# ==================================================
# CREATE STRUCTURE
# ==================================================

created_folders = []
created_files = []
existing_items = []


def create_structure(base_path, items):

    for name, content in items.items():

        current_path = base_path / name

        if isinstance(content, dict):

            if not current_path.exists():
                current_path.mkdir(parents=True)
                created_folders.append(current_path)

            create_structure(current_path, content)

        elif isinstance(content, list):

            if not current_path.exists():
                current_path.mkdir(parents=True)
                created_folders.append(current_path)

            for filename in content:

                file_path = current_path / filename

                if file_path.exists():
                    existing_items.append(file_path)
                    continue

                file_path.touch()
                created_files.append(file_path)


# ==================================================
# RUN
# ==================================================

create_structure(ROOT, structure)


# ==================================================
# REPORT
# ==================================================

print("\n" + "=" * 60)
print("MOMO50 PROJECT STRUCTURE CREATED")
print("=" * 60)

print(f"\nFolders created: {len(created_folders)}")
print(f"Files created:   {len(created_files)}")
print(f"Already existed: {len(existing_items)}")

print("\n--- NEW FOLDERS ---")
for item in created_folders:
    print(f"[DIR]  {item.relative_to(ROOT)}")

print("\n--- NEW FILES ---")
for item in created_files:
    print(f"[FILE] {item.relative_to(ROOT)}")

if existing_items:
    print("\n--- SKIPPED (ALREADY EXISTED) ---")
    for item in existing_items:
        print(f"[SKIP] {item.relative_to(ROOT)}")

print("\nDone!")



import re
import unicodedata


def normalize_vietnamese_text(text: str) -> str:
    """
    Normalize Vietnamese text for rule-based matching.

    - Convert to lowercase.
    - Remove Vietnamese diacritics.
    - Normalize whitespace.
    - Preserve original text outside this function.
    """

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    text = text.lower().strip()

    # Normalize Unicode characters.
    text = unicodedata.normalize("NFD", text)

    # Remove combining diacritical marks.
    # Remove combining diacritical marks.
    text = "".join(
        char
        for char in text
        if unicodedata.category(char) != "Mn"
    )

    # Normalize Vietnamese đ/Đ to d.
    # text = text.replace("đ", "d")
    # Handle Vietnamese đ/Đ.
    text = text.replace("đ", "d")

    # Normalize whitespace.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def remove_extra_punctuation(text: str) -> str:
    """
    Remove repeated punctuation and normalize spaces.
    """

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    text = re.sub(r"([!?.,]){2,}", r"\1", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()

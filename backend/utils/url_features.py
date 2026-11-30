
import ipaddress
import re
from typing import Any, Dict
from urllib.parse import urlsplit


def normalize_url(url: str) -> str:
    """
    Normalize URL for feature extraction.

    Does not access the URL or make network requests.
    """
    if not isinstance(url, str):
        raise TypeError("URL must be a string.")

    url = url.strip()

    if not url:
        return ""

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url

    return url


def extract_url_features(url: str) -> Dict[str, Any]:
    """
    Extract structural features from a URL.

    These features can later be used by a LightGBM classifier.
    No network requests are performed.
    """
    normalized = normalize_url(url)

    if not normalized:
        raise ValueError("URL cannot be empty.")

    try:
        parsed = urlsplit(normalized)
        hostname = parsed.hostname or ""
        path = parsed.path or ""
        query = parsed.query or ""
        port = parsed.port
    except ValueError:
        raise ValueError("Malformed URL.")

    hostname = hostname.lower()

    try:
        ipaddress.ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    labels = [part for part in hostname.split(".") if part]

    features = {
        "url_length": len(normalized),
        "hostname_length": len(hostname),
        "path_length": len(path),
        "query_length": len(query),

        "num_dots": normalized.count("."),
        "num_hyphens": normalized.count("-"),
        "num_underscores": normalized.count("_"),
        "num_slashes": normalized.count("/"),
        "num_question_marks": normalized.count("?"),
        "num_equal_signs": normalized.count("="),
        "num_at_symbols": normalized.count("@"),

        "num_subdomains": (
            0 if has_ip else max(len(labels) - 2, 0)
        ),

        "has_https": int(parsed.scheme.lower() == "https"),
        "has_http": int(parsed.scheme.lower() == "http"),
        "has_ip_address": has_ip,
        "has_port": int(port is not None),
        "has_at_symbol": int("@" in normalized),
        "has_fragment": int(bool(parsed.fragment)),
        "has_query": int(bool(parsed.query)),

        "has_encoded_characters": int(
            bool(re.search(r"%[0-9a-fA-F]{2}", normalized))
        ),

        "has_suspicious_keywords": int(
            bool(
                re.search(
                    r"login|verify|update|secure|account|"
                    r"banking|confirm|password|signin",
                    normalized,
                    re.IGNORECASE,
                )
            )
        ),
    }

    return features

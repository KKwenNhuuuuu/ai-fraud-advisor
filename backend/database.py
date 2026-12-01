import re
import json
import sqlite3
import logging
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

logger = logging.getLogger(__name__)

# Path to SQLite database file inside backend/
DB_DIR = Path(__file__).resolve().parent
DB_FILE = DB_DIR / "antifraud_community.db"


@contextmanager
def get_db_connection() -> Iterator[sqlite3.Connection]:
    """Open a transactional SQLite connection and always close it."""
    conn = sqlite3.connect(str(DB_FILE), timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def anonymize_content(text: str) -> str:
    """
    Anonymizes sensitive personal data from text before storing in community database.
    Redacts:
    - National Citizen IDs (CCCD/CMND: 9 or 12 digits)
    - Vietnamese Phone numbers (10 digits starting with 03, 05, 07, 08, 09, or +84)
    - Bank OTP codes (4-8 digits associated with verification keywords)
    - Sensitive bank account numbers (long digit sequences)
    """
    if not text:
        return ""

    anonymized = text
    anonymized = re.sub(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        "[ĐÃ_ẨN_EMAIL]",
        anonymized,
        flags=re.IGNORECASE,
    )

    # Redact national IDs before phone numbers to avoid partial matches.
    anonymized = re.sub(
        r"(?<!\d)(?:\d[\s.-]?){11}\d(?!\d)",
        "[ĐÃ_ẨN_CCCD]",
        anonymized,
    )
    anonymized = re.sub(
        r"(?<!\d)(?:\d[\s.-]?){8}\d(?!\d)",
        "[ĐÃ_ẨN_CMND]",
        anonymized,
    )

    # Match Vietnamese mobile numbers with optional common separators.
    anonymized = re.sub(
        r"(?<!\d)(?:\+84[\s.-]?(?:3[2-9]|5[6-9]|7[0-9]|8[1-9]|9[0-9])|0(?:3[2-9]|5[6-9]|7[0-9]|8[1-9]|9[0-9]))(?:[\s.-]?\d){7}(?!\d)",
        "[ĐÃ_ẨN_SỐ_ĐIỆN_THOẠI]",
        anonymized,
    )

    # Redact OTP tokens following keywords like "mã OTP là 123456", "OTP: 9876"
    anonymized = re.sub(
        r"(?i)(?:otp|mã xác thực|mã bảo mật|code)(?:\s+là)?[:\s]+([0-9]{4,8})\b",
        r"OTP: [ĐÃ_ẨN_MÃ_OTP]",
        anonymized,
    )

    # Redact long bank account numbers (10 to 16 consecutive digits)
    anonymized = re.sub(
        r"(?i)(?:stk|số tài khoản|tài khoản)[:\s]+([0-9]{8,18})\b",
        r"STK: [ĐÃ_ẨN_SỐ_TÀI_KHOẢN]",
        anonymized,
    )

    # Do not persist screenshot payloads in the community database.
    if "data:image" in anonymized.lower() or "base64," in anonymized.lower():
        anonymized = "[ẢNH_ĐÍNH_KÈM_ĐÃ_LƯỢC_BỎ]"

    return anonymized


def _anonymize_metadata(value: Any) -> Any:
    """Redact sensitive values even when they occur in nested metadata."""
    if isinstance(value, str):
        return anonymize_content(value)
    if isinstance(value, list):
        return [_anonymize_metadata(item) for item in value]
    if isinstance(value, dict):
        return {
            anonymize_content(key) if isinstance(key, str) else key: _anonymize_metadata(item)
            for key, item in value.items()
        }
    return value


def init_db():
    """
    Initializes SQLite tables for community fraud knowledge base and user reports.
    Designed for future extensibility (Crawler bots, Vector DB / RAG, News Tab).
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            # 1. Bảng knowledge_base: Lưu trữ các mẫu lừa đảo cộng đồng & dữ liệu train AI
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS knowledge_base (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    input_type TEXT NOT NULL DEFAULT 'text',
                    risk_level TEXT NOT NULL,
                    identity_theft_risk INTEGER NOT NULL DEFAULT 0,
                    source TEXT NOT NULL DEFAULT 'COMMUNITY_SCAN',
                    metadata_json TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )

            # 2. Bảng user_reports: Lưu các ca nghi vấn do người dùng gửi báo cáo lên
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS user_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    content TEXT NOT NULL,
                    input_type TEXT NOT NULL DEFAULT 'text',
                    risk_level TEXT,
                    identity_theft_risk INTEGER DEFAULT 0,
                    reporter_note TEXT,
                    source TEXT NOT NULL DEFAULT 'USER_REPORT',
                    metadata_json TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )

            # Tạo chỉ mục (Index) hỗ trợ truy vấn nhanh
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_kb_source ON knowledge_base (source)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_kb_risk ON knowledge_base (risk_level)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_kb_created ON knowledge_base (created_at DESC)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_ur_created ON user_reports (created_at DESC)"
            )

            logger.info("[Database] SQLite initialized successfully at %s", DB_FILE)
    except Exception:
        logger.exception("[Database] Failed to initialize SQLite database at %s", DB_FILE)
        raise


def save_knowledge_item(
    title: str,
    content: str,
    input_type: str,
    risk_level: str,
    identity_theft_risk: bool,
    source: str = "COMMUNITY_SCAN",
    metadata: Optional[Dict[str, Any]] = None,
) -> Optional[int]:
    """
    Inserts a newly verified or high-risk scam sample into knowledge_base.
    Automatically applies anonymization to protect personal user data.
    """
    try:
        clean_content = (
            "[ẢNH_ĐÍNH_KÈM_ĐÃ_LƯỢC_BỎ]"
            if input_type == "image"
            else anonymize_content(content)
        )
        clean_title = anonymize_content(title) if title else "Mẫu cảnh báo lừa đảo cộng đồng"
        now_iso = datetime.now().isoformat()
        clean_metadata = _anonymize_metadata(metadata) if metadata else None
        metadata_str = json.dumps(clean_metadata, ensure_ascii=False) if clean_metadata else None

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO knowledge_base (
                    title, content, input_type, risk_level, identity_theft_risk, source, metadata_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_title,
                    clean_content,
                    input_type,
                    risk_level.upper(),
                    1 if identity_theft_risk else 0,
                    source,
                    metadata_str,
                    now_iso,
                ),
            )
            item_id = cursor.lastrowid
            logger.info("[Database] Stored knowledge_base item #%s from source '%s'", item_id, source)
            return item_id
    except Exception:
        logger.exception("[Database] Error saving knowledge_base item")
        raise


def save_user_report(
    content: str,
    input_type: str = "text",
    title: Optional[str] = None,
    risk_level: Optional[str] = None,
    identity_theft_risk: bool = False,
    reporter_note: Optional[str] = None,
    source: str = "USER_REPORT",
    metadata: Optional[Dict[str, Any]] = None,
) -> Optional[int]:
    """
    Saves an end-user submitted fraud report into user_reports table.
    Ensures that content is anonymized to comply with privacy regulations.
    """
    try:
        clean_content = (
            "[ẢNH_ĐÍNH_KÈM_ĐÃ_LƯỢC_BỎ]"
            if input_type == "image"
            else anonymize_content(content)
        )
        clean_title = anonymize_content(title) if title else "Báo cáo nghi vấn từ người dùng"
        clean_note = anonymize_content(reporter_note) if reporter_note else None
        now_iso = datetime.now().isoformat()
        clean_metadata = _anonymize_metadata(metadata) if metadata else None
        metadata_str = json.dumps(clean_metadata, ensure_ascii=False) if clean_metadata else None

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO user_reports (
                    title, content, input_type, risk_level, identity_theft_risk,
                    reporter_note, source, metadata_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_title,
                    clean_content,
                    input_type,
                    risk_level.upper() if risk_level else "UNKNOWN",
                    1 if identity_theft_risk else 0,
                    clean_note,
                    source,
                    metadata_str,
                    now_iso,
                ),
            )
            report_id = cursor.lastrowid
            logger.info("[Database] Saved user_report #%s", report_id)
            return report_id
    except Exception:
        logger.exception("[Database] Error saving user report")
        raise


def get_knowledge_items(
    limit: int = 50,
    offset: int = 0,
    source: Optional[str] = None,
    risk_level: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Retrieves list of knowledge items for News/Community Feed or Vector RAG."""
    items = []
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM knowledge_base"
            params: List[Any] = []
            conditions = []

            if source:
                conditions.append("source = ?")
                params.append(source)
            if risk_level:
                conditions.append("risk_level = ?")
                params.append(risk_level.upper())

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY id DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor.execute(query, params)
            rows = cursor.fetchall()

            for row in rows:
                meta = None
                if row["metadata_json"]:
                    try:
                        meta = json.loads(row["metadata_json"])
                    except json.JSONDecodeError:
                        logger.warning(
                            "[Database] Invalid metadata JSON for knowledge item #%s",
                            row["id"],
                        )

                items.append(
                    {
                        "id": row["id"],
                        "title": row["title"],
                        "content": row["content"],
                        "input_type": row["input_type"],
                        "risk_level": row["risk_level"],
                        "identity_theft_risk": bool(row["identity_theft_risk"]),
                        "source": row["source"],
                        "metadata": meta,
                        "created_at": row["created_at"],
                    }
                )
    except Exception:
        logger.exception("[Database] Error reading knowledge items")
        raise
    return items


def get_user_reports(limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """Retrieves submitted user reports for AI evaluation or moderation."""
    reports = []
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM user_reports ORDER BY id DESC LIMIT ? OFFSET ?",
                (limit, offset),
            )
            rows = cursor.fetchall()
            for row in rows:
                meta = None
                if row["metadata_json"]:
                    try:
                        meta = json.loads(row["metadata_json"])
                    except json.JSONDecodeError:
                        logger.warning(
                            "[Database] Invalid metadata JSON for user report #%s",
                            row["id"],
                        )

                reports.append(
                    {
                        "id": row["id"],
                        "title": row["title"],
                        "content": row["content"],
                        "input_type": row["input_type"],
                        "risk_level": row["risk_level"],
                        "identity_theft_risk": bool(row["identity_theft_risk"]),
                        "reporter_note": row["reporter_note"],
                        "source": row["source"],
                        "metadata": meta,
                        "created_at": row["created_at"],
                    }
                )
    except Exception:
        logger.exception("[Database] Error reading user reports")
        raise
    return reports

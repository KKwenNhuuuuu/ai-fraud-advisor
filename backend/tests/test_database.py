import json
import sqlite3

import pytest

from backend import database
from backend.api.routes import analyze as analyze_route
from backend.api.routes import knowledge as knowledge_route
from backend.schemas.request import AnalyzeRequest
from backend.schemas.response import AnalyzeResponse


def test_anonymize_content_redacts_vietnamese_personal_data():
    content = "CCCD 079123456789, CMND 123456789, gọi 0912345678 hoặc +84987654321."

    anonymized = database.anonymize_content(content)

    assert "079123456789" not in anonymized
    assert "123456789" not in anonymized
    assert "0912345678" not in anonymized
    assert "84987654321" not in anonymized


def test_saved_knowledge_and_report_anonymize_metadata_and_notes(tmp_path, monkeypatch):
    database_path = tmp_path / "community.sqlite3"
    monkeypatch.setattr(database, "DB_FILE", database_path)
    database.init_db()

    knowledge_id = database.save_knowledge_item(
        title="Cảnh báo số 0912345678",
        content="CCCD 079123456789, mã OTP: 123456",
        input_type="text",
        risk_level="CRITICAL",
        identity_theft_risk=True,
        metadata={"reasons": ["Liên hệ 0912345678, OTP: 123456"]},
    )
    report_id = database.save_user_report(
        content="Số điện thoại 0912345678",
        reporter_note="CCCD: 079123456789",
    )

    assert knowledge_id is not None
    assert report_id is not None

    with sqlite3.connect(database_path) as connection:
        knowledge = connection.execute(
            "SELECT title, content, metadata_json FROM knowledge_base WHERE id = ?",
            (knowledge_id,),
        ).fetchone()
        report = connection.execute(
            "SELECT content, reporter_note FROM user_reports WHERE id = ?",
            (report_id,),
        ).fetchone()

    assert "0912345678" not in knowledge[0]
    assert "079123456789" not in knowledge[1]
    assert "123456" not in knowledge[1]
    assert "0912345678" not in json.loads(knowledge[2])["reasons"][0]
    assert "0912345678" not in report[0]
    assert "079123456789" not in report[1]


def test_database_read_errors_are_not_reported_as_empty_results(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_FILE", tmp_path / "missing.sqlite3")

    with pytest.raises(sqlite3.OperationalError):
        database.get_knowledge_items()


def test_image_reports_do_not_persist_the_image_payload(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_FILE", tmp_path / "community.sqlite3")
    database.init_db()

    report_id = database.save_user_report(
        content="private image bytes",
        input_type="image",
    )

    with sqlite3.connect(database.DB_FILE) as connection:
        content = connection.execute(
            "SELECT content FROM user_reports WHERE id = ?",
            (report_id,),
        ).fetchone()[0]

    assert content == "[ẢNH_ĐÍNH_KÈM_ĐÃ_LƯỢC_BỎ]"


@pytest.mark.parametrize("risk_level", ["HIGH", "CRITICAL"])
def test_high_risk_analysis_is_saved_to_community_knowledge(
    risk_level, tmp_path, monkeypatch
):
    monkeypatch.setattr(database, "DB_FILE", tmp_path / "community.sqlite3")
    database.init_db()
    result = AnalyzeResponse(
        riskLevel=risk_level,
        fraudType="SMS_PHISHING",
        identityTheftRisk=False,
        reasons=["Tin nhắn có liên kết đáng ngờ."],
    )
    monkeypatch.setattr(
        analyze_route.analysis_service,
        "analyze",
        lambda **_: result,
    )

    analyze_route.analyze_fraud(
        AnalyzeRequest(
            input_type="text",
            content="Tin nhắn từ 0912345678 có liên kết đáng ngờ.",
        )
    )

    items = database.get_knowledge_items()
    assert len(items) == 1
    assert items[0]["source"] == "COMMUNITY_SCAN"
    assert "0912345678" not in items[0]["content"]


def test_lower_risk_analysis_is_not_added_to_community_knowledge(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(database, "DB_FILE", tmp_path / "community.sqlite3")
    database.init_db()
    result = AnalyzeResponse(
        riskLevel="MEDIUM",
        fraudType="QR_SCAM",
        identityTheftRisk=False,
    )
    monkeypatch.setattr(
        analyze_route.analysis_service,
        "analyze",
        lambda **_: result,
    )

    analyze_route.analyze_fraud(
        AnalyzeRequest(input_type="text", content="Kiểm tra nội dung này.")
    )

    assert database.get_knowledge_items() == []


def test_report_endpoint_persists_anonymized_user_report(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_FILE", tmp_path / "community.sqlite3")
    database.init_db()

    response = knowledge_route.submit_report(
        knowledge_route.UserReportRequest(
            content="Gọi số 0912345678 để nhận OTP.",
            reporter_note="CCCD 079123456789",
        )
    )

    report = database.get_user_reports()[0]
    assert response["success"] is True
    assert report["source"] == "USER_REPORT"
    assert "0912345678" not in report["content"]
    assert "079123456789" not in report["reporter_note"]
    assert database.get_knowledge_items() == []

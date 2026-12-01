import logging
from typing import Any, Dict, Literal, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.database import (
    save_user_report,
    get_knowledge_items,
)

logger = logging.getLogger(__name__)

router = APIRouter()


class UserReportRequest(BaseModel):
    content: str = Field(..., description="Nội dung tin nhắn, liên kết hoặc thông tin nghi vấn lừa đảo.")
    input_type: Literal["text", "url", "qr", "image"] = Field(
        "text", description="Loại dữ liệu: text, url, qr, image"
    )
    title: Optional[str] = Field(None, description="Tiêu đề hoặc tên thủ đoạn lừa đảo")
    risk_level: Optional[str] = Field(None, description="Mức độ rủi ro người dùng hoặc hệ thống đánh giá")
    identity_theft_risk: bool = Field(False, description="Có nguy cơ thu thập CCCD/khuôn mặt/OTP không")
    reporter_note: Optional[str] = Field(None, description="Ghi chú hoặc lời kể chi tiết từ người báo cáo")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Thông tin siêu dữ liệu mở rộng")


@router.post("/api/report", status_code=status.HTTP_201_CREATED)
def submit_report(payload: UserReportRequest):
    """
    Endpoint cho phép người dùng đóng góp báo cáo lừa đảo lên CSDL cộng đồng.
    Dữ liệu được tự động vô danh hóa để bảo mật thông tin cá nhân.
    """
    clean_content = payload.content.strip()
    if not clean_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nội dung báo cáo không được để trống.",
        )

    try:
        report_id = save_user_report(
            content=clean_content,
            input_type=payload.input_type,
            title=payload.title,
            risk_level=payload.risk_level,
            identity_theft_risk=payload.identity_theft_risk,
            reporter_note=payload.reporter_note,
            source="USER_REPORT",
            metadata=payload.metadata,
        )

        if not report_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Không thể lưu báo cáo vào hệ thống.",
            )

        return {
            "success": True,
            "message": "Cảm ơn bạn đã gửi báo cáo đóng góp cho cơ sở tri thức cộng đồng!",
            "report_id": report_id,
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error processing user report: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi tiếp nhận báo cáo.",
        )


@router.get("/api/knowledge")
def get_community_knowledge(
    limit: int = Query(20, ge=1, le=100, description="Số lượng mục cần lấy"),
    offset: int = Query(0, ge=0, description="Vị trí bắt đầu"),
    source: Optional[str] = Query(None, description="Lọc theo nguồn: COMMUNITY_SCAN, USER_REPORT, CRAWLER"),
    risk_level: Optional[str] = Query(None, description="Lọc theo mức độ rủi ro: LOW, MEDIUM, HIGH, CRITICAL"),
):
    """
    Endpoint trả về danh sách các mẫu lừa đảo đã lưu trong Knowledge Base.
    Sẵn sàng phục vụ cho Tab Tin tức cảnh báo hoặc truy vấn Vector DB / RAG.
    """
    try:
        items = get_knowledge_items(
            limit=limit,
            offset=offset,
            source=source,
            risk_level=risk_level,
        )
        return {
            "success": True,
            "count": len(items),
            "limit": limit,
            "offset": offset,
            "data": items,
        }
    except Exception as exc:
        logger.exception("Error retrieving knowledge items: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Không thể tải dữ liệu tri thức cộng đồng.",
        )

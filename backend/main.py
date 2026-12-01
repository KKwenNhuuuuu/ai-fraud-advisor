# import os
# import json
# import re
# from typing import List, Literal, Optional
# from fastapi import FastAPI, HTTPException, status
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field
# import requests
# from dotenv import load_dotenv

# # Load environment configuration
# load_dotenv()

# OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
# MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5")

# app = FastAPI(
#     title="ShieldVn Anti-Fraud Advisor API",
#     description="AI-powered fraud detection & identity theft advisory backend for mobile banking protection.",
#     version="1.0.0",
# )

# # Enable CORS for all origins so mobile devices on LAN can connect smoothly
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # ---------------------------------------------------------
# # Pydantic Schemas
# # ---------------------------------------------------------

# class AnalyzeRequest(BaseModel):
#     input_type: Literal["text", "image", "url"] = Field(
#         ...,
#         description="Type of input content: text (SMS, chat), image (Base64 screenshot), or url."
#     )
#     content: str = Field(
#         ...,
#         description="Text content, URL string, or Base64 encoded screenshot image."
#     )

# class AnalyzeResponse(BaseModel):
#     riskLevel: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = Field(
#         ...,
#         description="Overall threat risk level."
#     )
#     fraudType: Literal["IDENTITY_THEFT", "SMS_PHISHING", "QR_SCAM", "OTHER"] = Field(
#         ...,
#         description="Categorized fraud or scam typology."
#     )
#     identityTheftRisk: bool = Field(
#         ...,
#         description="True if request attempts to harvest National ID (CCCD), facial biometrics, or bank OTPs for unauthorized loans/account takeovers."
#     )
#     reasons: List[str] = Field(
#         ...,
#         description="List of suspicious factors and red flags detected."
#     )
#     actionSteps: List[str] = Field(
#         ...,
#         description="List of recommended actionable steps for the user."
#     )

# # ---------------------------------------------------------
# # Heuristic Fallback Engine
# # ---------------------------------------------------------

# def heuristic_fallback_analyze(content: str, input_type: str) -> AnalyzeResponse:
#     """
#     Robust fallback analyzer when LLM is offline or returns invalid JSON.
#     Uses pattern matching specifically calibrated for Vietnamese cybersecurity threats.
#     """
#     text = content.lower()

#     # 1. Identity Theft / Unauthorized Loan Risk Check
#     id_theft_keywords = [
#         "cccd", "cmnd", "căn cước", "chứng minh nhân dân", "selfie",
#         "khuôn mặt", "ảnh mặt", "ảnh chân dung", "otp", "mã xác thực",
#         "vay tiền", "khoản vay", "giải ngân", "hạn mức", "đăng ký vay",
#         "tín dụng", "face id", "mở tài khoản", "vneid"
#     ]
#     is_id_theft = any(k in text for k in id_theft_keywords)

#     if is_id_theft:
#         return AnalyzeResponse(
#             riskLevel="CRITICAL",
#             fraudType="IDENTITY_THEFT",
#             identityTheftRisk=True,
#             reasons=[
#                 "Phát hiện yêu cầu cung cấp hình ảnh CCCD/CMND 2 mặt, ảnh khuôn mặt hoặc mã xác thực OTP.",
#                 "Dấu hiệu thu thập danh tính sinh trắc học để mở tài khoản ma hoặc đăng ký khoản vay trực tuyến trái phép đứng tên bạn.",
#                 "Sử dụng áp lực tâm lý giả danh ngân hàng/cơ quan công quyền để yêu cầu cung cấp dữ liệu định danh gấp."
#             ],
#             actionSteps=[
#                 "TUYỆT ĐỐI KHÔNG gửi ảnh CCCD, ảnh selfie nhận diện khuôn mặt hoặc mã OTP cho bất kỳ ai.",
#                 "Liên hệ ngay hotline ngân hàng để khóa tính năng kích hoạt thẻ tín dụng và vay trực tuyến.",
#                 "Bật cảnh báo kiểm tra tín dụng cá nhân trên hệ thống CIC và bảo vệ tài khoản VNeID.",
#                 "Chặn ngay số điện thoại, tin nhắn hoặc liên hệ Cơ quan Công an nếu đã trót cung cấp thông tin."
#             ]
#         )

#     # 2. QR Scam Check
#     if input_type == "url" and ("qr" in text or "scan" in text):
#         return AnalyzeResponse(
#             riskLevel="MEDIUM",
#             fraudType="QR_SCAM",
#             identityTheftRisk=False,
#             reasons=[
#                 "Mã QR dẫn tới trang thanh toán hoặc liên kết bên ngoài chưa được kiểm chứng danh tính.",
#                 "Nguy cơ bị điều hướng sang trang giả mạo giao diện ngân hàng để thu thập thông tin đăng nhập."
#             ],
#             actionSteps=[
#                 "Xác minh danh tính người nhận tiền trước khi xác nhận chuyển khoản.",
#                 "Không quét các mã QR lạ dán đè tại nơi công cộng hoặc được gửi từ người không quen biết.",
#                 "Kiểm tra kỹ tên miền trong thanh địa chỉ trình duyệt sau khi quét."
#             ]
#         )

#     # 3. Phishing / Malicious Link Check
#     phishing_keywords = [
#         "http://", "https://", "vcb-", "bidv-", "vietinbank-", "acb-", "techcom-",
#         "bit.ly", "tinyurl", "link", "khóa tài khoản", "xác minh ngay",
#         "30 phút", "nâng cấp", "phạt nguội", "truy nã", "bộ công an"
#     ]
#     is_phishing = any(k in text for k in phishing_keywords)

#     if is_phishing:
#         return AnalyzeResponse(
#             riskLevel="HIGH",
#             fraudType="SMS_PHISHING",
#             identityTheftRisk=False,
#             reasons=[
#                 "Tin nhắn chứa đường dẫn (URL) giả mạo, không thuộc tên miền chính thức của ngân hàng hoặc cơ quan nhà nước.",
#                 "Dùng chiêu trò 'tài khoản bị khóa' hoặc 'yêu cầu xác thực trong 30 phút' để đánh lừa tâm lý.",
#                 "Yêu cầu người dùng truy cập trang web lạ nhằm đánh cắp mật khẩu đăng nhập Internet Banking."
#             ],
#             actionSteps=[
#                 "Không nhấn vào đường dẫn hoặc tải bất kỳ tệp tin nào đính kèm.",
#                 "Chỉ sử dụng ứng dụng ngân hàng chính thức tải về từ Apple App Store hoặc Google Play Store.",
#                 "Xóa tin nhắn rác và báo cáo số điện thoại nghi vấn cho nhà mạng (tổng đài 156 / 5656)."
#             ]
#         )

#     # 4. Low Risk / Normal message
#     return AnalyzeResponse(
#         riskLevel="LOW",
#         fraudType="OTHER",
#         identityTheftRisk=False,
#         reasons=[
#             "Không phát hiện thấy yêu cầu cung cấp CCCD, mật khẩu hay mã OTP bí mật.",
#             "Không phát hiện liên kết độc hại hoặc các từ khóa gây sức ép thời gian.",
#             "Nội dung mang tính thông báo thông thường, ít dấu hiệu rủi ro an ninh mạng."
#         ],
#         actionSteps=[
#             "Tiếp tục nâng cao cảnh giác với các cuộc gọi hoặc tin nhắn bất thường.",
#             "Không bao giờ chia sẻ mật khẩu ngân hàng hoặc mã OTP cho bất kỳ ai, kể cả nhân viên tự xưng là ngân hàng.",
#             "Chủ động liên hệ hotline ngân hàng theo số in trên mặt sau thẻ ATM nếu có bất kỳ nghi vấn nào."
#         ]
#     )

# # ---------------------------------------------------------
# # API Endpoints
# # ---------------------------------------------------------

# @app.get("/")
# def read_root():
#     return {
#         "service": "ShieldVn Anti-Fraud Advisor API",
#         "status": "online",
#         "model": MODEL_NAME,
#         "ollama_url": OLLAMA_URL,
#     }

# @app.get("/health")
# def health_check():
#     return {"status": "ok"}

# @app.post("/api/analyze", response_model=AnalyzeResponse)
# def analyze_fraud(payload: AnalyzeRequest):
#     """
#     Analyzes suspicious SMS, links, QR data, or screenshots for fraud and identity theft risk
#     using Ollama with qwen2.5 and strict JSON output.
#     """
#     content = payload.content.strip()
#     input_type = payload.input_type

#     if not content:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Content cannot be empty."
#         )

#     # Truncate extremely large Base64 strings for prompt text while keeping sample context
#     prompt_content = content
#     if input_type == "image" and len(content) > 1000 and "base64" in content.lower():
#         prompt_content = "[Base64 Image Payload of suspicious screenshot or document]"

#     # Comprehensive Vietnamese Cybersecurity Expert Persona System Prompt
#     system_prompt = (
#         "Bạn là Chuyên gia An ninh mạng và Điều tra Gian lận Tài chính Công nghệ cao tại Việt Nam (ShieldVn AI Advisor).\n"
#         "Nhiệm vụ của bạn là thẩm định và phân tích mức độ lừa đảo (fraud analysis) từ nội dung SMS, liên kết (URL), mã QR, hoặc hình ảnh do người dùng gửi đến.\n\n"
#         "ĐẶC BIỆT CHÚ TRỌNG CÁC DẤU HIỆU ĐÁNH CẮP DANH TÍNH (IDENTITY THEFT RISK):\n"
#         "- Thu thập hình ảnh Căn cước công dân (CCCD / CMND) 2 mặt.\n"
#         "- Thu thập ảnh chụp chân dung / quét khuôn mặt (Face ID / Video selfie sinh trắc học).\n"
#         "- Thu thập mã OTP ngân hàng, mật khẩu Internet Banking.\n"
#         "- Dấu hiệu kẻ gian dùng thông tin của nạn nhân để đăng ký vay tiền qua app (vay nóng/tín dụng đen) hoặc mở tài khoản ngân hàng ảo rửa tiền.\n\n"
#         "QUY TẮC PHÂN LOẠI:\n"
#         "- riskLevel: Chỉ nhận 1 trong 4 giá trị: 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'.\n"
#         "  + CRITICAL: Khi có dấu hiệu đòi hỏi CCCD, ảnh chân dung, OTP, hoặc nguy cơ mở khoản vay/tài khoản trái phép.\n"
#         "  + HIGH: Trang web giả mạo ngân hàng, tin nhắn đe dọa khóa tài khoản/bắt bớ, lừa đảo chuyển tiền.\n"
#         "  + MEDIUM: Mã QR hoặc liên kết lạ chưa xác minh được danh tính.\n"
#         "  + LOW: Tin nhắn thông thường, an toàn, không có yếu tố độc hại.\n"
#         "- fraudType: Chỉ nhận 1 trong 4 giá trị: 'IDENTITY_THEFT', 'SMS_PHISHING', 'QR_SCAM', 'OTHER'.\n"
#         "- identityTheftRisk: true (nếu có nguy cơ đánh cắp CCCD/OTP/khuôn mặt/vay tiền trái phép), ngược lại false.\n"
#         "- reasons: Mảng từ 2-4 chuỗi tiếng Việt giải thích rõ bằng chứng và thủ đoạn gian lận.\n"
#         "- actionSteps: Mảng từ 2-4 chuỗi tiếng Việt hướng dẫn hành động cụ thể cho nạn nhân để tự bảo vệ.\n\n"
#         "BẠN BẮT BUỘC PHẢI TRẢ VỀ DUY NHẤT MỘT ĐỐI TƯỢNG JSON HỢP LỆ VỚI CÁC TRƯỜNG:\n"
#         "{\n"
#         '  "riskLevel": "LOW" | "MEDIUM" | "HIGH" | "CRITICAL",\n'
#         '  "fraudType": "IDENTITY_THEFT" | "SMS_PHISHING" | "QR_SCAM" | "OTHER",\n'
#         '  "identityTheftRisk": true | false,\n'
#         '  "reasons": ["..."],\n'
#         '  "actionSteps": ["..."]\n'
#         "}"
#     )

#     user_prompt = f"Phân tích nội dung sau (Loại: {input_type}):\n\"\"\"\n{prompt_content}\n\"\"\""

#     ollama_endpoint = f"{OLLAMA_URL}/api/generate"

#     try:
#         response = requests.post(
#             ollama_endpoint,
#             json={
#                 "model": MODEL_NAME,
#                 "system": system_prompt,
#                 "prompt": user_prompt,
#                 "stream": False,
#                 "format": "json",
#                 "options": {
#                     "temperature": 0.1,  # Low temperature for deterministic classification
#                     "num_predict": 512,
#                 }
#             },
#             timeout=12.0  # Safe timeout for local LLM inference
#         )

#         if response.status_code == 200:
#             data = response.json()
#             raw_text = data.get("response", "").strip()

#             # Clean potential Markdown formatting (e.g. ```json ... ```)
#             clean_json_str = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()

#             parsed_data = json.loads(clean_json_str)

#             # Validate riskLevel enum
#             level = str(parsed_data.get("riskLevel", "")).upper()
#             if level not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
#                 level = "HIGH" if parsed_data.get("identityTheftRisk") else "MEDIUM"

#             # Validate fraudType enum
#             f_type = str(parsed_data.get("fraudType", "")).upper()
#             if f_type not in ["IDENTITY_THEFT", "SMS_PHISHING", "QR_SCAM", "OTHER"]:
#                 f_type = "IDENTITY_THEFT" if parsed_data.get("identityTheftRisk") else "SMS_PHISHING"

#             # Validate identityTheftRisk boolean
#             id_theft_flag = bool(parsed_data.get("identityTheftRisk", False))
#             if level == "CRITICAL":
#                 id_theft_flag = True

#             reasons = parsed_data.get("reasons", [])
#             if not isinstance(reasons, list) or len(reasons) == 0:
#                 reasons = ["Phát hiện dấu hiệu đe dọa bảo mật và lừa đảo trực tuyến."]

#             action_steps = parsed_data.get("actionSteps", [])
#             if not isinstance(action_steps, list) or len(action_steps) == 0:
#                 action_steps = [
#                     "Tuyệt đối không chuyển tiền hoặc cung cấp thông tin nhạy cảm.",
#                     "Liên hệ ngay ngân hàng hoặc cơ quan chức năng để kiểm tra."
#                 ]

#             return AnalyzeResponse(
#                 riskLevel=level,
#                 fraudType=f_type,
#                 identityTheftRisk=id_theft_flag,
#                 reasons=[str(r) for r in reasons],
#                 actionSteps=[str(a) for a in action_steps],
#             )

#     except requests.exceptions.RequestException as e:
#         print(f"[Ollama Request Warning] Connection to Ollama failed ({e}). Using expert heuristic fallback.")
#     except (json.JSONDecodeError, KeyError, ValueError) as e:
#         print(f"[Ollama Parse Warning] Failed to parse model output ({e}). Using expert heuristic fallback.")
#     except Exception as e:
#         print(f"[Ollama Unexpected Error] {e}. Using expert heuristic fallback.")

#     # Safe heuristic fallback if Ollama call fails or generates non-conformant JSON
#     return heuristic_fallback_analyze(content, input_type)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config.settings import APP_NAME, APP_VERSION
from backend.api.routes.analyze import router as analyze_router
from backend.api.routes.health import router as health_router
from backend.api.routes.knowledge import router as knowledge_router
from backend.database import init_db


app = FastAPI(
    title=APP_NAME,
    description="AI-powered fraud detection and prevention API",
    version=APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def initialize_database() -> None:
    init_db()


@app.get("/")
def root():
    return {
        "service": APP_NAME,
        "status": "online",
        "version": APP_VERSION,
    }


app.include_router(health_router)
app.include_router(analyze_router)
app.include_router(knowledge_router)

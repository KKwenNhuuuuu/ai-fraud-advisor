# Backend - VI3W AI Fraud Advisor

Backend FastAPI nhận yêu cầu phân tích từ frontend, tổng hợp các detector bằng Risk Engine, và tùy cấu hình có thể tạo phần giải thích qua Gemini. Đây là công cụ hỗ trợ nhận diện dấu hiệu đáng ngờ, không phải kết luận pháp lý hay bảo đảm an toàn tuyệt đối.

## Kiến trúc hiện tại

- **Detectors:** văn bản/phishing, URL, QR, thanh toán, giả mạo và đánh cắp danh tính.
- **Risk Engine:** áp dụng quy tắc xác định mức rủi ro cuối cùng. ML/ngữ nghĩa chỉ là tín hiệu hỗ trợ, không được xem là xác suất đã hiệu chuẩn.
- **Ảnh:** giải mã QR trước; nếu không có QR đọc được thì EasyOCR trích xuất văn bản.
- **Gemini:** tùy chọn; chỉ giải thích đánh giá hiện có, không thay mức rủi ro. Không có API key hoặc khi Gemini lỗi, trường `explanation` có thể là `null`.
- **RAG:** nếu semantic encoder khả dụng, truy xuất một số tri thức HIGH/CRITICAL và báo cáo HIGH/CRITICAL chưa xác minh làm ngữ cảnh giải thích. Đây không phải huấn luyện mô hình.
- **SQLite:** `backend/antifraud_community.db` lưu `knowledge_base` và `user_reports`.

Semantic model được nạp khi module phân tích được import nếu model assets có sẵn. Vì vậy startup có thể mất thời gian; EasyOCR chỉ được khởi tạo khi request cần OCR.

## Cài đặt và khởi động trên Windows

Chạy các lệnh từ **thư mục gốc repository**. Python 3.13 được khuyến nghị cho môi trường Windows hiện tại; các thư viện OCR/ML có dependency native và bản Python mới hơn có thể khiến pip build package từ source.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
python -m pip check
```

Tạo `.env` ở thư mục gốc nếu cần cấu hình Gemini:

```powershell
Copy-Item backend\.env.example .env
```

Đặt `GEMINI_API_KEY` trong `.env` để bật giải thích Gemini. Một số biến cấu hình:

| Biến | Mặc định | Ghi chú |
|---|---|---|
| `HOST` | `0.0.0.0` | Host được cấu hình trong settings |
| `PORT` | `8000` | Port được cấu hình trong settings |
| `GEMINI_API_KEY` | rỗng | Không có key thì Gemini bị tắt |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model giải thích |
| `GEMINI_TIMEOUT` | `15` | Timeout giây |

Các biến Ollama còn trong `.env.example` để tương thích cấu hình cũ; luồng phân tích hiện tại không gọi Ollama.

Khởi động:

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Từ máy chủ mở `http://127.0.0.1:8000/docs`; health check tại `http://127.0.0.1:8000/health`. Muốn dùng từ điện thoại cùng Wi-Fi, giữ host `0.0.0.0`, dùng IPv4 của máy chủ và cho phép cổng trong Windows Firewall. Không chạy tunnel trước khi backend truy cập được tại `localhost:8000`.

## API

### `POST /api/analyze`

Request:

```json
{
  "input_type": "text",
  "content": "Nội dung cần phân tích"
}
```

`input_type`: `text`, `url` hoặc `image`. Với ảnh, `content` là chuỗi Base64. Frontend chuyển QR thành loại `url` khi gửi API.

Response:

```json
{
  "riskLevel": "HIGH",
  "fraudType": "SMS_PHISHING",
  "identityTheftRisk": false,
  "reasons": ["Phát hiện dấu hiệu đáng ngờ."],
  "actionSteps": ["Xác minh yêu cầu qua kênh chính thức."],
  "explanation": null
}
```

Các mức rủi ro là `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`; `fraudType` công khai là `IDENTITY_THEFT`, `SMS_PHISHING`, `QR_SCAM` hoặc `OTHER`. `explanation` là tùy chọn.

Kết quả HIGH/CRITICAL được tự động thêm vào `knowledge_base` với `source="COMMUNITY_SCAN"`. Dữ liệu được vô danh hóa theo các mẫu trong `database.py`; ảnh được lưu dưới dạng placeholder, không lưu Base64 ảnh.

### `POST /api/report`

Lưu báo cáo người dùng vào `user_reports` với `source="USER_REPORT"`. Nội dung, ghi chú và metadata được xử lý qua quy tắc vô danh hóa. Báo cáo không tự động huấn luyện AI; báo cáo HIGH/CRITICAL có thể được RAG truy xuất dưới dạng dữ liệu chưa xác minh nếu semantic encoder sẵn sàng.

### `GET /api/knowledge`

Trả danh sách `knowledge_base`, có `limit` (1–100, mặc định 20), `offset`, `source` và `risk_level` tùy chọn. Endpoint này không trả danh sách `user_reports` trực tiếp.

### Các endpoint khác

- `GET /`: thông tin dịch vụ.
- `GET /health`: health check.

## SQLite và quyền riêng tư

- Database file: `backend/antifraud_community.db`; bảng được khởi tạo khi ứng dụng startup.
- `knowledge_base` lưu các scan HIGH/CRITICAL; `user_reports` lưu báo cáo do người dùng gửi.
- `database.py` che một số mẫu email, số điện thoại, CCCD/CMND, OTP và tài khoản ngân hàng. Đây là vô danh hóa theo regex, không bảo đảm nhận diện mọi dữ liệu cá nhân.
- Không gửi dữ liệu cá nhân thật trong thử nghiệm. Sao lưu database file nếu cần giữ dữ liệu.

## Kiểm thử

Từ thư mục gốc, khi virtualenv đã kích hoạt:

```powershell
python -m pytest backend\tests
```

## Công khai backend

`--host 0.0.0.0` chỉ làm dịch vụ lắng nghe trên các giao diện mạng của máy; nó không tự tạo HTTPS hay địa chỉ Internet. Cloudflare Quick Tunnel có thể tạo URL HTTPS tạm thời để thử nghiệm, nhưng URL đổi khi tunnel khởi động lại và backend phải luôn chạy. API hiện chưa có authentication/rate limiting đầy đủ; không xem CORS là biện pháp bảo vệ và không dùng cấu hình thử nghiệm này làm dịch vụ public ổn định.

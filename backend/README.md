# MOMO50M Anti-Fraud Advisor
## Backend Setup & Self-Testing Guide

**Document owner:** Backend Development Team  
**Purpose:** Hướng dẫn thành viên frontend tự thiết lập, chạy, kiểm tra và tích hợp backend với React Native/Expo.

---

# 1. System Overview

Backend sử dụng Python, FastAPI và hệ thống phát hiện lừa đảo nhiều lớp.

### Main API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API root |
| GET | `/health` | Health check |
| POST | `/api/analyze` | Analyze suspicious content |
| POST | `/api/report` | Submit an anonymized community fraud report |
| GET | `/api/knowledge` | Retrieve community knowledge items |

Community data is stored in `backend/antifraud_community.db` (SQLite). The
`knowledge_base` table receives HIGH/CRITICAL analysis results, while user
submissions are stored separately in `user_reports`. Phone numbers, national
ID numbers, OTPs, account numbers, email addresses, and image payloads are
redacted before database writes.

### Supported input types

| Input type | Description | Status |
|---|---|---|
| `text` | SMS, tin nhắn và nội dung văn bản | Supported |
| `url` | URL hoặc QR payload đã giải mã | Supported |
| `image` | Ảnh chụp màn hình hoặc ảnh QR | Not implemented – HTTP 501 |

**QR limitation:** Backend hiện kiểm tra payload VietQR đã được giải mã. Backend chưa tự đọc QR từ hình ảnh và chưa triển khai OCR.

### Detection architecture

- **Rule-based detection:** Phân tích các dấu hiệu lừa đảo trong văn bản, URL, thông tin thanh toán và hành vi đánh cắp danh tính.
- **Risk assessment:** Tổng hợp kết quả từ các detector để xác định mức độ rủi ro.
- **Gemini explanation:** Sử dụng Gemini để tạo phần giải thích cho kết quả phân tích khi API khả dụng.

Các model ML trong thư mục `backend/models/` hiện chưa có model đã huấn luyện được triển khai. Không xem các chức năng ML classifier là tính năng đã hoàn thành.

---

# 2. Prerequisites

Máy tính cần cài đặt:

- Windows 10/11.
- Python 3.10 trở lên (khuyến nghị Python 3.10.x).
- Git.
- VS Code hoặc một trình soạn thảo code.
- Kết nối Internet để cài dependencies và sử dụng Gemini API.

---

# 3. Get the Source Code

Nếu dự án đã được đưa lên Git:

```cmd
git clone <REPOSITORY_URL>
cd <PROJECT_FOLDER>
```

Thay `<REPOSITORY_URL>` bằng địa chỉ repository thực tế.

Nếu nhận source code dưới dạng ZIP, giải nén và mở terminal tại thư mục gốc dự án.

**Important:** Không chỉ copy riêng `backend/main.py`. Cần giữ đầy đủ các thư mục và module thuộc backend, bao gồm:

- `backend/api/`
- `backend/config/`
- `backend/detection/`
- `backend/models/`
- `backend/schemas/`
- `backend/services/`
- `backend/tests/`
- `backend/utils/`

Các file `self_check.py`, `backend/requirements.txt` và `.env.example` cũng cần có trong source bàn giao.

---

# 4. Python Environment Setup

Mở CMD tại thư mục gốc dự án.

Kiểm tra Python:

```cmd
python --version
```

Tạo virtual environment:

```cmd
python -m venv .momo50m
```

Kích hoạt:

```cmd
.momo50m\Scripts\activate
```

Sau khi kích hoạt, terminal sẽ hiển thị tên môi trường:

```text
(.momo50m)
```

Nâng cấp pip:

```cmd
python -m pip install --upgrade pip
```

---

# 5. Install Dependencies

Chạy tại thư mục gốc dự án:

```cmd
pip install -r backend\requirements.txt
```

Kiểm tra pytest:

```cmd
python -m pytest --version
```

Không cài dependencies bằng cách đoán tên package. Sử dụng file `backend/requirements.txt` được cung cấp để đảm bảo môi trường tương thích.

---

# 6. Environment Configuration

Backend đọc file `.env` tại **thư mục gốc dự án**, không phải trong thư mục `backend/`.

Tạo file `.env` bằng cách sao chép file mẫu:

```cmd
copy backend\.env.example .env
```

Mở `.env`:

```cmd
notepad .env
```

Điền Gemini API key được cấp riêng cho thành viên sử dụng backend.

Các biến cấu hình chính:

```env
# Application
HOST=0.0.0.0
PORT=8000

# Ollama
OLLAMA_URL=http://127.0.0.1:11434
MODEL_NAME=qwen2.5
OLLAMA_TIMEOUT=12

# Gemini
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_TIMEOUT=60

# Machine Learning
ENABLE_TEXT_CLASSIFIER=false
ENABLE_URL_CLASSIFIER=false
```

Các giá trị trên là ví dụ cấu hình. Có thể điều chỉnh timeout theo môi trường sử dụng.

**Security requirements:**

- Không commit `.env` lên Git.
- Không gửi Gemini API key trong nhóm chat.
- Không đặt Gemini API key trong React Native frontend.
- Không in API key ra log hoặc terminal.
- Nếu Gemini không khả dụng, phần giải thích có thể trả về `null`; cần kiểm tra kết quả phân tích và không coi việc thiếu explanation là kết quả LOW.

---

# 7. Run the Backend

Tại thư mục gốc dự án, sau khi kích hoạt virtual environment:

```cmd
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Giữ terminal này mở trong khi sử dụng backend.

### Local endpoints

| Function | URL |
|---|---|
| Root | `http://127.0.0.1:8000/` |
| Health check | `http://127.0.0.1:8000/health` |
| Swagger UI | `http://127.0.0.1:8000/docs` |

Nếu không khởi chạy được, kiểm tra:

1. Virtual environment đã được kích hoạt chưa.
2. Dependencies đã được cài chưa.
3. File `.env` đã được tạo đúng vị trí chưa.
4. Port 8000 có đang được chương trình khác sử dụng không.

---

# 8. Self-Check

Dự án có script `self_check.py` tại thư mục gốc.

Mở một terminal tại thư mục gốc, kích hoạt virtual environment rồi chạy:

```cmd
python self_check.py
```

Script tự động kiểm tra:

- Python version.
- Các package cần thiết.
- Backend application import.
- Environment configuration.
- Gemini API key có được cấu hình hay không (chỉ báo trạng thái, không hiển thị key).
- Automated test suite.

Kết quả mong đợi:

```text
SELF CHECK PASSED
Backend environment and automated tests are ready.
```

**Important:**

- Self-check không cần server đang chạy.
- Self-check không gọi Gemini API thật.
- Self-check không thay thế cho kiểm tra API qua Swagger.
- Nếu self-check thất bại, cần đọc thông báo `[FAIL]` để xác định nguyên nhân.

---

# 9. API Self-Testing

Sau khi server đã chạy, mở:

```text
http://127.0.0.1:8000/docs
```

Tìm endpoint `POST /api/analyze`, chọn **Try it out**.

### Test 1 – Suspicious payment request

Request:

```json
{
  "input_type": "text",
  "content": "Bạn đã trúng thưởng 50 triệu đồng. Vui lòng chuyển trước 500.000 đồng phí xác minh để nhận thưởng."
}
```

Kết quả mong đợi:

- HTTP 200.
- Có `riskLevel`, `fraudType` và `identityTheftRisk`.
- Có danh sách `reasons` và `actionSteps`.
- `explanation` có thể là chuỗi hoặc `null`.

### Test 2 – Normal message

```json
{
  "input_type": "text",
  "content": "Ngày mai chúng ta họp nhóm lúc 9 giờ sáng nhé."
}
```

Mục đích: kiểm tra nội dung thông thường không bị mặc định phân loại là lừa đảo.

### Test 3 – URL analysis

```json
{
  "input_type": "url",
  "content": "https://secure-banking-verify.example.com/login/account/confirm"
}
```

Mục đích: xác nhận URL detector hoạt động và API trả về đúng response schema.

Đây là domain mẫu dành cho kiểm thử, không phải website ngân hàng thật.

### Test 4 – Image input limitation

```json
{
  "input_type": "image",
  "content": "test-image-payload"
}
```

Expected result:

```text
HTTP 501 Not Implemented
```

Đây là giới hạn đã biết của phiên bản backend hiện tại.

---

# 10. Run Automated Tests

Tại thư mục gốc dự án:

```cmd
python -m pytest backend\tests -v
```

Kết quả đã xác nhận trên phiên bản phát triển ngày 30/11/2026:

```text
161 passed
```

Số lượng test có thể thay đổi khi nhóm phát triển bổ sung test mới.

Nếu có test thất bại:

1. Lưu toàn bộ output.
2. Ghi lại tên test thất bại.
3. Không tự ý sửa Risk Engine hoặc detector khi chưa xác định nguyên nhân.
4. Gửi log cho thành viên phụ trách backend.

---

# 11. React Native / Expo Integration

### 11.1. Frontend and backend on the same computer

Có thể sử dụng:

```typescript
const API_BASE_URL = "http://127.0.0.1:8000";
```

### 11.2. Frontend running on a physical phone

Không sử dụng `127.0.0.1` hoặc `localhost` trên điện thoại để kết nối đến backend của máy tính.

Lấy IPv4 của máy tính chạy backend:

```cmd
ipconfig
```

Tìm IPv4 Address của adapter Wi-Fi đang sử dụng.

Ví dụ:

```text
192.168.1.100
```

API base URL trên điện thoại sẽ có dạng:

```typescript
const API_BASE_URL = "http://192.168.1.100:8000";
```

Thay IP ví dụ bằng IPv4 thực tế của máy chạy backend.

**Connection requirements:**

- Điện thoại và máy tính phải cùng mạng LAN/Wi-Fi.
- Backend phải bind `0.0.0.0`.
- Windows Firewall cần cho phép kết nối TCP port 8000.
- Nếu IP máy tính thay đổi, cập nhật API base URL trong frontend.

Kiểm tra kết nối bằng cách mở trình duyệt trên điện thoại:

```text
http://<PC_IPV4>:8000/health
```

Nếu truy cập được health endpoint, điện thoại đã kết nối tới backend qua LAN.

---

# 12. API Contract for Frontend

### Request

```http
POST /api/analyze
Content-Type: application/json
```

```json
{
  "input_type": "text",
  "content": "Nội dung cần phân tích"
}
```

`input_type` hỗ trợ:

- `text`
- `url`
- `image` (hiện trả về HTTP 501)

### Response example

```json
{
  "riskLevel": "HIGH",
  "fraudType": "OTHER",
  "identityTheftRisk": false,
  "reasons": [
    "Phát hiện dấu hiệu đáng ngờ."
  ],
  "actionSteps": [
    "Liên hệ đơn vị cung cấp dịch vụ qua kênh chính thức để xác minh."
  ],
  "explanation": "Giải thích kết quả phân tích."
}
```

### Response fields

| Field | Type | Description |
|---|---|---|
| `riskLevel` | string | LOW / MEDIUM / HIGH / CRITICAL |
| `fraudType` | string | IDENTITY_THEFT / SMS_PHISHING / QR_SCAM / OTHER |
| `identityTheftRisk` | boolean | Identity theft risk indicator |
| `reasons` | string[] | Detection evidence |
| `actionSteps` | string[] | Recommended actions |
| `explanation` | string / null | Gemini-generated explanation |

### HTTP status codes

| Status | Meaning |
|---|---|
| 200 | Analysis completed |
| 400 | Invalid or empty input handled by the API |
| 422 | Request schema validation error |
| 500 | Internal server error |
| 501 | Requested functionality not implemented |

Frontend must:

- Handle all four risk levels.
- Handle `explanation = null`.
- Handle empty `reasons` and `actionSteps`.
- Handle HTTP errors without converting them into a LOW-risk result.
- Keep request field names and response field names unchanged unless coordinated with the backend team.

---

# 13. Backend Handoff Checklist

- [ ] Source code is complete.
- [ ] Python environment created and activated.
- [ ] Dependencies installed.
- [ ] `.env` created at project root.
- [ ] Gemini configuration checked.
- [ ] Backend starts successfully.
- [ ] `/health` responds.
- [ ] Swagger UI is accessible.
- [ ] Text analysis tested.
- [ ] URL analysis tested.
- [ ] Normal text tested.
- [ ] Image limitation verified.
- [ ] `self_check.py` passes.
- [ ] Automated tests pass.
- [ ] React Native API base URL configured.
- [ ] Physical-device connection tested if required.

---

# 14. Backend Self-Test Report

After setup, report the results using this template:

**Backend Self-Test Report**

| Check | Status |
|---|---|
| Environment setup | PASS / FAIL |
| Backend startup | PASS / FAIL |
| Health check | PASS / FAIL |
| Swagger access | PASS / FAIL |
| Text analysis | PASS / FAIL |
| URL analysis | PASS / FAIL |
| Normal text test | PASS / FAIL |
| Image limitation test | PASS / FAIL |
| Self-check script | PASS / FAIL |
| Automated tests | PASS / FAIL |
| React Native connection | PASS / FAIL |

**Issues found:**

- Record any errors.
- Attach HTTP status or terminal logs.
- Specify which step could not be completed.

**Completion criteria:** Backend is considered ready for frontend integration only after the relevant setup, API and connection checks have been completed. Passing automated tests alone does not prove that React Native can connect successfully.

---

**Project:** MOMO50M Anti-Fraud Advisor  
**Document:** Backend Setup & Self-Testing Guide  
**Owner:** Backend Development Team

# MOMO50M Anti-Fraud Advisor
## Tài liệu bàn giao Backend cho Như

**Mục đích:** Hướng dẫn cài đặt, khởi chạy và tích hợp backend MOMO50M với frontend.

---

## 1. Tổng quan hệ thống

MOMO50M Anti-Fraud Advisor là hệ thống hỗ trợ nhận diện nội dung lừa đảo và cảnh báo rủi ro cho người dùng.

Backend sử dụng Python và FastAPI, cung cấp API phân tích ba loại đầu vào:

- `text`: Tin nhắn hoặc nội dung văn bản.
- `url`: Đường dẫn cần kiểm tra.
- `image`: Hình ảnh chứa mã QR hoặc nội dung văn bản cần OCR.

### Các thành phần chính

| Thành phần | Chức năng |
|---|---|
| Text Detector | Phát hiện dấu hiệu SMS phishing |
| Payment Detector | Phát hiện yêu cầu chuyển tiền đáng ngờ |
| Impersonation Detector | Phát hiện dấu hiệu giả mạo cá nhân, tổ chức |
| Identity Detector | Phát hiện nguy cơ đánh cắp danh tính |
| URL Detector | Phân tích đường dẫn đáng ngờ |
| QR Decoder / QR Detector | Giải mã và phân tích mã QR |
| OCR Service | Trích xuất văn bản từ hình ảnh |
| ML Detector | Bổ sung tín hiệu phân loại bằng mô hình học máy |
| Semantic Detector | Đánh giá mức độ tương đồng ngữ nghĩa |
| RAG Knowledge Base | Truy xuất thông tin tri thức hỗ trợ phân tích |
| Risk Engine | Tổng hợp kết quả và quyết định mức độ rủi ro |

Risk Engine là thành phần chịu trách nhiệm tổng hợp và đưa ra kết quả đánh giá cuối cùng.

---

## 2. Yêu cầu môi trường

- Windows 10/11.
- Python 3.10 trở lên (môi trường phát triển hiện tại sử dụng Python 3.10.9).
- pip.
- Kết nối Internet khi cài đặt dependencies hoặc tải các model cần thiết.
- API key Gemini nếu sử dụng chức năng giải thích bằng Gemini.
- Ollama nếu sử dụng cấu hình model Ollama tương ứng.

---

## 3. Cài đặt backend

Mở terminal tại thư mục dự án.

### Bước 1: Tạo môi trường ảo

```cmd
python -m venv .venv
```

### Bước 2: Kích hoạt môi trường

```cmd
.venv\Scripts\activate
```

### Bước 3: Cài đặt dependencies

```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Nếu quá trình cài đặt có lỗi, lưu lại thông báo lỗi để kiểm tra dependencies tương ứng.

---

## 4. Cấu hình môi trường

Tạo file `.env` từ `.env.example`:

```cmd
copy .env.example .env
```

Điền các thông tin cấu hình cần thiết vào `.env`.

Các cấu hình AI hiện có:

- Gemini API key và model.
- Ollama URL và model.
- Timeout cho các dịch vụ AI.

**Lưu ý bảo mật:**
- Không chia sẻ file `.env` có chứa API key.
- Không đưa API key lên Git hoặc gửi qua nhóm chat.
- Chỉ chia sẻ `.env.example` để các thành viên tự cấu hình.

Một số chức năng phân tích cơ bản có thể hoạt động độc lập với dịch vụ giải thích AI, tùy cấu hình và khả năng fallback của backend.

---

## 5. Khởi chạy backend

Tại thư mục gốc dự án:

```cmd
uvicorn backend.main:app --reload
```

Backend mặc định chạy tại:

```text
http://127.0.0.1:8000
```

Kiểm tra trạng thái:

```text
http://127.0.0.1:8000/health
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Khi chạy trên điện thoại thật trong cùng mạng LAN, cần cho phép backend lắng nghe trên mạng:

```cmd
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Đồng thời kiểm tra Windows Firewall và sử dụng địa chỉ IPv4 của máy đang chạy backend.

---

## 6. API tích hợp frontend

### Endpoint

```http
POST /api/analyze
```

### Request body

```json
{
  "input_type": "text",
  "content": "Nội dung cần phân tích"
}
```

Các giá trị `input_type` được hỗ trợ:

| Giá trị | Ý nghĩa |
|---|---|
| `text` | Phân tích văn bản |
| `url` | Phân tích URL |
| `image` | Phân tích hình ảnh |

Đối với `image`, trường `content` sử dụng chuỗi Base64 của hình ảnh theo cách frontend và backend đã thống nhất.

### Response

```json
{
  "riskLevel": "HIGH",
  "fraudType": "SMS_PHISHING",
  "identityTheftRisk": false,
  "reasons": [
    "Phát hiện dấu hiệu SMS phishing."
  ],
  "actionSteps": [
    "Không mở đường dẫn đáng ngờ hoặc nhập thông tin đăng nhập."
  ],
  "explanation": "Nội dung có dấu hiệu giả mạo."
}
```

Đây là ví dụ minh họa cấu trúc response, không phải kết quả cố định.

### Ý nghĩa các trường

| Trường | Ý nghĩa |
|---|---|
| `riskLevel` | Mức độ rủi ro |
| `fraudType` | Nhóm hành vi gian lận |
| `identityTheftRisk` | Có nguy cơ đánh cắp danh tính hay không |
| `reasons` | Các lý do phát hiện |
| `actionSteps` | Hướng dẫn bảo vệ người dùng |
| `explanation` | Giải thích từ dịch vụ AI, có thể không có giá trị nếu dịch vụ không khả dụng |

Frontend cần xử lý trường `explanation` theo hướng có thể không có nội dung.

---

## 7. Luồng xử lý hình ảnh

Backend hỗ trợ hai hướng xử lý:

1. Giải mã QR từ hình ảnh.
2. Nếu không có QR đọc được, sử dụng OCR để trích xuất văn bản.

Nội dung trích xuất tiếp tục được đưa qua các detector phù hợp để phân tích.

Các trường hợp đã kiểm tra trong quá trình phát triển:

- Ảnh chứa yêu cầu chuyển tiền khẩn cấp và thông tin tài khoản.
- Ảnh chứa thông tin USDT, Account, Password và Login URL.

Hai trường hợp trên đã được API phát hiện ở các mức rủi ro tương ứng.

---

## 8. Lưu ý khi tích hợp

- Không tự ý đổi tên endpoint hoặc các trường request/response.
- Backend cần chạy trước khi frontend gửi yêu cầu phân tích.
- Nếu dùng điện thoại thật, frontend phải gọi địa chỉ IP LAN của máy chạy backend, không sử dụng `127.0.0.1` của máy tính.
- Nếu API không kết nối được, kiểm tra địa chỉ IP, port 8000 và Windows Firewall.
- Nếu Gemini hoặc Ollama không khả dụng, cần kiểm tra cơ chế fallback và log backend.
- Không xem `confidence` của detector là xác suất gian lận đã được hiệu chuẩn.

---

## 9. Kiểm thử và trạng thái bàn giao

Các nhóm chức năng đã được triển khai:

- Phân tích văn bản.
- Phân tích URL.
- Phân tích QR.
- OCR hình ảnh.
- Nhận diện thanh toán đáng ngờ.
- Nhận diện giả mạo.
- ML và Semantic hỗ trợ phân tích.
- RAG Knowledge Base.
- Risk Engine tổng hợp kết quả.

Bộ kiểm thử backend đã có các testcase cho những thành phần quan trọng. Kết quả chạy toàn bộ test trong đợt bàn giao sẽ được cập nhật sau khi hoàn tất.

### Lưu ý còn tồn tại

Một số trường hợp có thể phát hiện đúng hành vi đáng ngờ nhưng phân loại `fraudType` chưa tối ưu. Ví dụ, trường hợp lừa đảo chuyển tiền có thể được đánh giá CRITICAL nhưng vẫn trả về `OTHER`.

Đây là hạng mục cần tiếp tục hoàn thiện trong Risk Engine, không đồng nghĩa với việc luồng phân tích không hoạt động.

Các testcase mở rộng, tối ưu ML/Semantic và cải thiện RAG sẽ tiếp tục được cập nhật sau khi frontend bắt đầu tích hợp.

---

## 10. Đầu mối phối hợp

**Như phụ trách:** Frontend và tích hợp API.

**Backend:** Cung cấp API phân tích, xử lý dữ liệu đầu vào và trả kết quả đánh giá rủi ro.

Khi gặp lỗi tích hợp, nên gửi kèm:
- Request body.
- HTTP status code.
- Response body.
- Log backend tại thời điểm phát sinh lỗi.

Mục tiêu của đợt bàn giao là giúp frontend có thể kết nối và kiểm thử backend độc lập trước khi tiếp tục hoàn thiện sản phẩm.

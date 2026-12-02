# VI3W - AI Fraud Advisor

Ứng dụng Expo giúp người dùng kiểm tra tin nhắn, URL, mã QR và ảnh chụp có dấu hiệu lừa đảo. Frontend gọi backend FastAPI; kết quả là cảnh báo hỗ trợ người dùng, không thay thế xác minh từ ngân hàng hoặc cơ quan chức năng.

## Tính năng hiện có

- Phân tích văn bản, URL và nội dung QR; với ảnh, backend thử đọc QR trước rồi dùng OCR tiếng Việt/tiếng Anh nếu không giải mã được QR.
- Các detector kiểm tra dấu hiệu phishing, giả mạo, yêu cầu thanh toán và đánh cắp danh tính. Risk Engine tổng hợp kết quả và quyết định mức `LOW`, `MEDIUM`, `HIGH` hoặc `CRITICAL`.
- Mô hình ML/ngữ nghĩa là tín hiệu hỗ trợ, không tự quyết định mức rủi ro. Gemini có thể tạo phần giải thích; nếu không cấu hình hoặc dịch vụ lỗi, kết quả phân tích vẫn có thể trả về mà không có `explanation`.
- Lịch sử cá nhân lưu trên thiết bị bằng AsyncStorage, tối đa 10 lượt gần nhất.
- Báo cáo cộng đồng và tri thức được lưu trong SQLite. Báo cáo người dùng **không tự động huấn luyện mô hình**; một số báo cáo HIGH/CRITICAL có thể được dùng làm ngữ cảnh RAG chưa xác minh.

## Cấu trúc repository

```text
backend/
  api/routes/            FastAPI endpoints: analyze, report, knowledge, health
  config/settings.py     Cấu hình môi trường
  detection/             Detector theo văn bản, URL, QR và rủi ro khác
  models/                Model assets cục bộ (nếu có)
  services/              Risk Engine, OCR, Gemini, QR và RAG
  database.py            SQLite và hàm vô danh hóa
  main.py                Khởi tạo ứng dụng FastAPI
  requirements.txt       Python dependencies
  tests/                 Backend tests
frontend/
  App.tsx                Luồng màn hình ứng dụng
  components/            Scanner, kết quả, lịch sử, báo cáo, cộng đồng
  services/api.ts        Kết nối API và chuyển đổi kết quả cho UI
  services/storage.ts    Lịch sử quét cục bộ
  app.json               Cấu hình Expo và EAS project
  eas.json               EAS build profiles
  vercel.json            SPA rewrite cho Expo Web
```

## Chạy backend trên Windows

Nên dùng Python 3.13 cho môi trường Windows hiện tại. Các dependency OCR/ML có gói native; Python mới hơn có thể khiến pip phải build từ source (ví dụ `scikit-image`).

Từ thư mục gốc repository:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
```

Nếu cần cấu hình Gemini, sao chép mẫu vào `.env` tại **thư mục gốc** (backend tìm file cấu hình ở đó):

```powershell
Copy-Item backend\.env.example .env
```

Điền `GEMINI_API_KEY` trong `.env` nếu muốn dùng Gemini để tạo giải thích. Không commit hoặc chia sẻ `.env`. Ollama variables trong mẫu cấu hình hiện không được dùng bởi luồng phân tích đang chạy.

Khởi động từ thư mục gốc:

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Mở `http://127.0.0.1:8000/docs` để xem API và `http://127.0.0.1:8000/health` để kiểm tra trạng thái. Khởi tạo ứng dụng nạp semantic model cục bộ nếu assets và dependencies có sẵn; lần khởi động đầu có thể chậm. EasyOCR được khởi tạo lười khi cần OCR ảnh. Không cần chạy Ollama cho luồng hiện tại.

SQLite được tạo tại `backend/antifraud_community.db`. Nếu cần giữ dữ liệu, hãy sao lưu file này định kỳ; backend phải chạy để API hoạt động.

### Kiểm thử backend

```powershell
python -m pytest backend\tests
```

## Chạy frontend bằng Expo

```powershell
Set-Location frontend
npm install
npx expo start
```

Với điện thoại thật, điện thoại và máy tính phải ở cùng mạng Wi-Fi; cấu hình `LAN_IP` trong `frontend/services/api.ts` theo IPv4 máy chạy backend. Hoặc đặt `EXPO_PUBLIC_API_URL` thành URL backend trước khi chạy Expo. Android Emulator thường truy cập máy host qua `10.0.2.2`, không phải `localhost`.

Khi backend không khả dụng, frontend có thể dùng kiểm tra cục bộ đơn giản cho văn bản; ảnh chưa được phân tích sẽ hiện trạng thái không khả dụng thay vì báo an toàn. Không gửi thông tin cá nhân thật khi thử nghiệm.

## APK bằng EAS

Project EAS đã liên kết qua `frontend/app.json`. Đăng nhập EAS, sau đó chạy từ `frontend`:

```powershell
npx eas-cli login
npx eas-cli build --platform android --profile preview
```

Profile `preview` dùng phân phối nội bộ và đọc `EXPO_PUBLIC_API_URL` trong `frontend/eas.json`. Đặt giá trị này thành backend HTTPS có thể truy cập từ Internet trước khi build. Nếu dùng Cloudflare Quick Tunnel để thử, URL có thể đổi và chỉ hoạt động khi cả backend lẫn tunnel còn chạy; cập nhật URL và build lại khi tunnel đổi. Không dùng URL LAN như `192.168.x.x` cho người dùng ở mạng ngoài.

Backend hiện không có xác thực hoặc giới hạn tốc độ đầy đủ. Quick Tunnel phù hợp cho thử nghiệm, không phải cấu hình phát hành công khai an toàn; cần có HTTPS endpoint ổn định và bảo vệ API trước khi chia sẻ rộng.

## Xuất bản Expo Web

Từ `frontend`:

```powershell
npx expo export --platform web
```

Build xuất vào `frontend/dist`. Với Vercel, đặt **Root Directory** là `frontend`, **Build Command** là `npx expo export --platform web`, **Output Directory** là `dist`. `frontend/vercel.json` chuyển các đường dẫn SPA về `index.html`. Nếu Vercel trỏ root repository thay vì `frontend`, file `vercel.json` ở root sẽ được dùng thay thế; cấu hình root đó dành cho backend, không phải SPA.

Để các chức năng phân tích trên web hoạt động, cấu hình `EXPO_PUBLIC_API_URL` trong môi trường build của Vercel thành URL backend có thể truy cập công khai. URL Quick Tunnel chỉ dành cho thử nghiệm tạm thời.

## API chính

| Method | Endpoint | Mục đích |
|---|---|---|
| `GET` | `/` | Thông tin dịch vụ |
| `GET` | `/health` | Health check |
| `POST` | `/api/analyze` | Phân tích văn bản, URL hoặc ảnh |
| `POST` | `/api/report` | Lưu báo cáo người dùng đã được xử lý/vô danh hóa |
| `GET` | `/api/knowledge` | Đọc danh sách tri thức cộng đồng, có phân trang và bộ lọc |

Ví dụ request phân tích:

```json
{
  "input_type": "text",
  "content": "Nội dung tin nhắn hoặc URL cần kiểm tra"
}
```

`input_type` nhận `text`, `url` hoặc `image`; ảnh được gửi dưới dạng Base64. Kết quả phân tích gồm `riskLevel`, `fraudType`, `identityTheftRisk`, `reasons`, `actionSteps` và `explanation` tùy chọn.

## Quyền riêng tư

Lịch sử cá nhân nằm trên thiết bị. SQLite backend áp dụng các quy tắc vô danh hóa cho một số mẫu như email, số điện thoại, CCCD/CMND, OTP và số tài khoản; payload ảnh được lưu dưới dạng placeholder. Vô danh hóa theo mẫu không đảm bảo loại bỏ mọi dữ liệu nhận dạng, vì vậy hãy tránh gửi thông tin cá nhân thật. Phân tích HIGH/CRITICAL có thể được lưu vào knowledge base; báo cáo từ người dùng được lưu riêng trong `user_reports`.

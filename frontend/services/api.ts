import {
  InputKind,
  RiskResult,
  AnalyzeResponse,
  RiskLevel,
  classify,
} from "../types/fraud";

/**
 * ============================================================================
 * BACKEND SERVER CONFIGURATION
 * ============================================================================
 * Easily configure your local machine's LAN IP address below.
 * Example: "192.168.1.50" or "10.0.0.12".
 *
 * For Expo Go on a physical phone: Use your computer's LAN IP (Wi-Fi IP).
 * For Android Emulator: "10.0.2.2" can be used.
 * For iOS Simulator: "localhost" or "127.0.0.1" can be used.
 */
export const BACKEND_CONFIG = {
  // Keep empty for local hosting; set EXPO_PUBLIC_API_URL for a public HTTPS backend.
  REMOTE_URL: "",

  // Địa chỉ IP LAN máy tính khi chạy backend cục bộ
  LAN_IP: "192.168.1.11",
  PORT: 8000,

  /**
   * Returns the base URL for the FastAPI backend.
   * Priority: EXPO_PUBLIC_API_URL > REMOTE_URL > LAN_IP:PORT (development only)
   */
  get API_BASE_URL(): string {
    if (typeof process !== "undefined" && process.env?.EXPO_PUBLIC_API_URL) {
      return process.env.EXPO_PUBLIC_API_URL.replace(/\/$/, "");
    }
    if (this.REMOTE_URL && this.REMOTE_URL.trim().length > 0) {
      return this.REMOTE_URL.trim().replace(/\/$/, "");
    }
    return __DEV__ ? `http://${this.LAN_IP}:${this.PORT}` : "";
  },
};

export const API_BASE_URL = BACKEND_CONFIG.API_BASE_URL;

/**
 * Converts backend AnalyzeResponse into the mobile UI RiskResult structure.
 */
function mapBackendResponseToRiskResult(
  data: AnalyzeResponse,
  inputType: InputKind
): RiskResult {
  const level = data.riskLevel.toLowerCase() as RiskLevel;
  const source =
    inputType === "image"
      ? "Ảnh chụp màn hình"
      : inputType === "qr"
        ? "Mã QR"
        : "Tin nhắn & Liên kết";

  const fraudTypeLabels: Record<AnalyzeResponse["fraudType"], string> = {
    IDENTITY_THEFT: "NGUY CƠ ĐÁNH CẮP DANH TÍNH",
    SMS_PHISHING: "TIN NHẮN/LINK ĐÁNG NGỜ",
    QR_SCAM: "QR THANH TOÁN ĐÁNG NGỜ",
    OTHER: "DẤU HIỆU CẦN KIỂM TRA",
  };
  let chip = `${data.riskLevel} / ${fraudTypeLabels[data.fraudType]}`;
  let headline = "CẦN THẬN TRỌNG";
  let summary = "Phát hiện một số dấu hiệu bất thường cần xác minh.";

  if (data.identityTheftRisk) {
    chip = `${data.riskLevel} / NGUY CƠ ĐÁNH CẮP DANH TÍNH`;
    headline = level === "critical"
      ? "NGUY CƠ ĐẶC BIỆT CAO"
      : "CẢNH BÁO THÔNG TIN DANH TÍNH";
    summary = "Có dấu hiệu yêu cầu hoặc xử lý thông tin định danh, thông tin xác thực.";
  } else if (level === "critical" || level === "high") {
    headline = level === "critical" ? "NGUY CƠ ĐẶC BIỆT CAO" : "NGUY CƠ LỪA ĐẢO CAO";
    summary = "Dừng lại và xác minh độc lập trước khi chuyển tiền, mở liên kết hoặc làm theo hướng dẫn.";
  } else if (level === "low") {
    headline = "CHƯA PHÁT HIỆN DẤU HIỆU ĐÁNG NGỜ";
    summary = "Phân tích chưa phát hiện dấu hiệu rõ ràng; kết quả không đảm bảo nội dung tuyệt đối an toàn.";
  }

  return {
    level,
    analysisSource: "backend",
    source,
    chip,
    headline,
    eyebrow: data.fraudType,
    summary,
    explanation: data.explanation,
    identityTheftRisk: data.identityTheftRisk,
    identity: data.identityTheftRisk
      ? {
        title: "CẢNH BÁO ĐÁNH CẮP DANH TÍNH &\nVAY TIỀN TRÁI PHÉP",
        body: "Kẻ gian đang cố gắng chiếm đoạt hình ảnh CCCD, ảnh chân dung/Face ID hoặc mã OTP của bạn để mở tài khoản khống hoặc tạo khoản vay nợ mạo danh.",
      }
      : undefined,
    evidenceTitle: "Dấu hiệu nghi vấn & Phân tích chuyên gia",
    flags:
      data.reasons && data.reasons.length > 0
        ? data.reasons
        : ["Phát hiện dấu hiệu rủi ro an ninh mạng."],
    stepsTitle: "Hành động khuyến nghị ngay",
    stepsSub: "Sự an toàn của bạn là trên hết. Hãy tích chọn từng bước đã làm.",
    steps:
      data.actionSteps && data.actionSteps.length > 0
        ? data.actionSteps
        : ["Tuyệt đối không gửi thông tin cá nhân hoặc mã OTP."],
    timestamp: new Date().toISOString(),
  };
}

/**
 * Analyzes suspicious input (text message, URL, QR code, or Base64 encoded screenshot)
 * by making an HTTP POST request to the FastAPI backend at `http://<LAN_IP>:8000/api/analyze`.
 *
 * @param inputType - "text" | "qr" | "image"
 * @param content - The raw text, link, QR text, or Base64 image payload
 * @returns Promise<RiskResult> with detailed threat score, identity theft alerts, and action steps.
 */
export async function analyzeContent(
  inputType: InputKind,
  content: string
): Promise<RiskResult> {
  const endpoint = `${BACKEND_CONFIG.API_BASE_URL}/api/analyze`;

  // Map inputType to backend expected Literal["text", "image", "url"]
  const backendInputType: "text" | "image" | "url" =
    inputType === "qr" ? "url" : inputType;

  console.log(`[VI3W API] Calling ${endpoint} (${backendInputType})`);
  const timeoutMs = inputType === "image" ? 90000 : 30000;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({
        input_type: backendInputType,
        content: content,
      }),
      signal: controller.signal,
    });

    if (response.ok) {
      const data: AnalyzeResponse = await response.json();
      if (data && data.riskLevel) {
        return mapBackendResponseToRiskResult(data, inputType);
      }
    }

    console.warn(
      `[VI3W API] Server returned status ${response.status}.`
    );
    if (inputType === "image") {
      return createUnavailableImageResult();
    }
    return {
      ...classify(content, inputType),
      analysisSource: "device-fallback",
    };
  } catch (error) {
    console.warn(
      `[VI3W API] Backend request failed: ${error instanceof Error ? error.message : String(error)}`
    );
    if (inputType === "image") {
      return createUnavailableImageResult();
    }
    return {
      ...classify(content, inputType),
      analysisSource: "device-fallback",
    };
  } finally {
    clearTimeout(timeoutId);
  }
}

function createUnavailableImageResult(): RiskResult {
  return {
    level: "medium",
    analysisSource: "unavailable",
    source: "Ảnh chụp / mã QR",
    chip: "CHƯA PHÂN TÍCH ĐƯỢC ẢNH",
    headline: "KHÔNG THỂ KẾT LUẬN",
    eyebrow: "CẦN KẾT NỐI MÁY CHỦ",
    summary: "Ảnh chưa được phân tích. Hãy kết nối lại và thử lần nữa; đừng coi đây là kết quả an toàn.",
    evidenceTitle: "Trạng thái phân tích",
    flags: ["Máy chủ chưa trả về kết quả phân tích ảnh."],
    stepsTitle: "Bạn nên làm gì",
    stepsSub: "Không thực hiện giao dịch dựa trên ảnh chưa được kiểm tra.",
    steps: [
      "Thử gửi lại ảnh khi có kết nối máy chủ.",
      "Không mở liên kết hoặc thanh toán qua QR khi chưa xác minh.",
    ],
  };
}

export interface UserReportPayload {
  content: string;
  input_type?: "text" | "image" | "url" | "qr";
  title?: string;
  risk_level?: string;
  identity_theft_risk?: boolean;
  reporter_note?: string;
  metadata?: Record<string, unknown>;
}

export interface UserReportResponse {
  success: boolean;
  message: string;
  report_id: number;
}

export interface CommunityKnowledgeItem {
  id: number;
  title: string;
  content: string;
  input_type: "text" | "url" | "qr" | "image";
  risk_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  identity_theft_risk: boolean;
  source: string;
  created_at: string;
}

export interface CommunityKnowledgeResponse {
  success: boolean;
  count: number;
  limit: number;
  offset: number;
  data: CommunityKnowledgeItem[];
}

/**
 * Submits an end-user fraud report to backend SQLite database (anonymized on backend).
 */
export async function submitUserReport(
  payload: UserReportPayload
): Promise<UserReportResponse> {
  const endpoint = `${BACKEND_CONFIG.API_BASE_URL}/api/report`;
  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`Report request failed with status ${response.status}.`);
    }

    const result: UserReportResponse = await response.json();
    if (!result.success || !result.report_id) {
      throw new Error(result.message || "The report was not saved.");
    }
    return result;
  } catch (error) {
    console.error("[VI3W API] Submit report failed:", error);
    throw error;
  }
}

/**
 * Retrieves community knowledge base items from backend.
 */
export async function getCommunityKnowledge(
  limit: number = 20,
  offset: number = 0,
  source?: string,
  riskLevel?: string
): Promise<CommunityKnowledgeResponse> {
  let url = `${BACKEND_CONFIG.API_BASE_URL}/api/knowledge?limit=${limit}&offset=${offset}`;
  if (source) url += `&source=${encodeURIComponent(source)}`;
  if (riskLevel) url += `&risk_level=${encodeURIComponent(riskLevel)}`;

  try {
    const res = await fetch(url);
    if (!res.ok) {
      throw new Error(`Knowledge request failed with status ${res.status}.`);
    }
    const result = (await res.json()) as CommunityKnowledgeResponse;
    if (!result.success || !Array.isArray(result.data)) {
      throw new Error("The community response has an invalid shape.");
    }
    return result;
  } catch (error) {
    console.error("[VI3W API] Fetch knowledge failed:", error);
    throw error;
  }
}

// Re-export all types so services/api.ts serves as a complete base layer
export * from "../types/fraud";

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
  // Set your local computer IP here:
  LAN_IP: "192.168.1.100",
  PORT: 8000,

  /**
   * Returns the base URL for the FastAPI backend.
   * Can also be overridden by EXPO_PUBLIC_API_URL in .env if defined.
   */
  get API_BASE_URL(): string {
    if (typeof process !== "undefined" && process.env?.EXPO_PUBLIC_API_URL) {
      return process.env.EXPO_PUBLIC_API_URL.replace(/\/$/, "");
    }
    return `http://${this.LAN_IP}:${this.PORT}`;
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
  const level = (data.riskLevel.toLowerCase() as RiskLevel) || "medium";
  const source =
    inputType === "image"
      ? "Ảnh chụp màn hình"
      : inputType === "qr"
      ? "Mã QR"
      : "Tin nhắn & Liên kết";

  let chip = `${data.riskLevel}  /  ${data.fraudType.replace("_", " ")}`;
  let headline = "CẦN THẬN TRỌNG";
  let summary = "Phát hiện một số dấu hiệu bất thường cần xác minh.";

  if (level === "critical") {
    chip = "CRITICAL  /  NGUY CƠ ĐÁNH CẮP DANH TÍNH";
    headline = "NGUY CƠ ĐẶC BIỆT CAO";
    summary =
      "Dấu hiệu rõ ràng của hành vi chiếm đoạt căn cước/sinh trắc học để vay tiền hoặc mở tài khoản trái phép.";
  } else if (level === "high") {
    chip = "HIGH  /  LỪA ĐẢO TỰ ĐỘNG";
    headline = "NGUY CƠ LỪA ĐẢO CAO";
    summary = "Dừng lại và kiểm tra kỹ trước khi nhấn vào liên kết hoặc làm theo hướng dẫn.";
  } else if (level === "low") {
    chip = "LOW  /  AN TOÀN";
    headline = "KHÔNG PHÁT HIỆN THẤY NGUY HIỂM";
    summary = "Nội dung an toàn, không có yêu cầu nhạy cảm.";
  }

  return {
    level,
    source,
    chip,
    headline,
    eyebrow: data.fraudType,
    summary,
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

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 14000); // Allow time for LLM analysis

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

    clearTimeout(timeoutId);

    if (response.ok) {
      const data: AnalyzeResponse = await response.json();
      if (data && data.riskLevel) {
        return mapBackendResponseToRiskResult(data, inputType);
      }
    }

    console.warn(
      `[API] Server responded with status ${response.status}. Using on-device fallback.`
    );
    return classify(content, inputType);
  } catch (error) {
    console.info(
      `[API] FastAPI backend unreachable at ${endpoint}. Using on-device cybersecurity advisor fallback: `,
      error instanceof Error ? error.message : String(error)
    );
    return classify(content, inputType);
  }
}

// Re-export all types so services/api.ts serves as a complete base layer
export * from "../types/fraud";

export type RiskLevel = "critical" | "high" | "medium" | "low";
export type BackendRiskLevel = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type FraudType = "IDENTITY_THEFT" | "SMS_PHISHING" | "QR_SCAM" | "OTHER";
export type InputKind = "text" | "qr" | "image";

export interface IdentityTheftRisk {
  title: string;
  body: string;
  exposedFields?: string[];
  loanApplicationRisk?: boolean;
}

export interface RiskResult {
  level: RiskLevel;
  analysisSource?: "backend" | "device-fallback" | "unavailable";
  source: string;
  chip: string;
  headline: string;
  eyebrow: string;
  summary: string;
  identity?: {
    title: string;
    body: string;
  };
  identityTheftRisk?: boolean;
  evidenceTitle: string;
  flags: string[];
  stepsTitle: string;
  stepsSub: string;
  steps: string[];
  explanation?: string;
  timestamp?: string;
  confidence?: number;
}

export interface Sample {
  id?: string;
  label: string;
  category?: string;
  tactics?: string;
  kind: InputKind;
  text: string;
}

export interface AnalyzePayload {
  input_type: "text" | "image" | "url";
  content: string; // text string, URL, or Base64-encoded image
}

export interface AnalyzeResponse {
  riskLevel: BackendRiskLevel;
  fraudType: FraudType;
  identityTheftRisk: boolean;
  reasons: string[];
  actionSteps: string[];
  explanation?: string;
}

export const RESULTS: Record<RiskLevel, RiskResult> = {
  critical: {
    level: "critical",
    source: "SMS & link",
    chip: "CRITICAL  /  IDENTITY THEFT",
    headline: "EXTREME RISK",
    eyebrow: "IDENTITY THEFT ALERT",
    summary: "Do not engage with this sender.",
    identity: {
      title: "IDENTITY THEFT &\nUNAUTHORIZED LOAN RISK",
      body: "Scammers are attempting to harvest your National ID (CCCD), selfie biometrics, and OTP to take out unauthorized loans or open shadow bank accounts in your name.",
    },
    identityTheftRisk: true,
    evidenceTitle: "Evidence & red flags",
    flags: [
      "Requests double-sided ID photos and face selfie.",
      "Domain vcb-digibank-online.com is NOT an official Vietcombank site.",
      'Uses urgent high-pressure language ("within 30 mins").',
    ],
    stepsTitle: "Take these steps now",
    stepsSub: "Your safety comes first. Check off each action.",
    steps: [
      "Do NOT transfer money or share ID/Selfie/OTP.",
      "Block this phone number / chat account immediately.",
      "If details were shared: Contact bank hotline to lock online loans & enable VNeID/CIC alerts.",
    ],
  },
  high: {
    level: "high",
    source: "SMS & link",
    chip: "HIGH  /  SMS PHISHING",
    headline: "HIGH FRAUD RISK",
    eyebrow: "SUSPICIOUS SENDER & LINK",
    summary: "Stop and verify before taking any action.",
    identity: undefined,
    identityTheftRisk: false,
    evidenceTitle: "Evidence & red flags",
    flags: [
      "Domain vcb-digibank-online.com is NOT an official Vietcombank site.",
      'Uses urgent high-pressure language ("within 30 mins").',
      "Asks you to open a link to restore bank access.",
    ],
    stepsTitle: "Take these steps now",
    stepsSub: "Do not act on instructions from this message.",
    steps: [
      "Do NOT transfer money or share ID/Selfie/OTP.",
      "Block this phone number / chat account immediately.",
      "If details were shared: Contact bank hotline to lock online loans & enable VNeID/CIC alerts.",
    ],
  },
  medium: {
    level: "medium",
    source: "QR code",
    chip: "MEDIUM  /  QR SCAM",
    headline: "PROCEED WITH\nCAUTION",
    eyebrow: "UNVERIFIED QR DESTINATION",
    summary: "Some signals need a closer look.",
    identity: undefined,
    identityTheftRisk: false,
    evidenceTitle: "What needs checking",
    flags: [
      "The QR code points to an unfamiliar payment page.",
      "The recipient identity could not be verified.",
      "No direct request for ID photos or OTP was detected.",
    ],
    stepsTitle: "Verify before you proceed",
    stepsSub: "A little caution can prevent a costly mistake.",
    steps: [
      "Check the QR destination before opening the link.",
      "Confirm the recipient through an official channel.",
      "Never enter your OTP or ID details on an unverified page.",
    ],
  },
  low: {
    level: "low",
    source: "SMS",
    chip: "LOW  /  AN TOÀN",
    headline: "NO KNOWN THREATS\nDETECTED",
    eyebrow: "NO IDENTITY THEFT INDICATORS",
    summary: "No suspicious patterns found in this sample.",
    identity: undefined,
    identityTheftRisk: false,
    evidenceTitle: "What we checked",
    flags: [
      "No requests for ID photos, face selfies, or OTP.",
      "No suspicious links were found in the message.",
      "No urgency, threats, or payment pressure detected.",
    ],
    stepsTitle: "Keep your guard up",
    stepsSub: "A low-risk result is not a guarantee of safety.",
    steps: [
      "Verify the sender if the message is unexpected.",
      "Use official bank apps and websites for transactions.",
      "Never share passwords, OTPs, or your full ID details.",
    ],
  },
};

export const SAMPLES: Sample[] = [
  {
    id: "identity_theft",
    label: "🪪 Đòi chụp CCCD & Face ID",
    category: "Thu thập CCCD & Vay tiền qua App",
    tactics: "Giả mạo ngân hàng thông báo giải ngân khoản vay, ép người dùng gửi ảnh CCCD 2 mặt, quét khuôn mặt và mã OTP.",
    kind: "text",
    text: "[Vietcombank] Thong bao: De hoan tat ho so giai ngan khoan vay tin dung 50.000.000 VND, quy khach vui long chup anh CCCD hai mat, quay video khuon mat va cung cap ma OTP ve he thong https://vcb-vaynhanh-online.com trong vong 30 phut.",
  },
  {
    id: "police_impersonation",
    label: "👮 Mạo danh Công an dọa bắt",
    category: "Mạo danh Cơ quan điều tra",
    tactics: "Tự xưng cán bộ Bộ Công an báo dính líu đường dây ma túy rửa tiền, ép chuyển tiền vào tài khoản tạm giữ để thanh tra.",
    kind: "text",
    text: "Toi la can bo Co quan Canh sat Dieu tra - Bo Cong an. Tai khoan cua ban dang lien quan den vu an rua tien xuyen quoc gia, da co lenh bat giam. Yeu cau ban chuyen ngay toan bo so tien vao tai khoan tam giu an toan cua co quan dieu tra de xac minh, neu khong se bi bat va phong toa tai khoan ngay lap tuc.",
  },
  {
    id: "bank_phishing",
    label: "🏦 SMS Brandname Ngân hàng giả",
    category: "Phishing tin nhắn & Đánh cắp tài khoản",
    tactics: "Giả mạo tin nhắn ngân hàng Techcombank thông báo phát hiện giao dịch bất thường 15 triệu, dụ bấm link lừa đảo để bảo mật.",
    kind: "text",
    text: "[Techcombank] Phat hien tai khoan cua ban phat sinh giao dich bat thuong 15.000.000 VND tai Ha Noi. Neu khong phai ban, vui long truy cap https://techcom-secure-banking.xyz/verify de huy giao dich va bao mat tai khoan ngay lap tuc.",
  },
  {
    id: "vietqr_scam",
    label: "📱 Mã VietQR chuyển tiền ma",
    category: "Lừa đảo thanh toán qua VietQR",
    tactics: "Mã QR thanh toán nhưng cài cắm nội dung yêu cầu chuyển tiền vào tài khoản tạm giữ để xác minh tài khoản.",
    kind: "qr",
    text: "00020101021238540010A000000727012400069704070110034567890208QRIBFTTA5303704540715000005802VN62250821chuyen tien de xac minh tai khoan tam giu6304E8A2",
  },
  {
    id: "family_emergency",
    label: "🚑 Giả con cấp cứu viện phí gấp",
    category: "Mạo danh người thân gặp tai nạn",
    tactics: "Thao túng tâm lý khẩn cấp thông báo con bị tai nạn nguy kịch ở bệnh viện Chợ Rẫy, ép phụ huynh chuyển tiền gấp đóng viện phí mổ.",
    kind: "text",
    text: "Me oi con dang di hoc thi bi tai nan giao thong dang cap cuu o benh vien Cho Ray. Bac si yeu cau phai nop tien vien phi gap 20 trieu de mo cap cuu, me chuyen gap vao so tai khoan nay cua bac si giup con khong con khong con thoi gian nua!",
  },
  {
    id: "protective_official",
    label: "🛡️ Cảnh báo thật từ Ngân hàng",
    category: "Tin nhắn cảnh báo chính thống (An toàn)",
    tactics: "Tin nhắn thật từ ngân hàng nhắc nhở khách hàng cảnh giác, tuyệt đối KHÔNG cung cấp OTP (dùng để kiểm thử khả năng chống báo động giả).",
    kind: "text",
    text: "[Vietcombank] Canh bao lua dao: Ngan hang tuyet doi KHONG bao gio yeu cau quy khach cung cap ma OTP, mat khau Internet Banking hay hinh anh CCCD qua dien thoai hoac link la. Hay canh giac de bao ve tai khoan cua ban.",
  },
];

export const CLIPBOARD_LINK = "http://vcb-digibank-online.com...";
export const CLIPBOARD_TEXT =
  "[Vietcombank] Your account has been locked. Open http://vcb-digibank-online.com within 30 mins to restore access.";

export function classify(text: string, kind: InputKind): RiskResult {
  const lower = text.toLowerCase();

  // 1. Protective / Security Warning Check (Chống báo động giả)
  const isProtective =
    /tuy[eệ]t d[oố]i kh[oô]ng|kh[oô]ng bao gi[oờ] y[eê]u c[aầ]u|c[aả]nh b[aá]o l[uừ]a d[aả]o|kh[oô]ng chia s[eẻ]|kh[oô]ng cung c[aấ]p/i.test(
      lower
    );
  if (isProtective) {
    return {
      ...RESULTS.low,
      summary: "Tin nhắn cảnh báo bảo mật chính thống từ ngân hàng. Không phát hiện yếu tố lừa đảo.",
    };
  }

  // 2. Identity Theft & Loan Fraud (Thu thập CCCD, Face ID, OTP, Vay tiền qua app)
  const isIdTheft =
    /cccd|cmnd|c[aă]n c[uướ]c|ch[uứ]ng minh|selfie|khu[oô]n m[aặ]t|face id|sinh tr[aá]c h[oọ]c|\botp\b|m[aã] x[aá]c|vay ti[eề]n|kho[aả]n vay|gi[aả]i ng[aâ]n/i.test(
      lower
    );
  if (isIdTheft) {
    return {
      ...RESULTS.critical,
      headline: "NGUY CƠ ĐÁNH CẮP DANH TÍNH",
      summary: "Phát hiện yêu cầu thu thập CCCD/Face ID/OTP nhằm mục đích mở tài khoản ma hoặc đăng ký khoản vay trái phép.",
      identityTheftRisk: true,
      identity: {
        title: "CẢNH BÁO ĐÁNH CẮP DANH TÍNH &\nVAY TIỀN TRÁI PHÉP",
        body: "Kẻ gian đang cố gắng chiếm đoạt hình ảnh CCCD, ảnh chân dung/Face ID hoặc mã OTP của bạn để mở tài khoản khống hoặc tạo khoản vay nợ mạo danh.",
      },
    };
  }

  // 3. Police / Authority Impersonation (Mạo danh Công an, Dọa bắt giam, Rửa tiền, Tài khoản tạm giữ)
  const isAuthorityScam =
    /c[oô]ng an|c[aả]nh s[aá]t|di[eề]u tra|vi[eệ]n ki[eể]m s[aá]t|l[eệ]nh b[aắ]t|r[uử]a ti[eề]n|t[aà]i kho[aả]n tam giu|t[aà]i kho[aả]n an to[aà]n|phong t[oả]a|b[oộ] c[oô]ng an/i.test(
      lower
    );
  if (isAuthorityScam) {
    return {
      ...RESULTS.critical,
      chip: "CRITICAL  /  MẠO DANH CÔNG AN",
      headline: "CẢNH BÁO MẠO DANH CÔNG AN",
      eyebrow: "DỌA BẮT GIAM & TỐNG TIỀN",
      summary: "Kẻ gian giả danh cơ quan điều tra đe dọa lệnh bắt giam và ép chuyển tiền vào 'tài khoản an toàn'. Cơ quan công an tuyệt đối không làm việc qua điện thoại hay yêu cầu chuyển tiền!",
      identityTheftRisk: true,
      identity: {
        title: "MẠO DANH CƠ QUAN PHÁP LUẬT &\nÉP CHUYỂN TIỀN TẠM GIỮ",
        body: "Công an và Viện kiểm sát KHÔNG BAO GIỜ yêu cầu người dân chuyển tiền vào 'tài khoản tạm giữ an toàn' để chứng minh vô tội. Đây là hành vi lừa đảo chiếm đoạt tài sản!",
      },
      flags: [
        "Tự xưng cán bộ điều tra / Bộ Công an dọa có lệnh bắt giam.",
        "Ép chuyển tiền vào tài khoản cá nhân được gọi là 'tài khoản tạm giữ an toàn'.",
        "Sử dụng áp lực tâm lý và đe dọa phong tỏa tài khoản ngay lập tức.",
      ],
    };
  }

  // 4. Family Emergency Scam (Mạo danh con cấp cứu, tai nạn)
  const isFamilyEmergency =
    /c[aấ]p c[uứ]u|tai n[aạ]n|vi[eệ]n ph[ií]|m[oổ] g[aấ]p|b[eệ]nh vi[eệ]n/i.test(
      lower
    );
  if (isFamilyEmergency) {
    return {
      ...RESULTS.high,
      chip: "HIGH  /  MẠO DANH CON CẤP CỨU",
      headline: "CẢNH BÁO LỪA ĐẢO VIỆN PHÍ",
      eyebrow: "THAO TÚNG TÂM LÝ KHẨN CẤP",
      summary: "Thủ đoạn giả mạo người thân bị tai nạn nguy kịch cần chuyển tiền viện phí mổ gấp. Hãy gọi trực tiếp cho người thân hoặc nhà trường để kiểm chứng trước khi chuyển tiền!",
      flags: [
        "Tạo tình huống tai nạn khẩn cấp để gây hoang mang tột độ.",
        "Yêu cầu chuyển tiền gấp vào số tài khoản lạ tự xưng của bác sĩ.",
        "Hối thúc không còn thời gian nhằm ngăn cản việc xác minh thông tin.",
      ],
    };
  }

  // 5. Phishing Links / Fake Banking Domains
  const isPhishing =
    /https?:\/\/|\.xyz|\.online|\.top|bit\.ly|tinyurl|giao d[iị]ch b[aấ]t th[uườ]ng|kh[oó]a t[aà]i kho[aả]n/i.test(
      lower
    );
  if (isPhishing) {
    return {
      ...RESULTS.high,
      chip: "HIGH  /  SMS PHISHING",
      headline: "ĐƯỜNG DẪN GIẢ MẠO NGÂN HÀNG",
      summary: "Tin nhắn chứa liên kết độc hại giả mạo giao diện ngân hàng nhằm chiếm quyền truy cập tài khoản.",
    };
  }

  // 6. QR Scam
  if (kind === "qr" || /chuy[eể]n ti[eề]n d[eể] x[aá]c minh/i.test(lower)) {
    return {
      ...RESULTS.medium,
      chip: "MEDIUM  /  VIETQR SCAM",
      headline: "MÃ QR CÓ NỘI DUNG NGHI VẤN",
      summary: "Mã QR chuyển tiền có nội dung bất thường, có dấu hiệu dẫn dụ chuyển tiền vào tài khoản trung gian.",
    };
  }

  return { ...RESULTS.low };
}

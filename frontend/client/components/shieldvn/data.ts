export type RiskLevel = "critical" | "high" | "medium" | "low";
export type InputKind = "text" | "qr" | "image";

export interface RiskResult {
  level: RiskLevel;
  source: string;
  chip: string;
  headline: string;
  eyebrow: string;
  summary: string;
  identity?: { title: string; body: string };
  evidenceTitle: string;
  flags: string[];
  stepsTitle: string;
  stepsSub: string;
  steps: string[];
}

export const RESULTS: Record<RiskLevel, RiskResult> = {
  critical: {
    level: "critical",
    source: "SMS & link",
    chip: "CRITICAL  /  3 RED FLAGS",
    headline: "EXTREME RISK",
    eyebrow: "IDENTITY THEFT ALERT",
    summary: "Do not engage with this sender.",
    identity: {
      title: "IDENTITY THEFT\nMANIPULATION DETECTED",
      body: "Scammers are attempting to steal your National ID/Face ID/OTP to open fraudulent accounts/loans.",
    },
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
    chip: "HIGH  /  3 RED FLAGS",
    headline: "HIGH FRAUD RISK",
    eyebrow: "SUSPICIOUS SENDER & LINK",
    summary: "Stop and verify before taking any action.",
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
    chip: "MEDIUM  /  VERIFY FIRST",
    headline: "PROCEED WITH\nCAUTION",
    eyebrow: "UNVERIFIED QR DESTINATION",
    summary: "Some signals need a closer look.",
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
    chip: "LOW  /  CHECKS COMPLETE",
    headline: "NO KNOWN THREATS\nDETECTED",
    eyebrow: "NO IDENTITY THEFT INDICATORS",
    summary: "No suspicious patterns found in this sample.",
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

export interface Sample {
  label: string;
  kind: InputKind;
  text: string;
}

export const SAMPLES: Sample[] = [
  {
    label: "Sample: Fake SMS",
    kind: "text",
    text: "[Vietcombank] Your account has been locked. Open http://vcb-digibank-online.com within 30 mins to restore access.",
  },
  {
    label: "Sample: ID Theft Request",
    kind: "text",
    text: "Vietcombank: to keep your account active, send double-sided ID photos and a face selfie, plus the OTP, via http://vcb-digibank-online.com within 30 mins.",
  },
  {
    label: "Sample: Unknown QR",
    kind: "qr",
    text: "QR code: https://secure-pay-transfer.example/pay",
  },
  {
    label: "Sample: Safe Link",
    kind: "text",
    text: "https://www.vietcombank.com.vn",
  },
];

export const CLIPBOARD_LINK = "http://vcb-digibank-online.com...";
export const CLIPBOARD_TEXT =
  "[Vietcombank] Your account has been locked. Open http://vcb-digibank-online.com within 30 mins to restore access.";

export function classify(text: string, kind: InputKind): RiskResult {
  if (kind === "qr") return RESULTS.medium;
  if (kind === "image") return { ...RESULTS.high, source: "Screenshot" };
  if (/otp|cccd|cmnd|selfie|căn cước|national id|face id|\bid\b/i.test(text))
    return RESULTS.critical;
  const official = /vietcombank\.com\.vn/i.test(text);
  if (
    !official &&
    /https?:\/\/|www\.|\.com|\.vn|bit\.ly|within \d+ min|urgent|locked/i.test(
      text,
    )
  )
    return RESULTS.high;
  return RESULTS.low;
}

# 🛡️ Anti-Fraud Personal Advisor (ShieldVn)

> **AI-Powered Mobile Protection Against High-Tech Financial Scams & Identity Theft in Vietnam**

[![Expo](https://img.shields.io/badge/Expo-SDK%2058-000020?style=flat-square&logo=expo&logoColor=white)](https://expo.dev/)
[![React Native](https://img.shields.io/badge/React%20Native-0.88-61DAFB?style=flat-square&logo=react&logoColor=black)](https://reactnative.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/AI%20Engine-Ollama%20(Qwen%202.5)-FF6F00?style=flat-square&logo=ollama&logoColor=white)](https://ollama.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.3+-3178C6?style=flat-square&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/NativeWind-Tailwind%20CSS-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white)](https://www.nativewind.dev/)

---

## 📖 Overview

**Anti-Fraud Personal Advisor** is a native mobile application and intelligent backend ecosystem engineered to safeguard everyday Vietnamese citizens against rampant digital fraud and social engineering threats. 

In Vietnam's evolving cybersecurity landscape, scammers frequently impersonate tax authorities, banks (e.g., Vietcombank, Techcombank, BIDV), law enforcement, or public utilities to siphon savings. Most critically, fraudsters increasingly orchestrate **identity theft manipulation**—tricking victims into sending double-sided National ID card photos (CCCD/CMND), biometric facial selfies, and one-time passwords (OTP) to open illicit bank accounts or secure unauthorized online shadow loans in the victim's name.

This application acts as a vigilant personal security advisor: users can quickly paste suspicious SMS text, scan unverified links, upload screenshots of chat conversations (Zalo, Telegram, Facebook Messenger), or inspect payment QR codes (VietQR). The app provides instantaneous threat assessments, risk scores, and step-by-step mitigation advice.

---

## ✨ Key Features

### 🔍 1. Multi-Input Detector
- **Suspicious SMS & Chat Analyzer**: Accepts raw text from SMS brandname spoofing, extortion chat logs, and fake job/investment solicitations.
- **Malicious URL Inspector**: Evaluates suspicious shortened links (bit.ly, tinyurl) and typosquatted banking domains (e.g., `vcb-digibank-online.com`).
- **Screenshot & Media OCR**: Supports picking or capturing screenshots directly from the mobile photo library with automatic Base64 encoding.
- **VietQR & Payment Code Scanner**: Analyzes destination account information and redirect links embedded within payment QR codes.
- **One-Tap Clipboard Detection**: Automatically detects URLs or phone numbers residing in the device clipboard for rapid verification before tapping.

### 🚨 2. Identity Protection Alert (Identity Theft & Loan Fraud)
- **High-Priority Flashing Red Warning**: Prominently alerts the victim when a message requests sensitive biometric or credential assets:
  - Double-sided CCCD / CMND images.
  - Video selfies / Face ID scans.
  - SMS OTPs or Smart OTPs.
- **Unauthorized Loan Warning**: Specifically detects patterns associated with illegal app loans (*vay tiền qua app*) or shadow banking accounts created using stolen credentials.
- **Instant Mitigation Playbook**: Provides an interactive checklist instructing users to immediately lock online lending features via banking apps, freeze cards, and activate CIC/VNeID credit alerts.

### 🧠 3. Multi-Layered Risk Analysis Architecture
- **Layer 1: Deterministic Heuristic Engine**: Microsecond-latency pattern matching detecting known phishing keywords, emergency pressure tactics (*"within 30 mins"*), and unauthorized identity collection cues.
- **Layer 2: Local LLM-Driven Reasoning**: Integrates **Qwen 2.5** via **Ollama**, fine-tuned with a Vietnamese Cybersecurity Expert persona to extract semantic nuance, manipulative psychology, and subtle fraud vectors.
- **Graceful Failover**: If network connectivity or Ollama is offline, the client seamlessly falls back to on-device rule-based evaluations to guarantee zero downtime.

---

## 🛠️ Tech Stack

| Domain | Technology | Purpose |
| :--- | :--- | :--- |
| **Mobile Client** | **React Native** (v0.88) | Native cross-platform mobile user interface |
| **Framework** | **Expo SDK** (v58) | Rapid deployment, universal modules, and Expo Go testing |
| **Styling** | **NativeWind** (Tailwind CSS) | Utility-first mobile styling and dark-mode themes |
| **Language** | **TypeScript** | Strict compile-time safety and typed data contracts |
| **Native APIs** | `expo-clipboard`, `expo-image-picker` | System clipboard reading & screenshot/camera image picking |
| **Vector Graphics**| `react-native-svg` | Native high-DPI vector icons |
| **Backend API** | **Python 3.10+** & **FastAPI** | High-performance asynchronous REST API |
| **Validation** | **Pydantic v2** | Request/response schema validation and serializing |
| **ASGI Server** | **Uvicorn** | Production-ready ASGI web server |
| **AI Inference** | **Ollama** (`qwen2.5`) | Local, privacy-first Large Language Model inference |

---

## 📂 Project Structure

```text
MOMO50/
├── backend/                        # Python FastAPI Backend
│   ├── main.py                     # FastAPI application, CORS, Ollama integration & heuristic fallback
│   ├── requirements.txt            # Python dependencies (FastAPI, uvicorn, requests, pydantic)
│   ├── .env.example                # Template for backend environment variables
│   └── .env                        # Local runtime environment configuration
│
├── frontend/                       # React Native Mobile Application (Expo)
│   ├── App.tsx                     # Main mobile root component & navigation state
│   ├── app.json                    # Expo project configuration & system permissions
│   ├── babel.config.js             # Babel config with NativeWind plugin
│   ├── tailwind.config.js          # Tailwind color palette & screen themes
│   ├── metro.config.js             # Metro bundler configuration
│   ├── package.json                # Mobile dependencies (Expo SDK 58, React 19, RN 0.88)
│   ├── tsconfig.json               # TypeScript configuration with React Native JSX
│   ├── declarations.d.ts           # Ambient type declarations for Expo modules
│   │
│   ├── components/                 # Pure React Native UI Components
│   │   ├── Icons.tsx               # Native vector SVG icons (react-native-svg)
│   │   ├── Scanner.tsx             # Home screen: Input, clipboard paste, image upload, sample chips
│   │   ├── Result.tsx              # Analysis card: Color-coded risk tier, evidence, checklist
│   │   ├── FlashingBanner.tsx      # Looped animated flashing red identity theft alert banner
│   │   ├── ProcessingModal.tsx     # Animated radar sweep scanning overlay
│   │   └── ReportModal.tsx         # Community fraud reporting dialog
│   │
│   ├── services/
│   │   └── api.ts                  # API base layer: LAN IP configuration & analyzeContent()
│   │
│   └── types/
│       └── fraud.ts                # TypeScript interfaces (RiskLevel, RiskResult, Sample, etc.)
│
├── package.json                    # Root package.json delegating convenience scripts
└── README.md                       # Project documentation
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Node.js** (v18.x or v20.x+) and **npm** / **pnpm**
- **Python** (v3.10+)
- **Ollama** installed from [ollama.com](https://ollama.com/)
- **Expo Go** app installed on your physical mobile phone ([iOS App Store](https://apps.apple.com/app/expo-go/id982107779) or [Google Play Store](https://play.google.com/store/apps/details?id=host.exp.exponent))

---

### Step 1: Start the Local AI Engine (Ollama)

Launch the Ollama daemon and pull the **Qwen 2.5** model:

```bash
# Pull and start the Qwen 2.5 model
ollama run qwen2.5
```

The Ollama API will now be listening locally at `http://127.0.0.1:11434`.

---

### Step 2: Set Up and Run the Python Backend (FastAPI)

1. Open a new terminal and navigate to the `backend/` folder:
   ```bash
   cd backend
   ```

2. (Optional) Create and activate a Python virtual environment:
   ```bash
   # Windows PowerShell
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure your `.env` file (pre-configured defaults in `.env.example`):
   ```ini
   OLLAMA_URL=http://127.0.0.1:11434
   MODEL_NAME=qwen2.5
   PORT=8000
   HOST=0.0.0.0
   ```

5. Launch the FastAPI server using Uvicorn:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

The backend is now live at `http://localhost:8000`. You can inspect the interactive OpenAPI documentation at `http://localhost:8000/docs`.

---

### Step 3: Configure Mobile LAN IP

To enable your physical phone running Expo Go to reach the FastAPI server:

1. Determine your computer's local Wi-Fi IPv4 address:
   - **Windows**: Run `ipconfig` (e.g., `192.168.1.50`).
   - **macOS / Linux**: Run `ifconfig` or `ip a` (e.g., `192.168.1.50`).

2. Update `LAN_IP` in `frontend/services/api.ts`:
   ```typescript
   export const BACKEND_CONFIG = {
     LAN_IP: "192.168.1.50", // Replace with your computer's IPv4 address
     PORT: 8000,
     // ...
   };
   ```

---

### Step 4: Run the Expo Mobile Application

1. Open another terminal and navigate into `frontend/`:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install --legacy-peer-deps
   ```

3. Start the Metro bundler:
   ```bash
   npx expo start -c
   ```

4. Open the App in **Expo Go**:
   - **Android**: Open the **Expo Go** app and tap **"Scan QR code"**.
   - **iOS (iPhone)**: Open the default **Camera** app, scan the terminal QR code, and tap the prompt to open in **Expo Go**.

> **Note for restricted networks:** If you are on a university, office, or public coffee shop Wi-Fi network that prevents device-to-device communication, start Expo in tunnel mode:
> ```bash
> npx expo start --tunnel
> ```

---

## 📡 API Reference

### `POST /api/analyze`

Submits text, URLs, or image data for automated fraud analysis.

#### Request Body
```json
{
  "input_type": "text",
  "content": "[Vietcombank] Tai khoan cua ban bi khoa. Vui long truy cap http://vcb-digibank-online.com de mo lai trong 30 phut."
}
```

#### Response Body (`200 OK`)
```json
{
  "riskLevel": "CRITICAL",
  "fraudType": "IDENTITY_THEFT",
  "identityTheftRisk": true,
  "reasons": [
    "Domain vcb-digibank-online.com is NOT an official Vietcombank portal.",
    "Requests double-sided National ID (CCCD) photos and Face ID biometrics.",
    "Employs psychological urgency ('within 30 mins') to prevent verification."
  ],
  "actionSteps": [
    "Do NOT share your National ID photos, face selfie, or OTP.",
    "Block this sender and report to telecom fraud prevention hotline 156 / 5656.",
    "Immediately contact your bank hotline to freeze online loan permissions."
  ]
}
```

---

## 🔒 Privacy & Security by Design

- **Zero Credential Persistence**: Input text and Base64 image data are processed strictly in-memory during request analysis and are never written to unencrypted disks.
- **Local AI Option**: By leveraging local Ollama instances, sensitive financial inquiries and screenshots can be analyzed without exposing user data to third-party cloud services.
- **Strict Anti-Phishing Guardrails**: The app explicitly warns users to *never* input actual passwords or live banking OTPs into verification fields.

---

## 📄 License

This project is released under the **MIT License**. Feel free to use, modify, and distribute for non-commercial and commercial purposes.

---

*Stay protected. Check before you tap!* 🛡️

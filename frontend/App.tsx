import React, { useState, useCallback } from "react";
import {
  StyleSheet,
  Alert,
  SafeAreaView,
  Platform,
  StatusBar as RNStatusBar,
} from "react-native";

import { Scanner } from "./components/Scanner";
import { Result } from "./components/Result";
import { ProcessingModal } from "./components/ProcessingModal";
import { ReportModal } from "./components/ReportModal";
import { HistoryModal } from "./components/HistoryModal";

import {
  CLIPBOARD_TEXT,
  BackendRiskLevel,
  InputKind,
  RiskResult,
  Sample,
} from "./types/fraud";
import { analyzeContent, submitUserReport } from "./services/api";
import { ScanHistoryItem, saveScanHistory } from "./services/storage";

export default function App() {
  const [text, setText] = useState<string>("");
  const [lastAnalyzedContent, setLastAnalyzedContent] = useState<string>("");
  const [lastAnalyzedKind, setLastAnalyzedKind] = useState<InputKind>("text");
  const [pendingResult, setPendingResult] = useState<RiskResult | null>(null);
  const [activeResult, setActiveResult] = useState<RiskResult | null>(null);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [isReporting, setIsReporting] = useState<boolean>(false);
  const [isHistoryVisible, setIsHistoryVisible] = useState<boolean>(false);

  // Trigger fraud analysis with backend API connection + heuristic fallback
  const startAnalysis = async (content: string, kind: InputKind) => {
    setIsProcessing(true);
    setLastAnalyzedContent(content);
    setLastAnalyzedKind(kind);
    try {
      const riskData = await analyzeContent(kind, content);
      setPendingResult(riskData);

      // Save scan to local device history (max 10 items)
      try {
        await saveScanHistory({
          input_type: kind,
          preview: content.length > 90 ? `${content.substring(0, 87)}...` : content,
          risk_level: riskData.level.toUpperCase() as BackendRiskLevel,
          identity_theft_risk: Boolean(riskData.identityTheftRisk),
          result: riskData,
        });
      } catch {
        Alert.alert(
          "Không lưu được lịch sử",
          "Phân tích vẫn hoàn tất nhưng lịch sử quét chưa được lưu trên thiết bị."
        );
      }
    } catch (error) {
      console.error("[VI3W] Analysis failure:", error);
      Alert.alert(
        "Analysis Warning",
        "Could not contact server. Falling back to on-device security checks."
      );
    }
  };

  // Called when radar/processing animation completes
  const handleFinishProcessing = useCallback(() => {
    setIsProcessing(false);
    if (pendingResult) {
      setActiveResult(pendingResult);
      setPendingResult(null);
    }
  }, [pendingResult]);

  // Handle manual input text scan
  const handleAnalyzeText = () => {
    if (!text.trim()) {
      Alert.alert(
        "Input Required",
        "Please paste or type a suspicious SMS, phone number, or link to analyze."
      );
      return;
    }
    startAnalysis(text.trim(), "text");
  };

  // Handle clipboard quick action
  const handleAnalyzeClipboard = () => {
    setText(CLIPBOARD_TEXT);
    startAnalysis(CLIPBOARD_TEXT, "text");
  };

  // Handle QR code action
  const handleQrScan = () => {
    startAnalysis("QR_CODE: https://secure-pay-transfer.example/pay", "qr");
  };

  // Handle image / screenshot upload with Base64 payload
  const handleImageUploaded = (base64OrUri: string, rawUri?: string) => {
    setText(`[Image Attached] ${rawUri || "Screenshot"}`);
    startAnalysis(base64OrUri, "image");
  };

  // Handle sample chips: Fill the input box, wait for user to press "ANALYZE RISK NOW"
  const handleSampleSelect = (sample: Sample) => {
    setText(sample.text);
  };

  const handleBackToScanner = () => {
    setActiveResult(null);
  };

  // Submit user report to backend SQLite database
  const handleSaveReport = async () => {
    setIsReporting(false);
    try {
      const reportPayload = {
        content: lastAnalyzedContent || text || "Nghi vấn lừa đảo từ người dùng",
        input_type: lastAnalyzedKind,
        title: activeResult?.eyebrow || "Báo cáo nghi vấn từ người dùng",
        risk_level: activeResult?.level?.toUpperCase() || "UNKNOWN",
        identity_theft_risk: Boolean(activeResult?.identityTheftRisk),
        reporter_note: activeResult?.summary || "",
        metadata: {
          flags: activeResult?.flags || [],
        },
      };

      await submitUserReport(reportPayload);
      Alert.alert(
        "Báo cáo thành công",
        "Cảm ơn bạn! Thông tin ẩn danh đã được ghi nhận vào CSDL cộng đồng để hỗ trợ huấn luyện AI bảo vệ mọi người."
      );
    } catch (error) {
      console.error("[VI3W] Report submission failed:", error);
      Alert.alert(
        "Không gửi được báo cáo",
        "Không thể lưu báo cáo vào máy chủ. Vui lòng kiểm tra kết nối và thử lại."
      );
    }
  };

  const handleSelectHistoryScan = (item: ScanHistoryItem) => {
    setLastAnalyzedContent(item.preview);
    setLastAnalyzedKind(item.input_type);
    setActiveResult(item.result);
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <RNStatusBar barStyle="light-content" />

      {activeResult ? (
        <Result
          result={activeResult}
          onBack={handleBackToScanner}
          onReport={() => setIsReporting(true)}
        />
      ) : (
        <Scanner
          value={text}
          onChange={setText}
          onAnalyze={handleAnalyzeText}
          onAnalyzeClipboard={handleAnalyzeClipboard}
          onQr={handleQrScan}
          onImage={handleImageUploaded}
          onSample={handleSampleSelect}
          onOpenHistory={() => setIsHistoryVisible(true)}
        />
      )}

      {/* Live Processing Radar Modal */}
      <ProcessingModal
        visible={isProcessing}
        onDone={handleFinishProcessing}
      />

      {/* Community Fraud Report Modal */}
      <ReportModal
        visible={isReporting}
        onCancel={() => setIsReporting(false)}
        onSave={handleSaveReport}
      />

      {/* Local Scan History Modal */}
      <HistoryModal
        visible={isHistoryVisible}
        onClose={() => setIsHistoryVisible(false)}
        onSelectScan={handleSelectHistoryScan}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: "#0F172A",
    paddingTop: Platform.OS === "android" ? RNStatusBar.currentHeight : 0,
  },
});


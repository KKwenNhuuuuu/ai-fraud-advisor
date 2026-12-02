import React, { useState } from "react";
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
import { CommunityModal } from "./components/CommunityModal";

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
  const [activeResult, setActiveResult] = useState<RiskResult | null>(null);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [isReporting, setIsReporting] = useState<boolean>(false);
  const [isHistoryVisible, setIsHistoryVisible] = useState<boolean>(false);
  const [isCommunityVisible, setIsCommunityVisible] = useState<boolean>(false);
  const [isHistoricalResult, setIsHistoricalResult] = useState<boolean>(false);

  // Analyze input, then dismiss the processing overlay when the request completes.
  const startAnalysis = async (content: string, kind: InputKind) => {
    setIsProcessing(true);
    setLastAnalyzedContent(content);
    setLastAnalyzedKind(kind);
    setIsHistoricalResult(false);
    try {
      const riskData = await analyzeContent(kind, content);
      setActiveResult(riskData);

      // Save scan to local device history (max 10 items)
      if (riskData.analysisSource !== "unavailable") {
        try {
          await saveScanHistory({
            input_type: kind,
            preview: kind === "image"
              ? "Ảnh hoặc mã QR đã phân tích"
              : content.length > 90
                ? `${content.substring(0, 87)}...`
                : content,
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
      }
    } catch (error) {
      console.error("[VI3W] Analysis failure:", error);
      Alert.alert(
        "Không thể phân tích",
        error instanceof Error ? error.message : "Vui lòng thử lại."
      );
    } finally {
      setIsProcessing(false);
    }
  };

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

  // Handle image / screenshot upload with Base64 payload
  const handleImageUploaded = (base64Image: string) => {
    setText("[Ảnh đã chọn]");
    startAnalysis(base64Image, "image");
  };

  // Handle sample chips: Fill the input box, wait for user to press "ANALYZE RISK NOW"
  const handleSampleSelect = (sample: Sample) => {
    setText(sample.text);
  };

  const handleBackToScanner = () => {
    setActiveResult(null);
    setIsHistoricalResult(false);
  };

  // Submit user report to backend SQLite database
  const handleSaveReport = async () => {
    try {
      const reportContent = lastAnalyzedKind === "image"
        ? [
            "Ảnh/QR đã được phân tích.",
            activeResult?.summary,
            ...(activeResult?.flags || []),
          ].filter(Boolean).join("\n")
        : lastAnalyzedContent;
      const reportPayload = {
        content: reportContent || text || "Nghi vấn lừa đảo từ người dùng",
        input_type: lastAnalyzedKind,
        title: activeResult?.eyebrow || "Báo cáo nghi vấn từ người dùng",
        risk_level: activeResult?.level?.toUpperCase() || "UNKNOWN",
        identity_theft_risk: Boolean(activeResult?.identityTheftRisk),
        reporter_note: activeResult?.summary || "",
        metadata: {
          flags: activeResult?.flags || [],
          analysis_source: activeResult?.analysisSource || "unknown",
        },
      };

      await submitUserReport(reportPayload);
      setIsReporting(false);
      Alert.alert(
        "Đã ghi nhận báo cáo",
        "Báo cáo đã được lưu để đội ngũ xem xét, hỗ trợ tra cứu hoặc chuẩn bị dữ liệu. Báo cáo không tự động huấn luyện AI."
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
    setIsHistoricalResult(true);
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <RNStatusBar barStyle="light-content" />

      {activeResult ? (
        <Result
          result={activeResult}
          onBack={handleBackToScanner}
          onReport={
            isHistoricalResult || activeResult.analysisSource === "unavailable"
              ? undefined
              : () => setIsReporting(true)
          }
        />
      ) : (
        <Scanner
          value={text}
          onChange={setText}
          onAnalyze={handleAnalyzeText}
          onAnalyzeClipboard={handleAnalyzeClipboard}
          onImage={handleImageUploaded}
          onSample={handleSampleSelect}
          onOpenHistory={() => setIsHistoryVisible(true)}
          onOpenCommunity={() => setIsCommunityVisible(true)}
        />
      )}

      {/* Live Processing Radar Modal */}
      <ProcessingModal
        visible={isProcessing}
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
      <CommunityModal
        visible={isCommunityVisible}
        onClose={() => setIsCommunityVisible(false)}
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


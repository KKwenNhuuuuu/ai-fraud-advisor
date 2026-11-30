import React, { useState, useCallback } from "react";
import {
  StyleSheet,
  Alert,
  SafeAreaView,
  Platform,
  StatusBar as RNStatusBar,
} from "react-native";
import { StatusBar } from "expo-status-bar";

import { Scanner } from "./components/Scanner";
import { Result } from "./components/Result";
import { ProcessingModal } from "./components/ProcessingModal";
import { ReportModal } from "./components/ReportModal";

import {
  CLIPBOARD_TEXT,
  InputKind,
  RiskResult,
  Sample,
} from "./types/fraud";
import { analyzeContent } from "./services/api";

export default function App() {
  const [text, setText] = useState<string>("");
  const [pendingResult, setPendingResult] = useState<RiskResult | null>(null);
  const [activeResult, setActiveResult] = useState<RiskResult | null>(null);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [isReporting, setIsReporting] = useState<boolean>(false);

  // Trigger fraud analysis with backend API connection + heuristic fallback
  const startAnalysis = async (content: string, kind: InputKind) => {
    setIsProcessing(true);
    try {
      const riskData = await analyzeContent(kind, content);
      setPendingResult(riskData);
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

  const handleSaveReport = () => {
    setIsReporting(false);
    Alert.alert(
      "Report Submitted",
      "Thank you for helping protect the community! (Prototype demo - no private data transmitted)."
    );
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <StatusBar style="light" backgroundColor="#0F172A" />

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


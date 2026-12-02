import React, { useState } from "react";
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  Alert,
} from "react-native";
import * as Clipboard from "expo-clipboard";
import * as ImagePicker from "expo-image-picker";
import {
  ShieldCheckIcon,
  LinkIcon,
  BoltIcon,
  ClipboardIcon,
  QrIcon,
  ImageIcon,
  LockIcon,
} from "./Icons";
import { CLIPBOARD_LINK, SAMPLES, Sample } from "../types/fraud";

interface ScannerProps {
  value: string;
  onChange: (text: string) => void;
  onAnalyze: () => void;
  onAnalyzeClipboard: () => void;
  onImage: (base64OrUri: string, rawUri?: string) => void;
  onSample: (sample: Sample) => void;
  onOpenHistory?: () => void;
  onOpenCommunity?: () => void;
}

export const Scanner: React.FC<ScannerProps> = ({
  value,
  onChange,
  onAnalyze,
  onAnalyzeClipboard,
  onImage,
  onSample,
  onOpenHistory,
  onOpenCommunity,
}) => {
  const [selectedSample, setSelectedSample] = useState<Sample | null>(null);

  const handleSelectSample = (sample: Sample) => {
    setSelectedSample(sample);
    onChange(sample.text);
    onSample(sample);
  };

  // Handles reading text from device clipboard using expo-clipboard
  const handlePasteClipboard = async () => {
    try {
      const hasString = await Clipboard.hasStringAsync();
      if (!hasString) {
        Alert.alert("Clipboard Empty", "No text was found in your clipboard.");
        return;
      }
      const copied = await Clipboard.getStringAsync();
      if (copied) {
        onChange(copied);
      }
    } catch (error) {
      Alert.alert(
        "Clipboard Error",
        "Could not read from clipboard: " +
          (error instanceof Error ? error.message : String(error))
      );
    }
  };

  // Handles picking screenshots / photo from device using expo-image-picker with base64 support
  const handleUploadScreenshot = async () => {
    try {
      const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (status !== "granted") {
        Alert.alert(
          "Permission Required",
          "VI3W needs permission to access your photo library to inspect screenshots."
        );
        return;
      }

      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: false,
        quality: 0.8,
        base64: true, // Support converting images to Base64 strings
      });

      if (!result.canceled && result.assets && result.assets.length > 0) {
        const asset = result.assets[0];
        if (!asset.base64) {
          Alert.alert("Không đọc được ảnh", "Vui lòng chọn ảnh khác và thử lại.");
          return;
        }
        const base64String = `data:${asset.mimeType || "image/jpeg"};base64,${asset.base64}`;

        onImage(base64String, asset.uri);
      }
    } catch (error) {
      Alert.alert(
        "Image Picker Error",
        "Failed to select image: " +
          (error instanceof Error ? error.message : String(error))
      );
    }
  };

  // Handles camera capture / QR code photo scan
  const handleScanQr = async () => {
    try {
      const { status } = await ImagePicker.requestCameraPermissionsAsync();
      if (status !== "granted") {
        Alert.alert(
          "Permission Required",
          "Camera permission is required to scan QR codes or suspicious documents."
        );
        return;
      }

      const result = await ImagePicker.launchCameraAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: false,
        quality: 0.8,
        base64: true,
      });

      if (!result.canceled && result.assets && result.assets.length > 0) {
        const asset = result.assets[0];
        if (!asset.base64) {
          Alert.alert("Không đọc được ảnh", "Vui lòng chụp lại mã QR và thử lại.");
          return;
        }
        const base64String = `data:${asset.mimeType || "image/jpeg"};base64,${asset.base64}`;
        onImage(base64String, asset.uri);
      }
    } catch (error) {
      Alert.alert(
        "Không thể quét ảnh",
        error instanceof Error ? error.message : "Vui lòng thử lại."
      );
    }
  };

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.contentContainer}
      showsVerticalScrollIndicator={false}
      keyboardShouldPersistTaps="handled"
    >
      {/* Top Header */}
      <View style={styles.header}>
        <View style={styles.branding}>
          <View style={styles.logoBadge}>
            <ShieldCheckIcon size={24} color="#34D399" />
          </View>
          <View style={styles.brandTextWrapper}>
            <Text style={styles.brandTitle}>VI3W</Text>
            <Text style={styles.brandSubtitle}>AI FRAUD ADVISOR</Text>
          </View>
        </View>

        <View style={styles.headerRight}>
          {onOpenHistory && (
            <TouchableOpacity
              style={styles.historyBtn}
              activeOpacity={0.75}
              onPress={onOpenHistory}
            >
              <Text style={styles.historyIconText}>🕒</Text>
              <Text style={styles.historyBtnText}>Lịch sử</Text>
            </TouchableOpacity>
          )}
          {onOpenCommunity && (
            <TouchableOpacity
              style={styles.historyBtn}
              activeOpacity={0.75}
              onPress={onOpenCommunity}
            >
              <Text style={styles.historyBtnText}>Cộng đồng</Text>
            </TouchableOpacity>
          )}

          <View style={styles.statusPill}>
            <View style={styles.statusDot} />
            <Text style={styles.statusText}>Sẵn sàng</Text>
          </View>
        </View>
      </View>

      {/* Main Heading */}
      <Text style={styles.mainTitle}>
        Pause. Check.{"\n"}Stay protected.
      </Text>
      <Text style={styles.mainSubtitle}>One scan. A safer next step.</Text>

      {/* Clipboard Link Detection Banner */}
      <View style={styles.clipboardBanner}>
        <View style={styles.bannerHeader}>
          <LinkIcon size={18} color="#FDE68A" />
          <Text style={styles.bannerLabel}>LINK DETECTED IN CLIPBOARD</Text>
        </View>
        <Text style={styles.bannerLinkText} numberOfLines={1}>
          {CLIPBOARD_LINK}
        </Text>
        <View style={styles.bannerActions}>
          <TouchableOpacity
            style={styles.analyzeNowBtn}
            activeOpacity={0.8}
            onPress={onAnalyzeClipboard}
          >
            <Text style={styles.analyzeNowText}>Analyze Now</Text>
            <BoltIcon size={14} color="#FDE68A" />
          </TouchableOpacity>
          <Text style={styles.bannerHintText}>Check before you tap</Text>
        </View>
      </View>

      {/* Main Input Section */}
      <View style={styles.inputCard}>
        <Text style={styles.inputSectionLabel}>
          WHAT WOULD YOU LIKE TO CHECK?
        </Text>

        {/* Selected Sample Scenario & Tactics Info Box */}
        {selectedSample && (
          <View style={styles.sampleDetailsBanner}>
            <View style={styles.sampleDetailsHeader}>
              <View style={styles.sampleCategoryBadge}>
                <Text style={styles.sampleCategoryBadgeText}>
                  {selectedSample.category || "KỊCH BẢN MẪU"}
                </Text>
              </View>
              <TouchableOpacity
                onPress={() => setSelectedSample(null)}
                hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
              >
                <Text style={styles.sampleCloseBtn}>✕ Đóng</Text>
              </TouchableOpacity>
            </View>

            <Text style={styles.sampleTacticsTitle}>Thủ đoạn & Kịch bản lừa đảo:</Text>
            <Text style={styles.sampleTacticsBody}>
              {selectedSample.tactics || selectedSample.label}
            </Text>

            <View style={styles.sampleActionHint}>
              <Text style={styles.sampleActionHintText}>
                👉 Nội dung mẫu đã được nạp bên dưới. Nhấn "ANALYZE RISK NOW" để AI quét rủi ro.
              </Text>
            </View>
          </View>
        )}

        <View style={styles.textInputContainer}>
          <TextInput
            style={styles.textInput}
            value={value}
            onChangeText={(txt) => {
              onChange(txt);
              if (!txt.trim()) setSelectedSample(null);
            }}
            placeholder="Paste SMS, chat logs, phone numbers, or suspicious links here..."
            placeholderTextColor="#64748B"
            multiline
            textAlignVertical="top"
          />

          <View style={styles.inputBottomBar}>
            {value.length > 0 ? (
              <TouchableOpacity
                onPress={() => {
                  onChange("");
                  setSelectedSample(null);
                }}
                hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
              >
                <Text style={styles.clearBtnText}>Clear</Text>
              </TouchableOpacity>
            ) : (
              <View />
            )}

            <TouchableOpacity
              style={styles.pasteClipboardBtn}
              activeOpacity={0.8}
              onPress={handlePasteClipboard}
            >
              <ClipboardIcon size={14} color="#22D3EE" />
              <Text style={styles.pasteClipboardText}>Paste from Clipboard</Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Media Buttons: QR & Screenshot Upload with Base64 */}
        <View style={styles.mediaButtonGrid}>
          <TouchableOpacity
            style={styles.mediaBtn}
            activeOpacity={0.75}
            onPress={handleScanQr}
          >
            <QrIcon size={24} color="#22D3EE" />
            <Text style={styles.mediaBtnText}>Scan / QR Code</Text>
          </TouchableOpacity>

          <View style={styles.mediaDivider} />

          <TouchableOpacity
            style={styles.mediaBtn}
            activeOpacity={0.75}
            onPress={handleUploadScreenshot}
          >
            <ImageIcon size={24} color="#22D3EE" />
            <Text style={styles.mediaBtnText}>Upload Screenshot</Text>
          </TouchableOpacity>
        </View>

        {/* Primary CTA Button */}
        <TouchableOpacity
          style={styles.primaryAnalyzeBtn}
          activeOpacity={0.85}
          onPress={onAnalyze}
        >
          <ShieldCheckIcon size={22} color="#0F172A" />
          <Text style={styles.primaryAnalyzeBtnText}>ANALYZE RISK NOW</Text>
        </TouchableOpacity>
      </View>

      {/* Sample Horizontal Selector */}
      <Text style={styles.sampleSectionLabel}>TRY A SAMPLE</Text>
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        contentContainerStyle={styles.sampleScrollContainer}
      >
        {SAMPLES.map((s) => {
          const isSelected = selectedSample?.label === s.label;
          return (
            <TouchableOpacity
              key={s.label}
              style={[
                styles.sampleChip,
                isSelected && styles.sampleChipActive,
              ]}
              activeOpacity={0.75}
              onPress={() => handleSelectSample(s)}
            >
              <Text
                style={[
                  styles.sampleChipText,
                  isSelected && styles.sampleChipTextActive,
                ]}
              >
                {s.label}
              </Text>
            </TouchableOpacity>
          );
        })}
      </ScrollView>

      {/* Trust Footer */}
      <View style={styles.footer}>
        <View style={styles.footerTrustRow}>
          <LockIcon size={15} color="#94A3B8" />
          <Text style={styles.footerTrustText}>
            Private by design. Powered by AI.
          </Text>
        </View>
        <Text style={styles.footerDisclaimer}>
          AI can make mistakes. Always verify with your bank.
        </Text>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#0F172A",
  },
  contentContainer: {
    paddingHorizontal: 20,
    paddingTop: 16,
    paddingBottom: 40,
  },
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    height: 48,
  },
  headerRight: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
  },
  historyBtn: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#1E293B",
    paddingVertical: 5,
    paddingHorizontal: 9,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: "#334155",
  },
  historyIconText: {
    fontSize: 12,
    marginRight: 4,
  },
  historyBtnText: {
    color: "#E2E8F0",
    fontSize: 11,
    fontWeight: "600",
  },
  branding: {
    flexDirection: "row",
    alignItems: "center",
  },
  logoBadge: {
    width: 42,
    height: 42,
    borderRadius: 14,
    backgroundColor: "#123C43",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 10,
  },
  brandTextWrapper: {
    justifyContent: "center",
  },
  brandTitle: {
    color: "#F8FAFC",
    fontSize: 22,
    fontWeight: "800",
    lineHeight: 26,
  },
  brandSubtitle: {
    color: "#94A3B8",
    fontSize: 9,
    fontWeight: "700",
    letterSpacing: 0.6,
  },
  statusPill: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#103431",
    paddingVertical: 5,
    paddingHorizontal: 10,
    borderRadius: 14,
  },
  statusDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: "#34D399",
    marginRight: 6,
  },
  statusText: {
    color: "#34D399",
    fontSize: 10,
    fontWeight: "600",
  },
  mainTitle: {
    color: "#F8FAFC",
    fontSize: 32,
    fontWeight: "800",
    lineHeight: 38,
    marginTop: 28,
  },
  mainSubtitle: {
    color: "#94A3B8",
    fontSize: 14,
    marginTop: 8,
  },
  clipboardBanner: {
    marginTop: 22,
    backgroundColor: "#252B30",
    borderRadius: 18,
    borderWidth: 1,
    borderColor: "#716536",
    padding: 14,
  },
  bannerHeader: {
    flexDirection: "row",
    alignItems: "center",
  },
  bannerLabel: {
    color: "#FDE68A",
    fontSize: 10,
    fontWeight: "700",
    marginLeft: 8,
    letterSpacing: 0.5,
  },
  bannerLinkText: {
    color: "#F8FAFC",
    fontSize: 12,
    fontWeight: "500",
    marginTop: 8,
  },
  bannerActions: {
    flexDirection: "row",
    alignItems: "center",
    marginTop: 10,
  },
  analyzeNowBtn: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#3F3C28",
    paddingHorizontal: 12,
    paddingVertical: 5,
    borderRadius: 8,
    marginRight: 12,
  },
  analyzeNowText: {
    color: "#FDE68A",
    fontSize: 11,
    fontWeight: "700",
    marginRight: 4,
  },
  bannerHintText: {
    color: "#94A3B8",
    fontSize: 10,
  },
  inputCard: {
    marginTop: 20,
    backgroundColor: "#152136",
    borderRadius: 22,
    borderWidth: 1,
    borderColor: "#334155",
    padding: 16,
  },
  inputSectionLabel: {
    color: "#94A3B8",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 0.5,
    marginBottom: 10,
  },
  textInputContainer: {
    backgroundColor: "#0F172A",
    borderRadius: 14,
    borderWidth: 1,
    borderColor: "#1E293B",
    padding: 12,
    minHeight: 140,
    justifyContent: "space-between",
  },
  textInput: {
    color: "#F8FAFC",
    fontSize: 13,
    lineHeight: 19,
    minHeight: 80,
    padding: 0,
  },
  inputBottomBar: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: 8,
  },
  clearBtnText: {
    color: "#94A3B8",
    fontSize: 11,
    fontWeight: "600",
  },
  pasteClipboardBtn: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#203247",
    paddingVertical: 6,
    paddingHorizontal: 10,
    borderRadius: 8,
  },
  pasteClipboardText: {
    color: "#22D3EE",
    fontSize: 11,
    fontWeight: "700",
    marginLeft: 6,
  },
  mediaButtonGrid: {
    flexDirection: "row",
    alignItems: "center",
    height: 78,
    borderRadius: 14,
    borderWidth: 1,
    borderStyle: "dashed",
    borderColor: "#475569",
    marginTop: 14,
  },
  mediaBtn: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    height: "100%",
  },
  mediaBtnText: {
    color: "#F8FAFC",
    fontSize: 11,
    fontWeight: "600",
    marginTop: 6,
  },
  mediaDivider: {
    width: 1,
    height: 44,
    backgroundColor: "#334155",
  },
  primaryAnalyzeBtn: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "#34D399",
    height: 52,
    borderRadius: 14,
    marginTop: 16,
  },
  primaryAnalyzeBtnText: {
    color: "#0F172A",
    fontSize: 13,
    fontWeight: "800",
    letterSpacing: 0.5,
    marginLeft: 8,
  },
  sampleSectionLabel: {
    color: "#94A3B8",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 0.5,
    marginTop: 24,
    marginBottom: 10,
  },
  sampleScrollContainer: {
    paddingRight: 20,
    gap: 8,
  },
  sampleChip: {
    backgroundColor: "#1E293B",
    borderRadius: 18,
    borderWidth: 1,
    borderColor: "#334155",
    paddingHorizontal: 14,
    paddingVertical: 8,
  },
  sampleChipActive: {
    backgroundColor: "#1E3A4B",
    borderColor: "#22D3EE",
  },
  sampleChipText: {
    color: "#F8FAFC",
    fontSize: 11,
    fontWeight: "600",
  },
  sampleChipTextActive: {
    color: "#22D3EE",
    fontWeight: "700",
  },
  sampleDetailsBanner: {
    backgroundColor: "#111E33",
    borderRadius: 14,
    borderWidth: 1,
    borderColor: "#1E3E5B",
    padding: 12,
    marginBottom: 12,
  },
  sampleDetailsHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 6,
  },
  sampleCategoryBadge: {
    backgroundColor: "rgba(34, 211, 238, 0.15)",
    paddingVertical: 3,
    paddingHorizontal: 8,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: "rgba(34, 211, 238, 0.3)",
  },
  sampleCategoryBadgeText: {
    color: "#22D3EE",
    fontSize: 10,
    fontWeight: "700",
  },
  sampleCloseBtn: {
    color: "#94A3B8",
    fontSize: 13,
    fontWeight: "700",
    paddingHorizontal: 4,
  },
  sampleTacticsTitle: {
    color: "#FDE68A",
    fontSize: 11,
    fontWeight: "700",
    marginTop: 4,
  },
  sampleTacticsBody: {
    color: "#E2E8F0",
    fontSize: 11,
    lineHeight: 16,
    marginTop: 2,
  },
  sampleActionHint: {
    marginTop: 8,
    paddingTop: 6,
    borderTopWidth: 1,
    borderTopColor: "#1E334D",
  },
  sampleActionHintText: {
    color: "#34D399",
    fontSize: 10,
    fontWeight: "600",
  },
  footer: {
    marginTop: 32,
    alignItems: "center",
  },
  footerTrustRow: {
    flexDirection: "row",
    alignItems: "center",
  },
  footerTrustText: {
    color: "#94A3B8",
    fontSize: 11,
    marginLeft: 6,
  },
  footerDisclaimer: {
    color: "#64748B",
    fontSize: 10,
    marginTop: 4,
    textAlign: "center",
  },
});


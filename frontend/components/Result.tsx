import React, { useState } from "react";
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
} from "react-native";
import {
  BackIcon,
  ShieldCheckIcon,
  AlertIcon,
  CrossIcon,
  CheckIcon,
} from "./Icons";
import { FlashingBanner } from "./FlashingBanner";
import { RiskLevel, RiskResult } from "../types/fraud";

interface ResultProps {
  result: RiskResult;
  onBack: () => void;
  onReport?: () => void;
}

interface ThemeConfig {
  bannerBg: string;
  borderColor: string;
  chipBg: string;
  chipTextColor: string;
  accent: string;
  summaryColor: string;
  flagType: "cross" | "alert" | "check";
}

const THEME: Record<RiskLevel, ThemeConfig> = {
  critical: {
    bannerBg: "#381B28",
    borderColor: "#7F1D1D",
    chipBg: "#DC2626",
    chipTextColor: "#FFFFFF",
    accent: "#FCA5A5",
    summaryColor: "#FECACA",
    flagType: "cross",
  },
  high: {
    bannerBg: "#38251F",
    borderColor: "#9A4C2E",
    chipBg: "#EA580C",
    chipTextColor: "#0F172A",
    accent: "#FDBA74",
    summaryColor: "#D7E5E1",
    flagType: "cross",
  },
  medium: {
    bannerBg: "#332C1A",
    borderColor: "#79622B",
    chipBg: "#CA8A04",
    chipTextColor: "#0F172A",
    accent: "#FDE68A",
    summaryColor: "#D7E5E1",
    flagType: "alert",
  },
  low: {
    bannerBg: "#153328",
    borderColor: "#25644A",
    chipBg: "#16A34A",
    chipTextColor: "#0F172A",
    accent: "#86EFAC",
    summaryColor: "#D7E5E1",
    flagType: "check",
  },
};

const FLAG_COLOR: Record<RiskLevel, string> = {
  critical: "#F87171",
  high: "#FDBA74",
  medium: "#FDE68A",
  low: "#86EFAC",
};

export const Result: React.FC<ResultProps> = ({ result, onBack, onReport }) => {
  const theme = THEME[result.level];
  const [checked, setChecked] = useState<boolean[]>(() =>
    result.steps.map(() => false)
  );

  const isSevere = result.level === "critical" || result.level === "high";

  // Check if identity theft / unauthorized loan risk is present
  const hasIdentityTheftRisk = result.identityTheftRisk === true;

  const renderFlagIcon = () => {
    const color = FLAG_COLOR[result.level];
    if (theme.flagType === "cross") return <CrossIcon size={16} color={color} />;
    if (theme.flagType === "check") return <CheckIcon size={16} color={color} />;
    return <AlertIcon size={16} color={color} />;
  };

  const toggleCheck = (index: number) => {
    setChecked((prev) => prev.map((val, idx) => (idx === index ? !val : val)));
  };

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.contentContainer}
      showsVerticalScrollIndicator={false}
    >
      {/* Header with Back Button */}
      <View style={styles.header}>
        <TouchableOpacity
          style={styles.backBtn}
          activeOpacity={0.75}
          onPress={onBack}
          hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
        >
          <BackIcon size={20} color="#F8FAFC" />
        </TouchableOpacity>
        <View style={styles.headerTitleWrapper}>
          <Text style={styles.headerTitle}>Analysis result</Text>
          <Text style={styles.headerSubtitle}>
            {result.source} · Just now
          </Text>
        </View>
      </View>

      <View style={styles.mainContent}>
        {/* Color-Coded Risk Card */}
        <View
          style={[
            styles.riskCard,
            {
              backgroundColor: theme.bannerBg,
              borderColor: theme.borderColor,
            },
          ]}
        >
          {/* Level Chip */}
          <View
            style={[
              styles.levelChip,
              { backgroundColor: theme.chipBg },
            ]}
          >
            <Text
              style={[
                styles.levelChipText,
                { color: theme.chipTextColor },
              ]}
            >
              {result.chip}
            </Text>
          </View>

          {/* Headline & Icon */}
          <View style={styles.headlineRow}>
            <View style={styles.levelIconWrapper}>
              {result.level === "low" ? (
                <ShieldCheckIcon size={26} color={theme.accent} />
              ) : (
                <AlertIcon size={26} color={theme.accent} />
              )}
            </View>
            <Text style={styles.headlineText}>{result.headline}</Text>
          </View>

          {/* Eyebrow & Summary */}
          <Text style={[styles.eyebrowText, { color: theme.accent }]}>
            {result.eyebrow}
          </Text>
          <Text style={[styles.summaryText, { color: theme.summaryColor }]}>
            {result.summary}
          </Text>
          {result.explanation ? (
            <View style={styles.explanationBox}>
              <Text style={styles.explanationTitle}>Giải thích từ AI</Text>
              <Text style={styles.explanationText}>{result.explanation}</Text>
            </View>
          ) : null}
          <Text style={styles.analysisSource}>
            {result.analysisSource === "backend"
              ? "Kết quả từ máy chủ"
              : result.analysisSource === "device-fallback"
                ? "Kết quả tham khảo trên thiết bị · Máy chủ chưa phản hồi"
                : result.analysisSource === "unavailable"
                  ? "Chưa có kết quả phân tích"
                  : ""}
          </Text>
        </View>

        {/* PROMINENT FLASHING RED BANNER FOR IDENTITY THEFT & UNAUTHORIZED LOAN RISKS */}
        {hasIdentityTheftRisk && (
          <FlashingBanner identity={result.identity} />
        )}

        {/* Suspicious Factors / Evidence Section */}
        <View style={styles.evidenceCard}>
          <Text style={styles.evidenceTitle}>{result.evidenceTitle}</Text>
          {result.flags.map((flag, idx) => (
            <View key={idx} style={styles.flagRow}>
              <View style={styles.flagIconContainer}>{renderFlagIcon()}</View>
              <Text style={styles.flagText}>{flag}</Text>
            </View>
          ))}
        </View>

        {/* Recommended Follow-up Actions Checklist */}
        <View style={styles.stepsCard}>
          <Text style={styles.stepsTitle}>{result.stepsTitle}</Text>
          <Text style={styles.stepsSub}>{result.stepsSub}</Text>

          <View style={styles.stepsList}>
            {result.steps.map((step, idx) => {
              const isChecked = checked[idx];
              return (
                <TouchableOpacity
                  key={idx}
                  style={styles.stepItem}
                  activeOpacity={0.8}
                  onPress={() => toggleCheck(idx)}
                >
                  <View
                    style={[
                      styles.checkbox,
                      isChecked && styles.checkboxActive,
                    ]}
                  >
                    {isChecked && <CheckIcon size={12} color="#0F172A" />}
                  </View>
                  <Text
                    style={[
                      styles.stepText,
                      isChecked && styles.stepTextChecked,
                    ]}
                  >
                    {step}
                  </Text>
                </TouchableOpacity>
              );
            })}
          </View>
        </View>
      </View>

      {/* Action Buttons */}
      <View style={styles.bottomActions}>
        {onReport ? (
          <>
            <TouchableOpacity
              style={[
                styles.reportButton,
                isSevere ? styles.reportButtonSevere : styles.reportButtonNormal,
              ]}
              activeOpacity={0.85}
              onPress={onReport}
            >
              <AlertIcon size={18} color={isSevere ? "#FFFFFF" : "#94A3B8"} />
              <Text
                style={[
                  styles.reportButtonText,
                  isSevere && styles.reportButtonTextWhite,
                ]}
              >
                Báo cáo vụ này
              </Text>
            </TouchableOpacity>
            <Text style={styles.reportHintText}>
              Báo cáo được lưu để xem xét, không tự động huấn luyện AI.
            </Text>
          </>
        ) : null}

        <TouchableOpacity
          style={[
            styles.scanAnotherButton,
            result.level === "low"
              ? styles.scanAnotherButtonLow
              : styles.scanAnotherButtonDefault,
          ]}
          activeOpacity={0.85}
          onPress={onBack}
        >
          <Text
            style={[
              styles.scanAnotherButtonText,
              result.level === "low" && styles.scanAnotherButtonTextDark,
            ]}
          >
            Scan Another
          </Text>
        </TouchableOpacity>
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
    alignItems: "center",
    height: 48,
  },
  backBtn: {
    width: 40,
    height: 40,
    borderRadius: 12,
    backgroundColor: "#1E293B",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 12,
  },
  headerTitleWrapper: {
    justifyContent: "center",
  },
  headerTitle: {
    color: "#F8FAFC",
    fontSize: 18,
    fontWeight: "700",
  },
  headerSubtitle: {
    color: "#94A3B8",
    fontSize: 11,
    marginTop: 1,
  },
  mainContent: {
    marginTop: 20,
    gap: 16,
  },
  riskCard: {
    borderRadius: 20,
    borderWidth: 1.5,
    padding: 18,
  },
  levelChip: {
    alignSelf: "flex-start",
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 7,
    marginBottom: 12,
  },
  levelChipText: {
    fontSize: 9,
    fontWeight: "800",
    letterSpacing: 0.5,
  },
  headlineRow: {
    flexDirection: "row",
    alignItems: "center",
  },
  levelIconWrapper: {
    marginRight: 10,
  },
  headlineText: {
    color: "#F8FAFC",
    fontSize: 22,
    fontWeight: "800",
    flex: 1,
    lineHeight: 28,
  },
  eyebrowText: {
    fontSize: 11,
    fontWeight: "700",
    marginTop: 8,
    letterSpacing: 0.5,
  },
  summaryText: {
    fontSize: 12,
    lineHeight: 18,
    marginTop: 4,
  },
  explanationBox: {
    marginTop: 12,
    padding: 12,
    borderRadius: 12,
    backgroundColor: "rgba(15, 23, 42, 0.55)",
  },
  explanationTitle: {
    color: "#5EEAD4",
    fontSize: 11,
    fontWeight: "700",
    marginBottom: 5,
  },
  explanationText: {
    color: "#CBD5E1",
    fontSize: 12,
    lineHeight: 18,
  },
  analysisSource: {
    color: "#94A3B8",
    fontSize: 10,
    marginTop: 10,
  },
  evidenceCard: {
    backgroundColor: "#1E293B",
    borderRadius: 18,
    padding: 18,
  },
  evidenceTitle: {
    color: "#F8FAFC",
    fontSize: 15,
    fontWeight: "700",
    marginBottom: 12,
  },
  flagRow: {
    flexDirection: "row",
    alignItems: "flex-start",
    marginBottom: 10,
  },
  flagIconContainer: {
    marginTop: 2,
    marginRight: 10,
  },
  flagText: {
    color: "#DDE5EF",
    fontSize: 12,
    lineHeight: 18,
    flex: 1,
  },
  stepsCard: {
    gap: 8,
  },
  stepsTitle: {
    color: "#F8FAFC",
    fontSize: 18,
    fontWeight: "700",
  },
  stepsSub: {
    color: "#94A3B8",
    fontSize: 11,
    marginBottom: 6,
  },
  stepsList: {
    gap: 8,
  },
  stepItem: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#152136",
    borderRadius: 12,
    padding: 12,
  },
  checkbox: {
    width: 20,
    height: 20,
    borderRadius: 5,
    borderWidth: 1.5,
    borderColor: "#64748B",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 12,
  },
  checkboxActive: {
    backgroundColor: "#34D399",
    borderColor: "#34D399",
  },
  stepText: {
    color: "#E2E8F0",
    fontSize: 12,
    lineHeight: 17,
    flex: 1,
  },
  stepTextChecked: {
    color: "#64748B",
    textDecorationLine: "line-through",
  },
  bottomActions: {
    marginTop: 28,
  },
  reportButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    height: 48,
    borderRadius: 12,
  },
  reportButtonSevere: {
    backgroundColor: "#DC2626",
  },
  reportButtonNormal: {
    backgroundColor: "#1E293B",
    borderWidth: 1,
    borderColor: "#475569",
  },
  reportButtonText: {
    color: "#CBD5E1",
    fontSize: 13,
    fontWeight: "700",
    marginLeft: 8,
  },
  reportButtonTextWhite: {
    color: "#FFFFFF",
  },
  reportHintText: {
    color: "#64748B",
    fontSize: 10,
    textAlign: "center",
    marginTop: 8,
  },
  scanAnotherButton: {
    height: 44,
    borderRadius: 12,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 14,
  },
  scanAnotherButtonLow: {
    backgroundColor: "#34D399",
  },
  scanAnotherButtonDefault: {
    backgroundColor: "#1E293B",
    borderWidth: 1,
    borderColor: "#334155",
  },
  scanAnotherButtonText: {
    color: "#F8FAFC",
    fontSize: 13,
    fontWeight: "700",
  },
  scanAnotherButtonTextDark: {
    color: "#0F172A",
  },
});


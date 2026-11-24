import React, { useEffect, useRef } from "react";
import { View, Text, Animated, StyleSheet } from "react-native";
import { ShieldAlertIcon } from "./Icons";
import { IdentityTheftRisk } from "../types/fraud";

interface FlashingBannerProps {
  identity?: {
    title: string;
    body: string;
  } | IdentityTheftRisk;
}

export const FlashingBanner: React.FC<FlashingBannerProps> = ({ identity }) => {
  const pulseAnim = useRef(new Animated.Value(0.4)).current;

  useEffect(() => {
    const animation = Animated.loop(
      Animated.sequence([
        Animated.timing(pulseAnim, {
          toValue: 1,
          duration: 700,
          useNativeDriver: true,
        }),
        Animated.timing(pulseAnim, {
          toValue: 0.35,
          duration: 700,
          useNativeDriver: true,
        }),
      ])
    );
    animation.start();

    return () => animation.stop();
  }, [pulseAnim]);

  const title =
    identity?.title || "IDENTITY THEFT &\nUNAUTHORIZED LOAN ALERT";
  const body =
    identity?.body ||
    "Scammers are attempting to steal your National ID (CCCD), facial biometric data, and OTP to apply for unauthorized loans or hijack banking accounts.";

  return (
    <View style={styles.container}>
      {/* Flashing animated pulsing glow border */}
      <Animated.View
        style={[
          styles.glowBorder,
          {
            opacity: pulseAnim,
          },
        ]}
      />

      <View style={styles.content}>
        <View style={styles.headerRow}>
          <View style={styles.iconContainer}>
            <ShieldAlertIcon size={24} color="#EF4444" />
          </View>
          <View style={styles.titleWrapper}>
            <Text style={styles.alertLabel}>CRITICAL SECURITY WARNING</Text>
            <Text style={styles.title}>{title}</Text>
          </View>
        </View>

        <Text style={styles.bodyText}>{body}</Text>

        <View style={styles.highlightPill}>
          <Text style={styles.highlightText}>
            DO NOT SHARE: CCCD/ID PHOTOS • FACE SELFIE • BANK OTP
          </Text>
        </View>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    position: "relative",
    borderRadius: 18,
    backgroundColor: "#2A141A",
    borderWidth: 1.5,
    borderColor: "#DC2626",
    overflow: "hidden",
    marginVertical: 4,
  },
  glowBorder: {
    ...StyleSheet.absoluteFillObject,
    borderRadius: 18,
    borderWidth: 2,
    borderColor: "#EF4444",
    backgroundColor: "rgba(220, 38, 38, 0.08)",
  },
  content: {
    padding: 16,
  },
  headerRow: {
    flexDirection: "row",
    alignItems: "flex-start",
  },
  iconContainer: {
    marginTop: 2,
    marginRight: 10,
  },
  titleWrapper: {
    flex: 1,
  },
  alertLabel: {
    color: "#F87171",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 0.6,
    marginBottom: 2,
  },
  title: {
    color: "#FCA5A5",
    fontSize: 14,
    fontWeight: "800",
    lineHeight: 19,
  },
  bodyText: {
    color: "#F1CBD0",
    fontSize: 12,
    lineHeight: 18,
    marginTop: 10,
  },
  highlightPill: {
    marginTop: 12,
    backgroundColor: "rgba(239, 68, 68, 0.2)",
    paddingVertical: 6,
    paddingHorizontal: 10,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "rgba(239, 68, 68, 0.4)",
  },
  highlightText: {
    color: "#FCA5A5",
    fontSize: 9,
    fontWeight: "700",
    textAlign: "center",
  },
});


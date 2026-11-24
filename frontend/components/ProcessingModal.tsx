import React, { useEffect, useState } from "react";
import { View, Text, StyleSheet, Modal, Animated } from "react-native";
import { ShieldCheckIcon } from "./Icons";

const MESSAGES = [
  "Extracting text & URLs...",
  "Checking Identity Theft indicators...",
  "Detecting unauthorized loan signals...",
  "Generating AI Agent recommendations...",
];

interface ProcessingModalProps {
  visible: boolean;
  onDone: () => void;
}

export const ProcessingModal: React.FC<ProcessingModalProps> = ({
  visible,
  onDone,
}) => {
  const [step, setStep] = useState(0);
  const spinValue = React.useRef(new Animated.Value(0)).current;

  useEffect(() => {
    if (!visible) {
      setStep(0);
      return;
    }

    const interval = setInterval(() => {
      setStep((prev) => prev + 1);
    }, 700);

    const spinAnimation = Animated.loop(
      Animated.timing(spinValue, {
        toValue: 1,
        duration: 2200,
        useNativeDriver: true,
      })
    );
    spinAnimation.start();

    return () => {
      clearInterval(interval);
      spinAnimation.stop();
    };
  }, [visible, spinValue]);

  useEffect(() => {
    if (visible && step >= MESSAGES.length) {
      onDone();
    }
  }, [step, visible, onDone]);

  if (!visible) return null;

  const progressPercent = Math.min(
    100,
    Math.round(((step + 1) / MESSAGES.length) * 100)
  );

  const spin = spinValue.interpolate({
    inputRange: [0, 1],
    outputRange: ["0deg", "360deg"],
  });

  return (
    <Modal transparent visible={visible} animationType="fade">
      <View style={styles.overlay}>
        <View style={styles.card}>
          <View style={styles.badge}>
            <Text style={styles.badgeText}>AI ANALYSIS LIVE</Text>
          </View>

          {/* Scanner Visual Circles */}
          <View style={styles.scannerContainer}>
            <View style={[styles.circle, { width: 170, height: 170 }]} />
            <View style={[styles.circle, { width: 120, height: 120 }]} />
            <View style={[styles.circle, { width: 70, height: 70 }]} />

            {/* Radar Crosshair lines */}
            <View style={styles.lineHorizontal} />
            <View style={styles.lineVertical} />

            {/* Rotating radar sweep */}
            <Animated.View
              style={[
                styles.sweepContainer,
                {
                  transform: [{ rotate: spin }],
                },
              ]}
            >
              <View style={styles.sweepLine} />
            </Animated.View>

            {/* Central Shield Icon */}
            <View style={styles.centerShield}>
              <ShieldCheckIcon size={28} color="#5EEAD4" />
            </View>
          </View>

          <Text style={styles.title}>Checking every signal</Text>
          <Text style={styles.stepMessage}>
            {MESSAGES[Math.min(step, MESSAGES.length - 1)]}
          </Text>

          {/* Progress Bar */}
          <View style={styles.progressBarBackground}>
            <View
              style={[
                styles.progressBarFill,
                { width: `${progressPercent}%` },
              ]}
            />
          </View>

          <Text style={styles.subtext}>
            Stay here. Your fraud analysis results are on the way.
          </Text>
        </View>
      </View>
    </Modal>
  );
};

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: "rgba(7, 15, 32, 0.92)",
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 20,
  },
  card: {
    width: "100%",
    maxWidth: 360,
    backgroundColor: "#111F33",
    borderRadius: 24,
    borderWidth: 1,
    borderColor: "#245162",
    paddingVertical: 24,
    paddingHorizontal: 20,
    alignItems: "center",
  },
  badge: {
    height: 26,
    paddingHorizontal: 16,
    backgroundColor: "#103C3D",
    borderRadius: 13,
    justifyContent: "center",
    alignItems: "center",
  },
  badgeText: {
    color: "#5EEAD4",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 0.5,
  },
  scannerContainer: {
    width: 180,
    height: 180,
    justifyContent: "center",
    alignItems: "center",
    marginVertical: 18,
    position: "relative",
  },
  circle: {
    position: "absolute",
    borderRadius: 100,
    borderWidth: 1,
    borderColor: "rgba(34, 211, 238, 0.25)",
    backgroundColor: "rgba(34, 211, 238, 0.02)",
  },
  lineHorizontal: {
    position: "absolute",
    width: 170,
    height: 1,
    backgroundColor: "#164452",
  },
  lineVertical: {
    position: "absolute",
    height: 170,
    width: 1,
    backgroundColor: "#164452",
  },
  sweepContainer: {
    position: "absolute",
    width: 180,
    height: 180,
    justifyContent: "center",
    alignItems: "center",
  },
  sweepLine: {
    width: 2,
    height: 70,
    backgroundColor: "#34D399",
    position: "absolute",
    top: 20,
    borderRadius: 1,
  },
  centerShield: {
    width: 54,
    height: 54,
    borderRadius: 18,
    backgroundColor: "#103F43",
    justifyContent: "center",
    alignItems: "center",
    zIndex: 2,
  },
  title: {
    color: "#F8FAFC",
    fontSize: 20,
    fontWeight: "700",
    textAlign: "center",
    marginTop: 4,
  },
  stepMessage: {
    color: "#5EEAD4",
    fontSize: 13,
    fontWeight: "500",
    textAlign: "center",
    marginTop: 8,
    minHeight: 20,
  },
  progressBarBackground: {
    width: "100%",
    height: 4,
    backgroundColor: "#273B50",
    borderRadius: 2,
    overflow: "hidden",
    marginTop: 20,
  },
  progressBarFill: {
    height: "100%",
    backgroundColor: "#34D399",
    borderRadius: 2,
  },
  subtext: {
    color: "#94A3B8",
    fontSize: 11,
    textAlign: "center",
    marginTop: 14,
  },
});


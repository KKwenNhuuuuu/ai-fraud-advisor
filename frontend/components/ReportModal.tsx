import React from "react";
import { View, Text, StyleSheet, Modal, TouchableOpacity } from "react-native";

interface ReportModalProps {
  visible: boolean;
  onSave: () => void;
  onCancel: () => void;
}

export const ReportModal: React.FC<ReportModalProps> = ({
  visible,
  onSave,
  onCancel,
}) => {
  if (!visible) return null;

  return (
    <Modal transparent visible={visible} animationType="slide">
      <View style={styles.overlay}>
        <View style={styles.card}>
          <Text style={styles.badgeText}>COMMUNITY SAFETY</Text>

          <Text style={styles.title}>Share a fraud report</Text>
          <Text style={styles.subtitle}>
            Help warn others about a suspicious sender, scam link, or impersonation attempt.
          </Text>

          <View style={styles.tipBox}>
            <Text style={styles.tipTitle}>Share signals, not personal data.</Text>
            <Text style={styles.tipDescription}>
              Include the suspicious URL, phone number, and manipulative tactics. Never include ID card photos, account numbers, passwords, or OTPs.
            </Text>
          </View>

          <TouchableOpacity
            style={styles.saveButton}
            activeOpacity={0.85}
            onPress={onSave}
          >
            <Text style={styles.saveButtonText}>Save Report</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.cancelButton}
            activeOpacity={0.7}
            onPress={onCancel}
          >
            <Text style={styles.cancelButtonText}>Cancel</Text>
          </TouchableOpacity>

          <Text style={styles.footerNote}>
            PROTOTYPE PREVIEW · NO DATA IS SUBMITTED
          </Text>
        </View>
      </View>
    </Modal>
  );
};

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: "rgba(7, 15, 32, 0.9)",
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 20,
  },
  card: {
    width: "100%",
    maxWidth: 360,
    backgroundColor: "#152136",
    borderRadius: 24,
    borderWidth: 1,
    borderColor: "#334155",
    paddingTop: 24,
    paddingBottom: 20,
    paddingHorizontal: 22,
  },
  badgeText: {
    color: "#5EEAD4",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 0.6,
  },
  title: {
    color: "#F8FAFC",
    fontSize: 22,
    fontWeight: "800",
    marginTop: 12,
  },
  subtitle: {
    color: "#CBD5E1",
    fontSize: 13,
    lineHeight: 18,
    marginTop: 8,
  },
  tipBox: {
    backgroundColor: "#0F172A",
    borderRadius: 14,
    padding: 14,
    marginTop: 18,
    borderWidth: 1,
    borderColor: "#1E293B",
  },
  tipTitle: {
    color: "#F8FAFC",
    fontSize: 12,
    fontWeight: "700",
  },
  tipDescription: {
    color: "#94A3B8",
    fontSize: 11,
    lineHeight: 16,
    marginTop: 6,
  },
  saveButton: {
    backgroundColor: "#34D399",
    height: 48,
    borderRadius: 12,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 22,
  },
  saveButtonText: {
    color: "#0F172A",
    fontSize: 14,
    fontWeight: "700",
  },
  cancelButton: {
    height: 40,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 8,
  },
  cancelButtonText: {
    color: "#94A3B8",
    fontSize: 13,
    fontWeight: "600",
  },
  footerNote: {
    color: "#64748B",
    fontSize: 9,
    fontWeight: "600",
    textAlign: "center",
    marginTop: 16,
    letterSpacing: 0.5,
  },
});


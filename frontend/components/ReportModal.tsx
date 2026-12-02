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
          <Text style={styles.badgeText}>AN TOÀN CỘNG ĐỒNG</Text>

          <Text style={styles.title}>Báo cáo vụ nghi lừa đảo</Text>
          <Text style={styles.subtitle}>
            Chia sẻ dấu hiệu về người gửi đáng ngờ, đường dẫn lừa đảo hoặc hành vi mạo danh để cảnh báo cộng đồng.
          </Text>

          <View style={styles.tipBox}>
            <Text style={styles.tipTitle}>Báo cáo này sẽ được gửi lên máy chủ.</Text>
            <Text style={styles.tipDescription}>
              Hãy tránh gửi CCCD, mật khẩu, OTP hoặc dữ liệu riêng tư. Hệ thống sẽ cố gắng ẩn một số thông tin trước khi lưu, nhưng không thể đảm bảo nhận diện mọi dữ liệu nhạy cảm.
            </Text>
          </View>

          <TouchableOpacity
            style={styles.saveButton}
            activeOpacity={0.85}
            onPress={onSave}
          >
            <Text style={styles.saveButtonText}>Gửi báo cáo</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.cancelButton}
            activeOpacity={0.7}
            onPress={onCancel}
          >
            <Text style={styles.cancelButtonText}>Hủy</Text>
          </TouchableOpacity>

          <Text style={styles.footerNote}>
            BÁO CÁO ĐƯỢC LƯU ĐỂ XEM XÉT, KHÔNG TỰ ĐỘNG HUẤN LUYỆN AI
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


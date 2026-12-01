import React, { useState, useEffect } from "react";
import {
  View,
  Text,
  StyleSheet,
  Modal,
  TouchableOpacity,
  ScrollView,
  Alert,
} from "react-native";
import { ScanHistoryItem, getScanHistory, clearScanHistory } from "../services/storage";

interface HistoryModalProps {
  visible: boolean;
  onClose: () => void;
  onSelectScan: (item: ScanHistoryItem) => void;
}

export const HistoryModal: React.FC<HistoryModalProps> = ({
  visible,
  onClose,
  onSelectScan,
}) => {
  const [history, setHistory] = useState<ScanHistoryItem[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (visible) {
      loadHistory();
    }
  }, [visible]);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const items = await getScanHistory();
      setHistory(items);
    } catch {
      Alert.alert(
        "Không tải được lịch sử",
        "Không thể đọc lịch sử quét từ bộ nhớ thiết bị."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleClearHistory = () => {
    Alert.alert(
      "Xóa lịch sử quét",
      "Bạn có chắc chắn muốn xóa toàn bộ lịch sử quét cá nhân trên thiết bị này không?",
      [
        { text: "Hủy", style: "cancel" },
        {
          text: "Xóa hết",
          style: "destructive",
          onPress: async () => {
            try {
              await clearScanHistory();
              setHistory([]);
            } catch {
              Alert.alert(
                "Không xóa được lịch sử",
                "Vui lòng thử lại sau."
              );
            }
          },
        },
      ]
    );
  };

  const formatTime = (isoString: string) => {
    try {
      const d = new Date(isoString);
      return `${d.getHours().toString().padStart(2, "0")}:${d
        .getMinutes()
        .toString()
        .padStart(2, "0")} - ${d.getDate()}/${d.getMonth() + 1}/${d.getFullYear()}`;
    } catch {
      return isoString;
    }
  };

  const getRiskBadgeColor = (risk: string) => {
    switch (risk?.toUpperCase()) {
      case "CRITICAL":
        return { bg: "#450a0a", border: "#ef4444", text: "#f87171" };
      case "HIGH":
        return { bg: "#431407", border: "#f97316", text: "#fb923c" };
      case "MEDIUM":
        return { bg: "#422006", border: "#eab308", text: "#facc15" };
      case "LOW":
      default:
        return { bg: "#052e16", border: "#22c55e", text: "#4ade80" };
    }
  };

  if (!visible) return null;

  return (
    <Modal transparent visible={visible} animationType="slide">
      <View style={styles.overlay}>
        <View style={styles.card}>
          <View style={styles.headerRow}>
            <View>
              <Text style={styles.badgeText}>LƯU TRỮ TRÊN THIẾT BỊ</Text>
              <Text style={styles.title}>Lịch sử quét ({history.length}/10)</Text>
            </View>
            {history.length > 0 && (
              <TouchableOpacity
                onPress={handleClearHistory}
                style={styles.clearBtn}
                activeOpacity={0.7}
              >
                <Text style={styles.clearBtnText}>Xóa tất cả</Text>
              </TouchableOpacity>
            )}
          </View>

          <Text style={styles.subtitle}>
            Tối đa 10 lượt kiểm tra gần nhất được lưu an toàn trên máy của bạn.
          </Text>

          <ScrollView style={styles.listContainer} showsVerticalScrollIndicator={false}>
            {loading ? (
              <View style={styles.emptyContainer}>
                <Text style={styles.emptyText}>Đang tải lịch sử...</Text>
              </View>
            ) : history.length === 0 ? (
              <View style={styles.emptyContainer}>
                <Text style={styles.emptyTitle}>Chưa có lượt quét nào</Text>
                <Text style={styles.emptyText}>
                  Các nội dung tin nhắn, liên kết hoặc mã QR bạn phân tích sẽ xuất hiện tại đây để xem lại.
                </Text>
              </View>
            ) : (
              history.map((item) => {
                const badge = getRiskBadgeColor(item.risk_level);
                return (
                  <TouchableOpacity
                    key={item.id}
                    style={styles.historyCard}
                    activeOpacity={0.8}
                    onPress={() => {
                      onSelectScan(item);
                      onClose();
                    }}
                  >
                    <View style={styles.cardTopRow}>
                      <View
                        style={[
                          styles.riskBadge,
                          {
                            backgroundColor: badge.bg,
                            borderColor: badge.border,
                          },
                        ]}
                      >
                        <Text style={[styles.riskBadgeText, { color: badge.text }]}>
                          {item.risk_level}
                        </Text>
                      </View>

                      {item.identity_theft_risk && (
                        <View style={styles.idTheftBadge}>
                          <Text style={styles.idTheftBadgeText}>⚠️ THU THẬP CCCD/OTP</Text>
                        </View>
                      )}

                      <Text style={styles.timeText}>{formatTime(item.timestamp)}</Text>
                    </View>

                    <Text style={styles.previewText} numberOfLines={2}>
                      {item.preview || "Nội dung phân tích"}
                    </Text>

                    <View style={styles.cardFooter}>
                      <Text style={styles.typeTag}>
                        Loại: {item.input_type.toUpperCase()}
                      </Text>
                      <Text style={styles.viewDetailsText}>Xem chi tiết →</Text>
                    </View>
                  </TouchableOpacity>
                );
              })
            )}
          </ScrollView>

          <TouchableOpacity
            style={styles.closeButton}
            activeOpacity={0.85}
            onPress={onClose}
          >
            <Text style={styles.closeButtonText}>Đóng</Text>
          </TouchableOpacity>
        </View>
      </View>
    </Modal>
  );
};

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: "rgba(0, 0, 0, 0.75)",
    justifyContent: "flex-end",
  },
  card: {
    backgroundColor: "#0d1527",
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    padding: 20,
    borderWidth: 1,
    borderColor: "#1e293b",
    maxHeight: "85%",
  },
  headerRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 4,
  },
  badgeText: {
    fontSize: 10,
    letterSpacing: 1.5,
    color: "#06b6d4",
    fontWeight: "700",
  },
  title: {
    fontSize: 20,
    fontWeight: "700",
    color: "#f8fafc",
    marginTop: 2,
  },
  subtitle: {
    fontSize: 13,
    color: "#94a3b8",
    marginBottom: 16,
  },
  clearBtn: {
    paddingHorizontal: 10,
    paddingVertical: 5,
    backgroundColor: "#1e293b",
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "#334155",
  },
  clearBtnText: {
    fontSize: 12,
    color: "#ef4444",
    fontWeight: "600",
  },
  listContainer: {
    maxHeight: 420,
    marginBottom: 12,
  },
  emptyContainer: {
    paddingVertical: 40,
    alignItems: "center",
  },
  emptyTitle: {
    fontSize: 16,
    color: "#f8fafc",
    fontWeight: "600",
    marginBottom: 6,
  },
  emptyText: {
    fontSize: 13,
    color: "#64748b",
    textAlign: "center",
    paddingHorizontal: 20,
  },
  historyCard: {
    backgroundColor: "#131f37",
    borderRadius: 14,
    padding: 14,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: "#1e293b",
  },
  cardTopRow: {
    flexDirection: "row",
    alignItems: "center",
    flexWrap: "wrap",
    marginBottom: 8,
    gap: 6,
  },
  riskBadge: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 6,
    borderWidth: 1,
  },
  riskBadgeText: {
    fontSize: 11,
    fontWeight: "700",
    letterSpacing: 0.5,
  },
  idTheftBadge: {
    backgroundColor: "#450a0a",
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: "#dc2626",
  },
  idTheftBadgeText: {
    fontSize: 10,
    color: "#fca5a5",
    fontWeight: "700",
  },
  timeText: {
    fontSize: 11,
    color: "#64748b",
    marginLeft: "auto",
  },
  previewText: {
    fontSize: 13,
    color: "#e2e8f0",
    lineHeight: 18,
    marginBottom: 8,
  },
  cardFooter: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    borderTopWidth: 1,
    borderTopColor: "#1e293b",
    paddingTop: 8,
  },
  typeTag: {
    fontSize: 11,
    color: "#64748b",
  },
  viewDetailsText: {
    fontSize: 12,
    color: "#38bdf8",
    fontWeight: "600",
  },
  closeButton: {
    backgroundColor: "#1e293b",
    paddingVertical: 14,
    borderRadius: 14,
    alignItems: "center",
    marginTop: 4,
  },
  closeButtonText: {
    color: "#f8fafc",
    fontSize: 15,
    fontWeight: "600",
  },
});

import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Modal,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import {
  CommunityKnowledgeItem,
  getCommunityKnowledge,
} from "../services/api";

interface CommunityModalProps {
  visible: boolean;
  onClose: () => void;
}

export const CommunityModal: React.FC<CommunityModalProps> = ({
  visible,
  onClose,
}) => {
  const [items, setItems] = useState<CommunityKnowledgeItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadItems = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await getCommunityKnowledge(30);
      setItems(response.data);
    } catch {
      setError("Không tải được dữ liệu cộng đồng. Hãy kiểm tra kết nối và thử lại.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (visible) {
      void loadItems();
    }
  }, [visible]);

  return (
    <Modal
      transparent
      visible={visible}
      animationType="slide"
      onRequestClose={onClose}
    >
      <View style={styles.overlay}>
        <View style={styles.card}>
          <View style={styles.header}>
            <View>
              <Text style={styles.eyebrow}>TRI THỨC CỘNG ĐỒNG</Text>
              <Text style={styles.title}>Cảnh báo gần đây</Text>
            </View>
            <TouchableOpacity onPress={onClose} accessibilityRole="button">
              <Text style={styles.closeText}>Đóng</Text>
            </TouchableOpacity>
          </View>

          <Text style={styles.disclaimer}>
            Các báo cáo do cộng đồng gửi có thể chưa được xác minh. Không dùng
            danh sách này làm căn cứ kết luận tài khoản hoặc cá nhân là lừa đảo.
          </Text>

          {loading ? (
            <View style={styles.state}>
              <ActivityIndicator color="#34D399" />
              <Text style={styles.stateText}>Đang tải...</Text>
            </View>
          ) : error ? (
            <View style={styles.state}>
              <Text style={styles.stateText}>{error}</Text>
              <TouchableOpacity style={styles.retryButton} onPress={loadItems}>
                <Text style={styles.retryText}>Thử lại</Text>
              </TouchableOpacity>
            </View>
          ) : items.length === 0 ? (
            <View style={styles.state}>
              <Text style={styles.stateText}>Chưa có cảnh báo cộng đồng.</Text>
            </View>
          ) : (
            <ScrollView
              style={styles.list}
              showsVerticalScrollIndicator={false}
            >
              {items.map((item) => (
                <View key={item.id} style={styles.item}>
                  <View style={styles.itemHeader}>
                    <Text
                      style={[
                        styles.risk,
                        item.risk_level === "CRITICAL" || item.risk_level === "HIGH"
                          ? styles.riskHigh
                          : styles.riskOther,
                      ]}
                    >
                      {item.risk_level}
                    </Text>
                    <Text style={styles.source}>
                      {item.source === "COMMUNITY_SCAN"
                        ? "Phân tích cộng đồng"
                        : item.source}
                    </Text>
                  </View>
                  <Text style={styles.itemTitle}>{item.title}</Text>
                  <Text style={styles.content} numberOfLines={4}>
                    {item.content}
                  </Text>
                  <Text style={styles.date}>
                    {new Date(item.created_at).toLocaleString()}
                  </Text>
                </View>
              ))}
            </ScrollView>
          )}

          <TouchableOpacity
            style={styles.closeButton}
            onPress={onClose}
            activeOpacity={0.85}
          >
            <Text style={styles.closeButtonText}>Quay lại</Text>
          </TouchableOpacity>
        </View>
      </View>
    </Modal>
  );
};

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    justifyContent: "flex-end",
    backgroundColor: "rgba(0, 0, 0, 0.75)",
  },
  card: {
    maxHeight: "88%",
    backgroundColor: "#0d1527",
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    borderWidth: 1,
    borderColor: "#1e293b",
    padding: 20,
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: 8,
  },
  eyebrow: {
    color: "#34D399",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 1,
  },
  title: {
    color: "#F8FAFC",
    fontSize: 20,
    fontWeight: "700",
    marginTop: 3,
  },
  closeText: {
    color: "#94A3B8",
    fontSize: 13,
  },
  disclaimer: {
    color: "#94A3B8",
    fontSize: 12,
    lineHeight: 18,
    marginBottom: 12,
  },
  list: {
    flexGrow: 0,
    marginBottom: 12,
  },
  item: {
    backgroundColor: "#131f37",
    borderColor: "#1e293b",
    borderWidth: 1,
    borderRadius: 14,
    padding: 14,
    marginBottom: 10,
  },
  itemHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 8,
  },
  risk: {
    fontSize: 10,
    fontWeight: "800",
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    overflow: "hidden",
  },
  riskHigh: {
    color: "#FCA5A5",
    backgroundColor: "#450a0a",
  },
  riskOther: {
    color: "#FDE68A",
    backgroundColor: "#422006",
  },
  source: {
    color: "#94A3B8",
    fontSize: 10,
  },
  itemTitle: {
    color: "#F8FAFC",
    fontSize: 14,
    fontWeight: "700",
    marginBottom: 5,
  },
  content: {
    color: "#CBD5E1",
    fontSize: 12,
    lineHeight: 17,
  },
  date: {
    color: "#64748B",
    fontSize: 10,
    marginTop: 8,
  },
  state: {
    minHeight: 160,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 16,
  },
  stateText: {
    color: "#94A3B8",
    fontSize: 13,
    textAlign: "center",
    marginTop: 8,
  },
  retryButton: {
    marginTop: 12,
    paddingHorizontal: 16,
    paddingVertical: 9,
    borderRadius: 10,
    backgroundColor: "#1E293B",
  },
  retryText: {
    color: "#34D399",
    fontSize: 13,
    fontWeight: "700",
  },
  closeButton: {
    alignItems: "center",
    backgroundColor: "#1e293b",
    borderRadius: 12,
    paddingVertical: 13,
  },
  closeButtonText: {
    color: "#F8FAFC",
    fontSize: 14,
    fontWeight: "600",
  },
});

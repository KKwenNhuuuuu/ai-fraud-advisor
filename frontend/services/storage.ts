import AsyncStorage from "@react-native-async-storage/async-storage";
import { InputKind, RiskResult } from "../types/fraud";

export interface ScanHistoryItem {
  id: string;
  timestamp: string; // ISO string or formatted date
  input_type: InputKind;
  preview: string;
  risk_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  identity_theft_risk: boolean;
  result: RiskResult;
}

const STORAGE_KEY_SCAN_HISTORY = "@vi3w_scan_history";
const MAX_HISTORY_ITEMS = 10;

/**
 * Saves a completed scan into AsyncStorage.
 * Enforces a maximum limit of 10 items (keeps recent ones).
 */
export async function saveScanHistory(
  scanItem: Omit<ScanHistoryItem, "id" | "timestamp">
): Promise<void> {
  try {
    const existingHistory = await getScanHistory();

    const newItem: ScanHistoryItem = {
      ...scanItem,
      id: `scan_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`,
      timestamp: new Date().toISOString(),
    };

    // Prepend new scan to the beginning of the list and slice to max 10
    const updatedHistory = [newItem, ...existingHistory].slice(0, MAX_HISTORY_ITEMS);

    await AsyncStorage.setItem(
      STORAGE_KEY_SCAN_HISTORY,
      JSON.stringify(updatedHistory)
    );
  } catch (error) {
    console.error("[Storage] Failed to save scan history:", error);
    throw error;
  }
}

/**
 * Retrieves the personal scan history from AsyncStorage.
 * Returns empty array if none found or on error.
 */
export async function getScanHistory(): Promise<ScanHistoryItem[]> {
  try {
    const jsonValue = await AsyncStorage.getItem(STORAGE_KEY_SCAN_HISTORY);
    if (!jsonValue) {
      return [];
    }
    const parsed: unknown = JSON.parse(jsonValue);
    if (!Array.isArray(parsed)) {
      throw new Error("Stored scan history is not a list.");
    }
    return parsed as ScanHistoryItem[];
  } catch (error) {
    console.error("[Storage] Failed to read scan history:", error);
    throw error;
  }
}

/**
 * Clears all personal scan history items from AsyncStorage.
 */
export async function clearScanHistory(): Promise<void> {
  try {
    await AsyncStorage.removeItem(STORAGE_KEY_SCAN_HISTORY);
  } catch (error) {
    console.error("[Storage] Failed to clear scan history:", error);
    throw error;
  }
}

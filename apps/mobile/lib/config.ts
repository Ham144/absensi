import Constants from "expo-constants";
import * as SecureStore from "expo-secure-store";

const extra = (Constants.expoConfig?.extra ?? {}) as { apiUrl?: string };
const API_KEY = "absensi.apiUrl";

export const DEFAULT_API_URL = (
  process.env.EXPO_PUBLIC_API_URL ||
  extra.apiUrl ||
  "http://192.168.169.12/absensi-api"
).replace(/\/$/, "");

export async function getApiUrl(): Promise<string> {
  const saved = await SecureStore.getItemAsync(API_KEY);
  return (saved || DEFAULT_API_URL).replace(/\/$/, "");
}

export async function setApiUrl(url: string) {
  await SecureStore.setItemAsync(API_KEY, url.trim().replace(/\/$/, ""));
}

import * as SecureStore from "expo-secure-store";

const TOKEN = "absensi.token";
const ME = "absensi.me";

export type Me = {
  id: number;
  username: string;
  display_name: string;
  description: string;
  office: string | null;
  manager_username: string | null;
  role: string;
  is_it_or_hr: boolean;
  is_manager: boolean;
};

export async function saveSession(token: string, me: Me) {
  await SecureStore.setItemAsync(TOKEN, token);
  await SecureStore.setItemAsync(ME, JSON.stringify(me));
}

export async function getToken() {
  return SecureStore.getItemAsync(TOKEN);
}

export async function getMe(): Promise<Me | null> {
  const raw = await SecureStore.getItemAsync(ME);
  return raw ? (JSON.parse(raw) as Me) : null;
}

export async function clearSession() {
  await SecureStore.deleteItemAsync(TOKEN);
  await SecureStore.deleteItemAsync(ME);
}

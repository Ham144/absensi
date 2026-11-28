import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { login, pingHealth } from "../lib/api";
import { DEFAULT_API_URL, getApiUrl, setApiUrl } from "../lib/config";
import { saveSession } from "../lib/session";
import { syncQueue } from "../lib/queue";

function normalizeUsername(raw: string) {
  const trimmed = raw.trim();
  const slash = trimmed.lastIndexOf("\\");
  return (slash >= 0 ? trimmed.slice(slash + 1) : trimmed).toLowerCase();
}

export default function LoginScreen() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [apiUrl, setApiUrlField] = useState(DEFAULT_API_URL);
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");
  const [busy, setBusy] = useState(false);
  const [advanced, setAdvanced] = useState(false);

  useEffect(() => {
    getApiUrl().then(setApiUrlField);
  }, []);

  async function persistUrl() {
    await setApiUrl(apiUrl.trim() || DEFAULT_API_URL);
  }

  async function onPing() {
    setBusy(true);
    setError("");
    setOk("");
    try {
      await persistUrl();
      const base = await pingHealth();
      setOk(`API terhubung · ${base}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "API tidak terjangkau");
    } finally {
      setBusy(false);
    }
  }

  async function onSubmit() {
    const user = normalizeUsername(username);
    if (!user || !password) {
      setError("Username dan password AD wajib diisi");
      return;
    }
    setBusy(true);
    setError("");
    setOk("");
    try {
      await persistUrl();
      const res = await login(user, password);
      await saveSession(res.token, res.employee);
      syncQueue().catch(() => undefined);
      router.replace("/(tabs)");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login gagal");
    } finally {
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView
      style={styles.wrap}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <ScrollView contentContainerStyle={styles.inner} keyboardShouldPersistTaps="handled">
        <Text style={styles.brand}>Absensi CSI</Text>
        <Text style={styles.sub}>Masuk dengan akun Active Directory</Text>

        <Text style={styles.label}>Username</Text>
        <TextInput
          autoCapitalize="none"
          autoCorrect={false}
          autoComplete="username"
          placeholder="sAMAccountName"
          placeholderTextColor="#8aa"
          value={username}
          onChangeText={setUsername}
          style={styles.input}
          returnKeyType="next"
        />

        <Text style={styles.label}>Password</Text>
        <TextInput
          placeholder="password AD"
          placeholderTextColor="#8aa"
          secureTextEntry
          autoComplete="password"
          value={password}
          onChangeText={setPassword}
          style={styles.input}
          returnKeyType="go"
          onSubmitEditing={onSubmit}
        />

        {error ? <Text style={styles.err}>{error}</Text> : null}
        {ok ? <Text style={styles.ok}>{ok}</Text> : null}

        <Pressable
          style={[styles.btn, busy && styles.btnBusy]}
          onPress={onSubmit}
          disabled={busy}
        >
          {busy ? <ActivityIndicator color="#fff" /> : <Text style={styles.btnText}>Masuk</Text>}
        </Pressable>

        <Pressable onPress={() => setAdvanced((v) => !v)} style={styles.advToggle}>
          <Text style={styles.advToggleText}>{advanced ? "Sembunyikan pengaturan" : "Pengaturan server"}</Text>
        </Pressable>

        {advanced ? (
          <View style={styles.adv}>
            <Text style={styles.label}>URL API</Text>
            <TextInput
              autoCapitalize="none"
              autoCorrect={false}
              value={apiUrl}
              onChangeText={setApiUrlField}
              style={styles.input}
            />
            <Pressable style={styles.btnGhost} onPress={onPing} disabled={busy}>
              <Text style={styles.btnGhostText}>Tes koneksi</Text>
            </Pressable>
          </View>
        ) : null}
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, backgroundColor: "#0F3D68" },
  inner: { flexGrow: 1, padding: 24, justifyContent: "center" },
  brand: { color: "#fff", fontSize: 28, fontWeight: "700" },
  sub: { color: "#cfe", marginBottom: 28, marginTop: 8, fontSize: 15 },
  label: { color: "#9cd", marginBottom: 6, fontSize: 13 },
  input: {
    backgroundColor: "#164a7a",
    color: "#fff",
    borderRadius: 10,
    padding: 14,
    marginBottom: 14,
    fontSize: 16,
  },
  btn: {
    backgroundColor: "#2bb673",
    padding: 16,
    borderRadius: 10,
    alignItems: "center",
    marginTop: 4,
  },
  btnBusy: { opacity: 0.7 },
  btnText: { color: "#fff", fontWeight: "700", fontSize: 16 },
  err: { color: "#ffb4b4", marginBottom: 12 },
  ok: { color: "#9eecc0", marginBottom: 12 },
  advToggle: { marginTop: 20, alignItems: "center" },
  advToggleText: { color: "#8bb", fontSize: 13 },
  adv: { marginTop: 12 },
  btnGhost: {
    borderWidth: 1,
    borderColor: "#8cc",
    padding: 12,
    borderRadius: 10,
    alignItems: "center",
  },
  btnGhostText: { color: "#cfe", fontWeight: "600" },
});

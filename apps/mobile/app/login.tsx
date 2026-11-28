import { useRouter } from "expo-router";
import { useState } from "react";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { login } from "../lib/api";
import { saveSession } from "../lib/session";
import { syncQueue } from "../lib/queue";

export default function LoginScreen() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit() {
    setBusy(true);
    setError("");
    try {
      const res = await login(username.trim(), password);
      await saveSession(res.token, res.employee);
      syncQueue().catch(() => undefined);
      router.replace("/(tabs)");
    } catch (err) {
      setError(err instanceof Error ? err.message : "login gagal");
    } finally {
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView
      style={styles.wrap}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <Text style={styles.brand}>Absensi CSI</Text>
      <Text style={styles.sub}>Login Active Directory</Text>
      <TextInput
        autoCapitalize="none"
        placeholder="username AD"
        placeholderTextColor="#8aa"
        value={username}
        onChangeText={setUsername}
        style={styles.input}
      />
      <TextInput
        placeholder="password"
        placeholderTextColor="#8aa"
        secureTextEntry
        value={password}
        onChangeText={setPassword}
        style={styles.input}
      />
      {error ? <Text style={styles.err}>{error}</Text> : null}
      <Pressable style={styles.btn} onPress={onSubmit} disabled={busy}>
        {busy ? <ActivityIndicator color="#fff" /> : <Text style={styles.btnText}>Masuk</Text>}
      </Pressable>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, backgroundColor: "#0F3D68", padding: 24, justifyContent: "center" },
  brand: { color: "#fff", fontSize: 28, fontWeight: "700" },
  sub: { color: "#cfe", marginBottom: 24, marginTop: 6 },
  input: {
    backgroundColor: "#164a7a",
    color: "#fff",
    borderRadius: 10,
    padding: 14,
    marginBottom: 12,
  },
  btn: {
    backgroundColor: "#2bb673",
    padding: 14,
    borderRadius: 10,
    alignItems: "center",
    marginTop: 8,
  },
  btnText: { color: "#fff", fontWeight: "700", fontSize: 16 },
  err: { color: "#ffb4b4", marginBottom: 8 },
});

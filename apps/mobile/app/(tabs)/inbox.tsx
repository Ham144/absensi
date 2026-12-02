import { useEffect, useState } from "react";
import {
  Alert,
  Image,
  Pressable,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { fetchPending, fileSource, reviewPunch, type Attendance } from "../../lib/api";

export default function InboxScreen() {
  const [rows, setRows] = useState<Attendance[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  async function load() {
    setRefreshing(true);
    try {
      setRows(await fetchPending());
    } catch {
      setRows([]);
    } finally {
      setRefreshing(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function decide(row: Attendance, direction: "in" | "out", decision: "approved" | "rejected") {
    try {
      await reviewPunch(row.id, direction, decision);
      await load();
    } catch (err) {
      Alert.alert("Gagal", err instanceof Error ? err.message : "review gagal");
    }
  }

  return (
    <ScrollView
      style={styles.wrap}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={load} />}
    >
      {rows.map((row) => (
        <View key={row.id} style={styles.card}>
          <Text style={styles.name}>{row.display_name}</Text>
          <Text style={styles.meta}>{row.work_date}</Text>
          {row.clock_in_status === "pending" ? (
            <Action
              label={`Masuk · ${row.clock_in_office || "kantor"} · ${row.clock_in_distance?.toFixed(0) ?? "?"} m`}
              photo={row.clock_in_photo}
              onYes={() => decide(row, "in", "approved")}
              onNo={() => decide(row, "in", "rejected")}
            />
          ) : null}
          {row.clock_out_status === "pending" ? (
            <Action
              label={`Pulang · ${row.clock_out_office || "kantor"} · ${row.clock_out_distance?.toFixed(0) ?? "?"} m`}
              photo={row.clock_out_photo}
              onYes={() => decide(row, "out", "approved")}
              onNo={() => decide(row, "out", "rejected")}
            />
          ) : null}
        </View>
      ))}
      {!rows.length ? <Text style={styles.empty}>Tidak ada pending</Text> : null}
    </ScrollView>
  );
}

function Action({
  label,
  photo,
  onYes,
  onNo,
}: {
  label: string;
  photo: string | null;
  onYes: () => void;
  onNo: () => void;
}) {
  const [src, setSrc] = useState<{ uri: string; headers?: { Authorization: string } } | null>(null);
  useEffect(() => {
    if (!photo) return;
    fileSource(photo).then(setSrc);
  }, [photo]);

  return (
    <View style={{ marginTop: 10 }}>
      <Text>{label}</Text>
      {src ? <Image source={src} style={styles.photo} /> : null}
      <View style={styles.row}>
        <Pressable style={styles.yes} onPress={onYes}>
          <Text style={styles.btnText}>Approve</Text>
        </Pressable>
        <Pressable style={styles.no} onPress={onNo}>
          <Text style={styles.btnText}>Tolak</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, backgroundColor: "#f4f7fb", padding: 16 },
  card: { backgroundColor: "#fff", padding: 14, borderRadius: 10, marginBottom: 10 },
  name: { fontWeight: "700", color: "#0F3D68" },
  meta: { color: "#666", marginTop: 2 },
  photo: { width: "100%", height: 180, borderRadius: 8, marginTop: 8, backgroundColor: "#ddd" },
  row: { flexDirection: "row", gap: 8, marginTop: 8 },
  yes: { backgroundColor: "#2bb673", padding: 10, borderRadius: 8, flex: 1, alignItems: "center" },
  no: { backgroundColor: "#c0392b", padding: 10, borderRadius: 8, flex: 1, alignItems: "center" },
  btnText: { color: "#fff", fontWeight: "700" },
  empty: { textAlign: "center", marginTop: 40, color: "#666" },
});

import { useEffect, useState } from "react";
import { Alert, Pressable, RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import { fetchPending, reviewPunch, type Attendance } from "../../lib/api";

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
          <Text>{row.work_date}</Text>
          {row.clock_in_status === "pending" ? (
            <Action
              label={`Masuk · ${row.clock_in_distance?.toFixed(0) ?? "?"} m`}
              onYes={() => decide(row, "in", "approved")}
              onNo={() => decide(row, "in", "rejected")}
            />
          ) : null}
          {row.clock_out_status === "pending" ? (
            <Action
              label={`Pulang · ${row.clock_out_distance?.toFixed(0) ?? "?"} m`}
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
  onYes,
  onNo,
}: {
  label: string;
  onYes: () => void;
  onNo: () => void;
}) {
  return (
    <View style={{ marginTop: 10 }}>
      <Text>{label}</Text>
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
  row: { flexDirection: "row", gap: 8, marginTop: 8 },
  yes: { backgroundColor: "#2bb673", padding: 10, borderRadius: 8, flex: 1, alignItems: "center" },
  no: { backgroundColor: "#c0392b", padding: 10, borderRadius: 8, flex: 1, alignItems: "center" },
  btnText: { color: "#fff", fontWeight: "700" },
  empty: { textAlign: "center", marginTop: 40, color: "#666" },
});

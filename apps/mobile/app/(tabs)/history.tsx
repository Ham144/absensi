import { useEffect, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import { fetchMine, type Attendance } from "../../lib/api";

export default function HistoryScreen() {
  const [rows, setRows] = useState<Attendance[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  async function load() {
    setRefreshing(true);
    try {
      setRows(await fetchMine());
    } catch {
      setRows([]);
    } finally {
      setRefreshing(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <ScrollView
      style={styles.wrap}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={load} />}
    >
      {rows.map((row) => (
        <View key={row.id} style={styles.card}>
          <Text style={styles.date}>{row.work_date}</Text>
          <Text>Masuk: {row.clock_in_at ? `${row.clock_in_at} (${row.clock_in_status})` : "—"}</Text>
          <Text>Pulang: {row.clock_out_at ? `${row.clock_out_at} (${row.clock_out_status})` : "—"}</Text>
        </View>
      ))}
      {!rows.length ? <Text style={styles.empty}>Belum ada riwayat</Text> : null}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, backgroundColor: "#f4f7fb", padding: 16 },
  card: { backgroundColor: "#fff", padding: 14, borderRadius: 10, marginBottom: 10 },
  date: { fontWeight: "700", color: "#0F3D68", marginBottom: 6 },
  empty: { textAlign: "center", marginTop: 40, color: "#666" },
});

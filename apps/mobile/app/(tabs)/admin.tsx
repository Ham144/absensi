import { useEffect, useState } from "react";
import {
  Alert,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import {
  createOffice,
  fetchEmployees,
  fetchOffices,
  fetchRoster,
  patchEmployee,
  patchOffice,
  type Attendance,
  type EmployeeAdmin,
  type Office,
} from "../../lib/api";
import { getApiUrl } from "../../lib/config";
import { getToken } from "../../lib/session";

export default function AdminScreen() {
  const today = new Date().toISOString().slice(0, 10);
  const [date, setDate] = useState(today);
  const [roster, setRoster] = useState<Attendance[]>([]);
  const [offices, setOffices] = useState<Office[]>([]);
  const [people, setPeople] = useState<EmployeeAdmin[]>([]);
  const [csvHint, setCsvHint] = useState("");

  async function load() {
    try {
      setRoster(await fetchRoster(date));
      setOffices(await fetchOffices());
      setPeople(await fetchEmployees());
    } catch (err) {
      Alert.alert("Gagal", err instanceof Error ? err.message : "load gagal");
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function downloadCsv() {
    try {
      const token = await getToken();
      const res = await fetch(`${await getApiUrl()}/attendance/export?date=${date}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      });
      if (!res.ok) throw new Error("export gagal");
      const text = await res.text();
      setCsvHint(`CSV ${date}: ${text.split("\n").length - 1} baris (siap tempel ke spreadsheet)`);
      Alert.alert("CSV", text.slice(0, 400) + (text.length > 400 ? "…" : ""));
    } catch (err) {
      Alert.alert("Gagal", err instanceof Error ? err.message : "export gagal");
    }
  }

  return (
    <ScrollView style={styles.wrap}>
      <Text style={styles.h}>Daftar hadir</Text>
      <TextInput value={date} onChangeText={setDate} style={styles.input} />
      <Pressable style={styles.btn} onPress={load}>
        <Text style={styles.btnText}>Muat</Text>
      </Pressable>
      <Pressable style={styles.btnAlt} onPress={downloadCsv}>
        <Text style={styles.btnText}>Unduh CSV</Text>
      </Pressable>
      {csvHint ? <Text style={styles.hint}>{csvHint}</Text> : null}
      {roster.map((r) => (
        <Text key={r.id} style={styles.line}>
          {r.display_name} · in {r.clock_in_status || "—"} · out {r.clock_out_status || "—"}
        </Text>
      ))}

      <Text style={styles.h}>Kantor / radius</Text>
      {offices.map((o) => (
        <OfficeRow key={o.id} office={o} onSaved={load} />
      ))}
      <NewOffice onSaved={load} />

      <Text style={styles.h}>Atasan pegawai</Text>
      {people.map((p) => (
        <ManagerRow key={p.id} person={p} onSaved={load} />
      ))}
    </ScrollView>
  );
}

function OfficeRow({ office, onSaved }: { office: Office; onSaved: () => void }) {
  const [inner, setInner] = useState(String(office.inner_radius_meters));
  const [outer, setOuter] = useState(String(office.outer_radius_meters));
  return (
    <View style={styles.card}>
      <Text style={styles.name}>{office.name}</Text>
      <TextInput value={inner} onChangeText={setInner} style={styles.input} keyboardType="numeric" />
      <TextInput value={outer} onChangeText={setOuter} style={styles.input} keyboardType="numeric" />
      <Pressable
        style={styles.btn}
        onPress={() =>
          patchOffice(office.id, {
            inner_radius_meters: Number(inner),
            outer_radius_meters: Number(outer),
          }).then(onSaved)
        }
      >
        <Text style={styles.btnText}>Simpan radius</Text>
      </Pressable>
    </View>
  );
}

function NewOffice({ onSaved }: { onSaved: () => void }) {
  const [name, setName] = useState("");
  const [lat, setLat] = useState("");
  const [lng, setLng] = useState("");
  return (
    <View style={styles.card}>
      <Text>Kantor baru</Text>
      <TextInput placeholder="nama = physicalDeliveryOfficeName" value={name} onChangeText={setName} style={styles.input} />
      <TextInput placeholder="lat" value={lat} onChangeText={setLat} style={styles.input} />
      <TextInput placeholder="lng" value={lng} onChangeText={setLng} style={styles.input} />
      <Pressable
        style={styles.btn}
        onPress={() =>
          createOffice({
            name,
            latitude: Number(lat),
            longitude: Number(lng),
            inner_radius_meters: 80,
            outer_radius_meters: 250,
          }).then(onSaved)
        }
      >
        <Text style={styles.btnText}>Tambah kantor</Text>
      </Pressable>
    </View>
  );
}

function ManagerRow({ person, onSaved }: { person: EmployeeAdmin; onSaved: () => void }) {
  const [mgr, setMgr] = useState(person.manager_username || "");
  return (
    <View style={styles.card}>
      <Text style={styles.name}>
        {person.display_name} ({person.username})
      </Text>
      <TextInput value={mgr} onChangeText={setMgr} style={styles.input} autoCapitalize="none" />
      <Pressable
        style={styles.btn}
        onPress={() => patchEmployee(person.id, { manager_username: mgr }).then(onSaved)}
      >
        <Text style={styles.btnText}>Simpan atasan</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, backgroundColor: "#f4f7fb", padding: 16 },
  h: { fontSize: 18, fontWeight: "700", color: "#0F3D68", marginTop: 16, marginBottom: 8 },
  input: { backgroundColor: "#fff", borderRadius: 8, padding: 10, marginBottom: 8 },
  btn: { backgroundColor: "#0F3D68", padding: 12, borderRadius: 8, alignItems: "center", marginBottom: 8 },
  btnAlt: { backgroundColor: "#2bb673", padding: 12, borderRadius: 8, alignItems: "center", marginBottom: 8 },
  btnText: { color: "#fff", fontWeight: "700" },
  line: { marginBottom: 4 },
  card: { backgroundColor: "#fff", padding: 12, borderRadius: 10, marginBottom: 10 },
  name: { fontWeight: "700", marginBottom: 6 },
  hint: { color: "#456", marginBottom: 8 },
});

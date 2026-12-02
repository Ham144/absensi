import { CameraView, useCameraPermissions } from "expo-camera";
import * as Location from "expo-location";
import { useRouter } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { Alert, AppState, Pressable, StyleSheet, Text, View } from "react-native";
import { fetchMine, fetchOfficeStatus } from "../../lib/api";
import { enqueue, queuedCount, syncQueue } from "../../lib/queue";
import { clearSession, getMe, type Me } from "../../lib/session";
import { jakartaDate } from "../../lib/time";

export default function ClockScreen() {
  const router = useRouter();
  const cam = useRef<CameraView>(null);
  const [perm, requestPerm] = useCameraPermissions();
  const [me, setMe] = useState<Me | null>(null);
  const [status, setStatus] = useState("memuat…");
  const [queued, setQueued] = useState(0);
  const [busy, setBusy] = useState(false);
  const [next, setNext] = useState<"in" | "out" | "done">("in");
  const [gpsReady, setGpsReady] = useState(true);

  async function refresh() {
    const profile = await getMe();
    setMe(profile);
    setQueued(await queuedCount());
    try {
      await syncQueue();
      try {
        const sites = await fetchOfficeStatus();
        if (!sites.offices_with_gps) {
          setGpsReady(false);
          setNext("in");
          setStatus(
            `IT belum isi GPS kantor (${sites.offices_with_gps}/${sites.offices}). Absen belum bisa.`,
          );
          setQueued(await queuedCount());
          return;
        }
        setGpsReady(true);
      } catch {
        /* if status endpoint fails, still try today's attendance */
      }
      const rows = await fetchMine();
      const today = rows.find((r) => r.work_date === jakartaDate()) ?? rows[0];
      if (!today || today.work_date !== jakartaDate()) {
        setNext("in");
        setStatus("belum clock in");
      } else if (!today.clock_out_at) {
        setNext("out");
        setStatus(`masuk ${today.clock_in_status || ""}`);
      } else {
        setNext("done");
        setStatus("sudah pulang");
      }
      setQueued(await queuedCount());
    } catch {
      setStatus("offline — absen masuk antrian perangkat");
    }
  }

  useEffect(() => {
    refresh();
    const sub = AppState.addEventListener("change", (state) => {
      if (state === "active") {
        refresh();
      }
    });
    return () => sub.remove();
  }, []);

  async function punch() {
    if (next === "done" || busy || !gpsReady) return;
    setBusy(true);
    try {
      if (!perm?.granted) {
        const asked = await requestPerm();
        if (!asked.granted) throw new Error("izin kamera ditolak");
      }
      const locPerm = await Location.requestForegroundPermissionsAsync();
      if (locPerm.status !== "granted") throw new Error("izin lokasi ditolak");
      const loc = await Location.getCurrentPositionAsync({
        accuracy: Location.Accuracy.High,
      });
      const shot = await cam.current?.takePictureAsync({ quality: 0.6 });
      if (!shot?.uri) throw new Error("selfie gagal");
      const mocked = Boolean((loc as { mocked?: boolean }).mocked);
      if (mocked) {
        throw new Error("Lokasi palsu (mock GPS) ditolak");
      }
      if (loc.coords.accuracy && loc.coords.accuracy > 50) {
        Alert.alert("GPS kasar", "Tunggu sinyal lebih akurat lalu coba lagi.");
        return;
      }
      await enqueue({
        id: crypto.randomUUID(),
        direction: next,
        lat: loc.coords.latitude,
        lng: loc.coords.longitude,
        accuracy: loc.coords.accuracy ?? 99,
        is_mock: mocked,
        device_captured_at: new Date().toISOString(),
        photoUri: shot.uri,
      });
      const sync = await syncQueue();
      if (sync.fail) {
        Alert.alert("Tersimpan di perangkat", "Menunggu jaringan. Akan dikirim otomatis.");
      } else {
        const rows = await fetchMine();
        const today = rows.find((r) => r.work_date === jakartaDate());
        const st = next === "in" ? today?.clock_in_status : today?.clock_out_status;
        const site = next === "in" ? today?.clock_in_office : today?.clock_out_office;
        if (st === "pending") {
          Alert.alert(
            "Menunggu atasan",
            `Absen di ${site || "kantor"} di luar radius dalam. Atasan harus approve.`,
          );
        } else if (st === "auto" && site) {
          Alert.alert("Terekam", `Absen di ${site}`);
        }
      }
      await refresh();
    } catch (err) {
      Alert.alert("Gagal", err instanceof Error ? err.message : "punch gagal");
    } finally {
      setBusy(false);
    }
  }

  return (
    <View style={styles.wrap}>
      <Text style={styles.hi}>{me?.display_name}</Text>
      <Text style={styles.meta}>
        {me?.description} · {me?.office || "kantor belum ada"}
      </Text>
      <Text style={styles.status}>{status}</Text>
      {queued ? <Text style={styles.q}>antrian offline: {queued}</Text> : null}
      <CameraView ref={cam} facing="front" style={styles.cam} />
      <Pressable
        style={[styles.btn, (next === "done" || !gpsReady) && styles.btnOff]}
        onPress={punch}
        disabled={busy || next === "done" || !gpsReady}
      >
        <Text style={styles.btnText}>
          {busy ? "memproses…" : next === "in" ? "Clock in" : next === "out" ? "Clock out" : "Selesai"}
        </Text>
      </Pressable>
      <Pressable
        onPress={async () => {
          await clearSession();
          router.replace("/login");
        }}
      >
        <Text style={styles.out}>Keluar</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, padding: 16, backgroundColor: "#f4f7fb" },
  hi: { fontSize: 22, fontWeight: "700", color: "#0F3D68" },
  meta: { color: "#456", marginBottom: 8 },
  status: { fontSize: 16, marginBottom: 8 },
  q: { color: "#b36b00", marginBottom: 8 },
  cam: { flex: 1, borderRadius: 12, overflow: "hidden", minHeight: 240 },
  btn: {
    backgroundColor: "#2bb673",
    padding: 16,
    borderRadius: 12,
    alignItems: "center",
    marginTop: 12,
  },
  btnOff: { backgroundColor: "#9aa" },
  btnText: { color: "#fff", fontWeight: "700", fontSize: 18 },
  out: { textAlign: "center", marginTop: 16, color: "#0F3D68" },
});

import * as FileSystem from "expo-file-system/legacy";
import { punchForm } from "./api";

export type QueuedPunch = {
  id: string;
  direction: "in" | "out";
  lat: number;
  lng: number;
  accuracy: number;
  is_mock: boolean;
  device_captured_at: string;
  photoUri: string;
};

const FILE = `${FileSystem.documentDirectory}punch-queue.json`;

async function readAll(): Promise<QueuedPunch[]> {
  const info = await FileSystem.getInfoAsync(FILE);
  if (!info.exists) return [];
  const raw = await FileSystem.readAsStringAsync(FILE);
  return raw ? (JSON.parse(raw) as QueuedPunch[]) : [];
}

async function writeAll(items: QueuedPunch[]) {
  await FileSystem.writeAsStringAsync(FILE, JSON.stringify(items));
}

export async function enqueue(item: QueuedPunch) {
  const items = await readAll();
  items.push(item);
  await writeAll(items);
}

export async function queuedCount() {
  return (await readAll()).length;
}

export async function listQueue() {
  return readAll();
}

export async function syncQueue(): Promise<{ ok: number; fail: number }> {
  const items = await readAll();
  const remain: QueuedPunch[] = [];
  let ok = 0;
  let fail = 0;
  for (const item of items) {
    try {
      const form = new FormData();
      form.append("lat", String(item.lat));
      form.append("lng", String(item.lng));
      form.append("accuracy", String(item.accuracy));
      form.append("client_punch_id", item.id);
      form.append("is_mock", item.is_mock ? "true" : "false");
      form.append("device_captured_at", item.device_captured_at);
      form.append("photo", {
        uri: item.photoUri,
        name: "selfie.jpg",
        type: "image/jpeg",
      } as unknown as Blob);
      const path = item.direction === "in" ? "/attendance/clock-in" : "/attendance/clock-out";
      await punchForm(path, form);
      ok += 1;
    } catch (err) {
      const message = err instanceof Error ? err.message : "";
      if (message.includes("sudah clock")) {
        ok += 1;
        continue;
      }
      fail += 1;
      remain.push(item);
    }
  }
  await writeAll(remain);
  return { ok, fail };
}

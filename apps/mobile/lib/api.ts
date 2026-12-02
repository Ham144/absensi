import { getApiUrl } from "./config";
import { getToken } from "./session";

const DEFAULT_TIMEOUT_MS = 8000;
const UPLOAD_TIMEOUT_MS = 20000;

function abortError(err: unknown, base: string): Error {
  const name = err instanceof Error ? err.name : "";
  const msg = err instanceof Error ? err.message : String(err);
  if (name === "AbortError" || msg.toLowerCase().includes("aborted")) {
    return new Error(`API tidak merespons (${base}). HP tidak menjangkau host ini.`);
  }
  return new Error(`Tidak terhubung ke API (${base}).`);
}

async function timedFetch(path: string, init: RequestInit = {}, timeoutMs = DEFAULT_TIMEOUT_MS) {
  const base = await getApiUrl();
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(`${base}${path}`, { ...init, signal: controller.signal });
  } catch (err) {
    throw abortError(err, base);
  } finally {
    clearTimeout(timer);
  }
}

async function readError(res: Response): Promise<string> {
  try {
    const body = await res.json();
    const detail = body.detail ?? body.message ?? body;
    return typeof detail === "string" ? detail : JSON.stringify(detail);
  } catch {
    const text = await res.text();
    return text || res.statusText;
  }
}

async function headers(extra?: HeadersInit): Promise<HeadersInit> {
  const token = await getToken();
  return {
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...extra,
  };
}

export async function pingHealth(): Promise<string> {
  const base = await getApiUrl();
  const res = await timedFetch("/health");
  if (!res.ok) throw new Error(`health ${res.status}`);
  return base;
}

export async function api<T>(
  path: string,
  init: RequestInit = {},
  timeoutMs = DEFAULT_TIMEOUT_MS,
): Promise<T> {
  const res = await timedFetch(
    path,
    {
      ...init,
      headers: await headers(init.headers),
    },
    timeoutMs,
  );
  if (!res.ok) {
    throw new Error(await readError(res));
  }
  const text = await res.text();
  return text ? (JSON.parse(text) as T) : (undefined as T);
}

export function login(username: string, password: string) {
  return api<{ token: string; employee: import("./session").Me }>(
    "/auth/login",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    },
    25000,
  );
}

export function fetchMe() {
  return api<import("./session").Me>("/auth/me");
}

export function fetchMine() {
  return api<Attendance[]>("/attendance/me");
}

export function fetchPending() {
  return api<Attendance[]>("/attendance/pending");
}

export function fetchPendingCount() {
  return api<{ count: number }>("/attendance/pending/count");
}

export function reviewPunch(id: number, direction: "in" | "out", decision: "approved" | "rejected") {
  return api<Attendance>(`/attendance/${id}/review`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ direction, decision }),
  });
}

export function fetchRoster(workDate: string) {
  return api<Attendance[]>(`/attendance?work_date=${workDate}`);
}

export async function exportUrl(workDate: string) {
  return `${await getApiUrl()}/attendance/export?date=${workDate}`;
}

export function fetchOffices() {
  return api<Office[]>("/offices");
}

export function fetchOfficeStatus() {
  return api<{ offices: number; offices_with_gps: number }>("/offices/status");
}

export function patchOffice(id: number, body: Partial<Office>) {
  return api<Office>(`/offices/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function importOfficesFromStock() {
  return api<{ count: number; names: string[]; missing_gps: string[] }>("/offices/from-stock-opname", {
    method: "POST",
  });
}

export function importOfficesCsv(csv: string) {
  return api<{ count: number; names: string[] }>("/offices/import", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ csv }),
  });
}

export function createOffice(body: {
  name: string;
  latitude: number;
  longitude: number;
  inner_radius_meters: number;
  outer_radius_meters: number;
}) {
  return api<Office>("/offices", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function fetchEmployees() {
  return api<EmployeeAdmin[]>("/employees");
}

export function patchEmployee(id: number, body: { manager_username?: string; role?: string }) {
  return api<EmployeeAdmin>(`/employees/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export type Attendance = {
  id: number;
  username?: string;
  display_name?: string;
  work_date: string;
  clock_in_at: string | null;
  clock_out_at: string | null;
  clock_in_status: string | null;
  clock_out_status: string | null;
  clock_in_distance: number | null;
  clock_out_distance: number | null;
  clock_in_photo: string | null;
  clock_out_photo: string | null;
  clock_in_office?: string | null;
  clock_out_office?: string | null;
};

export type Office = {
  id: number;
  name: string;
  latitude: number | null;
  longitude: number | null;
  inner_radius_meters: number;
  outer_radius_meters: number;
};

export type EmployeeAdmin = {
  id: number;
  username: string;
  display_name: string;
  description: string;
  office: string | null;
  manager_username: string | null;
  role: string;
};

export async function fileSource(filename: string) {
  const token = await getToken();
  const base = await getApiUrl();
  return {
    uri: `${base}/files/${encodeURIComponent(filename)}`,
    headers: token ? { Authorization: `Bearer ${token}` } : undefined,
  };
}

export async function punchForm(path: string, form: FormData) {
  const token = await getToken();
  const res = await timedFetch(
    path,
    {
      method: "POST",
      headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      body: form,
    },
    UPLOAD_TIMEOUT_MS,
  );
  if (!res.ok) {
    throw new Error(await readError(res));
  }
  return res.json();
}

import { API_URL } from "./config";
import { getToken } from "./session";

async function headers(extra?: HeadersInit): Promise<HeadersInit> {
  const token = await getToken();
  return {
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...extra,
  };
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: await headers(init.headers),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      detail = await res.text();
    }
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  const text = await res.text();
  return text ? (JSON.parse(text) as T) : (undefined as T);
}

export function login(username: string, password: string) {
  return api<{ token: string; employee: import("./session").Me }>("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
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

export function exportUrl(workDate: string) {
  return `${API_URL}/attendance/export?date=${workDate}`;
}

export function fetchOffices() {
  return api<Office[]>("/offices");
}

export function patchOffice(id: number, body: Partial<Office>) {
  return api<Office>(`/offices/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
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
};

export type Office = {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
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

export async function punchForm(path: string, form: FormData) {
  const token = await getToken();
  const res = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: token ? { Authorization: `Bearer ${token}` } : undefined,
    body: form,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      detail = await res.text();
    }
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return res.json();
}

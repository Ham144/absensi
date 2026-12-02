import { Tabs } from "expo-router";
import { useEffect, useState } from "react";
import { AppState } from "react-native";
import { fetchPendingCount } from "../../lib/api";
import { getMe } from "../../lib/session";

export default function TabsLayout() {
  const [badge, setBadge] = useState<string | undefined>();
  const [me, setMe] = useState<Awaited<ReturnType<typeof getMe>>>(null);

  useEffect(() => {
    function load() {
      getMe().then(setMe);
      fetchPendingCount()
        .then((r) => setBadge(r.count ? String(r.count) : undefined))
        .catch(() => undefined);
    }
    load();
    const sub = AppState.addEventListener("change", (state) => {
      if (state === "active") load();
    });
    return () => sub.remove();
  }, []);

  return (
    <Tabs
      screenOptions={{
        headerStyle: { backgroundColor: "#0F3D68" },
        headerTintColor: "#fff",
        tabBarActiveTintColor: "#0F3D68",
      }}
    >
      <Tabs.Screen name="index" options={{ title: "Absen" }} />
      <Tabs.Screen name="history" options={{ title: "Riwayat" }} />
      <Tabs.Screen
        name="inbox"
        options={{
          title: "Inbox",
          href: me?.is_manager ? undefined : null,
          tabBarBadge: badge,
        }}
      />
      <Tabs.Screen
        name="admin"
        options={{
          title: "IT/HR",
          href: me?.is_it_or_hr ? undefined : null,
        }}
      />
    </Tabs>
  );
}

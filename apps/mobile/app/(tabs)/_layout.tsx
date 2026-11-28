import { Tabs } from "expo-router";
import { useEffect, useState } from "react";
import { fetchPendingCount } from "../../lib/api";
import { getMe } from "../../lib/session";

export default function TabsLayout() {
  const [badge, setBadge] = useState<string | undefined>();
  const [me, setMe] = useState<Awaited<ReturnType<typeof getMe>>>(null);

  useEffect(() => {
    getMe().then(setMe);
    fetchPendingCount()
      .then((r) => setBadge(r.count ? String(r.count) : undefined))
      .catch(() => undefined);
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

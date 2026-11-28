import { Redirect } from "expo-router";
import { useEffect, useState } from "react";
import { ActivityIndicator, View } from "react-native";
import { getToken } from "../lib/session";

export default function Gate() {
  const [token, setToken] = useState<string | null | undefined>(undefined);
  useEffect(() => {
    getToken().then(setToken);
  }, []);
  if (token === undefined) {
    return (
      <View style={{ flex: 1, justifyContent: "center", backgroundColor: "#0F3D68" }}>
        <ActivityIndicator color="#fff" />
      </View>
    );
  }
  return <Redirect href={token ? "/(tabs)" : "/login"} />;
}

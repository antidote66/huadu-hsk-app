import React, { useState } from "react";
import { SafeAreaView, View, Text, TextInput, Button, ScrollView } from "react-native";

const API = process.env.EXPO_PUBLIC_API_URL || process.env.API_URL;

export default function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const onScore = async () => {
    if (!API) { alert("请在 Expo 环境变量中设置 EXPO_PUBLIC_API_URL"); return; }
    setLoading(true);
    const r = await fetch(API + "/score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const json = await r.json();
    setResult(json);
    setLoading(false);
  };

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: "#f8fafc" }}>
      <ScrollView contentContainerStyle={{ padding: 16 }}>
        <Text style={{ fontSize: 20, fontWeight: "bold", marginBottom: 12 }}>华读 · 移动端</Text>
        <TextInput
          multiline
          style={{ minHeight: 160, borderWidth: 1, borderColor: "#e5e7eb", borderRadius: 8, padding: 12, backgroundColor: "#fff" }}
          placeholder="粘贴中文文本，点击评分"
          value={text}
          onChangeText={setText}
        />
        <View style={{ height: 12 }} />
        <Button title={loading ? "分析中…" : "开始评分"} onPress={onScore} disabled={loading || !text.trim()} />
        {result && (
          <View style={{ marginTop: 16, backgroundColor: "#fff", padding: 12, borderRadius: 8, borderWidth: 1, borderColor: "#e5e7eb" }}>
            <Text style={{ fontSize: 16 }}>华读指数：<Text style={{ fontWeight: "bold" }}>{result.score}</Text> · 等级：<Text style={{ fontWeight: "bold" }}>{result.level}</Text></Text>
            <Text selectable style={{ marginTop: 8 }}>{JSON.stringify(result.explain, null, 2)}</Text>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

import { useEffect, useState } from "react";
import { Pressable, ScrollView, Text, View } from "react-native";
import type { LogEvent } from "../types";
import { Card, SectionTitle } from "./ui";

const HIDDEN = new Set(["id", "ts", "type", "host"]);
const summarize = (e: LogEvent) =>
  Object.entries(e).filter(([k]) => !HIDDEN.has(k)).map(([k, v]) => `${k}=${String(v)}`).join("  ");

type Props = { logs: LogEvent[]; evidence: Set<string> };

/** Replays the recorded events as if they were streaming in. Nothing is read from a live source. */
export function LogPreview({ logs, evidence }: Props) {
  const [shown, setShown] = useState(0);
  const [run, setRun] = useState(0);

  useEffect(() => {
    setShown(0);
    const t = setInterval(() => setShown((n) => (n >= logs.length ? n : n + 2)), 80);
    return () => clearInterval(t);
  }, [logs, run]);

  const live = shown < logs.length;
  return (
    <View>
      <SectionTitle title="Log preview" hint="Recorded events, replayed. Amber rows are evidence for the verdict." />
      <Card className="p-0">
        <View className="flex-row items-center justify-between border-b border-line px-4 py-2">
          <Text className={`text-sm ${live ? "text-ok" : "text-mist"}`}>{live ? "Replaying" : `${logs.length} events`}</Text>
          <Pressable accessibilityRole="button" onPress={() => setRun((n) => n + 1)}>
            <Text className="text-sm text-info">Replay</Text>
          </Pressable>
        </View>
        <ScrollView className="max-h-80" nestedScrollEnabled>
          {logs.slice(0, shown).map((e) => {
            const hit = evidence.has(e.id);
            return (
              <View key={e.id} className={`border-b border-line/60 px-4 py-2 ${hit ? "border-l-4 border-l-signal bg-signal/10" : ""}`}>
                <Text className="text-xs text-mist">{e.ts.slice(11, 19)}  {e.type}  {e.host}</Text>
                <Text className="text-sm text-white">{summarize(e)}</Text>
              </View>
            );
          })}
        </ScrollView>
      </Card>
    </View>
  );
}

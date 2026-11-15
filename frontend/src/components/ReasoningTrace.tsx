import { useEffect, useState } from "react";
import { Pressable, Text, View } from "react-native";
import type { TraceKind, TraceStep } from "../types";
import { Card, SectionTitle } from "./ui";

const icon = (s: TraceStep) =>
  s.kind === "CHECK" ? (s.status === "proven" ? "✓" : "✗")
  : ({ GOAL: "?", RULE: "→", CONCLUDE: "✓", FAIL: "✗", MEMO: "↺" } as Record<TraceKind, string>)[s.kind];

const tone = (s: TraceStep) =>
  s.status === "proven" ? "text-ok" : s.status === "failed" ? "text-bad" : s.kind === "RULE" ? "text-info" : "text-signal";

/** Steps appear one at a time so the reader can follow the chain from hypothesis down to evidence. */
export function ReasoningTrace({ trace }: { trace: TraceStep[] }) {
  const [shown, setShown] = useState(0);
  const [run, setRun] = useState(0);

  useEffect(() => {
    setShown(0);
    const t = setInterval(() => setShown((n) => (n >= trace.length ? n : n + 1)), 450);
    return () => clearInterval(t);
  }, [trace, run]);

  return (
    <View>
      <SectionTitle title="How the system reasoned" hint="It starts from your hypothesis and asks what would have to be true." />
      <Card>
        <View className="mb-3 flex-row justify-between">
          <Text className="text-sm text-mist">Step {Math.min(shown, trace.length)} of {trace.length}</Text>
          <View className="flex-row gap-4">
            <Pressable accessibilityRole="button" onPress={() => setShown(trace.length)}><Text className="text-sm text-info">Show all</Text></Pressable>
            <Pressable accessibilityRole="button" onPress={() => setRun((n) => n + 1)}><Text className="text-sm text-info">Replay</Text></Pressable>
          </View>
        </View>
        {trace.slice(0, shown).map((s) => (
          <View key={s.step} className="mb-3 flex-row" style={{ paddingLeft: s.depth * 14 }}>
            <Text className={`w-6 text-base font-bold ${tone(s)}`}>{icon(s)}</Text>
            <View className="flex-1">
              <Text className="text-sm font-medium text-white">{s.title}</Text>
              {s.detail ? <Text className="text-sm text-mist">{s.detail}</Text> : null}
              {s.evidence_ids.length > 0 && s.kind === "CHECK" ? (
                <Text className="text-xs text-signal">Evidence: {s.evidence_ids.slice(0, 4).join(", ")}{s.evidence_ids.length > 4 ? ` and ${s.evidence_ids.length - 4} more` : ""}</Text>
              ) : null}
            </View>
          </View>
        ))}
      </Card>
    </View>
  );
}

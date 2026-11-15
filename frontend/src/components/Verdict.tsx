import { Text, View } from "react-native";
import type { Diagnosis } from "../types";
import { Badge, Card, SectionTitle, severityClass } from "./ui";

export function Verdict({ d }: { d: Diagnosis }) {
  return (
    <View>
      <SectionTitle title="Verdict" />
      <Card className={d.proven ? "border-ok/60" : "border-bad/60"}>
        <Text className={`text-xl font-bold ${d.proven ? "text-ok" : "text-bad"}`}>
          {d.proven ? `${d.goal_label} confirmed` : `${d.goal_label} not supported`}
        </Text>
        <Text className="mt-1 text-sm text-white">{d.summary}</Text>
        {d.proven ? (
          <View className="mt-3 flex-row flex-wrap items-center gap-2">
            <Badge text={`${Math.round(d.confidence * 100)}% confidence`} className="bg-ok/20 text-ok" />
            <Badge text={`${d.severity} severity`} className={severityClass[d.severity] ?? ""} />
            {d.rule_applied ? <Text className="text-xs text-mist">via rule {d.rule_applied}</Text> : null}
          </View>
        ) : d.unmet_symptoms.length > 0 ? (
          <View className="mt-3">
            <Text className="text-sm text-mist">Not seen in these logs:</Text>
            {d.unmet_symptoms.map((s) => <Text key={s} className="text-sm text-white">• {s}</Text>)}
          </View>
        ) : null}
      </Card>
    </View>
  );
}

export function RemediationList({ d }: { d: Diagnosis }) {
  if (!d.proven) return null;
  return (
    <View>
      <SectionTitle title="What to do next" hint="Advice only. This app never changes any system." />
      {d.remediation.map((r) => (
        <Card key={r.action} className="mb-2 flex-row">
          <Text className="mr-3 text-lg font-bold text-signal">{r.priority}</Text>
          <View className="flex-1">
            <Text className="text-base font-semibold text-white">{r.action}</Text>
            <Text className="text-sm text-mist">{r.detail}</Text>
          </View>
        </Card>
      ))}
    </View>
  );
}

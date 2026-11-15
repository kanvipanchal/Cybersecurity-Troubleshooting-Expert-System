import { Pressable, Text, View } from "react-native";
import type { Goal } from "../types";
import { Badge, SectionTitle, severityClass } from "./ui";

type Props = {
  goals: Goal[]; selected: string | null; onSelect: (id: string) => void;
  onRun: () => void; running: boolean; disabled: boolean;
};

export function HypothesisPicker({ goals, selected, onSelect, onRun, running, disabled }: Props) {
  const current = goals.find((g) => g.id === selected);
  return (
    <View>
      <SectionTitle title="What do you suspect?" hint="The expert system works backward from this hypothesis." />
      <View className="flex-row flex-wrap gap-2">
        {goals.map((g) => (
          <Pressable
            key={g.id}
            accessibilityRole="button"
            accessibilityState={{ selected: g.id === selected }}
            onPress={() => onSelect(g.id)}
            className={`rounded-full border px-3 py-1.5 ${g.id === selected ? "border-signal bg-signal/10" : "border-line bg-panel"}`}
          >
            <Text className={g.id === selected ? "text-signal" : "text-mist"}>{g.label}</Text>
          </Pressable>
        ))}
      </View>
      {current ? (
        <View className="mt-3 gap-1.5">
          <Text className="text-sm text-mist">{current.description}</Text>
          <View className="flex-row flex-wrap items-center gap-2">
            <Badge text={`${current.severity} severity`} className={severityClass[current.severity] ?? ""} />
            {current.mitre.map((m) => <Text key={m} className="text-xs text-mist">{m}</Text>)}
          </View>
        </View>
      ) : null}
      <Pressable
        accessibilityRole="button"
        disabled={disabled || running}
        onPress={onRun}
        className={`mt-4 items-center rounded-xl py-3 ${disabled || running ? "bg-line" : "bg-signal"}`}
      >
        <Text className={`text-base font-semibold ${disabled || running ? "text-mist" : "text-ink"}`}>
          {running ? "Running diagnosis" : "Run diagnosis"}
        </Text>
      </Pressable>
    </View>
  );
}

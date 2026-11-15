import { Pressable, ScrollView, Text, View } from "react-native";
import type { IncidentSummary } from "../types";
import { SectionTitle } from "./ui";

type Props = { incidents: IncidentSummary[]; selectedId: string | null; onSelect: (id: string) => void };

export function IncidentPicker({ incidents, selectedId, onSelect }: Props) {
  return (
    <View>
      <SectionTitle title="Pick an incident" hint="Each one is a recorded, simulated case." />
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerClassName="gap-3 pr-4">
        {incidents.map((i) => {
          const active = i.id === selectedId;
          return (
            <Pressable
              key={i.id}
              accessibilityRole="button"
              accessibilityState={{ selected: active }}
              onPress={() => onSelect(i.id)}
              className={`w-64 rounded-xl border p-4 ${active ? "border-signal bg-signal/10" : "border-line bg-panel"}`}
            >
              <Text className="text-xs text-mist">{i.id} on {i.host}</Text>
              <Text className="mt-1 text-base font-semibold text-white">{i.title}</Text>
              <Text className="mt-1 text-sm text-mist" numberOfLines={3}>{i.description}</Text>
              <Text className="mt-2 text-xs text-mist">{i.event_count} events</Text>
            </Pressable>
          );
        })}
      </ScrollView>
    </View>
  );
}

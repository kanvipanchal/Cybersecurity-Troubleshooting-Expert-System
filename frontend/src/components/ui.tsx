import { Text, View } from "react-native";
import type { ReactNode } from "react";

export const severityClass: Record<string, string> = {
  critical: "bg-bad/20 text-bad",
  high: "bg-signal/20 text-signal",
  medium: "bg-info/20 text-info",
};

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <View className={`rounded-xl border border-line bg-panel p-4 ${className}`}>{children}</View>;
}

export function SectionTitle({ title, hint }: { title: string; hint?: string }) {
  return (
    <View className="mb-2 mt-6">
      <Text className="text-lg font-semibold text-white">{title}</Text>
      {hint ? <Text className="text-sm text-mist">{hint}</Text> : null}
    </View>
  );
}

export function Badge({ text, className = "" }: { text: string; className?: string }) {
  return (
    <View className={`self-start rounded-full px-2.5 py-0.5 ${className.split(" ").filter((c) => c.startsWith("bg-")).join(" ")}`}>
      <Text className={`text-xs font-medium ${className.split(" ").filter((c) => c.startsWith("text-")).join(" ")}`}>{text}</Text>
    </View>
  );
}

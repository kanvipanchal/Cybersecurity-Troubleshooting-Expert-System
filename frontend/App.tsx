import "./global.css";
import { useCallback, useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, Text, View } from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { api } from "./src/api";
import { API_URL } from "./src/config";
import type { Diagnosis, Goal, IncidentSummary, LogEvent } from "./src/types";
import { IncidentPicker } from "./src/components/IncidentPicker";
import { HypothesisPicker } from "./src/components/HypothesisPicker";
import { LogPreview } from "./src/components/LogPreview";
import { ReasoningTrace } from "./src/components/ReasoningTrace";
import { RemediationList, Verdict } from "./src/components/Verdict";

export default function App() {
  const [incidents, setIncidents] = useState<IncidentSummary[]>([]);
  const [goals, setGoals] = useState<Goal[]>([]);
  const [incidentId, setIncidentId] = useState<string | null>(null);
  const [goalId, setGoalId] = useState<string | null>(null);
  const [logs, setLogs] = useState<LogEvent[]>([]);
  const [diagnosis, setDiagnosis] = useState<Diagnosis | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectIncident = useCallback(async (id: string, list: IncidentSummary[]) => {
    setIncidentId(id);
    setDiagnosis(null);
    setGoalId(list.find((i) => i.id === id)?.suggested_hypothesis ?? null);
    try { setLogs(await api.logs(id)); } catch (e) { setError((e as Error).message); }
  }, []);

  const load = useCallback(async () => {
    setLoading(true); setError(null);
    try {
      const [inc, g] = await Promise.all([api.incidents(), api.goals()]);
      setIncidents(inc); setGoals(g);
      if (inc.length) await selectIncident(inc[0].id, inc);
    } catch (e) { setError((e as Error).message); }
    finally { setLoading(false); }
  }, [selectIncident]);

  useEffect(() => { load(); }, [load]);

  const run = async () => {
    if (!incidentId || !goalId) return;
    setRunning(true); setError(null);
    try { setDiagnosis(await api.diagnose(incidentId, goalId)); }
    catch (e) { setError((e as Error).message); }
    finally { setRunning(false); }
  };

  const evidence = useMemo(() => new Set(diagnosis?.evidence_event_ids ?? []), [diagnosis]);

  return (
    <SafeAreaProvider>
      <SafeAreaView className="flex-1 bg-ink">
        <StatusBar style="light" />
        <ScrollView contentContainerClassName="px-4 pb-16 pt-4 w-full max-w-3xl self-center">
          <Text className="text-2xl font-bold text-white">Cybersecurity Troubleshooting Expert System</Text>
          <Text className="mt-1 text-sm text-mist">Pick a case, state a hypothesis, and see how the rules prove or reject it. All data is simulated.</Text>

          {loading ? <ActivityIndicator className="mt-10" color="#F5B544" /> : null}
          {error ? (
            <View className="mt-4 rounded-xl border border-bad/60 bg-bad/10 p-4">
              <Text className="text-sm text-white">{error}</Text>
              <Text className="mt-1 text-xs text-mist">Tried {API_URL}. Start the backend, or set EXPO_PUBLIC_API_URL.</Text>
              <Pressable accessibilityRole="button" onPress={load} className="mt-2"><Text className="text-sm font-medium text-info">Try again</Text></Pressable>
            </View>
          ) : null}

          {incidents.length > 0 ? (
            <>
              <IncidentPicker incidents={incidents} selectedId={incidentId} onSelect={(id) => selectIncident(id, incidents)} />
              <LogPreview logs={logs} evidence={evidence} />
              <HypothesisPicker goals={goals} selected={goalId} onSelect={setGoalId} onRun={run} running={running} disabled={!incidentId || !goalId} />
            </>
          ) : null}

          {diagnosis ? (
            <>
              <Verdict d={diagnosis} />
              <ReasoningTrace trace={diagnosis.trace} />
              <RemediationList d={diagnosis} />
            </>
          ) : null}
        </ScrollView>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

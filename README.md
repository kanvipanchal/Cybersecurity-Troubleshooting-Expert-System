# Cybersecurity Troubleshooting Expert System

A rule-based expert system that diagnoses simulated security incidents with **backward chaining**.
Pick an incident, state a hypothesis (for example "Malware infection"), and the engine works backward
to find which symptoms must be true, tests each one against recorded logs, and shows every step.

**Safety:** all data is synthetic (RFC 5737 documentation IPs). The backend never scans a network,
runs a shell command, or executes data from the logs. Evaluators only read in-memory JSON.

## Structure

```
cyber-expert-system/
├── backend/
│   ├── app/
│   │   ├── main.py            FastAPI app and endpoints
│   │   ├── engine.py          Backward-chaining inference engine and trace
│   │   ├── knowledge_base.py  Loads and validates rules.json
│   │   ├── evaluators.py      Read-only symptom tests over log events
│   │   └── store.py           Loads mock incidents
│   ├── data/
│   │   ├── rules.json         Symptoms, goals, rules, remediation advice
│   │   └── incidents.json     Mock logs (generated, deterministic)
│   ├── scripts/generate_mock_data.py
│   └── tests/test_engine.py
└── frontend/                  Expo (React Native) + NativeWind
    ├── App.tsx
    └── src/{api,config,types}.ts, src/components/*
```

## Run the backend (Python 3.10+)

In PowerShell:

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest                                          # optional: verify the engine
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

In Bash:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest                                          # optional: verify the engine
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000        #this to run 
```

Docs at http://localhost:8000/docs. Regenerate mock data with `python scripts/generate_mock_data.py`.

## Run the frontend (Node 18+)

```bash
cd frontend
npm install
npx expo install --fix        # aligns package versions with your Expo SDK
npm run web                   # or: npm run android / npm run ios / npm start
```

API address:
- Web and iOS simulator: `http://localhost:8000` (default).
- Android emulator: `http://10.0.2.2:8000` (default on Android).
- Physical phone: `EXPO_PUBLIC_API_URL=http://<your-computer-LAN-IP>:8000 npm start`, and add your
  Expo web origin to `CORS_ORIGINS` on the backend if you use the browser.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Status |
| GET | `/api/incidents` | Incident summaries |
| GET | `/api/incidents/{id}/logs` | Mock log events |
| GET | `/api/goals` | Hypotheses the system can test |
| POST | `/api/diagnose` | `{ "incident_id": "INC-002", "goal": "malware_infection" }` returns verdict, trace, evidence, remediation |

## How backward chaining works here

`prove(goal)`: if the goal is a symptom, test it against the logs. Otherwise, for each rule that
concludes the goal, prove every condition (recursively) and stop at the first rule that fully holds.
Results are memoised, circular rule chains are rejected at load time, and confidence is the rule's
certainty times the weakest condition.

Example for `malware_infection` on INC-002: R4 needs `c2_beaconing` → R3 needs port 4444 traffic
(found) and periodic beaconing (60s interval, about 2% jitter) → then `high_cpu_unknown_process`
(found) → R4 fires at 86% confidence. INC-004 shows the opposite: regular traffic and high CPU exist,
but they come from a known backup process, so every rule is rejected.

## Add or change rules

Edit `backend/data/rules.json` only. Add a symptom (choose an evaluator: `match_events`,
`grouped_threshold`, `success_after_failures`, `periodic_beacon`), then reference it in a rule's `if`
list. The server validates unknown names, bad operators, and loops at startup.

## Hardening notes for real deployment

Add authentication, rate limiting, and a strict `CORS_ORIGINS`. Serve over HTTPS. Keep the mock-only
design: if you later ingest real logs, treat every field as untrusted text.

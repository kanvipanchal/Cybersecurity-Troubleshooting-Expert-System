"""Generate deterministic, fully synthetic incident logs (RFC 5737 documentation IPs only).

Run:  python scripts/generate_mock_data.py
"""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

rng = random.Random(1337)
BASE = datetime(2026, 10, 24, 2, 0, 0, tzinfo=timezone.utc)


class Log:
    def __init__(self, prefix):
        self.prefix, self.events = prefix, []

    def add(self, t, type_, host, **fields):
        self.events.append({"ts": (BASE + timedelta(seconds=t)).isoformat(), "type": type_, "host": host, **fields})

    def done(self):
        self.events.sort(key=lambda e: e["ts"])
        return [{"id": f"{self.prefix}-{i:03d}", **e} for i, e in enumerate(self.events, 1)]


def brute_force():
    h, L = "SRV-WEB01", Log("e1")
    users = ["admin", "root", "oracle", "test", "ubuntu", "deploy", "postgres", "guest"]
    for i in range(26):
        L.add(i * 7 + rng.randint(0, 3), "auth_failure", h, user=users[i % 8], src_ip="203.0.113.45", service="sshd")
    L.add(200, "auth_success", h, user="deploy", src_ip="203.0.113.45", service="sshd")
    L.add(40, "auth_success", h, user="alice", src_ip="10.0.4.12", service="sshd")
    L.add(120, "auth_failure", h, user="alice", src_ip="10.0.4.12", service="sshd")
    L.add(150, "process_metric", h, process="nginx", pid=811, cpu=14, known=True)
    return {
        "id": "INC-001", "title": "Repeated SSH failures, then a login", "host": h,
        "description": "Web server auth log shows a burst of SSH failures from one outside address.",
        "suggested_hypothesis": "credential_compromise", "logs": L.done(),
    }


def malware_c2():
    h, L = "WS-014", Log("e2")
    L.add(5, "dns", h, domain="update-cdn-check.example", age_days=3)
    L.add(20, "persistence", h, mechanism="registry_run_key", path="HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\svchost32", process="svchost32.exe")
    for i in range(12):
        L.add(30 + i * 60 + rng.randint(-1, 1), "network_conn", h, dst_ip="198.51.100.77", dst_port=4444, bytes_out=rng.randint(180, 260), process="svchost32.exe")
    for i in range(6):
        L.add(rng.randint(10, 700), "network_conn", h, dst_ip="203.0.113.10", dst_port=443, bytes_out=rng.randint(2000, 90000), process="chrome.exe")
    for i in range(5):
        L.add(60 + i * 120, "process_metric", h, process="svchost32.exe", pid=4312, cpu=rng.randint(88, 97), known=False, path="C:\\Users\\Public\\svchost32.exe")
    L.add(100, "process_metric", h, process="chrome.exe", pid=2210, cpu=12, known=True, path="C:\\Program Files\\Chrome\\chrome.exe")
    return {
        "id": "INC-002", "title": "Slow workstation with odd outbound traffic", "host": h,
        "description": "A user reports a sluggish PC. Egress logs show repeated traffic on port 4444.",
        "suggested_hypothesis": "malware_infection", "logs": L.done(),
    }


def priv_esc():
    h, L = "SRV-APP02", Log("e3")
    L.add(10, "auth_success", h, user="jsmith", src_ip="10.0.4.33", service="sshd")
    L.add(60, "sudo", h, user="jsmith", command="/bin/bash")
    L.add(75, "group_change", h, user="jsmith", group="sudo", actor="jsmith", action="add")
    L.add(90, "sudo", h, user="jsmith", command="cat /etc/shadow")
    L.add(30, "sudo", h, user="admin_ops", command="systemctl status nginx")
    L.add(45, "group_change", h, user="bob", group="docker", actor="admin_ops", action="add")
    L.add(50, "process_metric", h, process="postgres", pid=902, cpu=22, known=True)
    return {
        "id": "INC-003", "title": "Standard user suddenly has root", "host": h,
        "description": "Audit log shows a regular user running root commands on an app server.",
        "suggested_hypothesis": "privilege_escalation", "logs": L.done(),
    }


def benign():
    h, L = "SRV-FILE01", Log("e4")
    for i in range(3):
        L.add(i * 40, "auth_failure", h, user="alice", src_ip="10.0.4.12", service="smb")
    L.add(150, "auth_success", h, user="alice", src_ip="10.0.4.12", service="smb")
    for i in range(8):
        L.add(i * 300, "network_conn", h, dst_ip="10.0.9.5", dst_port=443, bytes_out=500000, process="backup.exe")
    for i in range(4):
        L.add(i * 400, "process_metric", h, process="backup.exe", pid=1500, cpu=90, known=True, path="C:\\Program Files\\Backup\\backup.exe")
    L.add(10, "dns", h, domain="backup.corp.example", age_days=3650)
    return {
        "id": "INC-004", "title": "Nightly backup alerts (likely benign)", "host": h,
        "description": "Monitoring flagged high CPU and regular outbound traffic during the backup window.",
        "suggested_hypothesis": "malware_infection", "logs": L.done(),
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "incidents.json"
    out.write_text(json.dumps([brute_force(), malware_c2(), priv_esc(), benign()], indent=2) + "\n")
    print(f"wrote {out}")

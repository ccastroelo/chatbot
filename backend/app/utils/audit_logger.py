import json
from datetime import datetime
import os

LOG_FILE = "data/audit_log.json"

def registrar_evento(user_id: str, evento: str, origem: str):
    os.makedirs("data", exist_ok=True)

    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": user_id,
        "evento": evento,
        "origem": origem
    }

    try:
        with open(LOG_FILE, "r") as f:
            logs = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        logs = []

    logs.append(log_entry)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)

import json
import os

CURATION_LOG = "backend/data/curation/curation_log.json"
CONVERSATION_PATH = "backend/data/user_conversations/"
output = []

with open(CURATION_LOG, "r") as f:
    curations = json.load(f)

for c in curations:
    if c["status"] == "nao" and c["suggestion"]:
        filename = os.path.join(CONVERSATION_PATH, c["id"])
        if os.path.exists(filename):
            with open(filename, "r") as fconv:
                conv = json.load(fconv)
                output.append({
                    "prompt": conv["message"],
                    "completion": c["suggestion"]
                })

os.makedirs("data/training", exist_ok=True)

with open("data/training/training_dataset.jsonl", "w") as fout:
    for pair in output:
        fout.write(json.dumps(pair) + "\n")

print(f"{len(output)} pares de treino salvos em data/training/training_dataset.jsonl")

import json
import os

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_ID = os.getenv("TELEGRAM_ADMIN_ID", "")

for path, default in [("questions.json", []), ("state.json", {}), ("scores.json", {})]:
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=2)

print("RAYLIFE bot sync check complete.")

import os, hmac, hashlib, requests
from flask import Flask, request, jsonify

app = Flask(__name__)

NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "Deputy-George-Lara-2026")
DEPUTY_TOKEN = os.environ.get("DEPUTY_TOKEN", "")
DEPUTY_INSTALL = os.environ.get("DEPUTY_INSTALL", "globo")
DEPUTY_GEO = os.environ.get("DEPUTY_GEO", "na")
WEBHOOK_SECRET = os.environ.get("DEPUTY_WEBHOOK_SECRET", "")
AUTO_CLAIM = os.environ.get("AUTO_CLAIM", "0") == "1"

BASE_URL = f"https://{DEPUTY_INSTALL}.{DEPUTY_GEO}.deputy.com"
HEADERS = {"Authorization": f"Bearer {DEPUTY_TOKEN}", "Content-Type": "application/json"}

@app.route("/deputy/webhook", methods=["POST"])
def webhook():
    payload = request.get_json(silent=True) or {}
    event = payload.get("event", "")
    data = payload.get("data", {})

    if "RosterOpen" in event:
        roster_id = data.get("Id") or data.get("intRosterId")
        start = data.get("StartTime", "")
        end = data.get("EndTime", "")
        msg = f"Turno disponible: {start} - {end} (ID: {roster_id})"
        requests.post(f"https://ntfy.sh/{NTFY_TOPIC}",
                      data=msg.encode("utf-8"),
                      headers={"Title": "Turno disponible en Deputy"})

        if AUTO_CLAIM and roster_id:
            r = requests.post(f"{BASE_URL}/api/v1/my/roster/bids/request",
                              headers=HEADERS,
                              json={"intRosterArray": [roster_id]})
            if r.status_code == 200:
                requests.post(f"https://ntfy.sh/{NTFY_TOPIC}",
                              data=f"ACEPTADO: {start} - {end}".encode("utf-8"),
                              headers={"Title": "Turno aceptado"})

    return jsonify({"ok": True})

@app.route("/")
def health():
    return "Deputy Webhook Relay OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

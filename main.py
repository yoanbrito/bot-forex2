import os
import time
import requests

TOKEN = os.getenv("TOKEN")
URL = f"https://api.telegram.org/bot{TOKEN}"

def get_updates(offset=None):
    r = requests.get(f"{URL}/getUpdates", params={"timeout": 30, "offset": offset})
    return r.json().get("result", [])

def send_message(chat_id, text):
    requests.post(f"{URL}/sendMessage", data={"chat_id": chat_id, "text": text})

print("Bot encendido...")
offset = None
while True:
    try:
        updates = get_updates(offset)
        for u in updates:
            offset = u["update_id"] + 1
            msg = u.get("message", {})
            chat_id = msg.get("chat", {}).get("id")
            text = msg.get("text", "")
            if text == "/start":
                send_message(chat_id, "Hola! Soy tu bot de Forex, estoy en vivo ✅")
            else:
                send_message(chat_id, f"Recibido: {text}")
    except Exception as e:
        print("Error:", e)
        time.sleep(5)

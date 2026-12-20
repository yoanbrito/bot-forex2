import os
import requests
import time
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.getenv("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    try:
        requests.post(f"{BASE}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
    except Exception as e:
        print("Error enviando:", e)

def run_bot():
    print("Bot encendido...")
    last = None
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"timeout": 30, "offset": last}, timeout=35)
            data = r.json()
            for u in data.get("result", []):
                last = u["update_id"] + 1
                msg = u.get("message", {})
                text = msg.get("text", "")
                chat = msg.get("chat", {}).get("id")
                if not chat:
                    continue
                if text == "/start":
                    send(chat, "Bot funcionando ✅\nEscribe /senales para ver señales")
                elif text == "/senales":
                    send(chat, "EUR/USD: COMPRA 📈\nGBP/USD: VENTA 📉\nXAU/USD: COMPRA 📈")
                else:
                    send(chat, "Escribe /start o /senales")
        except Exception as e:
            print("Error:", e)
            time.sleep(5)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot activo")
    def log_message(self, *a):
        pass

port = int(os.getenv("PORT", 10000))
threading.Thread(target=lambda: HTTPServer(("0.0.0.0", port), H).serve_forever(), daemon=True).start()
run_bot()

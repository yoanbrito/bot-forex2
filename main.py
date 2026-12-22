import os
import time
import threading
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, time as dtime
import pytz

TOKEN = os.getenv("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
CHAT_ID = os.getenv("CHAT_ID", "")

def send(chat_id, text):
    try:
        requests.post(f"{BASE}/sendMessage", json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})
    except Exception as e:
        print("Error enviando:", e)

def get_price(symbol="EURUSD=X"):
    try:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=5m&range=1d", headers={"User-Agent": "Mozilla/5.0"}, timeout=10).json()
        closes = r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        return [c for c in closes if c is not None]
    except Exception as e:
        print("Error precio:", e)
        return []

def ny_orb_job():
    # Calcula ORB NY 9:30 - 10:00 y manda ruptura
    # Este bot revisa cada minuto
    sent_today = ""
    while True:
        try:
            ny = datetime.now(pytz.timezone("America/New_York"))
            today = ny.strftime("%Y-%m-%d")
            # Solo Lunes a Viernes, 10:00 a 11:00 NY
            if ny.weekday() < 5 and ny.hour == 10 and sent_today != today:
                prices = get_price("EURUSD=X")
                if prices:
                    orb_high = max(prices[-6:])
                    orb_low = min(prices[-6:])
                    msg = f"🗽 *NY ORB - EURUSD*\n\nRango 9:30-10:00 NY:\n🔼 Alto: {orb_high:.5f}\n🔽 Bajo: {orb_low:.5f}\n\nSi rompe arriba -> COMPRA\nSi rompe abajo -> VENTA\nSL: dentro del rango\nTP: 1:2"
                    if CHAT_ID:
                        send(CHAT_ID, msg)
                    sent_today = today
        except Exception as e:
            print(e)
        time.sleep(60)

def run_bot():
    print("Bot encendido...")
    threading.Thread(target=ny_orb_job, daemon=True).start()
    last = None
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"timeout": 30, "offset": last}, timeout=40).json()
            for u in r.get("result", []):
                last = u["update_id"] + 1
                msg = u.get("message", {})
                text = msg.get("text", "")
                chat = msg.get("chat", {}).get("id")
                if text == "/start":
                    send(chat, "🤖 Bot NY ORB encendido\n\nTe mando el rango de New York 9:30-10:00 de EURUSD todos los días a las 10:00 AM NY.\n\nComandos:\n/orb - ver rango ahora")
                elif text == "/orb":
                    prices = get_price("EURUSD=X")
                    if prices:
                        send(chat, f"📊 EURUSD ahora: {prices[-1]:.5f}\nRango últimas velas 5m:\nAlto: {max(prices[-6:]):.5f}\nBajo: {min(prices[-6:]):.5f}")
        except Exception as e:
            print(e)
            time.sleep(5)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, *a): pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.getenv("PORT", 10000))), H).serve_forever(), daemon=True).start()
run_bot()

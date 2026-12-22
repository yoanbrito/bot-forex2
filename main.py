import os, time, requests, threading
from datetime import datetime
import pytz
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.getenv("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
CHAT_ID = os.getenv("CHAT_ID", "")

def send(chat_id, text):
    try: requests.post(f"{BASE}/sendMessage", data={"chat_id": chat_id, "text": text})
    except Exception as e: print(e)

def calcular_senal():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?interval=5m&range=1d"
    data = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}).json()
    r = data["chart"]["result"][0]
    tz_ny = pytz.timezone("America/New_York")
    orb_h, orb_l = [], []
    for i, ts in enumerate(r["timestamp"]):
        dt = datetime.fromtimestamp(ts, tz_ny)
        if dt.hour == 9 and 30 <= dt.minute < 60:
            if r

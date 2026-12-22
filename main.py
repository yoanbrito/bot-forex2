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
            if r["indicators"]["quote"][0]["high"][i] is not None:
                orb_h.append(r["indicators"]["quote"][0]["high"][i])
                orb_l.append(r["indicators"]["quote"][0]["low"][i])
    if not orb_h: return "🔴 HOY NO TE METAS"
    alto = max(orb_h); bajo = min(orb_l)
    rango_pips = (alto - bajo) * 10000
    if rango_pips < 8 or rango_pips > 35:
        return f"🔴 HOY NO TE METAS\nRango feo: {rango_pips:.1f} pips"
    ultimo = r["indicators"]["quote"][0]["close"][-1]
    if ultimo >= alto:
        e = alto + 0.0002; sl = bajo; tp = e + (e - sl)*2
        return f"🟢 HOY SÍ - COMPRA\nEntra en: {e:.5f}\nSL en: {sl:.5f}\nTP en: {tp:.5f}"
    elif ultimo <= bajo:
        e = bajo - 0.0002; sl = alto; tp = e - (sl - e)*2
        return f"🔴 HOY SÍ - VENTA\nEntra en: {e:.5f}\nSL en: {sl:.5f}\nTP en: {tp:.5f}"
    else:
        e_c = alto + 0.0002; s_c = bajo; t_c = e_c + (e_c - s_c)*2
        e_v = bajo - 0.0002; s_v = alto; t_v = e_v - (s_v - e_v)*2
        return f"🟢 HOY SÍ, ESPERA ROMPIMIENTO\nCOMPRA en {e_c:.5f}\nSL {s_c:.5f} | TP {t_c:.5f}\nVENTA en {e_v:.5f}\nSL {s_v:.5f} | TP {t_v:.5f}"
def escuchar_comandos():
    offset = 0
    while True:
        try:
            resp = requests.get(f"{BASE}/getUpdates", params={"timeout": 20, "offset": offset}).json()
            for u in resp.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                texto = msg.get("text", "")
                cid = msg.get("chat", {}).get("id")
                if texto in ["/start", "/senales", "/orb"]:
                    if texto == "/start":
                        send(cid, "🤖 Bot encendido\n/senales para ver señal")
                    else:
                        send(cid, calcular_senal())
        except Exception as e: print(e)
        time.sleep(2)

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", 10000), H).serve_forever()
threading.Thread(target=keep_alive, daemon=True).start()
threading.Thread(target=escuchar_comandos, daemon=True).start()

print("Bot listo con Entrada, SL y TP")
ya_mando = None
while True:
    tz_rd = pytz.timezone("America/Santo_Domingo")
    ahora = datetime.now(tz_rd)
    if ahora.hour == 11 and ahora.minute == 0 and ya_mando != ahora.date():
        try: send(CHAT_ID, calcular_senal())
        except Exception as e: print(e)
        ya_mando = ahora.date()
    time.sleep(30)

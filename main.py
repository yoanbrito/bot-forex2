import os, requests, time, threading, pytz
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID", "")
BASE = f"https://api.telegram.org/bot{TOKEN}"

def send(cid, texto):
    try: requests.post(f"{BASE}/sendMessage", json={"chat_id": cid, "text": texto})
    except: pass

def calcular_senal():
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?interval=5m&range=2d"
        headers = {"User-Agent": "Mozilla/5.0"}
        d = requests.get(url, headers=headers, timeout=15).json()
        r = d["chart"]["result"][0]
        ts = r["timestamp"]
        q = r["indicators"]["quote"][0]
        highs = q["high"]; lows = q["low"]; closes = q["close"]
        tz_rd = pytz.timezone("America/Santo_Domingo")
        # Buscar velas de 10 a 11 de hoy
        hoy = datetime.now(tz_rd).date()
        rango_high = None; rango_low = None
        for i, t in enumerate(ts):
            if highs[i] is None: continue
            dt = datetime.fromtimestamp(t, tz_rd)
            if dt.date() == hoy and dt.hour == 10:
                if rango_high is None: rango_high = highs[i]; rango_low = lows[i]
                else:
                    rango_high = max(rango_high, highs[i])
                    rango_low = min(rango_low, lows[i])
        if rango_high is None:
            return "🔴 HOY NO TE METAS\nTodavia no hay rango"
        rango_pips = (rango_high - rango_low) * 10000
        if rango_pips < 10:
            return f"🔴 HOY NO TE METAS\nRango feo: {rango_pips:.1f} pips\nQuédate tranquilo, no entres."
        # Precio actual
        precio = closes[-1]
        if precio > rango_high:
            entrada = rango_high
            sl = rango_low
            tp = entrada + (entrada - sl) * 2
            return f"🟢 HOY SÍ, MÉTETE - COMPRA\n\nEntra en: {entrada:.5f}\nSL en: {sl:.5f}\nTP en: {tp:.5f}"
        elif precio < rango_low:
            entrada = rango_low
            sl = rango_high
            tp = entrada - (sl - entrada) * 2
            return f"🔴 HOY SÍ, MÉTETE - VENTA\n\nEntra en: {entrada:.5f}\nSL en: {sl:.5f}\nTP en: {tp:.5f}"
        else:
            return f"🟡 ESPERA ROMPIMIENTO\nRango: {rango_low:.5f} - {rango_high:.5f}\nRango: {rango_pips:.1f} pips"
    except Exception as e:
        return f"Error: {e}"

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
    schedule.every().day.at("23:20").do(job_diaria)
        try: send(CHAT_ID, calcular_senal())
        except Exception as e: print(e)
        ya_mando = ahora.date()
    time.sleep(30)

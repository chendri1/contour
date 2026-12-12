#!/usr/bin/env python3
"""
Lokale server voor het intervals.icu-dashboard.

Start:   python3 serve.py
Open:    http://localhost:8787

Serveert index.html (plus de app-bestanden) en stuurt verzoeken door:
  /api/...     -> intervals.icu
  /garmin/...  -> Garmin Connect Personal API (zelfde werking als de Cloudflare Worker)
Zo heeft de browser geen last van CORS. De server luistert alleen op je eigen
computer (127.0.0.1), bewaart geen keys of tokens en logt nooit headers.
"""
import http.server
import os
import urllib.error
import urllib.request

PORT = int(os.environ.get("PORT", "8787"))
HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = "https://intervals.icu"
# De pagina heet index.html (in de repository) of dashboard.html (oudere versies).
PAGE = "index.html" if os.path.exists(os.path.join(HERE, "index.html")) else "dashboard.html"
GARMIN = "https://personal.connectapi.garmin.com"
GARMIN_TOKEN = "/personalapitoken-service/personal-api/personal-api-key/token"
# Alleen deze onderdelen van de Garmin-API worden doorgegeven.
GARMIN_ALLOWED = ("/activitylist-service/", "/usersummary-service/", "/sleep-service/", "/hrv-service/", "/wellness-service/")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=HERE, **kwargs)

    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html", "/dashboard.html"):
            self.path = "/" + PAGE
            return super().do_GET()
        if self.path.startswith("/api/"):
            return self.proxy(UPSTREAM + self.path)
        if self.path.startswith("/garmin/"):
            sub = self.path[len("/garmin"):]
            if sub.startswith(GARMIN_ALLOWED) and ".." not in sub:
                return self.proxy(GARMIN + sub)
            return self.send_error(404)
        clean = self.path.split("?")[0]
        if clean in ("/manifest.webmanifest", "/sw.js") or (
                clean.startswith("/icons/") and clean.endswith(".png") and ".." not in clean):
            return super().do_GET()
        self.send_error(404)

    def end_headers(self):
        # Nooit een oude versie uit de browsercache laten zien.
        if not self.path.startswith(("/api/", "/garmin/")):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_POST(self):
        # Alleen het omwisselen van je Garmin-key voor een token (24 uur geldig).
        if self.path.split("?")[0] == "/garmin/token":
            return self.proxy(GARMIN + GARMIN_TOKEN, method="POST")
        self.send_error(404)

    def proxy(self, url, method="GET"):
        req = urllib.request.Request(url, method=method, data=b"" if method == "POST" else None)
        auth = self.headers.get("Authorization")
        if auth:
            req.add_header("Authorization", auth)
        req.add_header("Accept", "*/*" if method == "POST" else "application/json")
        req.add_header("User-Agent", "intervals-dashboard-local/1.0")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body, status = r.read(), r.status
                ctype = r.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as e:
            body, status = e.read(), e.code
            ctype = e.headers.get("Content-Type", "text/plain")
        except Exception as e:  # netwerkfout
            body, status, ctype = str(e).encode(), 502, "text/plain"
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # Log alleen het pad zonder querystring, nooit headers.
        print(f"  {self.command} {self.path.split('?')[0]} -> {args[1] if len(args) > 1 else ''}")


if __name__ == "__main__":
    import time
    page = os.path.join(HERE, PAGE)
    if not os.path.exists(page):
        print(f"Let op: er staat geen index.html of dashboard.html in {HERE}")
    else:
        stamp = time.strftime("%d-%m-%Y %H:%M", time.localtime(os.path.getmtime(page)))
        print(f"Dashboard: {page}\n           (laatst gewijzigd {stamp})")
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print(f"Poort {PORT} is al in gebruik: er draait waarschijnlijk nog een oude serve.py."
              " Sluit dat venster (of druk daar Ctrl+C) en start opnieuw.")
        raise SystemExit(1)
    print(f"Dashboard draait op http://localhost:{PORT}  (stoppen: Ctrl+C)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGestopt.")

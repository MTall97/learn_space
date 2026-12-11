# Fausse appli : renvoie en JSON la méthode, le chemin brut et les en-têtes reçus
# (Host, Authorization, X-Forwarded-For) pour vérifier ce que le proxy transmet.
# Usage : python3 fausse_appli.py PORT
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class H(BaseHTTPRequestHandler):
    def rep(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n: self.rfile.read(n)
        corps = json.dumps({"appli": True, "methode": self.command, "chemin": self.path,
                            "host": self.headers.get("Host"),
                            "authorization": self.headers.get("Authorization"),
                            "xff": self.headers.get("X-Forwarded-For"),
                            "cookie": (self.headers.get("Cookie") or "")[:60]}).encode()
        self.send_response(200); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length", str(len(corps))); self.end_headers(); self.wfile.write(corps)
    do_GET = do_POST = do_HEAD = do_PUT = do_DELETE = rep
    def log_message(self, f, *a): sys.stderr.write("APPLI %s\n" % (f % a))
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()

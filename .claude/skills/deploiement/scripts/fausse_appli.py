# Fausse appli : renvoie en JSON la méthode, le chemin brut et les en-têtes reçus
# (Host, Authorization, X-Forwarded-For) pour vérifier ce que le proxy transmet.
# Usage : python3 fausse_appli.py PORT [--refuser-expire]
# Avec --refuser-expire, elle répond 401 quand le jeton reçu a dépassé son « exp »
# (comme une vraie appli qui revérifie le jeton), pour essayer la reconnexion.
import base64, json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
REFUSER = "--refuser-expire" in sys.argv
def reste(auth):
    try:
        charge = auth.split(" ")[1].split(".")[1]
        charge += "=" * (-len(charge) % 4)
        return json.loads(base64.urlsafe_b64decode(charge))["exp"] - int(time.time())
    except Exception:
        return None
class H(BaseHTTPRequestHandler):
    def rep(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n: self.rfile.read(n)
        auth = self.headers.get("Authorization")
        r = reste(auth) if auth else None
        code = 401 if REFUSER and (r is None or r <= 0) else 200
        corps = json.dumps({"appli": True, "methode": self.command, "chemin": self.path,
                            "host": self.headers.get("Host"),
                            "authorization": auth, "secondes_restantes": r,
                            "xff": self.headers.get("X-Forwarded-For"),
                            "cookie": (self.headers.get("Cookie") or "")[:60]}).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length", str(len(corps))); self.end_headers(); self.wfile.write(corps)
    do_GET = do_POST = do_HEAD = do_PUT = do_DELETE = rep
    def log_message(self, f, *a): sys.stderr.write("APPLI %s\n" % (f % a))
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()

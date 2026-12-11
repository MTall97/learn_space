# Faux fournisseur OIDC (rôle de Google ou Microsoft) pour essayer oauth2-proxy en local.
# Usage : python3 faux_fournisseur_oidc.py PORT [DUREE_DU_JETON_EN_S]  (besoin du paquet cryptography)
# Courriel renvoyé : admin@exemple.ml ; le changer avec GET /choisir?email=...
# Écrit par le juge du 11/12/2026 ; jetons RS256 signés par une clé tirée au démarrage.
import json, sys, time, base64, secrets, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
PORT = int(sys.argv[1]); ISS = f"http://127.0.0.1:{PORT}"
DUREE = int(sys.argv[2]) if len(sys.argv) > 2 else 3600
cle = rsa.generate_private_key(public_exponent=65537, key_size=2048)
pub = cle.public_key().public_numbers()
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
i2b = lambda i: i.to_bytes((i.bit_length()+7)//8, "big")
JWK = {"kty":"RSA","kid":"k1","use":"sig","alg":"RS256","n":b64(i2b(pub.n)),"e":b64(i2b(pub.e))}
etat = {"email": "admin@exemple.ml"}; codes = {}
def jwt(claims):
    h = b64(json.dumps({"alg":"RS256","kid":"k1","typ":"JWT"}).encode()); p = b64(json.dumps(claims).encode())
    s = cle.sign(f"{h}.{p}".encode(), padding.PKCS1v15(), hashes.SHA256()); return f"{h}.{p}.{b64(s)}"
class H(BaseHTTPRequestHandler):
    def js(self, o, code=200):
        c = json.dumps(o).encode(); self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length", str(len(c))); self.end_headers(); self.wfile.write(c)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/.well-known/openid-configuration":
            return self.js({"issuer":ISS,"authorization_endpoint":ISS+"/authorize","token_endpoint":ISS+"/token",
                "jwks_uri":ISS+"/jwks","userinfo_endpoint":ISS+"/userinfo","response_types_supported":["code"],
                "subject_types_supported":["public"],"id_token_signing_alg_values_supported":["RS256"],
                "code_challenge_methods_supported":["S256","plain"]})
        if u.path == "/jwks": return self.js({"keys":[JWK]})
        if u.path == "/choisir": etat["email"] = q["email"]; return self.js(etat)
        if u.path == "/authorize":
            c = secrets.token_hex(8); codes[c] = {"nonce": q.get("nonce"), "client_id": q.get("client_id"), "email": etat["email"]}
            sys.stderr.write(f"IDP authorize redirect_uri={q.get('redirect_uri')} scope={q.get('scope')}\n")
            loc = q["redirect_uri"] + ("&" if "?" in q["redirect_uri"] else "?") + urllib.parse.urlencode({"code": c, "state": q.get("state","")})
            self.send_response(302); self.send_header("Location", loc); self.end_headers(); return
        if u.path == "/userinfo": return self.js({"sub":"u1","email":etat["email"],"email_verified":True})
        self.js({"err":"?"}, 404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); f = dict(urllib.parse.parse_qsl(self.rfile.read(n).decode()))
        if self.path == "/token":
            d = codes.pop(f.get("code"), None)
            if not d: return self.js({"error":"invalid_grant"}, 400)
            now = int(time.time())
            cl = {"iss":ISS,"aud":d["client_id"],"sub":"u-"+d["email"],"email":d["email"],"email_verified":True,"iat":now,"exp":now+DUREE}
            if d["nonce"]: cl["nonce"] = d["nonce"]
            return self.js({"access_token":"at-"+secrets.token_hex(8),"token_type":"Bearer","expires_in":DUREE,"id_token":jwt(cl)})
        self.js({"err":"?"}, 404)
    def log_message(self, f, *a): sys.stderr.write("IDP %s\n" % (f % a))
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()

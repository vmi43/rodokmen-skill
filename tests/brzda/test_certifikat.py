"""Test rady k certifikátu v tools/slusne.py: web s certifikátem, kterému Python nevěří (firemní SSL inspekce),
skončí chybou jako dřív a k ní slusne.py vypíše radu s balíčkem truststore. Bez chyby certifikátu rada nepadne.
Převzato z upstreamu vzoha/dejiny-domu-skill (eb7e19c), přepsáno na naši brzdu.

Z kořene repozitáře, složka s testovaným slusne.py je argument:
  python3 -I tests/brzda/test_certifikat.py shared/tools
  (Windows: python -I -X utf8 …)
Potřebuje openssl (vyrobí certifikát na den). Komunikuje jen s lokálními servery na 127.0.0.1 (localhost brzda
nebrzdí), stav brzdy je v dočasné složce (SLUSNE_STAV). Je-li nainstalovaný truststore, rada se záměrně nevypíše –
test pak vynechá první směr.
"""
import contextlib, io, os, shutil, ssl, subprocess, sys, tempfile, threading, urllib.error, urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

TOOLS = os.path.abspath(sys.argv[1])
tmp = tempfile.mkdtemp(prefix="slusne_certifikat_")
os.environ["SLUSNE_STAV"] = tmp
sys.path.insert(0, TOOLS)
import slusne  # noqa: E402,F401  (import zapne úpravu http.client)

VYSLEDKY = []


def check(popis, ok, detail=""):
    VYSLEDKY.append(ok)
    print(f"{'OK ' if ok else 'CHYBA'} {popis}{'' if ok else ' – ' + detail}")


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


def server(kontext=None):
    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
    if kontext:
        s.socket = kontext.wrap_socket(s.socket, server_side=True)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


def stahni(url):
    chyba, vyjimka = io.StringIO(), None
    with contextlib.redirect_stderr(chyba):
        try:
            urllib.request.urlopen(url, timeout=10).read()
        except urllib.error.URLError as e:
            vyjimka = e
    return vyjimka, chyba.getvalue()


if not shutil.which("openssl"):
    sys.exit("bez openssl nejde vyrobit certifikát")
cert = os.path.join(tmp, "cert.pem")
subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes",
                "-keyout", cert, "-out", cert, "-days", "1", "-subj", "/CN=127.0.0.1"], check=True, capture_output=True)
kontext = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
kontext.load_cert_chain(cert)

# 1) Neověřený certifikát: chyba zůstane, k ní rada
e, err = stahni(f"https://127.0.0.1:{server(kontext)}/ok")
check("neověřený certifikát skončí chybou (ověřování zůstává zapnuté)",
      e is not None and isinstance(e.reason, ssl.SSLCertVerificationError), repr(e))
if "truststore" in sys.modules:
    print("--  truststore je nainstalovaný: rada se nevypisuje, směr s radou vynechán")
else:
    check("k chybě certifikátu přijde rada s truststore", "truststore" in err and "instalace.md" in err, repr(err))

# 2) Bez chyby certifikátu rada nepadne
e, err = stahni(f"http://127.0.0.1:{server()}/ok")
check("běžné stažení projde bez rady", e is None and "truststore" not in err, f"{e!r} {err!r}")

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)

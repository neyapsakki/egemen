import json, os, sys, tempfile, threading, http.server
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, bulut, araclar as A
ayar.klasorleri_hazirla()
gelen = []; durum = {"hata": False}
class U(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); gelen.append((self.headers.get("Authorization"), j))
        if durum["hata"]: self.send_response(503); self.end_headers(); return
        v = json.dumps({"model": "groq/llama-3.3-70b", "choices": [{"message": {"content": "BULUT ÖZETİ"}}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), U); threading.Thread(target=s.serve_forever, daemon=True).start()
ayar.yaz({"bulut": {"etkin": True, "adres": "http://127.0.0.1:%d" % s.server_address[1]}})
ayar.gizli_yaz("bulut.anahtar", "deneme-anahtar")
class Yerel:
    def sohbet(self, m, **k):
        class C: icerik = "YEREL ÖZET"
        return C()
hata = []
def ok(c, ad, e=""): print(("✔ " if c else "✘ ") + ad, "" if c else str(e)[:300]); c or hata.append(ad)
b = A.Baglam("b1", K / "isler" / "b1", olay=lambda m, t="adim": print("   ", m) or False); b.model = Yerel()
r = A.cagir(b, A.tanimlar(["metin_isle"])[0], {"talimat": "Özetle", "metin": "Un fiyatları bu ay yüzde 8 arttı."})
ok("BULUT ÖZETİ" in r and "ücretsiz bulut" in r and gelen[-1][0] == "Bearer deneme-anahtar", "genel metin → bulut (birleşik anahtarla)", r)
n = len(gelen)
for m, ad in [("Müşteri: ahmet@ornek.com ödemedi", "e-posta"), ("IBAN TR12 0006 2001 1900 0006 6723 15", "IBAN"),
              ("Kimlik 12345678901 olan kişi", "TCKN"), ("Tel 0532 123 45 67", "telefon"), ("parola: abc123", "parola")]:
    r = A.cagir(b, A.tanimlar(["metin_isle"])[0], {"talimat": "Özetle", "metin": m})
    ok("YEREL ÖZET" in r and len(gelen) == n, "kişisel bilgi (%s) → buluta gitmedi, yerelde" % ad, r)
durum["hata"] = True
r = A.cagir(b, A.tanimlar(["metin_isle"])[0], {"talimat": "Çevir", "metin": "Bugün hava güzel."})
ok("YEREL ÖZET" in r, "bulut hata verdi → yerel model", r)
ayar.yaz({"bulut": {"etkin": False}}); n = len(gelen)
r = A.cagir(b, A.tanimlar(["metin_isle"])[0], {"talimat": "Çevir", "metin": "Bugün hava güzel."})
ok("YEREL ÖZET" in r and len(gelen) == n, "bulut kapalı → hiç istek gitmedi")
print("SONUÇ:", "HATASIZ" if not hata else hata)

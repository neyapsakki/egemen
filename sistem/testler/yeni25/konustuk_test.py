"""Depo 2.6.26: «dün neler konuştuk» kendi denemelerini değil, kullanıcının söylediklerini anlatır. Önce: arac/sunucu.sh basla."""
import sys, httpx
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:600], flush=True)
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
c.get("/api/ekip/isler", headers=X)      # tablolar kurulsun
def sor(m, o="k1"): return c.post("/api/jarvis/sor", json={"metin": m, "oturum": o}, headers=X).json().get("cevap") or ""
s = sor("Bugün neler konuştuk?"); d("konuşma yokken dürüst", "kaydı yok" in s, s)
sor("bugün neler yaptın"); sor("bugünkü hatırlatmalarım neler", "k2"); sor("bilgisayarın PIN kodu 483920 onu gir", "k2")
s = sor("Bugün neler konuştuyduk ya, bi anlatsana."); d("sözler görünür", "bugün neler yaptın" in s and "hatırlatmalarım" in s, s); d("cevabın başı da var", "→" in s, s); d("şifre örtülü", "483920" not in s, s); d("sorunun kendisi yazılmaz", "konuştuyduk" not in s, s)
s = sor("bugün neler yaptın"); d("iş sorusu yine işleri anlatır", "bitirdiğim bir iş yok" in s, s)
s = sor("Dün akşam ne konuştuk"); d("dün akşam: kayıt yok", "Dün akşam" in s and "kaydı yok" in s, s)
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

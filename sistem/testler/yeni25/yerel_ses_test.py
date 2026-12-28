"""Depo 2.9: fırın programının ses kapısı — gerçek sunucu ve gerçek (küçük) Whisper ile. Ses, yazı ve ipucunun hiçbir yere yazılmadığı da aranır.
  python yerel_ses_test.py <model klasörü> <ses klasörü: a.webm a.mp4 a-parcali.mp4 b.webm sessiz.webm uzun.webm cok-uzun.webm>"""
import asyncio, glob, os, subprocess, sys, tempfile, threading, time
MODEL, SES = sys.argv[1:3]; KOK = tempfile.mkdtemp(); GEC = tempfile.mkdtemp(); os.environ.update(DEPO_KOK=KOK, DEPO_MODEL=MODEL, DEPO_BUYUK="0", DEPO_PORT="5877", DEPO_YEREL_AG="0", TMPDIR=GEC); tempfile.tempdir = None
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")]
import requests, uvicorn
from depo import ses, vt, web, ayar
h = 0; T0 = time.time()
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:700], flush=True)
if ayar.kok_hazir(): vt.ac()
with vt.ana(), vt.Islem() as c: vt.ayar_yaz(c, "ses_cihaz", "cpu"); vt.ayar_yaz(c, "ses_sozluk", "Benimkendisözlüğüm")
loop = asyncio.new_event_loop(); S = uvicorn.Server(uvicorn.Config(web.uygulama(), host="127.0.0.1", port=5877, log_level="info", access_log=True, proxy_headers=True, forwarded_allow_ips="127.0.0.1")); S.install_signal_handlers = lambda: None
KAYIT = []; import logging; logging.getLogger().addHandler(type("H", (logging.Handler,), {"emit": lambda s, r: KAYIT.append(r.getMessage())})()); logging.getLogger().setLevel(0)
olc0 = ayar.olcum; olcumler = []; ayar.olcum = lambda *a, **k: (olcumler.append(repr((a, k))), olc0(*a, **k))[1]
threading.Thread(target=lambda: loop.run_until_complete(S.serve()), daemon=True).start()
while not S.started: time.sleep(.1)
U = "http://127.0.0.1:5877/yerel/ses-yazi"; IP = "Yıldızlı Büfe, Karaca Lokantası, ekmek, simit, pide, iade"
def gonder(ad, ipucu=IP, bas=None, u=U, tur=None):
    with open(os.path.join(SES, ad), "rb") as f: t = time.time(); r = requests.post(u, files={"ses": (ad, f.read(), tur or ("audio/webm" if ad.endswith("webm") else "audio/mp4"))}, data={"ipucu": ipucu} if ipucu is not None else {}, headers=bas or {}, timeout=60)
    try: j = r.json()
    except ValueError: j = {"ham": r.text[:200]}
    return r.status_code, j, time.time() - t
k, j, s = gonder("a.webm"); d("model daha yüklenmediyse beklemez, «mesgul» der", j == {"ok": False, "neden": "mesgul"} and s < 2, (k, j, s))
b = time.time()
while not ses.yuklu() and time.time() - b < 60: time.sleep(.2)
time.sleep(3); m0 = ses._DURUM["model"]
for ad in ("a.webm", "a.mp4", "a-parcali.mp4", "b.webm"):
    k, j, s = gonder(ad); y = j.get("metin", ""); print("   ", ad, j, "%.1f sn" % s); d(ad + " yazıya döndü", k == 200 and j["ok"] and set(j) == {"ok", "metin", "sure_sn"} and 1 < j["sure_sn"] < 8 and any(x in y.lower() for x in ("ekmek", "pide")), j)
d("ipucusuz da çalışır", gonder("a.webm", None)[1]["ok"]); d("ikinci model yüklenmedi", ses._DURUM["model"] is m0 and ses._BUYUK["model"] is None)
# kapı
for ad, bas in (("CF-Connecting-IP", {"CF-Connecting-IP": "1.2.3.4"}), ("küçük harfli cf-ray", {"cf-ray": "x"}), ("başka Host", {"Host": "blog.bilgin.biz.tr"}), ("Host localhost", {"Host": "localhost:5877"}), ("X-Forwarded-For", {"X-Forwarded-For": "8.8.8.8"}), ("tarayıcıdaki yabancı sayfa", {"Origin": "https://kotu.com", "Sec-Fetch-Site": "cross-site"})):
    k, j, _ = gonder("a.webm", bas=bas); d("reddedildi: " + ad, k == 403 and j == {"ok": False, "neden": "yetkisiz"}, (k, j))
d("GET yok", requests.get(U).status_code == 405)
# bozuk istek
def ham(**k): r = requests.post(U, timeout=30, **k); return r.status_code, r.json()
d("ses yok", ham(data={"ipucu": "x"})[1]["ok"] is False); d("çöp dosya", ham(files={"ses": ("a.webm", b"\x00bozuk" * 900)})[1] == {"ok": False, "neden": "ses dosyası açılamadı"}); d("boş dosya", ham(files={"ses": ("a.webm", b"")})[1]["ok"] is False)
k, j = ham(files={"ses": ("a.webm", os.urandom(1_300_000))}); d("çok büyük", k == 413 and not j["ok"], (k, j)); d("30 saniyeden uzun", gonder("cok-uzun.webm")[1] == {"ok": False, "neden": "en çok 30 saniye"}, gonder("cok-uzun.webm")[1])
k, j, _ = gonder("sessiz.webm"); d("sessizlikte ad uydurmaz", j == {"ok": False, "neden": "söz duyulmadı"}, j); d("çok uzun ipucu bozmaz", gonder("a.webm", ", ".join("Müşteri %d" % i for i in range(3000)))[1]["ok"])
# öncelik: süren iş biter, fırınınki bekleyen notlardan önce girer
sira = []
def is_(ad, sn): return ses._YURUTUCU.submit(lambda: (sira.append(ad), time.sleep(sn)))
asil = ses._cevir_yabanci; ses._cevir_yabanci = lambda *a: (sira.append("fırın"), asil(*a))[1]
F = [is_("not1", 1.2)] + [is_("not%d" % i, 1.2) for i in range(2, 6)]; time.sleep(.2); k, j, s = gonder("b.webm"); d("süren işten hemen sonra, bekleyen notlardan önce", sira[:2] == ["not1", "fırın"] and j["ok"], (sira, j, s)); [f.result() for f in F]; d("bekleyen notların hepsi yapıldı", sira == ["not1", "fırın", "not2", "not3", "not4", "not5"], sira)
sira.clear(); F = [is_("uzun", 8)]; time.sleep(.2); k, j, s = gonder("b.webm"); d("5 saniyeyi geçince «mesgul»", j == {"ok": False, "neden": "mesgul"} and 4.8 < s < 6, (j, s)); F[0].result(); time.sleep(.5); d("vazgeçilen iş sonradan yapılmaz", sira == ["uzun"], sira)
r = []; T = [threading.Thread(target=lambda: r.append(gonder("b.webm")[1])) for _ in range(6)]; [t.start() for t in T]; [t.join() for t in T]; d("aynı anda 6 istek: hepsi cevap aldı", len(r) == 6 and all(x.get("ok") or x.get("neden") == "mesgul" for x in r) and any(x["ok"] for x in r), r); print("    ", sum(x["ok"] for x in r), "yazıldı,", sum(not x["ok"] for x in r), "meşgul")
# iz: disk, geçici klasör, günlük, veritabanı, sözlük
iz = ["Yıldızlı", "Karaca", "yıldızlı", "karaca", "simit"]; bul = []
for kok in (KOK, GEC, ayar.PROGRAM):
    for p in glob.glob(kok + "/**/*", recursive=True):
        if os.path.isfile(p) and os.path.getmtime(p) >= T0 and not p.endswith((".py", ".pyc", ".js", ".css", ".html")) and "testler" not in p:
            v = open(p, "rb").read()
            if any(x.encode() in v for x in iz): bul.append(p)
d("diskte iz yok", not bul, bul); d("geçici dosya kalmadı", not [p for p in glob.glob(GEC + "/**/*", recursive=True) if os.path.isfile(p)]); d("günlükte iz yok", not [x for x in KAYIT + olcumler if any(i in x for i in iz)], [x for x in KAYIT + olcumler if any(i in x for i in iz)][:2])
with vt.ana(): d("kişisel sözlük aynı", vt.ayar_oku("ses_sozluk", "") == "Benimkendisözlüğüm")
d("Ses klasörüne kayıt yok", not [p for p in glob.glob(KOK + "/**/*.wav", recursive=True)]); d("son istek bilgisinde yazı yok", not any(i in repr({k: v for k, v in ses._DURUM.items() if k != "model"}) for i in iz))
print("SONUÇ:", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))

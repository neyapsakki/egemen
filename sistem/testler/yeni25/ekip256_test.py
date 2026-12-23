"""Ekip 2.5.6 (24.12.2026 gecesi): kart taşınca canlı hız bekçisi, sade son yazı, iç özetin ayıklanması, denetçiye tarayıcı kanıtı, yerel sayfa açma."""
import json, os, sys, tempfile, time
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ekip256_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK); os.environ["no_proxy"] = "127.0.0.1,localhost"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
S = KOK / "llama.py"; S.write_text('''#!%s
import http.server, sys
a = sys.argv[1:]; open(%r, "a").write(" ".join(a) + "\\n")
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *x): pass
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b"{}")
if "--n-cpu-moe" in a and open(%r).read() == "1": sys.exit(1)
http.server.ThreadingHTTPServer(("127.0.0.1", int(a[a.index("--port") + 1])), H).serve_forever()
''' % (sys.executable, str(KOK / "ac.txt"), str(KOK / "bozuk")), "utf-8"); S.chmod(0o755); (KOK / "m.gguf").write_text("x"); (KOK / "bozuk").write_text("0")
from bilgin_ekip import ayar, model as M, motor as MT
(KOK / "ayar.json").write_text(json.dumps({"model": {"adres": "http://127.0.0.1:8097", "sunucu": str(S), "dosya": str(KOK / "m.gguf"), "baslatma_sn": 20, "bayraklar": ["--jinja"]}, "olcum": {"guvenli": [{"uretim_tps": 187.8}]}}), "utf-8"); ayar._on["a"] = None
ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
BOS = [937]; M.nvidia = lambda: {"ad": "x", "toplam_mb": 24000, "bos_mb": BOS[0]}; M.kart_dolu_mb = lambda: None; M.Sunucu.cuda_denetle = lambda s, t=None: ""; PAY = [0]; M.paylasilan_mb = lambda p: PAY[0]
ac = lambda: (KOK / "ac.txt").read_text().strip().splitlines()
s = M.Sunucu(); d("model açıldı, bütün katmanlar kartta", s.hazirla() and "--n-cpu-moe" not in ac()[-1])
def yaz(v, n):
    with open(s.cikti_dosya, "a") as f:
        for _ in range(n): f.write("9.09 I slot print_timing: id 0 | task 5 | n_gen = 10, tg = 40.0 t/s, tg_3s = %6.2f t/s\n" % v)
def sur(v, tur=8, adim=3.2):      # saat ileri alınarak 3 saniyelik satırlar
    g = time.time; t = [g()]; r = ""
    M.time.time = lambda: t[0]
    try:
        for _ in range(tur):
            yaz(v, 1); t[0] += adim; r = s.hiz_bak() or r
    finally: M.time.time = g
    return r
s.katman_t = -1e9; s.hiz_bak()
d("hızlıyken dokunmaz", sur(150) == "" and len(ac()) == 1); BOS[0] = 1500
d("yavaş ama kart boşsa dokunmaz (uzun metin)", sur(15) == "" and len(ac()) == 1); BOS[0] = 120; s._hizlar = []
d("kısa süren yavaşlıkta dokunmaz", sur(15, 3) == "" and len(ac()) == 1)
r = sur(15); d("yarım dakika yavaş + kart dolu: 3 katman işlemciye", "yavaşlamıştı" in r and ac()[-1].endswith("--n-cpu-moe 3"), (r, ac()[-1]))
BOS[0] = 1300; s._hizlar = []; d("sonra yeniden başlatmaz", sur(90) == "" and len(ac()) == 2, ac())
s.katman_t = time.time() - 400; BOS[0] = 1500; s.hazirla(); d("kart az boşaldıysa değiştirmez", len(ac()) == 2); BOS[0] = 2600; s.hazirla(); d("kart boşalınca tam hıza döner", "--n-cpu-moe" not in ac()[-1] and len(ac()) == 3, ac())
s.durdur(); BOS[0] = 100; s.hazirla(); time.sleep(.5); d("açılışta kart doluysa baştan yer açar", ac()[-1].endswith("--n-cpu-moe 3") and "--n-cpu-moe" not in ac()[-2], ac()[-3:]); n = len(ac())
s.durdur(); s.katman = 0; s.katman_t = 0; (KOK / "bozuk").write_text("1"); d("bu ayarla açılmıyorsa eskisiyle açılır", s.hazirla() and s.calisiyor_mu() and "--n-cpu-moe" not in ac()[-1], ac()[-3:]); s.durdur()
(KOK / "goz.gguf").write_text("x"); (KOK / "bozuk").write_text("0"); ayar.yaz({"model": {"mmproj": str(KOK / "goz.gguf"), "bayraklar": ["--jinja", "--spec-type", "draft-mtp"]}}); s2 = M.Sunucu(); BOS[0] = 317; s2.goz_iste(); s2.hazirla()
d("göz karta sığmayınca GERÇEKTEN işlemcide yeniden açılır", ac()[-1].endswith("--no-mmproj-offload") and "--mmproj" in ac()[-2], ac()[-2:]); BOS[0] = 937; s2.goz_t = 0; s2.hazirla(); d("resim işi bitince hızlı hâline döner", "draft-mtp" in ac()[-1] and "--mmproj" not in ac()[-1], ac()[-1]); s2.durdur()
# ---- son yazı
Y = MT.yalin_yazi; O = "## Objective\n- Linux sayfası\n## Work State\n### Completed\n- x\n## Next Move\n1. aç"
d("iç özet ve «devam et» sözü kullanıcıya gitmez", Y(["Önce bakayım.", O, "Continue if you have next steps, or stop and ask for clarification if you are unsure how to proceed.", "Kaldığım yerden sürdürüyorum.", "Sayfa hazır: index.html dosyasını açın."], 4) == "Sayfa hazır: index.html dosyasını açın.")
R = "Rapor: " + "un tasarrufu " * 60; d("önce rapor sonra «bitti» yazdıysa rapor kaybolmaz", Y([R, "Bitti."], 1) == R + "\nBitti."); d("uzun son yazı tek başına", Y(["ara söz " * 80, R], 1) == R.strip()); d("yalnız ara söz varsa boş kalmaz", Y(["Bakıyorum."], 1) == "Bakıyorum."); d("boş liste", Y([]) == "")
# ---- «Lütfen bakın» maddenin kendisini yazar, kullanıcı M3'ün ne olduğunu bilmez
src = open(MT.__file__, encoding="utf-8").read(); d("madde numarası gösterilmiyor", "denetçilerin anlaşamadığı madde" not in src)
# ---- tarayıcı kanıtı
from bilgin_ekip.uzman import html as H
(KOK / "a.html").write_text("<!doctype html><html><body><h1>Fiyat listesi</h1><p>Ekmek 15 lira</p></body></html>", "utf-8"); g, so, b = H.denetle(KOK / "a.html"); d("denetim ekranda görüneni de yazar", g and any("Ekmek 15 lira" in x for x in b), (g, so, b))
print("SONUÇ", ok, "geçti", hata, "kaldı"); sys.exit(bool(hata))

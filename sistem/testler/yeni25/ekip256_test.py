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
# ---- kullanıcı gibi deneme (iş 50: kendi denemesi geçen, gerçekte hiç çalışmayan sayfa)
BZ = """<!doctype html><meta charset=utf-8><body><input id=g><div id=c></div><script>var K=null;function ekle(k,a){k[a]=1;return Object.keys(k)}
document.getElementById('g').onkeydown=function(e){if(e.key==='Enter'){var c=document.getElementById('c');try{c.textContent=ekle(K,this.value).join()}catch(x){c.textContent='böyle bir dizin yok'}}};window.BILGIN_TEST=function(){return [{ad:'ekle',ok:ekle({},'a')[0]==='a'}]}</script></body>"""
(KOK / "bz.html").write_text(BZ, "utf-8"); (KOK / "iyi.html").write_text(BZ.replace("K=null", "K={}"), "utf-8")
AD = ["yaz=firin", "tus=Enter", "gor=firin", "yok=dizin yok"]; g, l = H.dene(KOK / "bz.html", AD); d("kendi denemesi geçen bozuk sayfa yakalandı", H.denetle(KOK / "bz.html")[0] and not g and "✘ yok=dizin yok" in l[-1], l); g, l = H.dene(KOK / "iyi.html", AD); d("sağlam sayfa geçti", g, l)
G = MT.kullanici_gibi; F = [str(KOK / "iyi.html")]; d("denenmemişse bitti sayılmaz, komut verilir", G(F, [])[0][1] is False and "html dene iyi.html" in G(F, [])[0][2]); d("denenip geçtiyse tamam", G(F, [{"komut": "python -m bilgin_ekip.uzman.html dene iyi.html x", "cikti": "✔ HEPSİ OLDU"}])[0][1]); d("son deneme kaldıysa tamam değil", not G(F, [{"komut": "python -m bilgin_ekip.uzman.html dene iyi.html x", "cikti": "✘ OLMAYAN VAR"}])[0][1]); d("kutusuz tanıtım sayfasında istenmez", G([str(KOK / "a.html")], []) == [])
# ---- Yapılanlar sayfası
from bilgin_ekip import yapilanlar as YP
k = KOK / "isler" / "7"; k.mkdir(parents=True); (k / "liste.xlsx").write_bytes(b"x" * 99); (k / "baslat.cmd").write_text("x"); (k / "kayit.json").write_text(json.dumps({"is": {"metin": "Un <b>listesi</b> yap"}, "durum": "teslim", "cevap": "Hazır.\n\n— ⏱ 3 dk", "sure_sn": 200}), "utf-8"); (KOK / "isler" / "8").mkdir()
n = YP.uret(KOK); y = (KOK / "YAPILANLAR.html").read_text("utf-8"); d("Yapılanlar: iş, dosya ve klasör bağlantısı", n == 1 and "isler/7/liste.xlsx" in y and "Un &lt;b&gt;listesi" in y and "baslat.cmd" in y and "⏱" not in y and "kayit.json" not in y)
# ---- beceriler ve hesap
from bilgin_ekip import beceri as BC
sec = lambda m: BC.sec(m); d("beceri: bilgisayarda site açma", "bilgisayar-kullanma" in sec("Asıl bilgisayarımdaki YouTube'u aç, oraya Furkan yaz"), sec("Asıl bilgisayarımdaki YouTube'u aç, oraya Furkan yaz")); d("beceri: yarın kaç ekmek", "uretim-tahmini" in sec("Yarın kaç ekmek pişireyim, satışlar bu dosyada"), sec("Yarın kaç ekmek pişireyim, satışlar bu dosyada")); d("ilgisiz işte açılmaz", not {"bilgisayar-kullanma", "uretim-tahmini"} & set(sec("Belediyeye kaldırım için dilekçe yaz, Word olsun")), sec("Belediyeye kaldırım için dilekçe yaz, Word olsun")); d("kod işi bilgisayar kullanma sanılmaz", "bilgisayar-kullanma" not in sec("C# ile hesap makinesi yap, hesap.exe olsun"), sec("C# ile hesap makinesi yap, hesap.exe olsun"))
sys.path.insert(0, os.path.join(os.path.dirname(MT.__file__), "uzman/kit")); import firin_kit as FK, datetime as DT
sat = {"ekmek": {DT.date(2026, 11, 1) + DT.timedelta(days=i): ([420, 390, 405, 430, 510, 620, 580][(DT.date(2026, 11, 1) + DT.timedelta(days=i)).weekday()] + (i % 3) * 4, 5) for i in range(53)}}; t_ = FK.tahmin(sat, "ekmek", "2026-12-25"); d("cuma tahmini cumaya bakar", 510 <= t_["beklenen_satis"] <= 519 and t_["pisirilecek"] > t_["beklenen_satis"], t_); d("geriye sınama dünkü kadardan iyi", FK.geriye_sina(sat, "ekmek")["kullanilir"]); d("un yeter", FK.un_yeter(60, 8, 3) == {"yeter_gun": 7, "siparis_en_gec_gun": 4})
# ---- bozuk üretim (iş 50: 14 deneme boşa)
from bilgin_ekip import tekrar as TK
bk = TK.Bekci(); r_ = None; n_ = 0
while not r_ and n_ < 5000: r_ = bk.besle("icerik", "/" * 20); n_ += 20
d("tek harf yağmuru erken kesilir (%d harf)" % n_, r_ and n_ <= 1200, (r_, n_)); bk = TK.Bekci(); d("çizgi dizisi kesilmez", not any(bk.besle("icerik", "-" * 20) for _ in range(100)))
class SS:
    hangisi = "ana"; l = []
    def durdur(s): s.l.append("dur")
    def baslat(s, h): s.l.append("ac"); return True
def cal(p_, met="", tk=1): x = MT.Calisma(); x.vekil = {"tekrar_kesildi": tk, "tekrar_parca": p_, "uretim": 0}; x.oturum = "o1"; x.metin = [met]; return x
SR = []; KU = []
def soc(b, mesaj, kl, ot, dz, sure, **k): KU.append((mesaj, ot)); return SR.pop(0)
MT.opencode = soc
class BG: iptal = False; calisma = KOK; ol = []; degisiklik = []; kanitlar = []; olay = lambda s, m, t="adim": s.ol.append(m) and False
def kos(sr): SR[:] = sr; KU.clear(); SS.l.clear(); BG.ol.clear(); m_ = MT.Motor(SS(), None); ky = {"kademe": 1, "denemeler": [], "vekil": {}, "tikanma": [], "dis_etki": []}; return m_._calistir_guvenli(BG(), "iş", None, "ajan", time.time() + 900, ky, {"metin": "x"}), ky
c_, ky = kos([cal("////"), cal("", "bitti", 0)]); d("bozuk üretimde model bir kez tazelenir, aynı oturum sürer", SS.l == ["dur", "ac"] and KU[1][1] == "o1" and c_.metin == ["bitti"] and ky["denemeler"][0]["durma"] == "model_tazelendi" and "🧯" in BG.ol[0], (SS.l, KU, ky))
c_, ky = kos([cal("aynı cümle yine "), cal("", "bitti", 0)]); d("olağan cümle tekrarında tazelenmez, farklı yol istenir", SS.l == [] and "farklı bir yolla" in KU[1][0], (SS.l, KU))
c_, ky = kos([cal("!!!!")] * 2 + [cal("aynı cümle "), cal("", "tamam", 0)]); d("en çok iki kez tazelenir", SS.l == ["dur", "ac"] * 2, SS.l)
from bilgin_ekip.isci import ingilizce_sizdi as IG
d("İngilizce sızıntısı bulunur", IG("PTT ödemeyi kendi sitesinden yapar, size such bir bağlantı göndermez.", "gerçek mi") == ["such"] and IG("Arama bittikten sonra haber verin, necessary olursa yardım ederim.", "x") == ["necessary"])
d("ad, alıntı, istenen İngilizce sızıntı sayılmaz", not IG("«The Economist» dergisini şuradan okuyabilirsiniz, içeriği güncel.", "x") and not IG("İngilizcesi: we have bread. Şöyle söyleyin, güzel olur.", "bunun İngilizcesi ne") and not IG("Bu ürünün özelliği şu: \"made with love\" yazısı.", "x") and not IG("Tamamı Türkçe, güzel ve kısa bir cevap.", "x"))
print("SONUÇ", ok, "geçti", hata, "kaldı"); sys.exit(bool(hata))

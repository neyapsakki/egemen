"""Ekip 2.9.70: sinema filmi düzeni — istek tanıma, senaryo şartları, istemler, kurgu (gerçek ffmpeg, sahte çekim)."""
import re, json, os, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_KOK", tempfile.mkdtemp())
from pathlib import Path
from types import SimpleNamespace as N
from bilgin_ekip import sinema_filmi as S, film, medya, niyet
h = []
def d(ad, k, x=""): print("✔" if k else "✘", ad, "" if k else x); h.append(1) if not k else None
SOZ = "Her biri en az 5 dakika uzunluğunda 5 tane dehşet kaliteli, gerçekçi 3B animasyonlu, Türkçe sesli ve dudak senkronlu hikâye videosu üret. Önce Video 1'den 30 saniyelik duman testini geçirip kalite kapısını doğrula, sonra 5 videoyu sırayla üretip Egemen uygulamasının içinden izleyebileceğim şekilde sun."
i = lambda m: S.istenen({"metin": m})
d("beş film, beşer dakika, önce deneme", i(SOZ) == (5, 5, True), i(SOZ)); d("tek film", i("Bana 3 dakikalık bir kısa film çek") == (1, 3, False), i("Bana 3 dakikalık bir kısa film çek"))
d("reklam ve başka işler girmez", not any(i(x) for x in ("20 saniyelik ekmek reklam videosu yap", "Bu videoyu özetle, 5 dakika sürmesin", "Bana 5 dakikalık bir oyun yap", "Film önerir misin", "https://youtube.com/x videosunu 3 dakikaya kırp")))
P = {"basrol": {"ad": "Kerem Alkan", "tarif": "a 42-year-old Turkish man with an oval weathered face, dark brown eyes, short black hair greying at the temples, light stubble", "ses": "deep calm man in his forties"}, "filmler": [{"ad": "Son Rota", "rol": "pilot", "giysi": "white pilot shirt with four stripes and black tie", "konu": "Kerem inişte karar verir."}]}
KIS, MEK = [{"ad": "Elif Sönmez", "tarif": "a 30-year-old Turkish woman with a narrow face and tied brown hair, wearing a navy co-pilot uniform", "ses": "clear young woman"}], [{"kod": "M1", "tarif": "inside an airliner cockpit at dawn, instrument lights, grey metal panels, clouds outside"}]
say = []
class M:
    def sohbet(s, msj, **k):
        t = msj[0]["content"] + msj[1]["content"]; say.append(t)
        if "yapımcısın" in t: j = P
        elif "ödüllü" in t or "senaryo doktorusun" in t: j = {"kisiler": KIS, "mekanlar": MEK, "sahneler": [{"mekan": "M1", "kisiler": ["Kerem Alkan", "Elif Sönmez"], "olay": "Kerem uyarıyı görür."}] * 4}
        elif "görüntü" in t or "yönetmen hem" in t: j = {"cekimler": [{"kisiler": ["Kerem Alkan"], "konusan": "Kerem Alkan" if q % 3 else "", "soz": "Elif, sol motorun sıcaklığına bak, bu gösterge az önce böyle değildi, gördün mü sen de" if q % 3 else "", "duygu": "quietly tense", "goruntu": "Close-up of Kerem Alkan in the left seat, his eyes move to the gauge, Kerem's hand reaches the lever; static camera; engine hum"} for q in range(7)]}
        else: j = {"sozler": ["Elif, sol motora bak."] * int(re.search(r"tam (\d+) söz", t)[1])}
        return N(icerik=json.dumps(j, ensure_ascii=False))
b = []; p = S.planla(M(), SOZ, 1, 2); H = S.senaryo(M(), p, p["filmler"][0], 2, b.append)
d("senaryo: başrol giysisiyle, bütün sahneler, sözler düzeltilmiş", H["kisiler"][0]["ad"] == "Kerem Alkan" and "pilot shirt" in H["kisiler"][0]["tarif"] and len({c["sahne"] for c in H["cekimler"]}) == 4 and all(c["soz"] in ("", "Elif, sol motora bak.") for c in H["cekimler"]), H["cekimler"][:2])
c = next(x for x in H["cekimler"] if x["soz"]); r = [(H["kisiler"][0], "a.png"), (None, "m.png")]; t = S.istem_h3(H, c, r, True)
d("hikâye ikinci gözle okunur, konuşma sahne sahne düzelir", sum("senaryo doktorusun" in t for t in say) == 1 and sum("diyalog yazarısın. Bir" in t for t in say) == 4, len(say))
d("sinema istemi altı bölüm, söz birebir, ses kopyası", all(x in t for x in ("subject_definitions:", "summary:", "retention_analysis:", "detailed_description:", "overall_soundscape:", "non_diegetic_music:", "<d>[Turkish] Elif, sol motora bak.</d>", "<Audio 1>: fully_copy", "<Picture 2>")) and "Kerem" not in t.split("<d>")[0], t)
d("sessiz çekimde söz yok", "<d>" not in S.istem_h3(H, dict(c, soz="", konusan=""), r, False)); d("yedek istemde ad yerine kişi, söz tırnakta", "Kerem" not in S.istem_ltx(H, c) and '"Elif, sol motora bak."' in S.istem_ltx(H, c), S.istem_ltx(H, c))
k = Path(tempfile.mkdtemp()); l = H["cekimler"][:8]
for x in l: film._ff(["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=24:d=3.2", "-f", "lavfi", "-i", "sine=f=300:d=3.2", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", k / ("cekim-%03d.mp4" % x["no"])])
s = S.kurgula(H, l, k, k / "film.mp4"); g = medya.sure_sn(k / "film.mp4")
d("kurgu: süre tutar, altyazı ayrı dosyada", abs(g - s) < .4 and abs(s - 8 * 3.2) < .5 and (k / "film.srt").read_text("utf-8").count("-->") == sum(bool(x["soz"]) for x in l), (g, s))
o = S.olcu([{"no": 1, "soz": "a", "soz_puan": .9}, {"no": 2, "soz": "b", "soz_puan": .3, "eksik": "söz anlaşılmıyor"}, {"no": 3, "soz": ""}]); d("ölçü", o["soz"] == 2 and o["anlasilan"] == 1 and o["bozuk"] == [2])
niyet.elimdekiler = lambda: "BU BİLGİSAYARDA SENDE HAZIR OLANLAR: film"
class Q:
    def sohbet(s, msj, **k):
        t = msj[0]["content"]; return N(icerik=json.dumps({"sor": True, "soru": "Burada video üretecek bir araç bağlı değil; başka bir yerde mi üreteceksin?"} if "sormadan önce karar" in t else {"istenen": "beş film", "bilinmeyen": ["nerede üretilecek"]}, ensure_ascii=False))
d("«araç yok, başka yerde mi» diye sormaz", niyet.anla(SOZ, Q(), ["x"])["sorular"] == [])
EK = SOZ + "\n\n(Sohbette anlaşılan, yanlış olabilir: 5 filmi sahne sahne üretip birleştirerek her biri en az 5 dakika sürsün.)\n\nBaşlamadan önce bana sorduğun: Nereye koyayım?\nCevabım: Telefonuma indir."
d("sohbetin eklediği not işi başka yere göndermez (iş 516)", i(EK) == (5, 5, True) and S.asil(EK) == SOZ, i(EK))
class Q2(Q):
    def sohbet(s, msj, **k):
        t = msj[0]["content"]; return N(icerik=json.dumps({"sor": True, "soru": '"Egemen" uygulaması nedir ve videoları izleyebilmem için tam olarak nereye koymam gerekiyor?'} if "sormadan önce karar" in t else {"istenen": "beş film", "bilinmeyen": ["nereye konacak"]}, ensure_ascii=False))
d("«Egemen nedir, nereye koyayım» diye sormaz (iş 515)", niyet.anla(SOZ, Q2(), ["x"])["sorular"] == [])
class Q3(Q):
    def sohbet(s, msj, **k):
        t = msj[0]["content"]; return N(icerik=json.dumps({"sor": True, "soru": "Raporu her gün mü istersin, haftada bir mi?"} if "sormadan önce karar" in t else {"istenen": "rapor", "bilinmeyen": ["sıklık"]}, ensure_ascii=False))
d("gerçek soru yine sorulur", len(niyet.anla("bana rapor hazırla düzenli", Q3(), ["x"])["sorular"]) == 1)
# --- 2.9.77 (iş 513): tek yanlış ad bütün filmi düşürmez
A = ["Kerem Aydın", "Elif Sönmez"]; G = "Close-up of the captain in the left seat, his eyes move to the gauge, his hand reaches the lever; static camera"
d("ad kısaltması ve ünvan tanınır", [S.kisi_bul(x, A) for x in ("Kerem", "KEREM AYDIN", "Elif:", "Kule", "Kaptan Kerem", "")] == [A[0], A[0], A[1], "", A[0], ""], [S.kisi_bul(x, A) for x in ("Kerem", "KEREM AYDIN", "Elif:", "Kule", "Kaptan Kerem", "")])
u = " ".join("söz%d" % i for i in range(50)); d("uzun söz bölünür, sözcük kaybolmaz", " ".join(S.soz_bol(u)) == u and max(len(x.split()) for x in S.soz_bol(u)) <= 22 and S.soz_bol("Kısa söz.") == ["Kısa söz."], S.soz_bol(u))
class Y:
    n = 0; ist = []
    def sohbet(s, msj, **k):
        s.n += 1; s.ist.append(msj[1]["content"]); z = lambda kim, soz: {"kisiler": [kim], "konusan": kim, "soz": soz, "duygu": "calm", "goruntu": G}
        return N(icerik=json.dumps({"cekimler": [z("Kule", "Yaklaşma izni verilmedi, beklemede kalın.")] + [z("Kerem", "Yakıtımız %d. dakikada bitiyor, başka çare kalmadı artık." % (s.n * 10 + i)) for i in range(3)] + ["bozuk"]}, ensure_ascii=False))
y = Y(); l = S.sahne_yaz(y, "yönetmen", A, 6, 38); d("iyi çekimler saklanır, eksik kadar yeniden istenir, yanlış ad söylenir", sum(map(S._sure, l)) >= 36 and all(x["konusan"] == A[0] for x in l) and y.n <= 4 and "Kule" in y.ist[1] and "DAHA yaz" in y.ist[1], (y.n, len(l)))
kl_ = Path(tempfile.mkdtemp()); M.kes = 0
class Kes(M):
    def sohbet(s, msj, **k):
        if "yönetmen hem" in msj[0]["content"]:
            M.kes += 1
            if M.kes == 3: raise RuntimeError("kesildi")
        return M.sohbet(s, msj, **k)
try: S.senaryo(Kes(), p, p["filmler"][0], 2, b.append, kl_)
except RuntimeError: pass
say.clear(); H2 = S.senaryo(M(), p, p["filmler"][0], 2, b.append, kl_); d("kesilen senaryo kaldığı sahneden sürer", len({c["sahne"] for c in H2["cekimler"]}) == 4 and sum("yönetmen hem" in t for t in say) == 2 and not any("ödüllü" in t for t in say), len(say))
print("SONUÇ", "HATA %d" % len(h) if h else "HATASIZ"); sys.exit(bool(h))

"""2.5.9: denetçi «karşılandı» deyip alıntıyı tam aktaramayınca bu «hayır» sayılıyor, doğru işe «kontrolden geçemedi» yazılıyordu (iş 90, 92, 103, 107, 114)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_EKIP_KOK", tempfile.mkdtemp())
from bilgin_ekip import denetci as D
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:900])
D._ek_kurulu = lambda: False; D._ek_denetci = lambda: None
class C: pass
class M:
    def __init__(s, *o): s.o = list(o); s.n = 0
    def sohbet(s, m, **k): c = C(); o = s.o[min(s.n, len(s.o) - 1)]; s.n += 1; c.icerik = json.dumps({"maddeler": [dict(no="M1", karsilandi=o[0], alinti=o[1], neden="n")]}); return c
CIK = "### ders.mp4 (734003 bayt)\n(ikili dosya)\n$ dene\nders.mp4: süre 0:30.00, 1280x720 h264 30 kare/sn, ses yok, 0.7 MB"; KAPI = "✔ excel un_takibi.xlsx: 111 formül yeniden hesaplandı, «Kalan Un (kg)» yedi satır doldurularak denendi"
kr = lambda metin, *o: D.incele("istek", [{"no": "M1", "metin": metin}], CIK, "derlem yazısı", M(*o), KAPI)["maddeler"]["M1"]["karar"]
d("programın kendi ölçümünden alıntı geçer (iş 114)", kr("Excel dosyası açılıp düzenlenebilir", (True, "111 formül yeniden hesaplandı")) == "karsilandi")
d("az farklı aktarılan alıntı geçer (iş 103)", kr("Ürün bir video dosyasıdır", (True, "ders.mp4 süre 0:30, 1280x720 h264, 30 kare")) == "karsilandi")
d("uydurma alıntı «hayır» değil ama «tamam» da değil", kr("Sayfada tarih var", (True, "Tarih alanı üstte büyük harflerle yazılmıştır")) == "belirsiz")
d("hiç yer göstermeyen «evet» sayılmaz", kr("Sayfada tarih var", (True, "")) == "karsilanmadi")
d("biri bulursa yeter", kr("Süresi 30 sn", (True, "süresi tam otuz saniye olarak ölçüldü burada"), (True, "süre 0:30.00")) == "karsilandi")
d("gerçek «hayır» hayır kalır", kr("Sayfada tarih var", (False, "")) == "karsilanmadi"); d("biri hayır derse belirsiz", kr("Süresi 30 sn", (True, "süre 0:30.00"), (False, "")) == "belirsiz")
d("yapılmadığını söyleyen maddede alıntı aranmaz (iş 90)", kr("Başka bir pencereye dokunulmamıştır", (True, "")) == "karsilandi" and kr("Uydurma bilgi yok", (True, "-")) == "karsilandi"); d("yokluk maddesinde de hayır hayırdır", kr("Başka bir pencereye dokunulmamıştır", (False, "")) == "karsilanmadi")
for a, b in (("tarih saat gün ay yıl sütunu", 0), ("ders.mp4: süre 9:99, 640x480 vp9", 0)): d("benzemeyen alıntı geçmez: " + a, D.alinti_var_mi(a, D._normal(CIK)) == bool(b))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

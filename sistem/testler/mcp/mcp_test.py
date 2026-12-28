import os, sys, tempfile, time
T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import mcp_kopru, araclar as A
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, ek)
NOT = T + "/not.txt"
sunucular = {
  "ornek": {"etkin": True, "komut": [sys.executable, "/home/claude/testler/mcp/ornek_sunucu.py"], "uzmanlar": ["kod"], "onay": "degistiren",
            "ortam": {"NOT_DOSYA": NOT}},
  "kapali": {"etkin": False, "komut": ["yok"], "uzmanlar": ["kod"]},
  "bozuk": {"etkin": True, "komut": ["olmayan-program-xyz"], "uzmanlar": ["kod"]},
}
sorulan = []
class B:  # Baglam benzeri
    def __init__(s, cevap): s.cevap = cevap
    def onay(s, soru, ayrinti=""): sorulan.append((soru, ayrinti)); return "evet" if s.cevap else None
t0 = time.time()
k = mcp_kopru.Kopru(sunucular)
r = k.baslat()
d("sunucu açıldı + araçlar listelendi (%.1f sn)" % (time.time() - t0), r["ornek"][0] == 18 and not r["ornek"][1], r)
d("kapalı sunucu başlatılmadı", "kapali" not in r)
d("kurulu olmayan program: hata, çökme yok", r["bozuk"][0] == 0 and "bulunamadı" in r["bozuk"][1], r.get("bozuk"))
t = k.tanimlar("kod", "iki sayıyı topla", en_cok=5)
adlar = [x["ad"] for x in t]
d("uzman başına sınır (5) ve en yakın araç seçildi", len(t) == 5 and "ornek__topla" in adlar, adlar)
d("başka uzmana verilmez", k.tanimlar("belge") == [])
tz = {x["ad"]: x for x in k.tanimlar("kod", en_cok=50)}
d("şema properties/required", tz["ornek__topla"]["parametreler"]["required"] == ["a", "b"])
d("araç çağrısı (A.cagir ile)", A.cagir(B(True), tz["ornek__topla"], {"a": 2, "b": 40}) == "42")
d("okuyan araç onay istemedi", sorulan == [])
cv = A.cagir(B(False), tz["ornek__write_note"], {"metin": "merhaba"})
d("değiştiren araç: onay sorulur, red → yapılmadı", cv.startswith("YAPILMADI") and not os.path.exists(NOT) and len(sorulan) == 1, cv)
cv = A.cagir(B(True), tz["ornek__write_note"], {"metin": "parola=gizli123 merhaba"})
d("onay → yapıldı", cv == "yazıldı" and open(NOT).read() == "parola=gizli123 merhaba\n", cv)
d("onay ayrıntısında gizli temizlendi", "gizli123" not in sorulan[-1][1], sorulan[-1])
cv = A.cagir(B(True), tz["ornek__hata_ver"], {})
d("araç hatası iletilir", "ARAÇ HATASI" in cv and "bilerek hata" in cv, cv)
cv = A.cagir(B(True), tz["ornek__coktur"], {})
t1 = time.time()
cv2 = A.cagir(B(True), tz["ornek__topla"], {"a": 1, "b": 1})
d("sunucu çöktü → kendiliğinden yeniden bağlandı (%.1f sn)" % (time.time() - t1), cv2 == "2", (cv, cv2, k.durum()))
d("durum", k.durum()["ornek"]["acik"] is True)
k.kapat()
# kopru(): ayarda açık sunucu yoksa None
d("açık sunucu yoksa köprü yok", mcp_kopru.kopru() is None)
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)

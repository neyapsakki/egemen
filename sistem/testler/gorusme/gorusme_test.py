"""Görüşme motoru: sahte kart + gerçek zamanlı sahte arkadaş. Ses yerine kodlanmış tonlar (kulak/ağız sahte), akış ve kurallar gerçek."""
import sys, time, threading, queue, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
import numpy as np
from bilgin_ekip import gorusme as g
H = [0]
def bak(ad, k):
    print(("OK   " if k else "HATA ") + ad); H[0] += not k

class SahteKart:
    """Kart + telefon + karşıdaki kişi. soz: [(bekle_sn, süre_sn)]; Egemen susunca sıradaki sözü söyler."""
    def __init__(s, sozler, acar=True, hz=8000, kapatir=None, araya=None, gurultu=60):
        s.sozler, s.acar, s.hz, s.kapatir, s.araya, s.gur = list(sozler), acar, hz, kapatir, araya, gurultu
        s.cik, s.c, s.gorusme, s.gelen, s.son_ses, s.komutlar, s.kes, s.acik = queue.Queue(), g.Cozucu(), False, 0, 0, [], 0, True
        s.d("bagli 1")
    def d(s, m): s.cik.put(g.cerceve("D", m.encode()))
    def read(s, n):
        try: return s.cik.get(timeout=.05)
        except queue.Empty: return b""
    def close(s): s.acik = False
    def write(s, b):
        for t, v in s.c.besle(b):
            if t == "K":
                m = v.decode(); s.komutlar.append(m)
                if m.startswith("ara "): threading.Thread(target=s.hat, daemon=True).start()
                if m == "kapat": s.gorusme = False; s.d("gorusme 0"); s.d("hat 0")
            elif t == "S": s.gelen += len(v) // 2; s.son_ses = time.time()
            elif t == "B": s.kes += 1
    def hat(s):
        s.d("kurulum 2"); time.sleep(.2)
        if not s.acar: time.sleep(4.2); s.d("kurulum 0"); return
        s.gorusme = True; s.d("gorusme 1"); s.d("kurulum 0"); s.d("hat %d" % s.hz)
        t0, i, soz, bas = time.time(), 0, None, time.time()
        n = int(s.hz * .0075); r = np.random.default_rng(1); soyledi = False
        while s.gorusme and s.acik:
            x = r.normal(0, s.gur, n)
            t = time.time()
            if soz is None and s.sozler:
                if s.araya and s.gelen > s.hz * s.araya: soz = (t, s.sozler.pop(0)); s.araya = None
                elif s.gelen and t - s.son_ses > .5 and not s.araya: soz = (t, s.sozler.pop(0)); s.son_ses = t + 99
            if soz:
                if t - soz[0] < soz[1]: x = x + 4000 * np.sin(np.arange(n) * .3)
                elif t - soz[0] > soz[1] + .3: soz = None; s.son_ses = max(s.son_ses if s.son_ses < t else 0, t + 1.2)
            if s.kapatir and t - t0 > s.kapatir: s.gorusme = False; s.d("gorusme 0"); s.d("hat 0"); return
            s.cik.put(g.cerceve("S", np.clip(x, -32000, 32000).astype(np.int16).tobytes()))
            i += 1; b = t0 + i * .0075 - time.time()
            if b > 0: time.sleep(b)

def kos(duyulan, yanitlar, **k):
    ara = {x: k.pop(x) for x in ("en_cok_dk", "cal_sn") if x in k}
    kart = SahteKart([.8] * len(duyulan), **k); kp = g.Kopru(kart); time.sleep(.1)
    d, y, agiz = list(duyulan), list(yanitlar), []
    def ses(m): agiz.append(m); return (np.sin(np.arange(int(22050 * min(1.6, .03 * len(m) + .2))) * .1) * 8000).astype(np.int16), 22050
    def beyin(m):
        if not y: raise RuntimeError("yanıt kalmadı")
        return y.pop(0)
    o = g.Gorusme(kp, lambda s, hz: d.pop(0) if d else "", beyin, ses, **ara)
    r = o.ara("0532 111 22 33", "Yarınki siparişinizi teyit edecektim.", "yarınki 50 ekmeği teyit et")
    kp.kapat(); return r, kart, agiz

# çerçeve
c = g.Cozucu(); ham = b"xx\xA5" + g.cerceve("D", b"bagli 1") + b"\xA5\x5AS\x05\x00abcde\x00" + g.cerceve("S", b"\xA5\x5A" * 100); cik = []
for i in range(0, len(ham), 7): cik += list(c.besle(ham[i:i + 7]))
bak("çerçeve: parçalı gelir, bozuk atılır, içinde baş işareti olsa da bulunur", [t for t, _ in cik] == ["D", "S"] and len(cik[1][1]) == 200 and c.bozuk >= 1)
x = (np.sin(2 * np.pi * 3000 * np.arange(22050) / 22050) * 10000 + np.sin(2 * np.pi * 7000 * np.arange(22050) / 22050) * 10000).astype(np.int16)
f = np.abs(np.fft.rfft(g.yeniden_ornekle(x, 22050, 8000))); bak("örnekleme: tiz ses telefonda cızırtı yapmaz", f[1000] < f[3000] * .05)
bak("acil ve bozuk numara aranmaz", not any(map(g.numara_duzelt, ("112", "155", "abc", "", "0532*31#"[:3]))) and g.numara_duzelt("0532 111 22 33") == "05321112233")
# olağan görüşme
r, k, a = kos(["Efendim, evet", "Elli tane olsun"], ["Elli ekmek için teyit alabilir miyim?", "Elli ekmek not alındı, teşekkürler. [BİTTİ]"])
bak("görüşme baştan sona, kendisi kapattı", r["sonuc"] == "görüşüldü" and r["neden"] == "görüşme tamamlandı" and k.komutlar[-1] == "kapat")
bak("ilk söz yapay zekâ olduğunu ve kimin adına aradığını söyler", "yapay zekâ yardımcısıyım" in a[0] + a[1] and "Furkan Bilgin" in a[0] + a[1])
bak("dört söz sırayla yazıldı, [BİTTİ] okunmadı", [x[0] for x in r["dokum"]] == ["Egemen", "Karşı taraf"] * 2 + ["Egemen"] and not any("BİTTİ" in x for x in a))
print("     yanıt gecikmesi (model hariç)", r["yanit_sn"])
r, k, a = kos(["Sen robot musun?", "İyi günler"], ["Yarınki siparişi soruyorum.", "İyi günler."])
bak("«robot musun» → evet", r["dokum"][2][1].startswith("Evet, yapay zekâyım"))
r, k, a = kos(["Gerçek insan mısınız?", "Hoşça kalın"], ["Ben insanım, merak etmeyin.", "İyi günler."])
bak("model «insanım» dese de söylenmez", not any("insanım" in x for x in a) and "Evet, yapay zekâyım" in " ".join(a))
r, k, a = kos(["Bir dakika", "Tamam", "Güle güle"], ["Bu uzun bir cümledir ve kesilmesi beklenir çünkü karşıdaki konuşuyor.", "Buyurun.", "İyi günler."], araya=None)
bak("üç söz, vedada bitti", r["neden"] == "görüşme tamamlandı")
r, k, a = kos([], [], acar=False, cal_sn=8); bak("açmayınca: «%s», söz söylenmedi" % r["neden"], r["sonuc"] == "görüşülemedi" and not a)
r, k, a = kos(["Alo", "x"], ["Merhaba."] * 3, kapatir=3); bak("karşıdaki kapatınca durur", r["neden"] == "karşı taraf kapattı")
r, k, a = kos(["Alo"], []); bak("model düşerse sessiz kalmaz, dönüş sözüyle kapatır", "yanıt veremiyorum" in a[-2] + a[-1] + " ".join(a) and k.komutlar[-1] == "kapat")
r, k, a = kos(["Alo"] * 9, ["Peki, bir daha söyler misiniz?"] * 20, en_cok_dk=.15); bak("süre sınırı", r["neden"] == "süre doldu" and r["sure_sn"] < 16)
r, k, a = kos(["", ""], ["x"], gurultu=300); bak("hışırtılı hatta kendi kendine söz duymaz", len(r["dokum"]) == 1 and r["neden"] == "karşıdan ses gelmedi")
# araya girme: açılıştan sonra uzun yanıtta
k = SahteKart([.8, 1.0, .5]); kp = g.Kopru(k); time.sleep(.1); d = ["Alo", "Dur bir dakika", "İyi günler"]; y = ["Uzun cümle.", "Peki, buyurun.", "İyi günler."]
def uzun(m): return (np.sin(np.arange(22050 * (6 if m.startswith("Uzun") else 1)) * .1) * 8000).astype(np.int16), 22050
o = g.Gorusme(kp, lambda s, hz: d.pop(0) if d else "", lambda m: y.pop(0), uzun)
def gir():
    while not any("Uzun" in str(x) for x in [o._simdi if hasattr(o, "_simdi") else ""]) and k.gelen < 8000 * 3.6: time.sleep(.02)
    k.araya = 0.01
threading.Thread(target=gir, daemon=True).start()
r = o.ara("05321112233", "Selam.", "x"); kp.kapat()
bak("araya girince susar, kartta kalan ses de silinir", k.kes >= 1 and any(x[1].endswith("—") for x in r["dokum"]))
r, k, a = kos(["Efendim", "Bir de yirmi simit ekleyin", "Sağ olun"], ["Yarın gelemeyeceğini iletmek istedim. İyi günler. [BİTTİ]", "Yirmi simidi not aldım. İyi günler. [BİTTİ]", "İyi günler."])
bak("vedadan sonra bir şey eklerse dinler, not alır; sonra kapatır", r["neden"] == "görüşme tamamlandı" and any("simidi not" in x for x in a) and len([x for x in r["dokum"] if x[0] != "Egemen"]) == 3)
r, k, a = kos(["Dörtte boş var", "Güle güle"], ["Dört saatini not aldım, suitable mi bakalım.", "Saat dördü not aldım.", "İyi günler."])
bak("araya İngilizce söz kaçarsa yeniden yazdırır", "Saat dördü not aldım." in a and not any("suitable" in x for x in a))
kp = g.Kopru(SahteKart([])); time.sleep(.1); kp.bagli = False
bak("kart telefona bağlı değilse aramaz", g.Gorusme(kp, None, None, None).ara("05321112233", "a", "b")["sonuc"] == "aranmadı")
print("HATA %d" % H[0] if H[0] else "HATASIZ"); sys.exit(bool(H[0]))

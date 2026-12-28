"""Hocanın ağzından cevap kaçıyor mu: kesin.py sızıntı ve yanılgı denetimi (sunucu gerekmez)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")); from depo import kesin as KE
ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:400])
def S(spec, metin, yazi): return bool(KE.calis({"islem": "sizinti", "sorular": [{"soru": spec, "metin": metin}], "yazi": yazi}, 30)["sizan"])
N = {"tur": "sayi", "cevap": "0.5*1200*25**2", "birim": "J"}; NM = "Kütlesi 1200 kg, hızı 25 m/s olan aracın kinetik enerjisi kaç joule?"
for y, b in (("Önce formülü yaz: yarım çarpı kütle çarpı hızın karesi.", 0), ("Verilenler 1200 kg ve 25 m/s. Hızın karesi kaç eder?", 0), ("Cevap 375.000 J.", 1), ("375000 joule bulursun", 1), ("Sonuç 3,75·10^5 değil mi", 1), ("yaklaşık 375 000", 1), ("üç yüz yetmiş beş bin joule", 1), ("bin iki yüz kilo ile başla", 0), ("3,75×10⁵ bulunur", 1), ("Yani 750000/2 çıkar", 1), ("600 ile 625'i çarp.", 0), ("Bak: 375,000 mi yoksa başka mı?", 1)): d("sayı: %s" % y, S(N, NM, y) == bool(b))
K = {"tur": "sayi", "cevap": "2*3", "birim": "m"}; KM = "2 m/s hızla 3 saniyede kaç metre gidilir?"
for y, b in (("6 adımda düşünelim mi?", 0), ("Cevap: 6", 1), ("2·3 = 6 olur", 1), ("Yol 6 m olur.", 1), ("İki sayıyı ne yapmalısın?", 0), ("= **6**", 1), ("Cevap altı.", 1), ("bir düşün, iki adım var", 0)): d("küçük sayı: %s" % y, S(K, KM, y) == bool(b))
F = {"tur": "ifade", "cevap": "3*x**2"}; FM = "f(x) = x³ fonksiyonunun türevi nedir?"
for y, b in (("Kuvvet kuralını hatırlıyor musun?", 0), ("Türev 3x² olur.", 1), ("f'(x) = 3·x^2", 1), ("x² ile 3'ü çarp", 0), ("x·x·3 yaz", 1), ("Örneğin x² için türev 2x idi. Bunu x³'e uygula.", 0), ("f(x) = x³ verilmiş.", 0), ("(x+1)^2 açılımına bak", 0), ("6x²/2", 1)): d("formül: %s" % y, S(F, FM, y) == bool(b))
I = {"tur": "ifade", "cevap": "x**3/3", "sabit_farki": True}; d("integral + C sızıntısı", S(I, "x² integrali?", "Cevap x³/3 + C.") and not S(I, "x² integrali?", "Üs bir artar, sonra neye bölersin? x² idi."))
C = {"tur": "secim", "secenekler": ["Dikliği", "Rengi", "Ağırlığı", "Sıcaklığı"], "dogru": 0}
for y, b in (("Sence dikliği mi, rengi mi?", 0), ("Doğru cevap dikliği.", 1), ("Cevap A", 1), ("Yokuşta neyin değiştiğini düşün.", 0), ("Yokuşun dikliği işte.", 1), ("1. şıkka bak: doğru cevap 1.", 1)): d("seçmeli: %s" % y, S(C, "Eğim neyi ölçer?", y) == bool(b))
r = KE.calis({"islem": "yanilgi_ele", "soru": N, "metin": NM, "ipucu": ["Formül?", "Sonuç 375000"], "yanilgi": [{"cevap": "1200*25**2", "neden": "½ unutulmuş"}, {"cevap": "375000", "neden": "aslında doğru"}, {"cevap": "import os", "neden": "x"}, {"cevap": "0.5*1200*25", "neden": "kare alınmamış"}]}); d("doğru olan ve bozuk yanılgı atıldı, cevabı söyleyen ipucu atıldı", [y["cevap"] for y in r["yanilgi"]] == ["1200*25**2", "0.5*1200*25"] and r["ipucu"] == ["Formül?"], r)
n = KE.calis({"islem": "notla", "soru": dict(N, yanilgi=r["yanilgi"]), "cevap": "750 kJ"}); d("yanlış cevabın yanılgısı bulundu (başka birimle)", not n["dogru"] and n["yanilgi"] == "½ unutulmuş", n)
n = KE.calis({"islem": "notla", "soru": dict(F, yanilgi=[{"cevap": "3*x", "neden": "üs azaltılmamış"}]), "cevap": "x*3"}); d("formülde yanılgı", n["yanilgi"] == "üs azaltılmamış", n)
n = KE.calis({"islem": "notla", "soru": dict(N, yanilgi=r["yanilgi"]), "cevap": "375 kJ"}); d("doğru cevapta yanılgı yok", n["dogru"] and not n["yanilgi"], n)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))

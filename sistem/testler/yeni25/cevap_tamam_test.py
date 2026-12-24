"""2.7 (iş 138): dosyalar tamam, yalnız açıklama eksikse ajan yeniden çalıştırılmaz; söz tamamlanır. Açıklama istenen işte cevap kırpılmaz."""
import os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import motor as M
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
IS = {"metin": "LED devresinin kartını yap. Ne işe yaradığını, neden böyle yapıldığını ve neye dikkat edileceğini kısaca anlat."}
TAM = "Kart hazır: kart.kicad_pcb. Düğmeye basınca LED yanar. 220 ohm direnç LED'in fazla akımdan yanmasını önler. LED'in uzun bacağı artıya gelir; ters takılırsa yanmaz."
class Mo(M.Motor):
    def __init__(s, yazi, karar): s.yazi, s.karar, s.n, s.cagri = yazi, karar, 0, []
    def _model(s): return N(sohbet=lambda m, **k: s.cagri.append((m, k)) or N(icerik=s.yazi))
    def _denetci_girdisi(s, *a): return "dosya: kart.kicad_pcb", "x"
    def _uretilenler(s, b, once): return [str(K / "kart.kicad_pcb")]
    def denetle(s, is_, b, mad, once, cevap, k_):
        s.n += 1; s.son = cevap
        for x in mad:
            if x["durum"] == "kanitsiz": x["durum"] = s.karar; x["kanit"] = "alıntı"
def hal(*m):
    mad = [{"no": "M1", "metin": "Kart 40 x 30 mm", "durum": "kesin_gecti", "kanit": ""}] + [{"no": "M%d" % (i + 8), "metin": x, "durum": y, "kanit": "yok"} for i, (x, y) in enumerate(m)]
    return mad, M.Motor._ozetle({"maddeler": mad, "gecti": True, "test_var": True, "gecen": 2, "toplam": 2, "kanit": [], "eksikler": []})
A = ("Teslimde devrenin ne işe yaradığını sade dille açıklayan bir açıklama verilir.", "denetci_kaldi"); B = ("Teslimdeki açıklama dikkat edilecek noktaları kısaca belirtir.", "denetci_kaldi"); b = N(olay=lambda *a: False, kanitlar=[])
m = Mo(TAM, "denetci_gecti"); mad, k = hal(A, B); assert not k["gecti"] and len(k["eksikler"]) == 2; c, k2 = m._cevabi_tamamla(IS, b, mad, {}, "DRC temiz. Bitti.", k, {}); d("söz tamamlandı, iş geçti", c == TAM and k2["gecti"] and not k2["eksikler"] and m.n == 1 and k2["puan"][0] == 1, (c, k2)); d("eksik maddeler ve gerçekler modele verildi", all(x in m.cagri[0][0][1]["content"] for x in ("ne işe yaradığını", "dikkat edilecek", "kart.kicad_pcb")))
m = Mo(TAM, "denetci_kaldi"); mad, k = hal(A); c, k2 = m._cevabi_tamamla(IS, b, mad, {}, "Bitti.", k, {}); d("denetçi yine beğenmezse geçmiş sayılmaz", not k2["gecti"] and len(k2["eksikler"]) == 1, k2)
for ad, h in (("dosyada eksik", (A, ("Kart 40 x 30 milimetre ölçüsünde olur.", "denetci_kaldi"))), ("kesin kontrol kaldı", (A, ("Kartın kuralları temiz olur.", "kesin_kaldi")))):
    m = Mo(TAM, "denetci_gecti"); mad, k = hal(*h); c, k2 = m._cevabi_tamamla(IS, b, mad, {}, "Bitti.", k, {}); d(ad + ": düzeltme turuna bırakılır", c == "Bitti." and not k2["gecti"] and not m.cagri, k2)
m = Mo("M8: tamam\n```x```", "denetci_gecti"); mad, k = hal(A); c, k2 = m._cevabi_tamamla(IS, b, mad, {}, "Bitti.", k, {}); d("bozuk yazı kullanılmaz", c == "Bitti." and not k2["gecti"] and mad[1]["durum"] == "denetci_kaldi")
ky = {}; m = Mo(TAM, "denetci_kaldi"); [m._cevabi_tamamla(IS, b, (h := hal(A))[0], {}, "Bitti.", h[1], ky) for _ in range(4)]; d("en çok iki kez", len(m.cagri) == 2)
k = {"gecti": True, "maddeler": [], "eksikler": []}; m = Mo("kısa", "x"); c = m._sade_cevap(IS, b, {"profil": "genis", "denemeler": [{}, {}]}, k, TAM, {}); d("açıklama istenmişse kırpılmaz", c == TAM and not m.cagri, c)
m = Mo("Kart hazır, dosyası teslim klasöründe.", "x"); c = m._sade_cevap({"metin": "LED kartını yap"}, b, {"profil": "genis", "denemeler": [{}, {}]}, k, TAM, {}); d("istenmemişse eskisi gibi kısa", c.startswith("Kart hazır") and "2-4" in m.cagri[0][0][0]["content"], c)
d("yazıyla uydurulan ölçü yakalanır", M.yazili_sayi("Ara mesafe tam otuz santimetre çıkar.", "a = 60 mm") and not M.yazili_sayi("Süreyi beş dakika uzatır, iki dişli döner.", "düğmeye basınca Beş  dakika eklesin") and not M.yazili_sayi("Bir saat gibi çalışır, üç tur döner. 60 mm.", "Bir saat gibi"))
m = Mo("Ara mesafe otuz santimetre olur, kart hazır.", "x"); c = m._sade_cevap({"metin": "dişli yap"}, b, {"profil": "genis", "denemeler": [{}, {}]}, k, "Ara mesafe 60 mm.", {}); d("uydurma ölçülü söz kullanılmaz, asıl söz kalır", c == "Ara mesafe 60 mm." and len(m.cagri) == 2, c)
# 2.7.2: söz değişince eski karar yeniden verilir
import time; from bilgin_ekip.araclar import Baglam
bg = Baglam("9", K / "isler/9"); (K / "isler/9/kart.txt").write_text("x"); mt = M.Motor(None, None); im = M._ozet(M._anlik(bg.calisma)); h = hash("eski söz")
def md(): return [{"no": "M%d" % i, "metin": x, "durum": y, "kanit": "z", "kontrol": None, "_imza": im, "_soz": h} for i, (x, y) in enumerate([("Kart 40 mm", "denetci_gecti"), ("Kart 30 mm", "denetci_kaldi"), A, ("Açıklama ne işe yaradığını anlatır", "denetci_gecti")])]
def kp(soz): l = md(); mt.kapi({"metin": "kart yap", "id": 9}, bg, time.time(), soz, {"_kok": str(bg.calisma), "_ozet": {}, "_icerik": {}, "_testler": {}, "_profil": "genis"}, l, {}); return [x["durum"] for x in l]
d("söz aynıysa kararlar durur", kp("eski söz") == ["denetci_gecti", "denetci_kaldi", "denetci_kaldi", "denetci_gecti"], kp("eski söz")); d("söz değişince: olumsuzlar ve sözle ilgililer yeniden, dosyanın geçen maddesi durur", kp("yeni söz") == ["denetci_gecti", "kanitsiz", "kanitsiz", "kanitsiz"], kp("yeni söz"))
HAM = """## Yapılan iş\n- **Seçim (M3):** 12 V, 60 W motor.\n- **Dosya:** `E:\\\\x\\\\motor.py` yazıldı.\n\n## Hesaplar (M4–M7)\n**1) Tork** T = 60 / 314,16 = **0,191 N·m**\n\n**2) Akım** 75 / 12 = **6,25 A**\n\n## Usta anlatır gibi (M8–M10)\n**M8 — Bu ne işe yarar?** Motorun milindeki çevirme kuvvetini bilirsin; redüktörle 300 devir, 1,91 N·m olur. Çünkü devir düşünce tork artar.\n\n**Doğrulama:** `motor.py` çalıştırıldı, denetçi için kanıt."""
HI = {"metin": "12 volt 60 vat motor: tork kaç, akım kaç amper? Ustaya anlatır gibi anlat."}; m = Mo("x", "x"); c = m._sade_cevap(HI, b, {"profil": "genis", "denemeler": [{}]}, k, HAM, {}); d("iş 145: sayılar kalır, iç işaretler gider", all(x in c for x in ("0,191 N·m", "6,25 A", "300 devir", "ne işe yarar")) and not any(x in c for x in ("M4", "M8", "**", "##", "Doğrulama", "E:")) and not m.cagri, c)
m = Mo("Bu motor belirli bir kuvvet üretir, akıma göre kablo seçin.", "x"); c = m._sade_cevap({"metin": "motorun akımı kaç amper"}, b, {"profil": "genis", "denemeler": [{}, {}]}, k, "Akım 6,25 A.", {}); d("sorulan sayı düşürülmez", c == "Akım 6,25 A.", c)
for ad, ic in (("kart.kicad_pcb", '(kicad_pcb (footprint "LED")'), ("a.ino", "void setup() { // LED"), ("s.svg", "<svg><text>LED</text></svg>")):
    (bg.calisma / ad).write_text(ic + " " * 5000, "utf-8"); d("yazı dosyasında aranan söz bulunur: " + ad, mt._madde_kontrol({"tur": "metin_var", "dosya": ad, "deger": "LED"}, bg, 0)[0] and not mt._madde_kontrol({"tur": "metin_var", "dosya": ad, "deger": "MOTOR"}, bg, 0)[0])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

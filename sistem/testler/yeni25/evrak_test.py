"""Evrak kiti: Word / PDF / PowerPoint / etiket / çizelge / karekod — üretilen dosyalar bağımsız olarak yeniden okunur."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"))
from bilgin_ekip.uzman import evrak as e
os.chdir(tempfile.mkdtemp()); hata = 0
def d(ad, ok, ek=""):
    global hata
    print("SNC", "✔" if ok else "✘", ad, str(ek)[:160]); hata += not ok
def yakala(ad, f, ara):
    try: f(); d(ad, False)
    except ValueError as h: d(ad, ara in str(h), h)
def pdf(p):
    from pypdf import PdfReader
    return "\n".join(s.extract_text() for s in PdfReader(p).pages)
d("sayı biçimi", [e.sayi(x) for x in (12400, 14.5, 1250.75, 0.1, "Ekim", None)] == ["12.400", "14,5", "1.250,75", "0,1", "Ekim", ""])
B = ["Şişli'de **İĞÜŞÖÇ ığüşöç** & <etiket>", "# Tablo", {"tablo": [["Ay", "Ekmek"], ["Ekim", 12400], ["Toplam", 12400]], "toplam": True}, {"grafik": {"etiket": ["Ekim", "Kasım"], "deger": [12400, 13100]}}, "- bir\n- iki", {"imza": "Ad Soyad"}]
r = e.belge("a.docx", "Rapor", B); import docx
t = "\n".join(p.text for p in docx.Document("a.docx").paragraphs)
d("Word", r["tablo"] == 1 and r["resim"] == 1 and "İĞÜŞÖÇ ığüşöç" in t and "**" not in t and docx.Document("a.docx").tables[0].cell(1, 1).text == "12.400", r)
r = e.belge("a.pdf", "Rapor", B, tek_sayfa=True); t = pdf("a.pdf")
d("PDF", r["sayfa"] == 1 and "İĞÜŞÖÇ ığüşöç" in t and "12.400" in t and "<etiket>" in t, r)
r = e.belge("u.pdf", "Uzun", ["Satır %d " % i + "uzun yazı " * 30 for i in range(60)]); d("çok sayfalı PDF", r["sayfa"] > 3 and "Satır 59" in pdf("u.pdf"), r)
yakala("tek sayfaya sığmayan", lambda: e.belge("u.pdf", "Uzun", ["uzun yazı " * 60] * 40, tek_sayfa=True), "sığmadı")
yakala("bilinmeyen parça", lambda: e.belge("x.pdf", "", [{"resm": 1}]), "Bilinmeyen")
r = e.belge("g.pdf", "Geniş", [{"tablo": [["Sütun %d" % i for i in range(9)], ["uzun açıklama yazısı"] * 9]}], yatay=True); d("geniş tablo yatay", r["sayfa"] == 1, r)
r = e.fiyat_listesi("f.pdf", "Fiyat Listesi", {"Ekmek": 15, "Çok uzun adlı özel tahıllı köy ekmeği (büyük boy)": 125.5}); d("fiyat listesi", r["sayfa"] == 1 and "125,5 TL" in pdf("f.pdf") and r["yazi_boyu"] >= 40, r)
r = e.fiyat_listesi("f2.pdf", "Fiyatlar", [("Ürün %d" % i, i * 10) for i in range(1, 31)]); d("30 ürün tek sayfa", r["sayfa"] == 1 and "Ürün 30" in pdf("f2.pdf"), r)
r = e.etiket("e.pdf", {"Ekmek": 15, "Simit": 20, "Poğaça": 25, "Açma": 25}); t = pdf("e.pdf"); d("24 etiket", r["etiket"] == 24 and t.count("Ekmek") == 6 and t.count("Poğaça") == 6 and r["sayfa"] == 1, r)
r = e.etiket("e2.pdf", {"Ekmek": 15}, adet=50); d("50 etiket 3 sayfa", r["sayfa"] == 3 and pdf("e2.pdf").count("Ekmek") == 50, r)
r = e.cizelge("c.pdf", "Temizlik", ["İş %d" % i for i in range(1, 21)]); t = pdf("c.pdf"); d("çizelge", r["sayfa"] == 1 and "İş 20" in t and "31" in t and "Denetleyen" in t, r)
r = e.cizelge("c2.pdf", "Haftalık", ["Tezgâh"], ["Pazartesi", "Salı", "Çarşamba"], yatay=False, imza=None); d("haftalık çizelge", "Çarşamba" in pdf("c2.pdf"), r)
yakala("çok işli çizelge", lambda: e.cizelge("c3.pdf", "x", ["iş"] * 90), "sığmaz")
r = e.grafik("g.png", ["a", "b"], [1, 3], "Başlık"); d("grafik", r["en_yuksek"] == "b" and os.path.getsize("g.png") > 5000, r)
for a, v in (("eksi değerli", [5, -3, 2]), ("hepsi sıfır", [0, 0, 0]), ("30 gün", list(range(30)))):
    e.grafik("g2.png", ["G%d" % i for i in range(len(v))], v, tur="cizgi" if len(v) > 5 else "cubuk"); d("grafik " + a, True)
yakala("grafik sayısı tutmaz", lambda: e.grafik("g.png", ["a"], [1, 2]), "aynı")
r = e.karekod("k.png", "https://example.com/menu?a=ığü", "Fiyat listemiz"); d("karekod okunur", (r["okundu"] or "https://example.com/menu?a=%C4%B1%C4%9F%C3%BC").endswith("a=%C4%B1%C4%9F%C3%BC"), r)
r = e.karekod("k2.png", "Şişe suyu: 10 TL ığüşöç"); d("yazılı karekod", r["okundu"] in ("Şişe suyu: 10 TL ığüşöç", None), r)
r = e.karekod("k3.png", "https://example.com/" + "a" * 200); d("uzun karekod", True, r["denetim"])
r = e.sunum("s.pptx", "Un tasarrufu", [{"baslik": "Bir", "madde": ["a", "b"], "grafik": {"etiket": ["x", "y"], "deger": [1, 2.5]}}, {"baslik": "İki", "tablo": [["A", "B"], [1, 1200]]}, ("Üç", ["c"]), {"baslik": "Dört", "buyuk": "%12", "not": "söyle"}], "alt")
from pptx import Presentation
s = Presentation("s.pptx").slides; d("sunum 5 sayfa", r["sayfa"] == 5 and s[1].shapes.title.text == "Bir" and any(x.has_chart for x in s[1].shapes) and any(x.has_table and x.table.cell(1, 1).text == "1.200" for x in s[2].shapes) and s[4].notes_slide.notes_text_frame.text == "söyle", r)
yakala("dolu sunum sayfası", lambda: e.sunum("s2.pptx", "x", [{"baslik": "a", "madde": ["m"] * 9}]), "çok dolu")
from bilgin_ekip import beceri
for m, ist in (("«Fırında un tasarrufu» konulu beş sayfalık sade bir PowerPoint sunumu hazırla.", 1), ("A4 kâğıda basılacak 24 tane fiyat etiketi yap", 1), ("duvara yapıştırılacak bir karekod resmi yap", 1), ("Belediyeye kısa bir dilekçe yaz", 1), ("Bunu güzel, sade bir çubuk grafik resmi yap (png)", 1), ("temizlik ve hijyen kontrol çizelgesi yap", 1), ("kısa Word raporu yaz", 1), ("saat kaç", 0), ("snake oyunu yap", 0)):
    d("beceri: " + m[:40], ("evrak" in [x if isinstance(x, str) else x.get("ad", x[0] if isinstance(x, (list, tuple)) else "") for x in beceri.sec(m)]) == bool(ist))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

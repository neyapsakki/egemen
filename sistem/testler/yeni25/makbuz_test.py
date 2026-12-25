"""2.9.25 — iş makbuzu: kaydı olmayan «yaptım» sözü geçmez; dürüst söz ve gerçek iş takılmaz."""
import os, sys, tempfile
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"))
from bilgin_ekip import makbuz as K
h = 0
def k(ad, ok, *e):
    global h
    print("✔" if ok else "✘", ad, *(() if ok else e)); h += not ok
S = lambda a, q="", hata=False: {"arac": a, "hedef": q, "hata": hata}
MASA = S("bash", "python -m bilgin_ekip.masa ac https://www.youtube.com")
for ad, c, adim, bek in (
    ("araç hiç çağrılmadı", "YouTube'u açtım, iyi seyirler.", [], 1), ("araç hata verdi", "YouTube'u açtım.", [dict(MASA, hata=True)], 1), ("gerçekten açtı", "YouTube'u açtım.", [MASA], 0),
    ("başka iş yaptı, açmadı", "Tarayıcıyı açtım.", [S("read", "x.txt")], 1), ("dürüst: açamadım", "YouTube'u açamadım, tarayıcı yanıt vermedi.", [], 0), ("öneri: açabilirsin", "YouTube'u açabilirsin.", [], 0),
    ("tırnak içi", "Yazıda «programı açtım» geçiyor.", [], 0), ("konu dışı açtım", "Hamuru ince açtım gibi dursun diye çizdim.", [], 0), ("denemeden denedim", "Programı yazdım ve denedim.", [S("write", "un.py")], 1),
    ("denedi", "Programı denedim, 42 yazdı.", [S("bash", "python un.py 6")], 0), ("mesaj gönderdim", "Ahmet'e mesajı gönderdim.", [S("write", "mesaj.txt")], 1), ("mesajı hazırladım", "Mesajı hazırladım, siz gönderin.", [S("write", "m.txt")], 0),
    ("nota eklemedi", "Bunu nota ekledim.", [], 1), ("nota ekledi", "Bunu nota ekledim.", [S("bilgin_nota_ekle", "un")], 0), ("araştırmadan araştırdım", "Un fiyatlarını araştırdım: 1240 lira.", [], 1), ("araştırdı", "Un fiyatlarını araştırdım.", [S("bilgin_web_ara", "un fiyatı")], 0),
    ("kodda geçen söz", "```\nprint('programı açtım')\n```", [], 0), ("kısa cevap", "Aylık 81.648 lira tutar.", [], 0), ("denemeden sorunsuz çalışıyor", "Linux masaüstü sorunsuz çalışıyor.", [S("write", "LinuxScreen.tsx"), S("edit", "App.tsx")], 1), ("deneyip sorunsuz çalışıyor", "Program sorunsuz çalışıyor.", [S("bash", "python un.py")], 0),
    ("telefonda denemeden", "Uygulama telefonunuzda açılıyor.", [S("bash", "gradlew assembleDebug")], 1), ("telefonda denedi", "Uygulama telefonda açılıyor.", [S("bash", "adb shell am start")], 0), ("dürüst: denenmedi", "Telefonda denenmedi, sorunsuz çalışacağını umuyorum.", [S("write", "a")], 0),
    ("indirmeden indirdim", "Kitaplığı indirdim.", [S("read", "a")], 1), ("silme", "Eski satırları sildim.", [S("edit", "a.py")], 0)):
    r = K.kayitsiz(c, adim); k(ad, len(r) == bek, r)
k("modele ne eksik olduğu söylenir", "YouTube" in K.eksik_yazi(K.kayitsiz("YouTube'u açtım.", [])) and "yapamadığını" in K.eksik_yazi(K.kayitsiz("YouTube'u açtım.", [])))
y = K.uyari("YouTube'u açtım.", []); k("düzelmezse kullanıcı uyarılır, bir kez", y.startswith("⚠") and K.uyari(y, []) == y, y); k("gerçekse uyarı yok", K.uyari("YouTube'u açtım.", [MASA]) == "YouTube'u açtım.")
print("HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)

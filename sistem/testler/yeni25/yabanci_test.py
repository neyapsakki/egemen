"""İş 78: cevaba kaçan tek yabancı harf işi batırmaz; yanlış kodlamayla yazılmış dosya UTF-8 olur."""
import os, sys, tempfile, types
T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from pathlib import Path
from bilgin_ekip import motor as M, kontrol as K
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:500])
class S:
    def __init__(s, y): s.y, s.n = y, 0
    def _model(s): return s
    def sohbet(s, m, **k):
        s.n += 1; s.gelen = m[1]["content"]
        if s.y is None: raise RuntimeError("model kapalı")
        return types.SimpleNamespace(icerik=s.y)
f = lambda y, c, i={"metin": "özet yaz"}: (lambda s: (M.Motor._turkcelestir(s, i, c), s))(S(y))
C = "Yalıtım %15 kazandırır. Kaynak: https://a.com/x\nIsı 从 baca kaybı azalır."; IY = "Yalıtım %15 kazandırır. Kaynak: https://a.com/x\nIsı ve baca kaybı azalır."
r, s = f(IY, C); d("bir kez yeniden yazdırılır", r == IY and s.n == 1); d("modele yabancı harf gösterilmez", "从" not in s.gelen, s.gelen)
r, s = f("Yalıtım %25 kazandırır. Isı ve baca kaybı azalır https://a.com/x bu kadar.", C); d("sayıyı değiştiren yazı alınmaz, harf atılır", "%15" in r and "从" not in r and "Isı baca kaybı azalır." in r, r)
r, s = f("Yalıtım %15 kazandırır. Isı ve baca kaybı azalır, hepsi bu kadar yani.", C); d("adresi atan yazı alınmaz", "https://a.com/x" in r and "从" not in r, r)
r, s = f(None, C); d("model kapalıysa da temizlenir", "从" not in r and "%15" in r, r); r, s = f("x", "- `从` (U+4ECE) araması\n- `[一-鿿]` taraması"); d("tırnak içindekiler de gider", not K.yabanci_harf(r), r)
r, s = f(IY, "Temiz Türkçe cevap."); d("temiz cevapta model çağrılmaz", s.n == 0 and r == "Temiz Türkçe cevap."); r, s = f(IY, "你好 merhaba demek", {"metin": "你好 ne demek?"}); d("çeviri isteğinde dokunulmaz", "你好" in r and s.n == 0)
d("boş cevap", f(IY, "")[0] == "" and f(IY, None)[0] is None)
p = Path(T) / "a.md"; p.write_text("bir\nIsı 从 kayıp\nüç", "utf-8"); k = K.yabanci_yazi([str(p)], "", "özet yaz"); d("dosyada satır söylenir, harf söylenmez", not k[0][1] and "2." in k[0][2] and "从" not in k[0][2], k)
Y = "Fırında ısı kaybı — şöyle: ğüşiöçİ"
def dosya(ad, h): q = Path(T) / ad; q.write_bytes(h); return str(q)
l = [dosya("r.md", Y.encode("cp1254")), dosya("t.csv", ("a;b\n" + Y).encode("cp1254")), dosya("u.txt", Y.encode("utf-16")), dosya("iyi.txt", Y.encode("utf-8")), dosya("x.cmd", Y.encode("cp1254")), dosya("r.png", b"\x89PNG\xff\xfe"), dosya("ing.txt", b"caf\xe9 x"), dosya("ikili.txt", b"\x00\xfd\x01")]
o = {q: Path(q).read_bytes() for q in l}; c = M.kodlama_duzelt(l)
d("Türkçe Windows ve UTF-16 çevrilir", [os.path.basename(x) for x in c] == ["r.md", "t.csv", "u.txt"] and Path(l[0]).read_text("utf-8") == Y and Path(l[2]).read_text("utf-8") == Y, c)
d("csv Excel'de doğru açılır (işaretli)", Path(l[1]).read_bytes().startswith(b"\xef\xbb\xbf")); d("ötekilere dokunulmaz", all(Path(q).read_bytes() == o[q] for q in l[3:])); d("olmayan dosya sorun çıkarmaz", M.kodlama_duzelt([T + "/yok.md"]) == [])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

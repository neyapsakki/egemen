"""Program zaten çalıştırıldıysa kanıt turu açılmaz; açılırsa artığı ve bozduğu kayıt temizlenir (24.12.2026, iş 85)."""
import os, sys, tempfile
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import motor as M
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:500])
class B: calisma = str(T / "is")
Path(B.calisma).mkdir(); K = Path(B.calisma); (K / "stok.py").write_text("print(1)"); (K / "stok.json").write_text('{"Un": 6}')
mo = M.Motor.__new__(M.Motor); a = lambda arac, h, c="Un: 6", hata=False: {"arac": arac, "hedef": h, "cikti": c, "hata": hata}
y = lambda *l: (setattr(mo, "_adimlar", list(l)), mo._program_kosuldu(B))[1]
d("yazdı, çalıştırdı → tur yok", y(a("write", "stok.py"), a("bash", "python stok.py liste"))); d("çalıştırmadan sonra değiştirdi → tur var", not y(a("bash", "python stok.py liste"), a("edit", "stok.py"))); d("çalıştırmadı", not y(a("write", "stok.py"), a("bash", "dir"))); d("hata verdi", not y(a("write", "stok.py"), a("bash", "python stok.py", "Traceback (most recent call last):\n x"))); d("çıktısız", not y(a("write", "stok.py"), a("bash", "python stok.py", "(no output)"))); d("yalnız kayıt dosyası sonradan düzeldi → tur yok", y(a("write", "stok.py"), a("bash", "python stok.py liste"), a("write", "stok.json"))); d("hiç adım yok", not y())
ilk = M._anlik(B.calisma); v = {str(K / "stok.json"): (K / "stok.json").read_bytes()}; (K / "kanit_m3.py").write_text("x"); (K / "rapor.txt").write_text("yeni"); (K / "stok.json").write_text("{}"); mo._kanit_artigi(B, ilk, v)
d("kanıt betiği silindi, gerçek dosya kaldı", not (K / "kanit_m3.py").exists() and (K / "rapor.txt").exists()); d("kayıt eski hâline döndü", (K / "stok.json").read_text() == '{"Un": 6}')
(K / "stok.py").write_text("print(2)"); (K / "stok.json").write_text("{}"); mo._kanit_artigi(B, ilk, v); d("program da düzeltildiyse kayda dokunulmaz", (K / "stok.json").read_text() == "{}")
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

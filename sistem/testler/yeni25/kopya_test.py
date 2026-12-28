"""2.9.11: başka klasörden aynen kopyalanan dosyalar bu işin ürünü sayılmaz (iş 210: dokunulmamış linux.html işi 10 dakika geri çevirdi)."""
import os, sys, tempfile, shutil
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, motor as M
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
S = Path(tempfile.mkdtemp()) / "kaynak" / "depo"; S.mkdir(parents=True); (S / "a.py").write_text("x = 1\n"); (S / "sayfa.html").write_text("<p>eski</p>")
O = ayar.ISLER / "200"; O.mkdir(parents=True); (O / "b.py").write_text("y = 1\n"); C = ayar.ISLER / "201"; C.mkdir()
met = "Program kaynağı %s%sa.py dosyasında. 200 numaralı işteki b.py'yi de al." % (S, os.sep); k = M._kaynak_klasorleri(met, C); d("adı geçen klasör ve iş bulunur", ("sayfa.html", 11) in k and any(a == "b.py" for a, _ in k), k)
once = {"_kok": str(C), "_ozet": M._anlik(C), "_kaynak": k}
shutil.copytree(S, C / "depo"); shutil.copy(O / "b.py", C / "b.py"); (C / "depo/a.py").write_text("x = 2\n"); (C / "yeni_test.py").write_text("t\n")
l = sorted(os.path.basename(p) for p in M.Motor._degisenler(once)); d("yalnız değiştirilen ve yeni dosyalar sayılır", l == ["a.py", "yeni_test.py"], l)
(C / "depo/a.py").write_text("x = 1\n"); (C / "yeni_test.py").unlink(); l = [os.path.basename(p) for p in M.Motor._degisenler(once)]; d("iş yalnız kopyalamaksa dosyalar yine görünür", sorted(l) == ["a.py", "b.py", "sayfa.html"], l)
d("klasör adı geçmeyen işte değişmez", M._kaynak_klasorleri("ekmek maliyeti hesapla", C) == {} and M._kaynak_klasorleri("", C) == {})
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))

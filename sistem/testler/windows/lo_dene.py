import os, subprocess, sys, tempfile, json, traceback
from pathlib import Path
S = Path(__file__).resolve().parents[2]; R = S / "bilgin-ekip" / "program"; sys.path[:0] = [str(R), str(S)]
KOK = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(KOK); os.environ["DEPO_KOK"] = str(KOK / "yok")
h = 0
def d(ad, f):
    global h
    try: r = f(); iyi = r is True or (r is not False and r is not None and r != "")
    except Exception as e: r = traceback.format_exc()[-700:]; iyi = False
    h += not iyi; print("SNC", "OK " if iyi else "HATA", ad, str(r)[:600].replace("\n", " / "), flush=True)
from bilgin_ekip import uyku, okunus, ayar
def u():
    o = (uyku._oku("STANDBYIDLE"), uyku._oku(uyku.GOZETIMSIZ)); a = uyku.kur(30); y = (uyku._oku("STANDBYIDLE"), uyku._oku(uyku.GOZETIMSIZ)); b = uyku.kur(0); z = (uyku._oku("STANDBYIDLE"), uyku._oku(uyku.GOZETIMSIZ))
    print("SNC     uyku", o, repr(a), y, repr(b), z); return a == "" and y == (1800, 1800) and b == "" and z == o
d("uyku 30 dk gerçek Windows'ta ayarlandı, geri alındı", u)
from bilgin_ekip import isci
d("uykuyu tutma çağrısı", lambda: isci.uyku_engelle(True) is None and isci.uyku_engelle(False) is None)
from bilgin_ekip.uzman import excel, planlayici, sema
class B: calisma = KOK; degisiklik = []; kanitlar = []
d("planlayıcı + Excel", lambda: "EN İYİ" in planlayici.arac(B, "vardiya", {"kisiler": ["Ali", "Ayşe", "Can"], "vardiyalar": ["Sabah"], "ihtiyac": {"Sabah": 1}}, "v.xlsx") and (KOK / "v.xlsx").exists())
d("şema (svg)", lambda: sema.ciz({"kutular": [{"id": "a", "ad": "Un"}, {"id": "b", "ad": "Hamur"}], "oklar": [["a", "b"]]})[0].startswith("<svg"))
x = KOK / "ornek.xlsm"; subprocess.run([sys.executable, str(R / "bilgin_ekip/yetenekler/excel-program/scripts/ornek_program.py"), str(x)], env=dict(os.environ, PYTHONPATH=str(R), PYTHONUTF8="1"))
for i in range(4): d("Excel denetimi %d" % i, lambda: excel.denetle(x)[0] is True and "makro denemesi geçti" in str(excel.denetle(x)[2]))
from depo import fis; d("fiş okuma", fis.kendini_dene)
from depo import web; d("Depo açılıyor", lambda: bool(web.uygulama()))
r = subprocess.run(["powershell", "-NoProfile", "-Command", "$e=$null;[void][Management.Automation.Language.Parser]::ParseFile('%s',[ref]$null,[ref]$e); $e.Count; $PSVersionTable.PSVersion.ToString()" % (S / "kurulum" / "egemen-kur.ps1")], capture_output=True, text=True); print("SNC     ps1", r.stdout.split(), r.stderr[:200]); d("kurulum betiği PS 5.1'de hatasız", lambda: r.stdout.split()[0] == "0")
print("SNC SONUÇ", "HATASIZ" if not h else "HATA %d" % h)

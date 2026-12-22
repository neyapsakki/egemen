"""LibreOffice makro denemesinin Windows'ta neden düştüğünü bulur. Her küçük makro AYRI LibreOffice açılışında, dört ayrı açılış biçimiyle."""
import json, os, subprocess, sys, tempfile, shutil, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"
sys.path.insert(0, str(R))
from bilgin_ekip.uzman import excel, vba
CIK = Path(r"C:\sonuc"); CIK.mkdir(exist_ok=True)
G = open(CIK / "lo.txt", "w", encoding="utf-8")
def yaz(*a):
    s = " ".join(map(str, a)); print(s.encode("ascii", "replace").decode(), flush=True); G.write(s + "\n"); G.flush()
s, py = excel.soffice(); yaz("soffice", s, py)
yaz(subprocess.run([py, "-c", "import sys;print(sys.version)"], capture_output=True, text=True).stdout)
yaz(open(Path(s).parent / "version.ini", encoding="utf-8", errors="replace").read()[:600])
g = Path(tempfile.mkdtemp()); d = g / "ornek.xlsm"
env = dict(os.environ, PYTHONPATH=str(R), PYTHONUTF8="1")
yaz(subprocess.run([sys.executable, str(R / "bilgin_ekip/yetenekler/excel-program/scripts/ornek_program.py"), str(d)], capture_output=True, text=True, env=env))
lo = (R / "bilgin_ekip/uzman/_lo.py").read_text(encoding="utf-8")
BIC = {"simdiki": lo, "gizli": lo.replace('Hidden=not g.get("makro_izni")', "Hidden=True"),
       "headsiz": lo.replace('"--headless", ', '"--invisible", '), "svp": lo.replace('"--headless", ', '"--headless", "--safe-mode-yok", ') if False else lo.replace("doc.calculateAll()\n        for a", "for a"),
       "soket": lo.replace('"--accept=pipe,name=%s;urp;" % boru', '"--accept=socket,host=127.0.0.1,port=2" + boru[-4:].replace("_","9").rjust(4,"0") + ";urp;"').replace('"uno:pipe,name=%s;urp;StarOffice.ComponentContext" % boru', '"uno:socket,host=127.0.0.1,port=2" + boru[-4:].replace("_","9").rjust(4,"0") + ";urp;StarOffice.ComponentContext"')}
def kos(kod, dosya, adim):
    y = g / "_l.py"; y.write_text(kod.replace("            p.wait(15)", "            p.wait(15); cik['cikis'] = p.returncode"), encoding="utf-8")
    t = time.time()
    try:
        r = subprocess.run([py, str(y)], input=json.dumps({"soffice": s, "dosya": str(dosya), "adimlar": adim, "makro_izni": True}).encode(), capture_output=True, timeout=100)
    except subprocess.TimeoutExpired:
        subprocess.run("taskkill /F /IM soffice.bin /T", shell=True, capture_output=True); return "SURE DOLDU"
    x = [l for l in r.stdout.decode("utf-8", "replace").splitlines() if l.startswith("{")]
    return "%.1f sn " % (time.time() - t) + (x[-1] if x else r.stderr.decode("utf-8", "replace")[-300:])
def main_dene(etiket):
    for ad, kod in BIC.items():
        yaz(etiket, "TAM", ad, kos(kod, d, [{"makro": "Program.SelfTest"}]))
    k, es = excel._sargili(d, str(g), ["Program.SelfTest"]); yaz(etiket, "SARGILI", kos(lo, k, [{"makro": es["Program.SelfTest"]}]))
    P = {"bos": "T = 1", "isdate": 'T = IsDate("abc")', "tarih": "T = CStr(Date)", "ws": 'Set w = ThisWorkbook.Worksheets(2): T = w.Name', "tr": 'Set w = ThisWorkbook.Worksheets("Kayıt"): T = w.Name',
         "endup": "Set w = ThisWorkbook.Worksheets(2): T = w.Cells(w.Rows.Count, 1).End(xlUp).Row", "yaz": 'Set w = ThisWorkbook.Worksheets(2): w.Cells(2, 1).Value = Date: T = CStr(w.Cells(2, 1).Value)',
         "yazmetin": 'Set w = ThisWorkbook.Worksheets(2): w.Cells(2, 2).Value = Trim("  A "): T = w.Cells(2, 2).Value', "sil": "Set w = ThisWorkbook.Worksheets(2): w.Rows(5).Delete: T = 1",
         "sayi": "T = IsNumeric(5) And CDbl(5) > 0", "hata": "On Error Resume Next: T = 1 / 0: T = Err.Number"}
    import re
    taban = g / "t.xlsx"
    import xlsxwriter
    wb = xlsxwriter.Workbook(str(taban)); [wb.add_worksheet(a) for a in ("Giriş", "Kayıt", "Silinen")]; wb.close()
    for ad, k in P.items():
        f = g / ("p_%s.xlsm" % ad); excel.makro_ekle(taban, {"M": "Option Explicit\nPublic Function T() As Variant\n    Dim w As Worksheet\n    %s\nEnd Function\n" % k.replace(": ", "\n    ")}, f)
        yaz(etiket, "PARCA", ad, kos(lo, f, [{"makro": "M.T"}]))
main_dene("EN")
subprocess.run(["powershell", "-NoProfile", "-Command", "Get-WinEvent -FilterHashtable @{LogName='Application'; Id=1000} -MaxEvents 5 -ErrorAction SilentlyContinue | ForEach-Object { $_.Message } | Out-File -Encoding utf8 C:\\sonuc\\cokme.txt; Set-Culture tr-TR; Set-WinSystemLocale tr-TR; Set-WinUserLanguageList tr-TR -Force"])
main_dene("TR")
subprocess.run(["powershell", "-NoProfile", "-Command", "Get-WinEvent -FilterHashtable @{LogName='Application'; Id=1000} -MaxEvents 8 -ErrorAction SilentlyContinue | ForEach-Object { $_.Message } | Out-File -Encoding utf8 C:\\sonuc\\cokme2.txt"])

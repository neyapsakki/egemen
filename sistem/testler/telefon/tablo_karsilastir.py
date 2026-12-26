"""Egemen'in yazdığı .xlsx'i gerçek hesap programı (LibreOffice) baştan hesaplar; sonuçlar Egemen'inkiyle karşılaştırılır. Önce TabloTest çalışmış olmalı."""
import subprocess, sys, openpyxl
D = "/tmp/cikti"; subprocess.run(["soffice", "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", D + "/lo", D + "/formul.xlsx"], check=True, capture_output=True)
w = openpyxl.load_workbook(D + "/lo/formul.xlsx", data_only=True); s = w.worksheets[0]; b = open(D + "/formul.txt", encoding="utf-8").read().split("\n"); hata = 0; import datetime
def deg(v):
    if isinstance(v, bool): return "b" + str(v).lower()
    if isinstance(v, datetime.datetime): return "n%r" % ((v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400)
    if isinstance(v, datetime.time): return "n%r" % ((v.hour * 3600 + v.minute * 60 + v.second) / 86400)
    if isinstance(v, datetime.timedelta): return "n%r" % (v.total_seconds() / 86400)
    if isinstance(v, (int, float)): return "n%r" % float(v)
    if v is None: return "s"
    return ("e" if str(v).startswith("#") else "s") + str(v)
for i, r in enumerate(b):
    f, e = r.split("\t"); g = deg(s.cell(i + 1, 7).value)
    ayni = e == g or e[0] == "n" and g[0] == "n" and abs(float(e[1:]) - float(g[1:])) <= 1e-9 * max(1, abs(float(g[1:])))
    if not ayni: hata += 1; print("FARK", f, "| Egemen", e, "| gerçek", g)
print("ikinci sayfa", w.worksheets[1]["A1"].value, w.worksheets[1]["A2"].value, "| kalın", s["A1"].font.b, "| donuk", s.freeze_panes); print("SONUÇ", len(b), "formül,", hata, "fark"); sys.exit(bool(hata))

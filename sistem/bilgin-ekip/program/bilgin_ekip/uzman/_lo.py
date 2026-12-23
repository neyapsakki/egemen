# LibreOffice'in KENDİ Python'uyla çalışır (uno modülü orada). Doğrudan çağırmayın; excel.py kullanır.
# Girdi (stdin JSON): {"soffice","dosya","adimlar":[{"yaz":{"Sayfa!A1":5}},{"makro":"Modul1.SelfTest","arg":[]},{"oku":["Sayfa!B2"]},
#                      {"tara":1},{"kaydet":"x.xlsx"},{"pdf":"x.pdf"}]}   Çıktı (stdout, son satır JSON)
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import uno
from com.sun.star.beans import PropertyValue
from com.sun.star.table.CellContentType import EMPTY, FORMULA, TEXT, VALUE  # noqa: F401

HATA = {501: "#HATA!", 502: "#VALUE!", 503: "#NUM!", 504: "#REF!", 508: "#HATA! (parantez)", 509: "#HATA! (işleç eksik)", 510: "#HATA! (değişken eksik)",
        511: "#HATA! (değişken eksik)", 519: "#VALUE!", 521: "#NULL!", 522: "#DÖNGÜ! (kendine başvuru)", 523: "#NUM! (yakınsamadı)", 524: "#REF!",
        525: "#NAME?", 532: "#DIV/0!", 32767: "#N/A", 533: "#HATA! (iç içe dizi)", 539: "#HATA! (desteklenmeyen dizi)"}


# 2.4: 22.12'de Asıl bilgisayarda (RTX 4090) makro çalışırken LibreOffice kapanıyordu («bridge disposed»); ekran kartsız Windows'ta aynı
# sürüm ve aynı dosya sorunsuz. Deneme kopyasının ekran kartına ihtiyacı yok: Skia / Vulkan çizimi ve OpenCL hesabı kapalı açılır.
KARTSIZ = {"SAL_DISABLESKIA": "1", "SAL_DISABLE_OPENCL": "1", "SC_FORCE_CALCULATION": "core", "SAL_DISABLEGL": "1"}
XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<item oor:path="/org.openoffice.Office.Common/Misc"><prop oor:name="UseOpenCL" oor:op="fuse"><value>false</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Misc"><prop oor:name="FirstRun" oor:op="fuse"><value>false</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/VCL"><prop oor:name="UseSkia" oor:op="fuse"><value>false</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/VCL"><prop oor:name="ForceSkiaRaster" oor:op="fuse"><value>true</value></prop></item>
</oor:items>
"""


def ozellik(**k):
    l = []
    for a, d in k.items():
        p = PropertyValue()
        p.Name, p.Value = a, d
        l.append(p)
    return tuple(l)


def hucre(doc, ad):
    sayfa, h = ad.rsplit("!", 1) if "!" in ad else (None, ad)
    s = doc.Sheets.getByName(sayfa.strip("'")) if sayfa else doc.Sheets.getByIndex(0)
    return s.getCellRangeByName(h.replace("$", ""))


def deger(c):
    if c.getError():
        return HATA.get(c.getError(), "#HATA %d" % c.getError())
    t = c.Type if c.Type != FORMULA else c.FormulaResultType2
    if c.Type == FORMULA:
        return c.String if t == 2 else c.Value      # FormulaResult.STRING = 2
    return None if c.Type == EMPTY else (c.String if c.Type == TEXT else c.Value)


def main():
    g = json.load(sys.stdin)
    prof = tempfile.mkdtemp(prefix="bilgin_lo_")
    boru = "bilgin%d_%d" % (os.getpid(), int(time.time() * 1000) % 100000)
    bicim = g.get("bicim") or "kartsiz"
    ortam = dict(os.environ)
    if bicim != "eski":
        ortam.update(KARTSIZ)
        os.makedirs(os.path.join(prof, "user"), exist_ok=True)
        with open(os.path.join(prof, "user", "registrymodifications.xcu"), "w", encoding="utf-8") as f:
            f.write(XCU)
    p = subprocess.Popen([g["soffice"], "--invisible" if bicim == "gorunmez" else "--headless", "--norestore", "--nologo", "--nodefault", "--accept=pipe,name=%s;urp;" % boru,
                          "-env:UserInstallation=" + uno.systemPathToFileUrl(prof)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ortam)
    cik = {"tamam": False, "adimlar": []}
    masa = doc = None
    try:
        yerel = uno.getComponentContext()
        cozucu = yerel.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", yerel)
        son = time.time() + 90
        while True:
            try:
                bag = cozucu.resolve("uno:pipe,name=%s;urp;StarOffice.ComponentContext" % boru)
                break
            except Exception:
                if time.time() > son:
                    raise RuntimeError("LibreOffice açılmadı")
                time.sleep(0.3)
        masa = bag.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", bag)
        doc = masa.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath(g["dosya"])), "_blank", 0,
                                        ozellik(Hidden=True, MacroExecutionMode=4 if g.get("makro_izni") else 0))
        if doc is None:
            raise RuntimeError("dosya açılamadı")
        if g.get("makro_izni"):
            # .End(xlUp) gibi komutlar görünüm ister; --headless olduğundan pencere çıkmaz. 23.12: dosya doğrudan görünür açılınca LibreOffice 26.8
            # formül çubuğu hazır olmadan ona yazıp çöküyordu (Asıl'da 12/12). Önce gizli açıp yükleme bitince göstermek bunu önlüyor (24/24 geçti).
            doc.CurrentController.Frame.ContainerWindow.setVisible(True)
        doc.calculateAll()
        for a in g["adimlar"]:
            if "yaz" in a:
                for ad, v in a["yaz"].items():
                    c = hucre(doc, ad)
                    if v is None:
                        c.String = ""
                    elif isinstance(v, bool):
                        c.Value = 1 if v else 0
                    elif isinstance(v, (int, float)):
                        c.Value = v
                    else:
                        c.String = v
                doc.calculateAll()
                cik["adimlar"].append({"yaz": len(a["yaz"])})
            elif "makro" in a:
                try:
                    s = doc.getScriptProvider().getScript("vnd.sun.star.script:%s?language=Basic&location=document" % (
                        a["makro"] if a["makro"].count(".") > 1 else "VBAProject." + a["makro"]))
                    r, _, _ = s.invoke(tuple(a.get("arg") or ()), (), ())
                    doc.calculateAll()
                    cik["adimlar"].append({"makro": a["makro"], "sonuc": r if isinstance(r, (int, float, str, bool, type(None))) else str(r)})
                except Exception as e:
                    m = str(getattr(e, "Message", "") or e)
                    if "disposed" in m.lower():      # hata makroda değil: LibreOffice kapandı
                        raise
                    cik["adimlar"].append({"makro": a["makro"], "hata": m[-600:]})
            elif "oku" in a:
                cik["adimlar"].append({"oku": {ad: deger(hucre(doc, ad)) for ad in a["oku"]}})
            elif "tara" in a:
                hatalar, formul, dolu = [], 0, 0
                for s in doc.Sheets:
                    im = s.createCursor()
                    im.gotoEndOfUsedArea(False)
                    son_s, son_k = min(im.RangeAddress.EndColumn, 200), min(im.RangeAddress.EndRow, 20000)
                    f = s.getCellRangeByPosition(0, 0, son_s, son_k).getFormulaArray()
                    for y, sat in enumerate(f):
                        for x, v in enumerate(sat):
                            if v == "":
                                continue
                            dolu += 1
                            if isinstance(v, str) and v.startswith(("=", "{=")):
                                formul += 1
                                c = s.getCellByPosition(x, y)
                                if c.getError() and len(hatalar) < 40:
                                    hatalar.append({"sayfa": s.Name, "hucre": c.AbsoluteName.rsplit(".", 1)[-1].replace("$", ""), "formul": v[:200],
                                                    "hata": deger(c)})
                cik["adimlar"].append({"tara": {"hatalar": hatalar, "formul": formul, "dolu": dolu}})
            elif "kaydet" in a:
                bicim = "Calc MS Excel 2007 VBA XML" if a["kaydet"].lower().endswith(".xlsm") else "Calc MS Excel 2007 XML"
                doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(a["kaydet"])), ozellik(FilterName=bicim))
                cik["adimlar"].append({"kaydet": a["kaydet"]})
            elif "pdf" in a:
                doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(a["pdf"])), ozellik(FilterName="calc_pdf_Export"))
                cik["adimlar"].append({"pdf": a["pdf"]})
        cik["tamam"] = True
    except Exception as e:
        cik["hata"] = str(getattr(e, "Message", "") or e)[-600:]
        if "disposed" in cik["hata"].lower() or "Connector" in type(e).__name__:
            cik["coktu"] = True
    finally:
        try:
            if doc is not None:
                doc.close(True)
        except Exception:
            pass
        try:
            if masa is not None:
                masa.terminate()
        except Exception:
            pass
        try:
            p.wait(15)
            if cik.get("coktu"):
                cik["hata"] = "LibreOffice kendiliğinden kapandı (çıkış 0x%08X, açılış «%s»)" % ((p.returncode or 0) & 0xFFFFFFFF, bicim)
        except Exception:
            p.kill()
        shutil.rmtree(prof, ignore_errors=True)
    sys.stdout.write("\n" + json.dumps(cik, ensure_ascii=True) + "\n")


main()

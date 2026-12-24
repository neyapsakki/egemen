"""Ekip 2.5.8: Excel'de «kalan» doğru devrediyor mu? fikstur_un.xlsx 24.12.2026'da (iş 99) gerçekten teslim edilen YANLIŞ dosyadır."""
import os, sys, tempfile
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); B0 = Path(__file__).resolve().parent; sys.path.insert(0, str(B0 / "../../bilgin-ekip/program"))
from bilgin_ekip.uzman import excel as X
import openpyxl, time
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:1200])
if not X.soffice()[0]: print("LibreOffice yok, atlandı"); sys.exit(0)
t = time.time(); r = X.denetle(B0 / "fikstur_un.xlsx"); d("gerçek yanlış dosya yakalandı (%.1f sn)" % (time.time() - t), not r[0] and "yanlış devrediyor" in r[1][0] and "Un Takibi!E" in r[1][0], r); print("   ", r[1][:1])
r = X.denetle(B0 / "fikstur_un58.xlsx"); d("gerçek dosya (iş 58): kalan devretmiyor", not r[0] and "devretmiyor" in r[1][0], r)
def yap(ad, f, bas="Kalan Un (kg)", ek=None, n=20, ilk="Tarih"):
    w = openpyxl.Workbook(); s = w.active; s.title = "Un"; s["A1"] = "Başlangıç"; s["B1"] = 100; [s.cell(3, i + 1, v) for i, v in enumerate((ilk, "Gelen", "Kullanılan", bas))]
    for q in range(4, 4 + n): s.cell(q, 1, "g%d" % q); s.cell(q, 4, f(q))
    w.save(T / ad); return X.denetle(T / ad)
r = yap("dogru.xlsx", lambda q: '=IF(AND(B%d="",C%d=""),"",$B$1+SUM(B$4:B%d)-SUM(C$4:C%d))' % (q, q, q, q)); d("doğru toplamlı devir geçer ve söylenir", r[0] and any("doğru devrediyor" in x for x in r[2]), r)
r = yap("onceki.xlsx", lambda q: "=$B$1+B4-C4" if q == 4 else "=D%d+B%d-C%d" % (q - 1, q, q)); d("önceki satıra ekleyen devir geçer", r[0] and any("doğru devrediyor" in x for x in r[2]), r)
r = yap("cuval.xlsx", lambda q: "=$B$1+SUM(B$4:B%d)*50-SUM(C$4:C%d)" % (q, q)); d("çuval × 50 gibi katsayı yanlış alarm vermez", r[0], r)
r = yap("siparis.xlsx", lambda q: "=B%d-C%d" % (q, q), "Kalan", ilk="Ürün"); d("satırı kendi başına hesaplanan sütuna karışılmaz", r[0] and not any("devrediyor" in x for x in r[2]), r)
r = yap("etopla.xlsx", lambda q: "=SUMIFS(B$4:B%d,A$4:A%d,A%d)-SUMIFS(C$4:C%d,A$4:A%d,A%d)" % ((q,) * 6)); d("ürüne göre ayrılan toplam: karışılmaz", r[0], r)
r = yap("kisa.xlsx", lambda q: "=SUM(D$3:D%d)+B%d-C%d" % (q - 1, q, q), n=3); d("çok kısa tablo: karışılmaz", r[0], r)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

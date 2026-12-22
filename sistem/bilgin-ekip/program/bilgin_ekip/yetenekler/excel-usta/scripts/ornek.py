"""Denenmiş örnek: Ayarlar + Veri (Excel Tablosu) + Pano (formül, grafik). Uyarlayarak kullanın.   python ornek.py cikti.xlsx"""
import datetime
import sys

import xlsxwriter

VERI = [("2026-01-05", "Un", "Gider", 12500), ("2026-01-09", "Ekmek satışı", "Gelir", 48250.5), ("2026-02-03", "Maya", "Gider", 1840),
        ("2026-02-14", "Ekmek satışı", "Gelir", 51320), ("2026-03-02", "Elektrik", "Gider", 9600), ("2026-03-20", "Ekmek satışı", "Gelir", 55010.75)]
yol = sys.argv[1] if len(sys.argv) > 1 else "ornek.xlsx"
wb = xlsxwriter.Workbook(yol)
b = lambda **k: wb.add_format(dict({"font_name": "Calibri", "font_size": 11, "valign": "vcenter"}, **k))      # noqa: E731
baslik, para, tarih, giris = b(bold=True, font_size=16, font_color="#1F3A5F"), b(num_format='#,##0.00 "₺"'), b(num_format="dd.mm.yyyy"), b(bg_color="#FFF6D6", num_format="0%", border=1, border_color="#D9D9D9")
kafa, kalin, ay = b(bold=True, font_color="#FFFFFF", bg_color="#1F3A5F"), b(bold=True, num_format='#,##0.00 "₺"', top=1), b(num_format="mmmm yyyy", align="left")
pano, veri, ayar = (wb.add_worksheet(a) for a in ("Pano", "Veri", "Ayarlar"))
# Ayarlar: sabitler yalnız burada
ayar.write("A1", "Ayarlar", baslik)
ayar.write("A3", "KDV oranı")
ayar.write("B3", 0.20, giris)
ayar.set_column("A:A", 24)
wb.define_name("KDV", "=Ayarlar!$B$3")
# Veri: Excel Tablosu — satır eklendikçe formüller büyür
n = len(VERI)
veri.add_table(0, 0, n, 4, {"name": "Hareket", "style": "Table Style Light 9", "columns": [
    {"header": "Tarih", "format": tarih}, {"header": "Açıklama"}, {"header": "Tür"}, {"header": "Tutar", "format": para},
    {"header": "KDV'siz", "format": para, "formula": "=Hareket[[#This Row],[Tutar]]/(1+KDV)"}]})
for i, (t, a, u, m) in enumerate(VERI, 1):
    veri.write_datetime(i, 0, datetime.datetime.fromisoformat(t), tarih)
    veri.write_row(i, 1, (a, u))
    veri.write_number(i, 3, m, para)
veri.data_validation(1, 2, 5000, 2, {"validate": "list", "source": ["Gelir", "Gider"], "error_title": "Tür", "error_message": "Gelir ya da Gider seçin."})
veri.set_column("A:A", 12)
veri.set_column("B:B", 28)
veri.set_column("C:C", 10)
veri.set_column("D:E", 16)
veri.freeze_panes(1, 0)
# Pano: yalnız formül
pano.hide_gridlines(2)
pano.write("A1", "Aylık durum", baslik)
pano.write_row("A3", ("Ay", "Gelir", "Gider", "Kalan"), kafa)
for i in range(12):
    s = i + 4
    pano.write_datetime(s - 1, 0, datetime.datetime(2026, i + 1, 1), ay)
    for k, u in ((1, "Gelir"), (2, "Gider")):
        pano.write_formula(s - 1, k, '=SUMIFS(Hareket[Tutar],Hareket[Tür],"%s",Hareket[Tarih],">="&$A%d,Hareket[Tarih],"<"&EDATE($A%d,1))' % (u, s, s), para)
    pano.write_formula(s - 1, 3, "=B%d-C%d" % (s, s), para)
pano.write("A16", "Toplam", b(bold=True, top=1))
for k, h in enumerate("BCD", 1):
    pano.write_formula(15, k, "=SUM(%s4:%s15)" % (h, h), kalin)
pano.conditional_format("D4:D16", {"type": "cell", "criteria": "<", "value": 0, "format": wb.add_format({"font_color": "#B42318"})})
pano.set_column("A:A", 18)
pano.set_column("B:D", 16)
g = wb.add_chart({"type": "column"})
for k, r in ((1, "#1F3A5F"), (2, "#C08A3E")):
    g.add_series({"name": ["Pano", 2, k], "categories": ["Pano", 3, 0, 14, 0], "values": ["Pano", 3, k, 14, k], "fill": {"color": r}, "gap": 80})
g.set_legend({"position": "top"})
g.set_y_axis({"num_format": "#,##0", "major_gridlines": {"visible": True, "line": {"color": "#E3E6EA"}}, "line": {"none": True}})
g.set_x_axis({"num_format": "mmm"})
g.set_size({"width": 640, "height": 300})
pano.insert_chart("F3", g)
for w in (pano, veri):
    w.set_paper(9)
    w.set_landscape()
    w.fit_to_pages(1, 0)
wb.close()
print("yazıldı:", yol)

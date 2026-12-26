"""Denenmiş örnek: düğmeli Excel programı (giriş ekranı, kaydet, sil → Silinen, SelfTest).   python ornek_program.py cikti.xlsm"""
import os
import sys
import tempfile

import xlsxwriter
from bilgin_ekip.uzman import excel

KOD = '''Option Explicit

Private Function Kayit() As Worksheet
    Set Kayit = ThisWorkbook.Worksheets("Kayıt")
End Function

Private Function SonSatir(ws As Worksheet) As Long
    SonSatir = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
End Function

' Girilenler uygun mu? Uygunsa boş metin, değilse kullanıcıya gösterilecek cümle döner.
Public Function Denetle(ByVal tarih As Variant, ByVal musteri As Variant, ByVal tutar As Variant) As String
    If Not IsDate(tarih) Then Denetle = "Tarih yanlış. Örnek: 22.12.2026": Exit Function
    If Len(Trim(CStr(musteri))) = 0 Then Denetle = "Müşteri adı boş.": Exit Function
    If Not IsNumeric(tutar) Or IsEmpty(tutar) Then Denetle = "Tutar sayı olmalı.": Exit Function
    If CDbl(tutar) <= 0 Then Denetle = "Tutar sıfırdan büyük olmalı.": Exit Function
    Denetle = ""
End Function

Public Function Ekle(ByVal tarih As Date, ByVal musteri As String, ByVal tutar As Double) As Long
    Dim ws As Worksheet, s As Long
    Set ws = Kayit()
    s = SonSatir(ws) + 1
    ws.Cells(s, 1).Value = tarih
    ws.Cells(s, 2).Value = Trim(musteri)
    ws.Cells(s, 3).Value = tutar
    Ekle = s
End Function

Public Sub Kaydet()
    Dim g As Worksheet, h As String
    Set g = ThisWorkbook.Worksheets("Giriş")
    h = Denetle(g.Range("C4").Value, g.Range("C5").Value, g.Range("C6").Value)
    If h <> "" Then MsgBox h, vbExclamation, "Kaydedilmedi": Exit Sub
    Ekle CDate(g.Range("C4").Value), CStr(g.Range("C5").Value), CDbl(g.Range("C6").Value)
    g.Range("C5:C6").ClearContents
    MsgBox "Kaydedildi.", vbInformation
End Sub

Public Function Tasi(ByVal satir As Long) As Boolean
    Dim ws As Worksheet, c As Worksheet, h As Long, i As Long
    Set ws = Kayit()
    If satir < 2 Or satir > SonSatir(ws) Then Tasi = False: Exit Function
    Set c = ThisWorkbook.Worksheets("Silinen")
    h = SonSatir(c) + 1
    For i = 1 To 3
        c.Cells(h, i).Value = ws.Cells(satir, i).Value
    Next i
    ws.Rows(satir).Delete
    Tasi = True
End Function

Public Sub SonKaydiSil()
    Dim s As Long
    s = SonSatir(Kayit())
    If s < 2 Then MsgBox "Kayıt yok.": Exit Sub
    If MsgBox(Kayit().Cells(s, 2).Value & " kaydı silinsin mi? (Silinen sayfasına taşınır)", vbYesNo + vbQuestion) = vbYes Then Tasi s
End Sub

' Denetçi bunu çalıştırır: ekrana kutu çıkarmaz, deneme satırlarını geri alır.
Public Function SelfTest() As Boolean
    Dim ws As Worksheet, once As Long, s As Long, sil As Worksheet, sonSil As Long
    Set ws = Kayit(): Set sil = ThisWorkbook.Worksheets("Silinen")
    once = SonSatir(ws): sonSil = SonSatir(sil)
    SelfTest = False
    If Denetle("abc", "Ali", 5) = "" Then Exit Function
    If Denetle(Date, " ", 5) = "" Then Exit Function
    If Denetle(Date, "Ali", 0) = "" Then Exit Function
    If Denetle(Date, "Ali", 12.5) <> "" Then Exit Function
    s = Ekle(Date, "  DENEME  ", 12.5)
    If s <> once + 1 Then Exit Function
    If ws.Cells(s, 2).Value <> "DENEME" Or ws.Cells(s, 3).Value <> 12.5 Then Exit Function
    If Not Tasi(s) Then Exit Function
    If SonSatir(ws) <> once Or sil.Cells(sonSil + 1, 2).Value <> "DENEME" Then Exit Function
    sil.Rows(sonSil + 1).Delete
    SelfTest = True
End Function
'''
yol = sys.argv[1] if len(sys.argv) > 1 else "program.xlsm"
with tempfile.TemporaryDirectory() as g:
    taban = os.path.join(g, "taban.xlsx")
    wb = xlsxwriter.Workbook(taban)
    bas, kafa = wb.add_format({"bold": True, "font_size": 16, "font_color": "#1F3A5F"}), wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#1F3A5F"})
    tar, par = wb.add_format({"num_format": "dd.mm.yyyy"}), wb.add_format({"num_format": '#,##0.00 "₺"'})
    ortak = {"bg_color": "#FFF6D6", "border": 1, "border_color": "#C9C9C9", "font_size": 13}
    w = wb.add_worksheet("Giriş")
    w.hide_gridlines(2)
    w.write("B2", "Yeni kayıt", bas)
    for s, (e, f) in enumerate((("Tarih", "dd.mm.yyyy"), ("Müşteri", "@"), ("Tutar", '#,##0.00 "₺"')), 4):
        w.write(s - 1, 1, e)
        w.write_blank(s - 1, 2, None, wb.add_format(dict(ortak, num_format=f)))
        w.set_row(s - 1, 24)
    w.write_formula("C4", "=TODAY()", wb.add_format(dict(ortak, num_format="dd.mm.yyyy")))
    w.write("B12", "Kayıt sayısı")
    w.write_formula("C12", "=COUNTA('Kayıt'!B2:B100000)")
    w.write("B13", "Toplam")
    w.write_formula("C13", "=SUM('Kayıt'!C2:C100000)", par)
    w.insert_button("B8", {"macro": "Kaydet", "caption": "Kaydet", "width": 130, "height": 36})
    w.insert_button("C8", {"macro": "SonKaydiSil", "caption": "Son kaydı sil", "width": 130, "height": 36, "x_offset": 40})
    w.set_column("B:B", 16)
    w.set_column("C:C", 30)
    for ad in ("Kayıt", "Silinen"):
        k = wb.add_worksheet(ad)
        k.write_row(0, 0, ("Tarih", "Müşteri", "Tutar"), kafa)
        k.set_column("A:A", 13, tar)
        k.set_column("B:B", 30)
        k.set_column("C:C", 16, par)
        k.freeze_panes(1, 0)
    wb.close()
    excel.makro_ekle(taban, {"Program": KOD}, yol)
print("yazıldı:", yol)

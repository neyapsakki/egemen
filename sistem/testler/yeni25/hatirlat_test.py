# -*- coding: utf-8 -*-
"""hatirlat_test.py — jarvis.niyet() hatırlatma zaman/metin doğrulaması (pytest)."""
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
import depo.jarvis as J

SIMDI = datetime(2026, 12, 24, 21, 20)  # 24.12.2026 Perşembe 21:20


def test_m1_sabah_cluster():
    r = J.niyet("Sabah saat 6.30, 7 gibi, hatta 8'e, 8'e, tam 8'e bana hatırlat. Claude'u sıfırlamayı hatırlat.", SIMDI)
    assert r["tur"] == "hatirlat"
    assert r["zaman"] == "2026-12-25 08:00", r["zaman"]
    assert r["metin"] == "Claude'u sıfırlamayı", r["metin"]


def test_m2_yok_cluster():
    r = J.niyet("yarın 9'da, yok 10'da toplantıyı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 10:00", r["zaman"]
    assert r["metin"] == "Toplantıyı", r["metin"]


def test_m3_dur_cluster():
    r = J.niyet("akşam 7'de, dur, 7 buçukta ekmekleri sormayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 19:30", r["zaman"]
    assert r["metin"] == "Ekmekleri sormayı", r["metin"]


def test_m4_daha_dogrusu():
    r = J.niyet("saat 5'e doğru, daha doğrusu 5 buçuğa Ahmet'i aramayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 05:30", r["zaman"]
    assert r["metin"] == "Ahmet'i aramayı", r["metin"]


def test_m5_iki_ayri_saat():
    r = J.niyet("7'de kalkıp 8'de fırını açmayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 07:00", r["zaman"]
    assert r["metin"] == "Kalkıp 8'de fırını açmayı", r["metin"]


def test_m6_cuma_gunu():
    r = J.niyet("cuma günü 14:00'te muhasebeciyi aramayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 14:00", r["zaman"]
    assert r["metin"] == "Muhasebeciyi aramayı", r["metin"]


def test_m7_ayin_14u():
    r = J.niyet("14'ünde saat 9'da faturayı hatırlat", SIMDI)
    assert r["zaman"] == "2027-01-14 09:00", r["zaman"]
    assert r["metin"] == "Faturayı", r["metin"]


def test_m8_ocak_3u():
    r = J.niyet("Ocak'ın 3'ünde 10'da vergiyi hatırlat", SIMDI)
    assert r["zaman"] == "2027-01-03 10:00", r["zaman"]
    assert r["metin"] == "Vergiyi", r["metin"]


def test_m9_3_kasa():
    r = J.niyet("yarın 8'de 3 kasa ekmek ayırmayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 08:00", r["zaman"]
    assert r["metin"] == "3 kasa ekmek ayırmayı", r["metin"]


def test_m10_her_gun():
    r = J.niyet("her gün saat 8'de ilacı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 08:00", r["zaman"]
    assert r["tekrar"] == "0,1,2,3,4,5,6", r["tekrar"]
    assert r["metin"] == "İlacı", r["metin"]


def test_m11_dakika_sonra():
    r = J.niyet("20 dakika sonra çayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-24 21:40", r["zaman"]
    assert r["metin"] == "Çayı", r["metin"]

def test_e1_yarin_sabah():
    r = J.niyet("yarın sabah 9'da toplantıyı hatırlat", SIMDI)
    assert r["tur"] == "hatirlat"
    assert r["zaman"] == "2026-12-25 09:00", r["zaman"]
    assert r["metin"] == "Toplantıyı", r["metin"]


def test_e2_yarin_aksam():
    r = J.niyet("yarın akşam 8'de filmi izlemeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 20:00", r["zaman"]
    assert r["metin"] == "Filmi izlemeyi", r["metin"]


def test_e3_cumartesi():
    r = J.niyet("cumartesi 11'de dişçi randevusunu hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-26 11:00", r["zaman"]
    assert r["metin"] == "Dişçi randevusunu", r["metin"]


def test_e4_pazartesi_sabah():
    r = J.niyet("pazartesi sabah 8'de kira ödemeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-28 08:00", r["zaman"]
    assert r["metin"] == "Kira ödemeyi", r["metin"]


def test_e5_30_dakika():
    r = J.niyet("30 dakika sonra suyu içmeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-24 21:50", r["zaman"]
    assert r["metin"] == "Suyu içmeyi", r["metin"]


def test_e6_bir_saat_sonra():
    r = J.niyet("bir saat sonra oğlunu almaya gitmeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-24 22:20", r["zaman"]
    assert r["metin"] == "Oğlunu almaya gitmeyi", r["metin"]


def test_e7_nokta_saat():
    r = J.niyet("yarın 12.30'da doktor randevusunu hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 12:30", r["zaman"]
    assert r["metin"] == "Doktor randevusunu", r["metin"]


def test_e8_iki_nokta_saat():
    r = J.niyet("yarın 15:45'te paylaşımı yapmayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 15:45", r["zaman"]
    assert r["metin"] == "Paylaşımı yapmayı", r["metin"]


def test_e9_bucuga_cekim_eki():
    r = J.niyet("yarın 6 buçuğa kahvaltıyı hazırlamayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 06:30", r["zaman"]
    assert r["metin"] == "Kahvaltıyı hazırlamayı", r["metin"]


def test_e10_ogleden_sonra():
    r = J.niyet("yarın öğleden sonra 3'te kuşağı çıkarmayı hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-25 15:00", r["zaman"]
    assert r["metin"] == "Kuşağı çıkarmayı", r["metin"]


def test_e11_subatin_14u():
    r = J.niyet("şubat'ın 14'ünde 10'da bayramlaşmayı hatırlat", SIMDI)
    assert r["zaman"] == "2027-02-14 10:00", r["zaman"]
    assert r["metin"] == "Bayramlaşmayı", r["metin"]


def test_e12_1_ocakta():
    r = J.niyet("1 ocakta 9'da yeni yılı kutlamayı hatırlat", SIMDI)
    assert r["zaman"] == "2027-01-01 09:00", r["zaman"]
    assert r["metin"] == "Yeni yılı kutlamayı", r["metin"]


def test_e13_ayin_28i():
    r = J.niyet("ayın 28'inde 16'da fatura ödemeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-28 16:00", r["zaman"]
    assert r["metin"] == "Fatura ödemeyi", r["metin"]


def test_e14_bugun_gece():
    r = J.niyet("bugün 22'de kayıtları yedeklemeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-24 22:00", r["zaman"]
    assert r["metin"] == "Kayıtları yedeklemeyi", r["metin"]


def test_e15_her_aksam_tekrar():
    r = J.niyet("her akşam 10'da ilacı içmeyi hatırlat", SIMDI)
    assert r["zaman"] == "2026-12-24 22:00", r["zaman"]
    assert r["tekrar"] == "0,1,2,3,4,5,6", r["tekrar"]
    assert r["metin"] == "İlacı içmeyi", r["metin"]


if __name__ == "__main__":
    for ad, f in sorted(globals().items()):
        if ad.startswith("test_"):
            f()
    print("HATASIZ")

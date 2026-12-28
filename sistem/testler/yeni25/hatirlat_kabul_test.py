"""Hatırlatma kabul denemesi (iş 218)."""
import os, sys
from datetime import datetime

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import depo.jarvis as J

SIMDI = datetime(2026, 12, 24, 21, 20)      # Perşembe 21:20
HEPSI = [
    ("yarın 10 gibi 20 ekmek siparişini hatırlat", "2026-12-25 10:00", "20 ekmek siparişini"),
    ("pazar günü 12 gibi mangalı hatırlat", "2026-12-27 12:00", "Mangalı"),
    ("akşam 6 değil 7'de markete gitmeyi hatırlat", "2026-12-25 19:00", "Markete gitmeyi"),
    ("haftaya salı 8'de 14 numaralı dükkanı hatırlat", "2026-12-29 08:00", "14 numaralı dükkanı"),
    ("yarın 8'de 3 kasa ekmek ayırmayı hatırlat", "2026-12-25 08:00", "3 kasa ekmek ayırmayı"),
    ("yarın 7 buçukta 5 kişiyle toplantıyı hatırlat", "2026-12-25 07:30", "5 kişiyle toplantıyı"),
    ("Sabah saat 6.30, 7 gibi, hatta 8'e, 8'e, tam 8'e bana hatırlat. Claude'u sıfırlamayı hatırlat.", "2026-12-25 08:00", "Claude'u sıfırlamayı"),
    ("yarın 9'da, yok 10'da toplantıyı hatırlat", "2026-12-25 10:00", "Toplantıyı"),
    ("7'de kalkıp 8'de fırını açmayı hatırlat", "2026-12-25 07:00", "Kalkıp 8'de fırını açmayı"),
    ("yarın sabah 9 gibi babamı aramayı hatırlat", "2026-12-25 09:00", "Babamı aramayı"),
    ("yarın annem gibi tatlı yapmayı 5'te hatırlat", None, "Annem gibi tatlı yapmayı"),
]


@pytest.mark.parametrize("soz,zaman,metin", HEPSI, ids=[x[0][:38] for x in HEPSI])
def test_hatirlat(soz, zaman, metin):
    r = J.niyet(soz, SIMDI)
    assert r["tur"] == "hatirlat"
    assert zaman is None or r["zaman"] == zaman
    assert r["metin"] == metin

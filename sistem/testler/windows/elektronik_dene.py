"""Elektronik alanı Windows'un tar.exe'si OLMADAN kurulup denenir (Asıl Windows 10: tar.exe LZMA açamıyor)."""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from bilgin_ekip.uzman import studyo as S
eski = S.kos
def kos(a, *x, **y):
    assert "tar.exe" not in str(a[0]), "tar.exe hâlâ kullanılıyor"
    return eski(a, *x, **y)
S.kos = kos
S.kur("elektronik", lambda m: print("SNC", m, flush=True)); print("SNC hazır:", S.hazir("elektronik"), S.ngspice()); sys.exit(0 if S.hazir("elektronik") else 1)

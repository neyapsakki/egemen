"""Depo 2.6.16 — üst üste gelen Ekip sürümleri Depo'yu bekletmez."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from depo import guncelle as G, dugme, ekip as EP
dugme.acik = lambda a: True; EP.guncelleme_durumu = lambda: {"var": True, "cevrimici": True, "destek": True}; G.durum = lambda: {"suruyor": False}; Y = []
G._deneme_hakki = lambda *a, **k: True; G._kaydet = lambda t, s, z: None; G.ekip_basla = lambda s, k: Y.append("ekip"); G.basla = lambda s, k: Y.append("depo")
E_, D_ = {"yeni": "2"}, {"yeni": "3"}; G.ekip_bak = lambda *a: dict(E_, hata=""); G.bak = lambda *a: dict(D_); h = 0
SAY = []; G._liste = lambda: (SAY.append(1), ("a" * 40, {}))[1]
def d(ad, k):
    global h; h += not k; print("✔" if k else "✘", ad, Y)
for _ in range(4): G.oto_tur()
d("aynı turda GitHub'a bir kez sorulur", len(SAY) == 1); d("sırayla: ekip, depo, ekip, depo", Y == ["ekip", "depo", "ekip", "depo"]); Y.clear(); D_["yeni"] = ""; [G.oto_tur() for _ in range(3)]; d("Depo'da yenilik yoksa Ekip beklemez", Y == ["ekip"] * 3); Y.clear(); D_["yeni"] = "3"; import time; G.SON_KULLANIM[0] = time.time(); G._SON_TUR[0] = ""; [G.oto_tur() for _ in range(2)]; d("telefon kullanılırken Depo kapatılmaz", Y == ["ekip"] * 2)
print("SONUÇ", "HATASIZ" if not h else "HATA"); sys.exit(bool(h))

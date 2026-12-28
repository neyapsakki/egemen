"""2.6.3 — günde birkaç saat, N günde bir, son günü olan hatırlatmalar."""
import os, sys
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import depo.anla as A, depo.bildirim as B
S = datetime(2026, 12, 25, 7, 10); h = 0
def k(ad, ok, *e):
    global h
    print("✔" if ok else "✘", ad, *(() if ok else e)); h += not ok
def zincir(tk, z, n):
    l = []
    while z and len(l) < n: l.append(z[5:]); z = B.sonraki(z, tk, datetime.strptime(z, "%Y-%m-%d %H:%M"))
    return l + ([None] if not z else [])
def c(**j): return A.coz(dict({"ne_zaman": "2026-12-25 08:00", "tekrar": "yok", "metin": "ilacı"}, **j), S)
n, _ = c(tekrar="her_gun", saatler=["20:00", "08:00"]); k("sabah akşam her gün", zincir(n["tekrar"], n["zaman"], 3) == ["12-25 08:00", "12-25 20:00", "12-26 08:00"], n); print("  ", A.tarif(n, S))
n, _ = c(saatler=["08:00", "10:00", "12:00"], ne_zaman="2026-12-26 08:00"); k("yalnız yarın üç saat", zincir(n["tekrar"], n["zaman"], 9) == ["12-26 08:00", "12-26 10:00", "12-26 12:00", None], n); print("  ", A.tarif(n, S))
n, _ = c(tekrar="gun_araligi", gun_araligi=2); k("iki günde bir", zincir(n["tekrar"], n["zaman"], 3) == ["12-25 08:00", "12-27 08:00", "12-29 08:00"], n); print("  ", A.tarif(n, S))
n, _ = c(tekrar="gun_araligi", gun_araligi=14, ne_zaman="2026-12-28 09:00"); k("iki haftada bir", zincir(n["tekrar"], n["zaman"], 2) == ["12-28 09:00", "01-11 09:00"], n); print("  ", A.tarif(n, S))
n, _ = c(tekrar="her_gun", son_gun="2026-12-27"); k("üç gün boyunca", zincir(n["tekrar"], n["zaman"], 9) == ["12-25 08:00", "12-26 08:00", "12-27 08:00", None], n); print("  ", A.tarif(n, S))
n, _ = c(tekrar="gunler", gunler=[0, 1, 2, 3, 4, 6], saatler=["08:00", "20:00"]); k("cumartesi hariç", zincir(n["tekrar"], n["zaman"], 3)[2] == "12-27 08:00", n); print("  ", A.tarif(n, S))
n, _ = c(tekrar="aralik", aralik_dk=10, kac_kez=3, bas="09:00", ne_zaman="2026-12-25 09:00"); k("10 dk arayla 3 kere", zincir(n["tekrar"], n["zaman"], 9) == ["12-25 09:00", "12-25 09:10", "12-25 09:20", None], n); print("  ", A.tarif(n, S))
k("saat yoksa sorar", c(tekrar="gun_araligi", gun_araligi=2, ne_zaman="")[0] is None)
k("geçmiş saatler sorar", c(saatler=["05:00", "06:00"])[0] is None)
for z, b in (("cumartesi hariç her gün 8'de ilacı hatırlat", [0,1,2,3,4,6]), ("cumartesi ve pazar hariç 8'de hatırlat", [0,1,2,3,4]), ("pazar günleri dışında her gün 8'de", [0,1,2,3,4,5]), ("her gün 8'de", None)):
    r = A.haric_duzelt({"tekrar": "her_gun"}, z).get("gunler"); k(z, r == b, r)
k("sondaki «hatırlat» atılır", c(metin="sütçüyü hatırlat")[0]["metin"] == "Sütçüyü")
for x in ("sa:25:00", "sa:08:00*2", "sa:08:00@2026-13-01", "sa:08:00@2026-12-30>2026-12-01", "sa:"):
    try: B.tekrar_duzelt(x); k("bozuk " + x, False)
    except B.Hata: k("bozuk " + x, True)
print("HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)

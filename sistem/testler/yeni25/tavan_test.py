"""2.9.24 — süre tavanını program tutar; tırnak içindeki örnek söz uzmanlık seçtirmez."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"))
from bilgin_ekip import beceri as B, motor as M
h = 0
def k(ad, ok, *e):
    global h
    print("✔" if ok else "✘", ad, *(() if ok else e)); h += not ok
for s, b in (("En çok 10 dakika uğraş; geçince dur", 600), ("en çok 5 dk harca", 300), ("en çok 1 dakika uğraş", 120), ("Filmde en çok 10 dakika olsun", None), ("ekmek en çok 40 dakika pişer", None), ("", None)):
    k("tavan: " + s, M.sure_tavani(s) == b, M.sure_tavani(s))
uzun = "Telefona söylediğim sözü anlayan küçük bir Python işlevi yaz. " * 6
k("not işine işletme hesabı gelmez", "isletme-hesabi" not in B.sec(B.ornek_disi(uzun + "Mesela «deftere geç kasada 1200 eksik var» diyorum.")))
k("gerçek kasa işine gelir", "isletme-hesabi" in B.sec(B.ornek_disi(uzun + "Kasada gün sonu farkını hesapla.")))
k("kısa istekte tırnak korunur", "isletme-hesabi" in B.sec(B.ornek_disi("Şunu yap: «veresiye ve stok programı»")))
print("HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)

import os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import medya, araclar as A, ayar
ayar.klasorleri_hazirla()
b = A.Baglam("u1", K / "isler" / "u1", olay=lambda m, t="adim": print("  " + m[:120]) or False)
video = b.calisma / "uzun.mp3"; video.write_bytes(b"x")
# 2 saatlik sahte döküm: her 10 sn'de bir cümle, 30. dakikada önemli karar
yazi = [(t, t + 9, ("Karar: un fiyatı 950 lira oldu." if t == 1800 else "Sıradan konuşma %d, ekmek ve hamur hakkında uzunca bir cümle daha." % t)) for t in range(0, 7200, 10)]
medya.sure_sn = lambda p: 7200.0
medya.dokum_al = lambda p, b=None: (yazi, False)
medya.goz_var = lambda: False
cagri = []
class M:
    def sohbet(self, m, **k):
        icerik = m[0]["content"]; cagri.append(icerik)
        class C: pass
        c = C(); c.icerik = ("PARÇA: 950 lira kararı" if "950 lira" in icerik and "bölümü" in icerik else
                             ("SON ÖZET, parçalar: %d, 950 var: %s" % (icerik.count("## "), "950" in icerik)) if "PARÇA PARÇA" in icerik else "parça")
        return c
r = medya.video_ozetle(b, M(), str(video))
print(r[:300])
parca = [c for c in cagri if "bölümü" in c]
son = cagri[-1]
ok1 = len(parca) >= 2 and all(len(c) < 45000 for c in parca)
ok2 = "PARÇA PARÇA" in son and "950" in son and len(son) < 45000
ok3 = (b.calisma / "uzun-parca-ozetleri.md").exists()
print("parça sayısı", len(parca), "en uzun istem", max(len(c) for c in cagri))
print("SONUÇ:", "HATASIZ" if ok1 and ok2 and ok3 else ("HATA", ok1, ok2, ok3))

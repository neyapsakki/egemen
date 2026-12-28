import os, sys, tempfile
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import mcp_kopru, araclar as A, ajan
k = mcp_kopru.Kopru({"ornek": {"etkin": True, "komut": [sys.executable, "/home/claude/testler/mcp/ornek_sunucu.py"], "uzmanlar": ["kod"], "onay": []}})
k.baslat()
etkin = k.tanimlar("kod", "konu3 hakkında", en_cok=4)
gizli = [x for x in k.tanimlar("kod", en_cok=10000) if x["ad"] not in {t["ad"] for t in etkin}]
etkin.append(ajan.arac_ara_tanimi(etkin, gizli))
hata = []
def ok(c, ad, e=""): print(("✔ " if c else "✘ ") + ad, "" if c else e); c or hata.append(ad)
ok(len(etkin) == 5 and "ornek__topla" not in [x["ad"] for x in etkin], "başta 4 araç + arac_ara, topla gizli", [x["ad"] for x in etkin])
r = A.cagir(None, etkin[-1], {"ne": "iki sayıyı toplamak istiyorum"})
ok("ornek__topla" in r and "ornek__topla" in [x["ad"] for x in etkin] and etkin[-1]["ad"] == "arac_ara", "arac_ara topla'yı ekledi", r)
t = {x["ad"]: x for x in etkin}
ok(A.cagir(None, t["ornek__topla"], {"a": 20, "b": 22}) == "42", "eklenen araç çalışır")
r = A.cagir(None, etkin[-1], {"ne": "zzzz qqq"})
ok("bulunamadı" in r, "uygunsuz arama: bulunamadı + liste", r)
k.kapat()
print("SONUÇ:", "HATASIZ" if not hata else hata)

"""Depo 2.5.9: «Teftiş açık mı» sorusu, uzun nabız yazısının bozulmaması. Önce: arac/sunucu.sh basla [pg]"""
import json, os, sys, tempfile
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="teftis_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK); os.environ["no_proxy"] = "127.0.0.1,localhost"
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); sys.path.insert(0, os.path.join(B, "../.."))
import httpx
from bilgin_ekip import depo as DP
from depo import jarvis as J
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}}))
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
def sor(m): return json.dumps(c.post("/api/jarvis/sor", json={"metin": m, "oturum": "t1"}, headers=X).json(), ensure_ascii=False)
for m in ("teftiş açık mı", "Teftiş açık mı?", "egemen teftiş ne durumda", "teftis calisiyor mu"): d("anlar: " + m, (J.niyet(m) or {}).get("tur") == "teftis", J.niyet(m))
for m in ("yarın teftiş var hatırlat", "teftiş için bir liste hazırla", "teftiş raporunu excel yap"): d("karıştırmaz: " + m, (J.niyet(m) or {}).get("tur") != "teftis", J.niyet(m))
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:25", "ip": "192.168.1.65"})
dp.nabiz({"teftis": {"acik": True, "zaman": "00:25:01", "cozulen": 2}, "uzun": "x" * 9000}); r = sor("teftiş açık mı")
d("açık + çözülen sayısı; 9.000 harflik nabız bozulmaz", "Teftiş açık" in r and "2 takılmayı" in r and "00:25:01" in r, r)
dp.nabiz({"teftis": {"acik": True, "zaman": "00:25:03"}, "cok": "x" * 40000}); d("çok uzun parça atılır, gerisi okunur", "takılan bir şey yok" in sor("teftiş açık mı"))
dp.nabiz({"teftis": {"acik": False}}); d("kapalıysa kapalı der", "Teftiş kapalı" in sor("teftiş açık mı"))
i = c.get("/api/ekip/durum").json()["isciler"]; d("sayfaya da gider", any("teftis" in x["bilgi"] for x in i))
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))

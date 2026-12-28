"""Görünmez harfli sonuç Depo'yu düşürmez, bitmiş iş baştan koşmaz (24.12.2026, iş 82). Önce arac/sunucu.sh basla [pg]."""
import json, os, sys, tempfile
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="nul_")); os.environ.update(BILGIN_EKIP_KOK=str(KOK), no_proxy="127.0.0.1,localhost"); B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program"))
import httpx
from bilgin_ekip import depo as DP, isci as I
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}})); c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:07", "ip": "192.168.1.63"}); dp.nabiz({"surum": "2.5.7", "bilgi": {}})
K = "çıktı \x00\x01 1a6d\x1b[31m ğüş\nikinci satır\tsekme \ud83d yarım"
d("not NUL harfiyle kaydedilir (eski ekip / kopyala yapıştır)", c.post("/api/ekip/isler", json={"metin": "iş \x00 bir", "tur": "otomatik"}, headers=X).status_code == 200)
i = dp.al(); i = i.get("is") or i; d("temizlik", DP.temiz_yazi({"a": [K]})["a"][0] == "çıktı  1a6d[31m ğüş\nikinci satır\tsekme  yarım", DP.temiz_yazi(K).encode("unicode_escape")); is_ = I.Isci.__new__(I.Isci); is_.depo = dp
is_._sonuc_gonder(i["id"], {"durum": "teslim", "sonuc": K, "dogrulama": K, "dogrulama_gecti": False, "motor": {"kanit": K}}); x = c.get("/api/ekip/is/%d" % i["id"]).json()["is"]; d("sonuç yerine ulaştı", x["durum"] == "teslim" and "ikinci satır" in x["sonuc"], x["durum"]); d("iş yeniden verilmez", not ((dp.al() or {}).get("is")))
c.post("/api/ekip/isler", json={"metin": "ikinci iş", "tur": "otomatik"}, headers=X); i = dp.al(); i = i.get("is") or i; asil = dp.bitir; say = []
def sahte(*a, **k):
    say.append(a)
    if a[6] is not None: h = DP.DepoHata("Depo hatası (500)."); h.durum, h.ag = 500, False; raise h
    return asil(*a, **k)
dp.bitir = sahte; is_._sonuc_gonder(i["id"], {"durum": "teslim", "sonuc": "tamam", "dogrulama": "x", "dogrulama_gecti": False, "motor": {"a": 1}}); x = c.get("/api/ekip/is/%d" % i["id"]).json()["is"]; d("ayrıntı reddedilirse kısa hâli gider, iş biter", len(say) == 2 and x["durum"] == "teslim" and x["sonuc"].startswith("tamam"), (len(say), x["durum"]))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

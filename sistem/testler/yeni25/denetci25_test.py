"""2.9.3: çok maddeli denetim parçalı; cevapsız madde «hayır» değildir; girişsiz dış akıl çağrılmaz; sınıfı çalıştırmayan deneme geçmez."""
import json, os, re, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, denetci as D, dis_akil as A
from bilgin_ekip.uzman import studyo as S
ayar.klasorleri_hazirla(); hata = 0; D._ek_kurulu = lambda: False
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
MD = [{"no": "M%d" % i, "metin": "Düğme %d çalışır" % i} for i in range(1, 13)]
class M:
    def __init__(s, f): s.f, s.g = f, []
    def sohbet(s, m, **k): n = re.findall(r"(?m)^(M\d+)\. ", m[-1]["content"]); s.g.append((n, k, m[-1]["content"])); return N(icerik=s.f(n, k))
ev = lambda n: {"no": n, "karsilandi": True, "alinti": "düğme hazır ve çalışıyor", "neden": ""}; CK = "günlük: düğme hazır ve çalışıyor"
m = M(lambda n, k: json.dumps({"maddeler": [ev(x) for x in n]})); r = D.incele("iş", MD, CK, CK, m)
d("12 madde dörder dörder, iki örnek", [len(x[0]) for x in m.g] == [4, 4, 4] * 2 and all(v["karar"] == "karsilandi" for v in r["maddeler"].values()), (len(m.g), r)); d("ortak kısım başta aynı (önbellek)", os.path.commonprefix([x[2] for x in m.g[:3]]).endswith("sözcük):\nM"), m.g[0][2][-200:])
m = M(lambda n, k: "" if "M5" in n and k.get("butce") else json.dumps({"maddeler": [ev(x) for x in n]})); r = D.incele("iş", MD, CK, CK, m); d("kesilen cevap düşünmeden yeniden sorulur", all(v["karar"] == "karsilandi" for v in r["maddeler"].values()) and any(x[1]["dusunme"] == "off" for x in m.g), r)
m = M(lambda n, k: "" if "M5" in n else json.dumps({"maddeler": [dict(ev(x), karsilandi=x != "M1") for x in n]})); r = D.incele("iş", MD, CK, CK, m); d("cevapsız madde «belirsiz», gerçek hayır «karşılanmadı»", r["maddeler"]["M5"]["karar"] == "belirsiz" and r["maddeler"]["M1"]["karar"] == "karsilanmadi" and r["maddeler"]["M9"]["karar"] == "karsilandi", r["maddeler"])
A._yol = lambda s: "yok.exe"; CAG = []; A.subprocess = N(run=lambda *a, **k: CAG.append(a) or N(returncode=1, stdout=b'{"loggedIn": false}', stderr=b""), DEVNULL=None, SubprocessError=Exception, TimeoutExpired=TimeoutError)
b = N(calisma=K, olay=lambda *a: None, kanitlar=[], degisiklik=[]); c = A.sor(b, "gemini", "soru"); d("girişsiz Gemini çağrılmaz (sekme açılmaz)", not CAG and "giriş yapılmamış" in c and not A.hazir_mi("gemini") and A.otomatik_danis(b, "x") is None, (CAG, c)); d("Claude'a giriş bir kez sorulur", not A.hazir_mi("claude") and len(CAG) == 1, CAG)
A.giris_yaz("gemini", True); d("giriş kanıtlanınca açılır", A.hazir_mi("gemini"))
y = K / "u"; (y / "app/src/main/java").mkdir(parents=True); (y / "app/src/test/java").mkdir(parents=True); (y / "settings.gradle").write_text(""); (y / "app/src/main/java/Oturum.kt").write_text("class Oturum {}"); t = y / "app/src/test/java/OturumTest.kt"
S.gradle = lambda: Path("gradle"); KOS = []; S.kos = lambda *a, **k: (KOS.append(1), (1, "e: hata"))[1]; t.write_text("// Oturum() kurulur\nclass OturumTest { @Test fun a() { /* Oturum.x */ assertEquals(1, Baska.y) } }"); g = S.denetle(y / "settings.gradle"); d("sınıfı çalıştırmayan deneme geçmez", g[0] is False and "hiç çalıştırmıyor" in g[1] and not KOS, g)
t.write_text("class OturumTest { @Test fun a() { val o = Oturum() } }"); S.denetle(y / "settings.gradle"); d("çalıştıran deneme derlenir", KOS)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

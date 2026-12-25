"""2.8: gerçek hareketli film düzeneği — hangi istek, senaryo denetimi, karakter tutarlılığı, komut, hareket ölçümü, kurgu (ses + altyazı), kaldığı yerden sürme, bellek yetmezse, bırakma."""
import json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
import cv2, numpy as np
from bilgin_ekip import ayar, film as F, kontrol, medya
from bilgin_ekip.uzman import canli as C, resim as R
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
E = ["Fırınım için 10 saniyelik reklam videosu yap", "Bana 5 dakikalık animasyon filmi yap, bir usta ile çırağı", "Instagram için tanıtım videosu hazırla", "kısa film çek: köy kahvesinde geçsin", "Denizanası animasyonu yap"]
H = ["Bu videoyu kes, 10 saniyelik klip yap", "Pisagor teoremini anlatan animasyon videosu yap, formülleri göster", "youtube videosu özetle", "Video sitesi yap", "Excel ile film listesi yap", "Bana bir oyun yap", "reklam afişi yap"]
d("film istekleri tanınır", all(F.film_mi({"metin": x}) for x in E), [x for x in E if not F.film_mi({"metin": x})]); d("öteki işler karışmaz", not any(F.film_mi({"metin": x}) for x in H), [x for x in H if F.film_mi({"metin": x})])
d("süre", [F.istenen_sure(x) for x in ("10 saniyelik", "5 dakikalık film", "yarım dakika", "iki dakikalık", "reklam yap", "90 dakika film")] == [10, 300, 30, 120, 20, 600])
SAH = lambda n: {"no": n, "kare": "Medium shot, USTA stands at the counter holding a steaming loaf of bread, warm bakery behind him", "hareket": "USTA breaks the loaf in half with both hands, steam rises and drifts to the left, crumbs fall; the camera slowly dollies in and stops at his hands. Crackling crust sound.", "sure": 5, "anlatici": "Her sabah taze ekmek." if n == 1 else "", "konusan": "USTA" if n == 2 else "", "konusma": "Buyurun sıcacık." if n == 2 else "", "yazi": "Korgun Ekmek" if n == 2 else ""}
PLAN = {"ad": "Taze Ekmek", "boyut": "dikey", "stil": "Warm 3D animated feature film look, soft light, 35mm lens", "karakterler": [{"ad": "USTA", "tarif": "a 55 year old stocky baker with a big grey moustache, white apron over a navy shirt"}], "mekan": "a small old stone bakery with a wood oven", "sahneler": ["biri", "ikisi"]}
class M:
    def __init__(s, *c): s.c, s.g = list(c), []
    def sohbet(s, m, **k): s.g.append(m[-1]["content"]); return N(icerik=json.dumps(s.c.pop(0), ensure_ascii=False))
m = M(dict(PLAN, sahneler=["tek"]), PLAN, {"sahneler": [dict(SAH(1), kare="Usta tezgâhın önünde ekmeği tutuyor, arkasında sıcak fırın görünüyor"), SAH(2)]}, {"sahneler": [SAH(1), SAH(2)]})
p = F.senaryo(m, "10 saniyelik reklam videosu yap", 10)
d("senaryo: yanlış sayı ve Türkçe istem geri çevrilir", len(p["sahneler"]) == 2 and "2 sahne olmalı" in m.g[1] and "İngilizce olmalı" in m.g[3], m.g)
m2 = M(PLAN, {"sahneler": [dict(SAH(1), anlatici=""), dict(SAH(2), konusma="")]}, {"sahneler": [SAH(1), SAH(2)]}); F.senaryo(m2, "10 saniyelik reklam videosu yap", 10); d("sözsüz reklam geri çevrilir", "sessiz kalmış" in m2.g[2], m2.g); m2 = M(PLAN, {"sahneler": [dict(SAH(1), anlatici=""), dict(SAH(2), konusma="")]}); d("sessiz istenirse serbest", len(F.senaryo(m2, "10 saniyelik sessiz reklam videosu yap", 10)["sahneler"]) == 2)
k1, h2 = F.kare_istemi(p, p["sahneler"][0]), F.hareket_istemi(p, p["sahneler"][1])
d("karakterin sabit tarifi, mekân ve üslup her sahnede", "grey moustache" in k1 and "USTA" not in k1 and "stone bakery" in k1 and "35mm" in k1 and "speaks in Turkish" in h2 and "Buyurun" in h2, (k1, h2))
kk = C.komut("x", "o.webm", "dikey", 5, 7, "a.png"); d("motor komutu", kk[kk.index("--video-frames") + 1] == "121" and kk[kk.index("-W") + 1] == "448" and "--hires" in kk and C.komut("x", "o", "dikey", 3, 7)[C.komut("x", "o", "dikey", 3, 7).index("-W") + 1] == "544" and all(C.bellek_mb(*C.taban(b_, n_), n_) <= C.BUTCE_MB and C.taban(b_, n_)[0] % 32 == C.taban(b_, n_)[1] % 32 == 0 for b_ in C.KADEME for n_ in range(25, 180, 8)) and "--hires" not in C.komut("x", "o", "dikey", 5, 7, taslak=True) and (int(C.komut("x", "o", "dikey", 6.3, 7)[C.komut("x", "o", "dikey", 6.3, 7).index("--video-frames") + 1]) - 1) % 8 == 0)
# hareket ölçümü: yakınlaştırılan resim donuk, gerçek hareket değil
rng = np.random.default_rng(3); IM = cv2.GaussianBlur((rng.random((960, 544, 3)) * 255).astype(np.uint8), (0, 0), 4); IM = cv2.normalize(IM, None, 0, 255, cv2.NORM_MINMAX)
def vid(p, hareketli, n=60):
    y = str(p) + ".avi"; v = cv2.VideoWriter(y, cv2.VideoWriter_fourcc(*"MJPG"), 24, (544, 960))
    for i in range(n):
        z = 1 + i * .002; a = np.float32([[z, 0, -544 * (z - 1) / 2], [0, z, -960 * (z - 1) / 2]]); f = cv2.warpAffine(IM, a, (544, 960), borderMode=cv2.BORDER_REPLICATE)
        if hareketli: cv2.circle(f, (100 + i * 5, 400 + int(80 * np.sin(i / 5))), 90, (20, 60, 240), -1); cv2.ellipse(f, (300, 700), (150, 60), i * 6, 0, 360, (240, 240, 30), -1)
        v.write(f)
    v.release(); subprocess.run([medya.ffmpeg(), "-loglevel", "error", "-y", "-i", y, "-f", "lavfi", "-i", "sine=300:r=48000", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-f", "mp4", str(p)], check=True); os.remove(y)
vid(K / "donuk.mp4", False); vid(K / "canli.mp4", True); o1, o2 = C.hareket(K / "donuk.mp4"), C.hareket(K / "canli.mp4")
d("yakınlaştırılan resim «donuk», hareketli sahne değil (%s / %s)" % (o1["alan"], o2["alan"]), o1["donuk"] and not o2["donuk"], (o1, o2))
kn = {x[0]: x for x in kontrol.hepsi([str(K / "donuk.mp4")], "hazır", "10 saniyelik reklam videosu yap", "", "", None)}; d("donuk video kapıdan geçmez", any("Hareket" in a and not x[1] for a, x in kn.items()), kn)
d("başka video işinde bakılmaz", not any("Hareket" in x[0] for x in kontrol.hepsi([str(K / "donuk.mp4")], "hazır", "şu videoyu kısalt", "", "", None)))
# sahte motorla uçtan uca
SAY = {"kare": 0, "klip": [], "oom": True, "donuk": {2}}
def sbir(istem, c, g, y, t, s): SAY["kare"] += 1; cv2.imwrite(str(c), cv2.resize(IM, (g, y)))
def skos(k, sure, iptal=lambda: False, env=None):
    if "--hires" in k and SAY["oom"]: SAY["oom"] = False; return 1, "ggml: failed to allocate CUDA0 buffer, out of memory"
    n, c = int(k[k.index("--video-frames") + 1]), k[k.index("-o") + 1]; SAY["klip"].append((n, "--hires" in k)); vid(Path(c), len(SAY["klip"]) not in SAY["donuk"], n); return 0, ""
R._bir, C._kos, C.kurulu = sbir, skos, lambda: True; R.motor = lambda: Path("sd-cli")
def ssay(b, metin, ad, hiz=1.0):
    subprocess.run([medya.ffmpeg(), "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=600:d=2", str(b.calisma / (ad + ".mp3"))], check=True); return "Ses dosyası hazır"
medya.seslendir = ssay; medya.yaziya_cevir = lambda p, b=None: [(0, 1, "hello friend")]
class SV:
    hangisi = "ana"; birakildi = False; l = []
    def durdur(s): s.l.append("dur")
    def hazirla(s, h): s.l.append(h); return True
from bilgin_ekip.araclar import Baglam
OL = []; b = Baglam(5, ayar.ISLER / "5", olay=lambda m, t="adim": OL.append(m)); i = N(model=M(PLAN, {"sahneler": [SAH(1), SAH(2)]}), model_yonet=True, sunucu=SV())
t = time.time(); r = F.calistir(i, {"id": 5, "metin": "10 saniyelik reklam videosu yap", "tur": "otomatik"}, b); f = ayar.ISLER / "5/Taze-Ekmek.mp4"
d("uçtan uca film (%.0f sn)" % (time.time() - t), r["durum"] == "teslim" and f.is_file() and abs(medya.sure_sn(f) - 10) < 1.2 and r["dosyalar"] == [str(f)], r); print(r["sonuc"]); print("\n".join(OL))
d("model karttan iner ve geri gelir", SV.l == ["dur", "ana"] and not i.sunucu.birakildi, SV.l)
d("bellek yetmeyince küçük boy; donuk sahne yeniden üretilir", SAY["klip"][0][1] is False and any("belleği bu boya yetmedi; sahne doğrudan 832×1472" in x for x in OL) and len(SAY["klip"]) == 3 and any("durgun" in x for x in OL), SAY)
d("anlaşılmayan Türkçe yerine seslendirme, dürüstçe söylenir", (ayar.ISLER / "5/film/ses-02.mp3").is_file() and "2. sahnede karakterin kendi sesi" in r["sonuc"])
a = (ayar.ISLER / "5/film/alt.ass").read_text("utf-8-sig"); d("altyazı ve ekran yazısı", "Her sabah taze ekmek." in a and "Buyuk,,0,0,0,,{" in a and "fscy100)}Korgun Ekmek" in a, a[-500:])
kare = K / "k.png"; subprocess.run([medya.ffmpeg(), "-loglevel", "error", "-y", "-ss", "7", "-i", str(f), "-frames:v", "1", str(kare)], check=True); kk = cv2.imread(str(kare)); d("yazı görüntüye gömülü, 1080×1920", kk.shape == (1920, 1080, 3) and ((abs(kk[250:460].astype(int) - (180, 230, 255)).max(axis=2) < 25).sum() > 800), kk.shape)
n = len(SAY["klip"]); os.remove(ayar.ISLER / "5/film/sahne-02.mp4"); i.model = M(); r = F.calistir(i, {"id": 5, "metin": "10 saniyelik reklam videosu yap"}, b); d("yarıda kalırsa yalnız eksik sahne üretilir", len(SAY["klip"]) == n + 1 and SAY["kare"] == 2 and r["durum"] == "teslim", SAY)
b2 = Baglam(6, ayar.ISLER / "6", olay=lambda m, t="adim": "sahne hazır" in m or "/ 2" in m); i.model = M(PLAN, {"sahneler": [SAH(1), SAH(2)]}); r = F.calistir(i, {"id": 6, "metin": "10 saniyelik reklam videosu yap"}, b2); d("bırakılınca durur, model geri gelir", r["durum"] == "iptal" and "1 sahne hazır" in r["sonuc"] and SV.l[-1] == "ana", r)
# karakter tutarlılığı: portre bir kez, sahne ona bakılarak
C.karakter_hazir = lambda: True; ED = []
def sduz(istem, refler, c, g, y, t, sure=900, iptal=None):
    ED.append((istem, [Path(r).name for r in refler]))
    if len(ED) == 1: raise R.Hata("bellek")
    sbir("", c, g, y, t, 1)
C.duzenle = sduz; SAY["kare"] = 0; SAY["donuk"] = set(); b3 = Baglam(7, ayar.ISLER / "7"); i.model = M(PLAN, {"sahneler": [SAH(1), dict(SAH(2), kare="Close-up of a fresh loaf of bread on a wooden table, steam rising, warm light from window")]}); r = F.calistir(i, {"id": 7, "metin": "10 saniyelik reklam videosu yap"}, b3)
d("karakter portresi + referanslı kare; olmazsa yazıdan; karaktersiz sahne yazıdan", r["durum"] == "teslim" and (ayar.ISLER / "7/film/karakter-1.png").is_file() and len(ED) == 2 and ED[0][1] == ["karakter-1.png"] and "the person from image 1" in ED[0][0] and SAY["kare"] == 3, (ED, SAY)); C.karakter_hazir = lambda: False
# 2.9.4: motor bembeyaz görüntü üretirse çalışan ayar bulunur, saklanır; bulunamazsa dürüstçe söylenir
def beyaz(p, n=60): subprocess.run([medya.ffmpeg(), "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=white:s=256x448:r=24:d=%.2f" % (n / 24), "-f", "lavfi", "-i", "sine=300:r=48000", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-f", "mp4", str(p)], check=True)
KM = []; IY = ["auto,te=off,vae=off"]
def skos2(k, sure, iptal=lambda: False, env=None):
    fa = k[k.index("--flash-attn") + 1]; KM.append((fa, k[k.index("-W") + 1], "--hires" in k)); c = Path(k[k.index("-o") + 1]); n = int(k[k.index("--video-frames") + 1])
    vid(c, True, n) if fa in IY and not ("--hires" in k and BZ[0]) else beyaz(c, n); return 0, ""
BZ = [False]; C._kos = skos2; C.KLASOR.mkdir(parents=True, exist_ok=True); SOY = []; v = C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5, soyle=SOY.append)
d("boş görüntü → ayar bulunur, saklanır, sahne çıkar", v["hareket"] and not v["hareket"]["donuk"] and C.motor_ayari()[-1] == "auto,te=off,vae=off" and KM[-1][0] == "auto,te=off,vae=off" and KM[1][1] == "256", (v, KM)); n = len(KM); C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5); d("sonraki sahne ayar aramaz", len(KM) == n + 1)
BZ[0] = True; C._ayar_dosya().unlink(); v = C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5, soyle=SOY.append); d("büyütme bozuyorsa büyütmesiz, basamak hatırlanır", not v["taslak"] and KM[-1][2] is False and C.basamak() == 1 and KM[-1][1] == "832", KM[-5:]); n = len(KM); C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5); d("sonraki sahne doğrudan çalışan basamaktan", len(KM) == n + 1 and KM[-1][2] is False)
IY[0] = "yok"; C._ayar_dosya().unlink()
try: C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5); d("hiçbiri olmazsa söylenir", False)
except R.Hata as h_: d("hiçbiri olmazsa söylenir", "boş görüntü" in str(h_) and (C.KLASOR / "motor-ayari-olmadi.json").is_file())
# 2.9.13: yiyecek gerçek dokusuyla anlatılır (iş 212: «golden round loaf» → cilalı sarı plastik)
_p = {"karakterler": [{"ad": "USTA", "tarif": "Turkish man, late 40s"}], "stil": "golden firelight", "mekan": "bakery"}
_k = F.kare_istemi(_p, {"kare": "USTA slides a golden round loaf out of the oven, a shiny, golden crust, golden light."}); d("ekmek gerçek dokusuyla", "golden round loaf" not in _k and "rustic brown loaf" in _k and "rustic brown crust" in _k and "golden light" in _k and _k.count("evenly baked") == 1 and "plastic" not in _k, _k)
d("görüntüye yazı çizdirilmez; öteki cümleler kalır", F.yazisiz("The bread piece settles gently on the workbench. The text 'Korgun Ekmek' materializes on the floor. Camera pulls back smoothly.") == "The bread piece settles gently on the workbench. Camera pulls back smoothly." and F.yazisiz("He reads the dough with his fingers and smiles at the camera.").startswith("He reads"))
d("yiyecek yoksa söz değişmez", F.dogal("Golden letters on the wall") == "Golden letters on the wall")
# 2.9.8: motor çökerse aynı boyda daha korumalı çalıştırma; çalışan koruma hatırlanır; bellek yetmezse boy küçülür (koruma değişmez)
CK = []; IST = [2]
def skos3(k, sure, iptal=lambda: False, env=None):
    CK.append((k[k.index("-W") + 1], "--hires" in k, (env or {}).get("GGML_CUDA_DISABLE_FUSION"), "--disable-prefetch" in k, k[-1 - k[::-1].index("--flash-attn") + 1], "--sage-attn" in k, k[k.index("-o") + 1][-4:]))
    if len(CK) <= IST[0]: return 1, "[E] ggml: CUDA error: an illegal memory access was encountered"
    vid(Path(k[k.index("-o") + 1]), True, int(k[k.index("--video-frames") + 1])); return 0, ""
C._kos = skos3; C._ayar_dosya().unlink(missing_ok=True); SOY = []; ESE = C.etiket; C.etiket = lambda: C.VIDEO_ETIKET; v = C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5, soyle=SOY.append)
d("çökünce aynı boy, başka korumayla", not v["taslak"] and [(x[0], x[1]) for x in CK] == [("544", True)] * 3 and [x[5] for x in CK] == [False, True, False] and all(x[3] and x[6] == ".avi" for x in CK) and C.basamak(alan="kalkan3") == 2 and C.basamak() == 0 and "illegal memory" in (ayar.GUNLUK / "canli-cokme.log").read_text("utf-8"), CK)
CK.clear(); IST[0] = 0; C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5); d("sonraki sahne çalışan korumayla", len(CK) == 1 and not CK[0][5])
CK.clear(); IST[0] = 4; C._ayar_dosya().unlink(); C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5); d("bu boyda hiç olmazsa doğrudan büyük", CK[-1][0] == "832" and not CK[-1][1] and CK[3][4] == "off" and C.basamak() == 1, CK)
CK.clear(); IST[0] = 99; C._ayar_dosya().unlink()
try: C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5, deneme=1); d("hep çökerse söylenir", False)
except R.Hata as h_: d("hep çökerse söylenir, sonsuza kadar denenmez", "illegal memory" in str(h_) and len(CK) == 16, len(CK))
C.etiket = ESE; CK.clear(); IST[0] = 0; C._ayar_dosya().unlink(missing_ok=True); C.yap("bread moves on the table with steam", K / "z.mp4", sure=2, tohum=5); d("eski motora yeni bayrak verilmez", not CK[0][3] and CK[0][6] == "webm", CK)
# video motorunun ayrı sürümü: özetle doğrulanır, resim motoru değişmez
import zipfile, hashlib as HL; from bilgin_ekip.uzman import iso as ISO
ZP = K / "sd.zip"; EX = "sd-cli.exe" if os.name == "nt" else "sd-cli"
with zipfile.ZipFile(ZP, "w") as z: z.writestr("build/bin/" + EX, "x"); z.writestr("cudart.dll", "y")
ES = R._surum, ISO.indir_dogrula, C.subprocess.run; R._surum = lambda e=None: [("sd.zip", "u", "o")] if e == C.VIDEO_ETIKET else None; ISO.indir_dogrula = lambda u, o, h, yaz=None: __import__("shutil").copyfile(ZP, h)
C.subprocess.run = lambda *a, **k: N(returncode=0, stdout=b"", stderr=b""); d("kurulmadan eski motor", C.etiket() == R.ETIKET and C.motor() == Path("sd-cli")); C.motor_kur(); C.subprocess.run = ES[2]
d("yeni video motoru yerinde, resim motoru aynı", C.etiket() == C.VIDEO_ETIKET and C.VIDEO_ETIKET in str(C.motor()) and (C.motor().parent / "cudart.dll").is_file() and R.motor() == Path("sd-cli") and not list((C.KLASOR / "motor").glob("*.zip")) and C.komut("x", "o.webm", "dikey", 2, 1)[0] == str(C.motor()), C.motor())
R._surum, ISO.indir_dogrula = ES[0], ES[1]; __import__("shutil").rmtree(C.KLASOR / "motor")
C._kos = skos
# 2.9.3: gören model kareye bakar; benzemeyen kare düzeltilmiş tarifle yeniden çizilir, üç kez olmazsa dürüstçe yazılır
eg, medya.goz_var = medya.goz_var, lambda: True
class GM(M):
    def __init__(s, bakis, *c): super().__init__(*c); s.b = list(bakis); s.gor = 0; s.kl = []; s.klg = 0
    def sohbet(s, m, **k):
        if isinstance(m[-1]["content"], list):
            t = m[-1]["content"][0]["text"]
            if "dört karesi" in t: s.klg += 1; return N(icerik=json.dumps(s.kl.pop(0) if s.kl else OK))
            s.gor += 1
            return N(icerik='{"ana":"kahverengi taş"}' if "ilk kez" in t else json.dumps(s.b.pop(0)))
        return super().sohbet(m, **k)
EK = {"uygun": False, "eksik": "Ekmek taşa benziyor.", "duzelt": "a golden crusty loaf with a scored top and visible soft crumb"}; OK = {"uygun": True, "eksik": "", "duzelt": ""}
IS = []; sb2 = lambda istem, c, g, y, t, s: (IS.append((istem, t)), sbir(istem, c, g, y, t, s))[1]; R._bir = sb2; SAY["donuk"] = set(); SV.l.clear(); OL.clear()
b4 = Baglam(8, ayar.ISLER / "8", olay=lambda m, t="adim": OL.append(m)); g = GM([EK, OK, OK], PLAN, {"sahneler": [SAH(1), SAH(2)]}); i.model = g; i.goz_ac = lambda: SV.l.append("göz") or True
r = F.calistir(i, {"id": 8, "metin": "10 saniyelik reklam videosu yap"}, b4)
d("benzemeyen kare tarifle yeniden çizilir, uygun olana bir daha bakılmaz", r["durum"] == "teslim" and len(IS) == 3 and "golden crusty loaf" in IS[2][0] and IS[2][1] != IS[0][1] and g.gor == 6 and any("taşa benziyor" in x for x in OL) and (ayar.ISLER / "8/film/kare-01-olmadi-1.png").is_file() and SV.l == ["dur", "göz", "dur", "göz", "dur", "göz", "dur", "ana"] and g.klg == 2, (r, IS, g.gor, SV.l))
b5 = Baglam(9, ayar.ISLER / "9"); i.model = GM([EK, OK, EK, EK], PLAN, {"sahneler": [SAH(1), SAH(2)]}); r = F.calistir(i, {"id": 9, "metin": "10 saniyelik reklam videosu yap"}, b5); d("üç denemede olmayan sahne saklanmaz", r["durum"] == "danisma" and "tam benzemedi: Ekmek taşa benziyor." in r["sonuc"], r)
# 2.9.14: üretilen sahnenin dört karesine bakılır; atlayan / patlayan sahne düzeltilmiş hareketle yeniden üretilir (iş 213: fırın patladı, kamera başka yere atladı)
KB = {"uygun": False, "eksik": "Fırın patlıyor, usta kayboluyor.", "duzelt": "the baker stays in frame and slowly opens the door"}; HR = []; ey = C.yap; C.yap = lambda istem, c, *a, **k: (HR.append((istem, k["tohum"])), ey(istem, c, *a, **k))[1]
def film(no, kl): i.model = GM([OK, OK], PLAN, {"sahneler": [SAH(1), dict(SAH(2), hareket="A violent burst of white steam and orange flame, then the oven explodes with light while the baker watches calmly.")]}); i.model.kl = list(kl); HR.clear(); return F.calistir(i, {"id": no, "metin": "10 saniyelik reklam videosu yap"}, Baglam(no, ayar.ISLER / str(no)))
r = film(10, [KB, OK, OK]); d("bozuk sahne düzeltilip yeniden üretilir", r["durum"] == "teslim" and len(HR) == 3 and "the baker stays in frame" in HR[2][0] and HR[2][1] != HR[0][1] and i.model.klg == 3 and (ayar.ISLER / "10/film/sahne-01-olmadi-1.mp4").is_file(), (r, HR, i.model.klg))
d("abartılı söz sakinleşir, tek çekim istenir", "violent" not in HR[1][0] and "explode" not in HR[1][0] and "a soft drift of white steam" in HR[1][0] and "without any cut" in HR[1][0], HR[1])
r = film(11, [KB, OK, KB, KB]); d("üç denemede olmayan sahne dürüstçe söylenir", r["durum"] == "danisma" and len(HR) == 4 and "tam istediğim gibi olmadı: Fırın patlıyor" in r["sonuc"], (r, len(HR)))
r = film(12, [dict(KB, puan=5, eksik="az bozuk"), OK, dict(KB, puan=2, eksik="çok bozuk"), dict(KB, puan=3, eksik="bozuk")]); d("üç deneme de olmazsa en iyisi kalır", r["durum"] == "danisma" and "az bozuk" in r["sonuc"] and (ayar.ISLER / "12/film/sahne-01.mp4").read_bytes() == (ayar.ISLER / "12/film/sahne-01-olmadi-1.mp4").read_bytes(), r["sonuc"])
r = film(13, [dict(KB, puan=8), OK]); d("7 ve üstü puan yeniden üretilmez", r["durum"] == "teslim" and len(HR) == 2, (r, len(HR)))
class MT:
    def __init__(s, c): s.c = c
    def sohbet(s, m, **k): return N(icerik=json.dumps({"cumleler": s.c}, ensure_ascii=False))
_q = lambda: {"sahneler": [dict(SAH(1), anlatici="Eller bilir, göz izlemez."), dict(SAH(2), anlatici=""), dict(SAH(1), no=3, anlatici="Topraktan sofraya.")]}
# 2.9.17: «2. sahnede …»: yalnız o sahne değişir
YS = dict(SAH(1), kare="Close-up of the baker's hands holding a matte brown loaf, thick steam rising above it, dark bakery behind"); eski = (ayar.ISLER / "13/film/sahne-02.mp4").read_bytes(); kj = (ayar.ISLER / "13/film/sahne-01.mp4").read_bytes()
fd = F.duzeltme_mi({"id": 14, "metin": "1. sahnede ekmek daha çok tütsün"}); d("hangi film, hangi sahne", fd and fd[0].name == "13" and fd[1] == [1], fd)
d("sahne sözleri", F.duzeltme_mi({"id": 14, "metin": "filmin ikinci sahnesi daha yavaş olsun, son sahne de"})[1] == [2] and F.duzeltme_mi({"id": 14, "metin": "13 numaralı filmde son sahnede yazı Korgun Fırın olsun"})[1] == [2])
for m_ in ("Tiyatro oyununun 2. sahnesini yaz", "Bana 10 sayfalık rapor yaz", "Videonun 2. sahnesini kes", "9. sahne kırmızı olsun"): d("karışmaz: " + m_, F.duzeltme_mi({"id": 14, "metin": m_}) is None)
HR.clear(); n_ = SAY["kare"]; i.model = GM([OK], YS); r = F.duzelt(i, {"id": 14, "metin": "1. sahnede ekmek daha çok tütsün"}, Baglam(14, ayar.ISLER / "14", olay=lambda m, t="adim": OL.append(m)), *fd)
d("yalnız istenen sahne yeniden yapılır, eski film durur", r["durum"] == "teslim" and len(HR) == 1 and SAY["kare"] == n_ + 1 and (ayar.ISLER / "14/film/sahne-02.mp4").read_bytes() == eski and (ayar.ISLER / "13/film/sahne-01.mp4").read_bytes() == kj and any("1. sahne değişiyor (görüntü, hareket)" in x for x in OL), (r, len(HR), OL[-6:]))
HR.clear(); n_ = SAY["kare"]; i.model = GM([], dict(YS, anlatici="Sıcacık ekmek sofranızda.")); r = F.duzelt(i, {"id": 15, "metin": "ilk sahnede sıcacık desin"}, Baglam(15, ayar.ISLER / "15", olay=lambda *a: None), ayar.ISLER / "14", [1]); d("yalnız söz değişince görüntü yeniden çizilmez", r["durum"] == "teslim" and not HR and SAY["kare"] == n_ and "Sıcacık" in (ayar.ISLER / "15/film/alt.ass").read_text("utf-8-sig"), (r, len(HR)))
C.yap = ey; q = _q(); d("dış ses ayrı gözle düzeltilir", F.metni_duzelt(MT(["Ustamız ekmeği taş fırından çıkarıyor.", "Korgun Ekmek, sofranızın sıcaklığı."]), "x", q) and [y["anlatici"] for y in q["sahneler"]] == ["Ustamız ekmeği taş fırından çıkarıyor.", "", "Korgun Ekmek, sofranızın sıcaklığı."])
q = _q(); d("eksik ya da uzun cevapta eskisi kalır", not F.metni_duzelt(MT(["bir cümle"]), "x", q) and not F.metni_duzelt(MT(["sözcük " * 40, "iki söz"]), "x", q) and q["sahneler"][0]["anlatici"].startswith("Eller"))
medya.goz_var = eg; R._bir = sbir
# gerçek _kos: süre ve bırakma
import importlib; importlib.reload(C); R.motor = lambda: Path(sys.executable)
t = time.time()
try: C._kos([sys.executable, "-c", "import time; time.sleep(30)"], 60, lambda: time.time() - t > 1); d("bırakma", False)
except R.Hata: d("bırakılınca motor kapanır (%.1f sn)" % (time.time() - t), time.time() - t < 4)
d("yüzde", C.yuzde() == 0); d("inen dosya yokken kurulu değil", not C.kurulu())
# parçalı indirme: kopar, sürer, özet tutar
import hashlib, http.server, threading
VER = os.urandom(5_300_000); SY = {"n": 0, "kes": 3}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        a, z = map(int, re.match(r"bytes=(\d+)-(\d+)", s.headers["Range"]).groups()); SY["n"] += 1; v = VER[a:z + 1]
        s.send_response(206); s.send_header("Content-Length", str(len(v))); s.end_headers()
        if SY["kes"] > 0: SY["kes"] -= 1; s.wfile.write(v[:1000]); s.connection.close(); return
        s.wfile.write(v)
sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=sv.serve_forever, daemon=True).start(); u = "http://127.0.0.1:%d/x" % sv.server_address[1]
C.PARCA = 1 << 20; C.MODEL = {"alt/m.bin": (u, hashlib.sha256(VER).hexdigest(), len(VER))}; DUR = [False]
def yz(m): DUR[0] = "%3" in m or "%5" in m
try: C.indir("alt/m.bin", yz, kol=1, dur=lambda: DUR[0]); d("yarıda durur", False)
except R.Hata as e: d("yarıda durunca biten parçalar kalır", 0 < C.yuzde() < 100, (C.yuzde(), e))
SY["n"] = 0; C.kur(lambda m: None); d("kaldığı yerden sürer, özet tutar", C.kurulu() and (C.KLASOR / "alt/m.bin").read_bytes() == VER and SY["n"] <= 5 and not (C.KLASOR / "alt/m.bin.parcalar").exists(), SY)
os.remove(C.KLASOR / "alt/m.bin"); (C.KLASOR / "alt/m.bin.yarim").write_bytes(VER[:3_500_000]); SY["n"] = 0; C.kur(lambda m: None); d("eski tek kollu yarım indirme boşa gitmez", (C.KLASOR / "alt/m.bin").read_bytes() == VER and SY["n"] == 3 and not (C.KLASOR / "alt/m.bin.yarim").exists(), SY)
C.MODEL = {"alt/b.bin": (u, "0" * 64, len(VER))}
try: C.kur(lambda m: None); d("bozuk dosya", False)
except R.Hata as e: d("bozuk dosya kabul edilmez", "bozuk" in str(e) and not (C.KLASOR / "alt/b.bin").exists())
# Godot şablonu: SHA-512, doğru klasör adı
import io, zipfile; from bilgin_ekip.uzman import sablon as SB
os.environ["APPDATA"] = os.environ["XDG_DATA_HOME"] = str(K / "appdata"); g_ = io.BytesIO(); z_ = zipfile.ZipFile(g_, "w"); [z_.writestr("templates/" + x, os.urandom(500000)) for x in SB.ISTENEN + ("web_release.zip",)]; z_.close(); VER = g_.getvalue()
C.DIGER[SB.AD] = (u, hashlib.sha512(VER).hexdigest(), len(VER)); SB.kur(lambda m: None); d("Godot şablonu yerine konur, fazlası silinir", SB.hazir() and SB.yer().name == "4.7.2.stable" and not (SB.yer() / "web_release.zip").exists() and not (C.KLASOR / SB.AD).exists(), list(SB.yer().glob("*")))
big = K / "b.mp4"; big.write_bytes(f.read_bytes()); d("küçük film olduğu gibi gider", F.telefona(big, 10) == big)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

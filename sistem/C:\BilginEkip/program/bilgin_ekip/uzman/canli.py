"""2.8 — Gerçek hareketli video (işletme sahibi 24.12.2026: «Bu resimden ibaret… buna video deme»). LTX-2.3 (22 milyar değişken, damıtılmış 1.1): resimden ya da yazıdan
sesli, hareketli sahne; hepsi bu bilgisayarda, ücretsiz. Motor, resim üretmedeki aynı küçük program (stable-diffusion.cpp).

  python -m bilgin_ekip.uzman.canli kur                                             (bir kez, ~28,5 GB; kesilirse kaldığı yerden sürer)
  python -m bilgin_ekip.uzman.canli yap "istem" --resim kare.png --cikti sahne.mp4 [--sure 5] [--boyut dikey] [--taslak]
  python -m bilgin_ekip.uzman.canli hareket video.mp4                               (gerçekten hareket var mı, yoksa yakınlaştırılmış resim mi)

Her sahne üretildikten sonra ölçülür: kamera hareketi çıkarılınca geriye hareket kalmıyorsa «video» sayılmaz, başka tohumla yeniden üretilir.
Lisans: LTX-2 Community (yıllık geliri 10 milyon doların altındaki işletmeye ticari kullanım serbest). Yapmaz: çıplaklık, gerçek kişinin yüzüyle oynama."""
import hashlib
import http.client
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from .. import ayar, surec
from . import resim

KLASOR = ayar.KOK / "canli"
_U = "https://huggingface.co/unsloth/LTX-2.3-GGUF/resolve/main/"
MODEL = {
    "ltx-2.3-22b-distilled-1.1-Q5_K_M.gguf": (_U + "distilled-1.1/ltx-2.3-22b-distilled-1.1-Q5_K_M.gguf", "5be111c2880b06569b182ab7b1917b613535e8b62f386f7782e988cd7db1b693", 15930424352),
    "gemma-3-12b-it-qat-UD-Q4_K_XL.gguf": ("https://huggingface.co/unsloth/gemma-3-12b-it-qat-GGUF/resolve/main/gemma-3-12b-it-qat-UD-Q4_K_XL.gguf", "da98f81c86916ed1c76b3eeda56b25cb7b8352b01093e2edb8028110fe2cb53b", 7432229248),
    "ltx-2.3-22b-distilled_embeddings_connectors.safetensors": (_U + "text_encoders/ltx-2.3-22b-distilled_embeddings_connectors.safetensors", "c61cbb396e2a8175d8b2da51f0fdac885a4ccd22c9f64dafa5aa2c455dc8a507", 2312144712),
    "ltx-2.3-22b-distilled_video_vae.safetensors": (_U + "vae/ltx-2.3-22b-distilled_video_vae.safetensors", "e68d6d8f8a42942ac9b862cc315beb3bc30805a8876c7ad63ba5bf7a2b8e168a", 1452256522),
    "ltx-2.3-22b-distilled_audio_vae.safetensors": (_U + "vae/ltx-2.3-22b-distilled_audio_vae.safetensors", "3cd6a6eb8cb28f5ecc12f1f3126952b2a3d2b0b42ad3270e63cefafafe0d9b57", 364853140),
    "buyutucu/ltx-2.3-spatial-upscaler-x2-1.1.safetensors": ("https://huggingface.co/Lightricks/LTX-2.3/resolve/main/ltx-2.3-spatial-upscaler-x2-1.1.safetensors", "5f416311fa8172b65af67530758964708d29a317b830d689a51143b7f91913ed", 995743560),
}
# Karakter tutarlılığı: referans resimden aynı kişiyi başka sahnede çizer (Qwen-Image-Edit-2511, Apache-2.0). Hareketli video indikten sonra arkadan iner (~20 GB); yoksa film yine olur.
KARAKTER = {
    "karakter/qwen_image_vae.safetensors": ("https://huggingface.co/Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors", "a70580f0213e67967ee9c95f05bb400e8fb08307e017a924bf3441223e023d1f", 253806246),
    "karakter/hizli.safetensors": ("https://huggingface.co/lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors", "22226e8d05d354bb356627d428809f5afd7819399b077238a2b70a82883a904f", 849608296),
    "karakter/goz.gguf": ("https://huggingface.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF/resolve/main/mmproj-F16.gguf", "987dd0733033fb5dd9b124d1ca926ae865572e432384eee7618b2eec3e735e17", 1354163040),
    "karakter/yazi.gguf": ("https://huggingface.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF/resolve/main/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf", "d16776dcd9a28d42758c2958ed3a752aabf20a305252cd64ff2be72b4a78c503", 4683072384),
    "karakter/duzenle.gguf": ("https://huggingface.co/unsloth/Qwen-Image-Edit-2511-GGUF/resolve/main/qwen-image-edit-2511-Q4_K_M.gguf", "07951f61941a81e236cbd4a9b6f250d49626b3ba518f260135bf2e01a87cf1c8", 12842830432),
}
TABAN = {"dikey": (544, 960), "yatay": (960, 544), "kare": (736, 736)}      # ×2 büyütülür: 1088×1920 → 1080×1920
# 2.9.3 (iş 203): 5 saniyelik sahnede 1088×1920 büyütme adımı 23.523 MB istedi, kartta 18.986 MB kalmıştı → sahne hiç çıkmadı. Boy, sahnenin süresine göre belleğe sığan en büyüğü seçilir; sonra 1080×1920'ye tamamlanır.
KADEME = {"dikey": [(544, 960), (512, 896), (480, 864), (448, 800), (416, 736), (384, 672), (352, 640)], "yatay": [(960, 544), (896, 512), (864, 480), (800, 448), (736, 416), (672, 384), (640, 352)], "kare": [(736, 736), (672, 672), (608, 608), (544, 544), (480, 480)]}
BUTCE_MB = 17000
# 2.9.11 (iş 211): yeni motor örneklemeyi 21 saniyede bitiriyor ama ikinci (büyütme) aşamasında her ayarda çöküyor. Büyütmesiz, doğrudan büyük çizim: önce en büyüğü, olmazsa bir küçüğü.
DOGRUDAN = {"dikey": [(832, 1472), (704, 1280), (544, 960)], "yatay": [(1472, 832), (1280, 704), (960, 544)], "kare": [(1088, 1088), (960, 960), (736, 736)]}


def bellek_mb(g, y, n):
    """Büyütme adımının istediği bellek (ölçüm: 544×960 taban, 121 kare → 23.523 MB; gizil hücre sayısıyla doğru orantılı)."""
    return 23523 * (g // 16) * (y // 16) * ((n - 1) // 8 + 1) / (34 * 60 * 16)


def taban(boyut, n, kucult=0):
    l = KADEME[boyut]
    i = next((i for i, (g, y) in enumerate(l) if bellek_mb(g, y, n) <= BUTCE_MB), len(l) - 1)
    return l[min(len(l) - 1, i + kucult)]


SON = {"dikey": (1080, 1920), "yatay": (1920, 1080), "kare": (1080, 1080)}
SIGMA, SIGMA2, KARE_SN = "1.0,0.99375,0.9875,0.98125,0.975,0.909375,0.725,0.421875,0.0", "0.85,0.725,0.421875,0.0", 24
DURGUN = 0.8      # kamera hareketi çıkarılınca karelerin ortalama % kaçı değişiyor (ortanca). Ölçüm 24.12: donuk reklam 0,2 · gerçek kısa filmler 7 ve 20
Hata = resim.Hata


DIGER = {}      # başka parçaların büyük dosyaları (sablon.py): ad → (adres, özet, boy)


def _kunye(a):
    return MODEL.get(a) or KARAKTER.get(a) or DIGER[a]


def _tamam(a):
    p = KLASOR / a
    return p.is_file() and p.stat().st_size == _kunye(a)[2]


# 2.9.8 (iş 203-208): resim motorunun Kasım sürümü hareketli videoda ekran kartını düşürüyordu («illegal memory access»). Video için motorun yeni, sabit sürümü AYRI klasörde durur; resim çizen eski motor değişmez.
VIDEO_ETIKET = "master-1300-43c763e"


def motor():
    k = KLASOR / "motor" / VIDEO_ETIKET
    if not os.environ.get("BILGIN_SD_CLI") and (k / "hazir.json").is_file():
        m = next(iter(sorted(k.rglob("sd-cli.exe" if os.name == "nt" else "sd-cli"))), None)
        if m:
            return m
    return resim.motor()


def etiket():
    m = motor()
    return VIDEO_ETIKET if m and VIDEO_ETIKET in str(m) else resim.ETIKET


def uzanti():
    """Yeni motor sesli WebM yazamıyor («requires FFmpeg», iş 211: sahne bitti, kaydedilemedi); AVI'yi sesiyle kendisi yazar."""
    return ".avi" if etiket() == VIDEO_ETIKET else ".webm"


def motor_kur(yaz=print):
    """Video motorunun sabit sürümü (~0,9 GB). GitHub'ın yayımladığı SHA-256 özetiyle doğrulanır, açılıp denenir; olmazsa eski motor kullanılır."""
    import zipfile
    from .iso import indir_dogrula
    if etiket() == VIDEO_ETIKET:
        return True
    h, g = KLASOR / "motor" / VIDEO_ETIKET, KLASOR / "motor" / "yeni"
    shutil.rmtree(g, ignore_errors=True)
    g.mkdir(parents=True, exist_ok=True)
    for ad, u, oz in resim._surum(VIDEO_ETIKET):
        z_ = KLASOR / "motor" / ad
        indir_dogrula(u, oz, z_, yaz)
        with zipfile.ZipFile(z_) as z:
            if any(n.startswith(("/", "\\")) or ".." in Path(n).parts for n in z.namelist()):
                raise Hata("arşiv güvenli değil")
            z.extractall(g)
    ic = next(iter(g.rglob("sd-cli.exe" if os.name == "nt" else "sd-cli")), None)
    if not ic:
        raise Hata("arşivde sd-cli yok")
    for d in g.rglob("*.dll"):
        if d.parent != ic.parent:
            shutil.move(str(d), str(ic.parent / d.name))
    c = subprocess.run([str(ic), "--version"], capture_output=True, timeout=90, creationflags=resim.PENCERESIZ, cwd=str(ic.parent))
    if c.returncode not in (0, 1):
        raise Hata("yeni video motoru bu bilgisayarda açılmadı (kod %s)" % c.returncode)
    (g / "hazir.json").write_text(json.dumps({"motor": VIDEO_ETIKET, "tarih": time.strftime("%Y-%m-%d")}), encoding="utf-8")
    shutil.rmtree(h, ignore_errors=True)
    os.replace(g, h)
    for z_ in (KLASOR / "motor").glob("*.zip"):
        z_.unlink()
    return True


def karakter_hazir():
    return bool(resim.motor() and all(_tamam(a) for a in KARAKTER))


def kurulu():
    return bool(resim.motor() and all(_tamam(a) for a in MODEL))


PARCA = 32 << 20


def _ozet(p, bek):
    """Özetin türü beklenenin uzunluğundan: 64 harf SHA-256, 128 harf SHA-512."""
    z = hashlib.sha512() if len(bek) == 128 else hashlib.sha256()
    with open(p, "rb") as f:
        for v in iter(lambda: f.read(1 << 22), b""):
            z.update(v)
    return z.hexdigest()


def _durum(a):
    """Parça parça inen dosyanın biten parçaları."""
    try:
        return set(json.loads((KLASOR / (a + ".parcalar")).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return set()


def yuzde():
    """İnen kısım (telefonda «% kaç» için)."""
    t = sum(b for _, _, b in MODEL.values())
    return int(100 * sum(b if _tamam(a) else min(b, len(_durum(a)) * PARCA) for a, (_, _, b) in MODEL.items()) / t)


def indir(a, yaz=print, kol=8, dur=lambda: False):
    """Sekiz koldan, 32 MB'lık parçalarla (24.12: tek kol saniyede 0,85 MB geliyordu, 28 GB dokuz saat sürerdi). Kesilirse biten parçalar durur; sonunda özet denetlenir."""
    import threading
    from .iso import UA
    adres, oz, boy = _kunye(a)
    h = KLASOR / a
    y, dp = h.with_name(h.name + ".iniyor"), KLASOR / (a + ".parcalar")
    h.parent.mkdir(parents=True, exist_ok=True)
    ys = h.with_name(h.name + ".yarim")
    if ys.is_file():      # tek koldan inmiş baş kısım boşa gitmesin
        n0 = min(ys.stat().st_size, boy) // PARCA
        if not y.is_file() and n0:
            with open(ys, "r+b") as f:
                f.truncate(boy)
            os.replace(ys, y)
            dp.write_text(json.dumps(list(range(n0))), encoding="utf-8")
        ys.unlink(missing_ok=True)
    bitti = _durum(a) if y.is_file() and y.stat().st_size == boy else set()
    if not y.is_file() or y.stat().st_size != boy:
        with open(y, "wb") as f:
            f.truncate(boy)
    n = -(-boy // PARCA)
    kalan, kilit, hata, t0, inen = [i for i in range(n) if i not in bitti], threading.Lock(), [0, ""], time.time(), [0]

    def isci():
        while True:
            with kilit:
                if not kalan or hata[0] > 60 or dur():
                    return
                i = kalan.pop(0)
            bas, son = i * PARCA, min(boy, (i + 1) * PARCA)
            try:
                r = urllib.request.urlopen(urllib.request.Request(adres, headers=dict(UA, Range="bytes=%d-%d" % (bas, son - 1))), timeout=60)
                if r.status != 206:
                    raise OSError("parçalı indirme desteklenmiyor (%s)" % r.status)
                yer = bas
                with r, open(y, "r+b") as f:
                    f.seek(bas)
                    for v in iter(lambda: r.read(1 << 18), b""):
                        if dur():
                            raise OSError("durduruldu")
                        f.write(v)
                        yer += len(v)
                        inen[0] += len(v)
                if yer != son:
                    raise OSError("parça eksik geldi")
                with kilit:
                    bitti.add(i)
                    g = dp.with_name(dp.name + ".yeni")
                    g.write_text(json.dumps(sorted(bitti)), encoding="utf-8")
                    os.replace(g, dp)
                    hata[0] = max(0, hata[0] - 2)
                    yaz("%s %%%d (%.1f MB/sn)" % (h.name, 100 * len(bitti) / n, inen[0] / 1e6 / max(1, time.time() - t0)))
            except (OSError, http.client.HTTPException) as e:
                with kilit:
                    kalan.append(i)
                    hata[0] += 1
                    hata[1] = str(e)
                time.sleep(min(20, 1 + hata[0]))
    l = [threading.Thread(target=isci, daemon=True) for _ in range(kol)]
    for x in l:
        x.start()
    for x in l:
        x.join()
    if len(bitti) < n:
        raise Hata("indirme yarım kaldı (%%%d): %s; kaldığı yerden sürer" % (100 * len(bitti) / n, hata[1][:150]))
    if _ozet(y, oz) != oz:
        y.unlink()
        dp.unlink(missing_ok=True)
        raise Hata("%s bozuk indi (özet tutmadı); silindi, baştan inecek" % h.name)
    os.replace(y, h)
    dp.unlink(missing_ok=True)


def kur(yaz=print, dur=lambda: False, kume=None):
    if not resim.motor():
        resim.kur(yaz)
    M_ = MODEL if kume is None else kume
    kalan = [a for a in M_ if not _tamam(a)]
    if not kalan:
        yaz("✔ %s zaten kurulu" % ("hareketli video" if kume is None else "karakter modeli"))
        return
    KLASOR.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(str(KLASOR)).free < sum(M_[a][2] for a in kalan) + 20 * 1024 ** 3:
        raise Hata("diskte yer az; %.0f GB boş yer gerekli" % (sum(M_[a][2] for a in kalan) / 1024 ** 3 + 20))
    for a in sorted(kalan, key=lambda x: M_[x][2]):      # küçükler önce
        yaz("• %s iniyor (%.1f GB)" % (Path(a).name, M_[a][2] / 1e9))
        indir(a, yaz, dur=dur)
    yaz("✔ %s hazır" % ("hareketli video" if kume is None else "karakter modeli"))


# ------------------------------------------------------------------ ölçüm
def hareket(p, kare_sn=4, en=240):
    """Kamera kayması / yakınlaşması çıkarıldıktan sonra karenin yüzde kaçı değişiyor? Döner: {"alan", "donuk", "kare"} ya da None (açılamadı)."""
    import cv2
    import numpy as np
    c = cv2.VideoCapture(str(p))
    f = c.get(cv2.CAP_PROP_FPS) or 24
    adim, once, l, i = max(1, round(f / kare_sn)), None, [], 0
    while c.grab():
        if i % adim == 0:
            ok, k = c.retrieve()
            if not ok:
                break
            g = cv2.cvtColor(k, cv2.COLOR_BGR2GRAY)
            g = cv2.resize(g, (en, max(16, round(g.shape[0] * en / g.shape[1]))), interpolation=cv2.INTER_AREA)
            if once is not None:
                w = np.float32([[1, 0, 0], [0, 1, 0]])
                a = cv2.goodFeaturesToTrack(once, 300, .01, 6)
                if a is not None and len(a) > 8:
                    b, s, _ = cv2.calcOpticalFlowPyrLK(once, g, a, None)
                    s = s.ravel() == 1
                    if s.sum() > 8:
                        m, _ = cv2.estimateAffinePartial2D(a[s], b[s], ransacReprojThreshold=1.0)
                        w = m.astype(np.float32) if m is not None else w
                y = cv2.warpAffine(once, w, (g.shape[1], g.shape[0]), borderMode=cv2.BORDER_REPLICATE)
                d = cv2.absdiff(cv2.GaussianBlur(y, (0, 0), 1.2), cv2.GaussianBlur(g, (0, 0), 1.2))[8:-8, 8:-8]
                l.append(float((d > 10).mean() * 100))
            once = g
        i += 1
    c.release()
    if not l:
        return None
    o = float(np.median(l))
    return {"alan": round(o, 2), "donuk": o < DURGUN, "kare": i, "hareketli_yuzde": round(float((np.array(l) > 1).mean() * 100))}


# ------------------------------------------------------------------ motor ayarı: bu kartta gerçekten görüntü üreten bayraklar
# 2.9.4 (iş 204): motor hata vermeden bembeyaz, sesi patlak video üretti (hesap taşması). Hangi ayarın çalıştığı küçük bir denemeyle bulunur ve saklanır.
AYARLAR = [("yazı kodlayıcı ayrı", ["--mmap", "--flash-attn", "auto,te=off"]), ("özgün", ["--mmap", "--flash-attn", "auto"]), ("ölçekli hesap", ["--mmap", "--flash-attn", "auto", "--linear-scale", "0.0078125", "--attn-scale", "0.0078125"]),
           ("belleğe eşlemesiz", ["--flash-attn", "auto,te=off"]),
           ("yazı ve görüntü çözücü ayrı", ["--mmap", "--flash-attn", "auto,te=off,vae=off"]), ("yazı kodlayıcı işlemcide", ["--mmap", "--flash-attn", "auto,te=off", "--backend", "te=cpu"]),
           ("hızlı dikkat kapalı", ["--mmap", "--flash-attn", "off"]), ("eski", ["--mmap", "--flash-attn", "on"])]


def _ayar_dosya():
    return KLASOR / "motor-ayari.json"


def motor_ayari():
    try:
        d = json.loads(_ayar_dosya().read_text(encoding="utf-8"))
        if d.get("motor") == etiket() and isinstance(d.get("ek"), list):
            return d["ek"]
    except (OSError, ValueError):
        pass
    return AYARLAR[0][1]


def bos_mu(p):
    """Görüntü var mı: bembeyaz, simsiyah ya da dümdüz mü? Döner: (boş mu, ölçü)"""
    import cv2
    c, l = cv2.VideoCapture(str(p)), []
    n = int(c.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    for i in sorted({0, 1, n // 3, n // 2, 2 * n // 3, max(0, n - 2)}):
        c.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, k = c.read()
        if ok:
            l.append((float(k.std()), float(k.mean())))
    c.release()
    if not l:
        return True, "açılamadı"
    duz = sum(s < 6 for s, _ in l)
    return duz >= max(1, len(l) / 2), "sapma %.0f, parlaklık %.0f" % (sorted(s for s, _ in l)[len(l) // 2], sorted(m for _, m in l)[len(l) // 2])


def ayar_bul(soyle=lambda m: None, iptal=lambda: False, denenen=None):
    """Bilinen ayarları küçük bir sahneyle (256×448, 25 kare) sırayla dener; görüntü üreten ilk ayarı saklar. Döner: ayarın adı ya da None. Ekran kartı boşaltılmış olmalı."""
    d = KLASOR / "ayar-deneme"
    d.mkdir(parents=True, exist_ok=True)
    not_ = []
    try:
        for ad, ek in AYARLAR:
            if ek == denenen or iptal():
                continue
            c = d / ("a" + uzanti())
            c.unlink(missing_ok=True)
            t0 = time.time()
            kod, e = _kos(komut("A golden crusty loaf of bread on a wooden table, steam rises, the camera slowly moves closer.", c, "dikey", 1, 7, taslak=True, ek=ek, olcu=(256, 448)), 420, iptal)
            if kod or not c.is_file():
                h = [x for x in e.splitlines() if re.search(r"(?i)\[E\]|error|failed|unknown", x)]
                not_.append("%s: çalışmadı (%s)" % (ad, " / ".join(h[-1:])[:140]))
                continue
            b, o = bos_mu(c)
            not_.append("%s: %s (%s, %.0f sn)" % (ad, "boş" if b else "GÖRÜNTÜ VAR", o, time.time() - t0))
            soyle("🔧 Video motoru ayarı deneniyor — " + not_[-1])
            if not b:
                _ayar_dosya().write_text(json.dumps({"motor": etiket(), "ad": ad, "ek": ek, "not": not_, "tarih": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False, indent=1), encoding="utf-8")
                return ad
        (KLASOR / "motor-ayari-olmadi.json").write_text(json.dumps({"motor": etiket(), "not": not_, "tarih": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False, indent=1), encoding="utf-8")
        return None
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ------------------------------------------------------------------ üretim
def komut(istem, cikti, boyut, sure, tohum, ilk=None, son=None, taslak=False, kucult=0, ek=None, olcu=None):
    n = max(25, min(241, round(sure * KARE_SN / 8) * 8 + 1))      # model 8n+1 kare ister; en çok 10 sn
    g, y = TABAN[boyut] if taslak else taban(boyut, n, kucult)
    k = [str(motor()), "-M", "vid_gen", "--diffusion-model", str(KLASOR / "ltx-2.3-22b-distilled-1.1-Q5_K_M.gguf"), "--vae", str(KLASOR / "ltx-2.3-22b-distilled_video_vae.safetensors"),
         "--audio-vae", str(KLASOR / "ltx-2.3-22b-distilled_audio_vae.safetensors"), "--llm", str(KLASOR / "gemma-3-12b-it-qat-UD-Q4_K_XL.gguf"),
         "--embeddings-connectors", str(KLASOR / "ltx-2.3-22b-distilled_embeddings_connectors.safetensors"), "--cfg-scale", "1", "--steps", "8", "--sigmas", SIGMA, "--sampling-method", "euler",
         "-W", str(g), "-H", str(y), "--video-frames", str(n), "--fps", str(KARE_SN), "--offload-to-cpu", "--vae-tiling", "--temporal-tiling", "-s", str(tohum), "-p", istem] + list(motor_ayari() if ek is None else ek)
    if olcu:
        k[k.index("-W") + 1], k[k.index("-H") + 1] = str(olcu[0]), str(olcu[1])
    if ilk:
        k += ["-i", str(ilk)]
    if son:
        k += ["--end-img", str(son)]
    if not taslak:
        k += ["--hires", "--hires-upscalers-dir", str(KLASOR / "buyutucu"), "--hires-upscaler", "ltx-2.3-spatial-upscaler-x2-1.1", "--hires-steps", "3", "--hires-sigmas", SIGMA2]
    if str(cikti).lower().endswith(".avi"):
        k += ["--compression-quality", "97"]
    return k + ["-o", str(cikti)]


def duzenle(istem, refler, cikti, g, y, tohum, sure=900, iptal=lambda: False):
    """Referans resimlerdeki kişileri / yeri koruyarak yeni kare çizer. Ekran kartı önceden boşaltılmış olmalı."""
    d = KLASOR / "karakter"
    k = [str(resim.motor()), "--diffusion-model", str(d / "duzenle.gguf"), "--vae", str(d / "qwen_image_vae.safetensors"), "--llm", str(d / "yazi.gguf"), "--llm_vision", str(d / "goz.gguf"), "--lora-model-dir", str(d),
         "--cfg-scale", "1", "--steps", "4", "--sampling-method", "euler", "--flow-shift", "3", "--model-args", "qwen_image_zero_cond_t=true", "--offload-to-cpu", "--mmap", "--flash-attn", "on",
         "-W", str(g), "-H", str(y), "-s", str(tohum), "-p", " ".join(istem.split()) + "<lora:hizli:1>"]
    for r in refler[:3]:
        k += ["-r", str(r)]
    kod, e = _kos(k + ["-o", str(cikti)], sure, iptal)
    if kod or not Path(cikti).is_file():
        h = [x for x in e.splitlines() if re.search(r"(?i)error|failed|out of memory|unknown|cannot", x)]
        raise Hata("Karakterli kare çizilemedi: %s" % (" / ".join(h[-2:])[:300] or "kod %s" % kod))


def _kos(k, sure, iptal=lambda: False, env=None):
    """Motoru çalıştırır; çıktı günlüğe akar. Süre dolarsa ya da iş bırakılırsa motor kapatılır."""
    ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
    g, t0 = ayar.GUNLUK / "canli.log", time.time()
    with open(g, "wb") as f:
        su = surec.Surec(k, stdout=f, stderr=subprocess.STDOUT, creationflags=resim.PENCERESIZ, cwd=str(Path(k[0]).parent), stdin=subprocess.DEVNULL, env=dict(os.environ, **(env or {})))
        p = su.p
        try:
            while p.poll() is None:
                if iptal():
                    raise Hata("Yarıda bırakıldı.")
                if time.time() - t0 > sure:
                    raise Hata("Sahne %d dakikada bitmedi." % (sure / 60))
                time.sleep(.3)
        finally:
            su.bitir()
            p.wait(30)
    return p.returncode, g.read_text(encoding="utf-8", errors="replace")[-60000:]


def kare_uydur(p, boyut, hedef):
    """Resmi sahnenin en-boy oranına ortadan kırpıp küçültür (motor resmi esnetebiliyor)."""
    from PIL import Image, ImageOps
    g, y = [2 * x for x in TABAN[boyut]]
    with Image.open(p) as im:
        ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (g, y), Image.LANCZOS).save(hedef)
    return hedef


_SADE = {"GGML_CUDA_DISABLE_FUSION": "1", "GGML_CUDA_DISABLE_CUTE_FATTN": "1", "GGML_CUDA_DISABLE_CUTLASS_FATTN": "1"}
# Motor çökerse (bellek yetmezliği değil) aynı boyda sırayla daha korumalı çalıştırma: (ad, ek bayrak, ortam)
# İş 211-212: çökme rastgele geliyor ve önden yükleme açıkken çok daha sık; kapalıyken büyütmeli tam boy sahne 138 sn'de bitti. Yine çökerse hazır gelen başka dikkat çekirdeği denenir.
KALKAN = [("önden yükleme kapalı", ["--disable-prefetch"], {}), ("ikinci dikkat çekirdeği", ["--disable-prefetch", "--sage-attn"], {}), ("aynı ayarla bir daha", ["--disable-prefetch"], {}),
          ("hızlı dikkat kapalı", ["--disable-prefetch", "--flash-attn", "off"], _SADE)]


def _kalkanlar():
    return KALKAN if etiket() == VIDEO_ETIKET else [("", [], {}), ("sade çekirdekler", [], _SADE)]      # eski motor yeni bayrakları tanımaz


def basamak(yeni=None, alan="basamak", en_cok=3):
    """Bu kartta en son çalışan boy basamağı (0 = iki aşamalı büyütme, 1-3 = doğrudan büyük, orta, küçük); her sahnede baştan çökmesin. alan="kalkan3": en son çalışan koruma."""
    try:
        d = json.loads(_ayar_dosya().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {"motor": etiket(), "ad": AYARLAR[0][0], "ek": AYARLAR[0][1]}
    if d.get("motor") != etiket():
        d = {"motor": etiket(), "ad": AYARLAR[0][0], "ek": AYARLAR[0][1]}
    if yeni is not None and d.get(alan) != yeni:
        d[alan] = yeni
        KLASOR.mkdir(parents=True, exist_ok=True)
        _ayar_dosya().write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return min(len(_kalkanlar()) - 1 if alan == "kalkan3" else en_cok, max(0, int(d.get(alan) or 0)))


def _cokme_yaz(e, boy, kalkan, kod):      # ekran kartının kendi hâli: kart.py (gunluk/kart.json)
    """Motor her çalışmada günlüğü baştan yazar; çökmenin hangi aşamada olduğu kaybolmasın."""
    try:
        l = [x.strip()[:200] for x in re.split(r"[\r\n]+", e) if x.strip() and not re.search(r"tensors|memory-mapped|####|it/s", x)][-14:]
        g = ayar.GUNLUK / "canli-cokme.log"
        if g.is_file() and g.stat().st_size > 400_000:
            g.unlink()
        with open(g, "a", encoding="utf-8") as f:
            f.write("==== %s · boy %s · %s · kod %s\n%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), boy or "iki aşamalı", kalkan or "olağan", kod, "\n".join(l)))
    except OSError:
        pass


BELLEK = re.compile(r"(?i)out of memory|failed to allocate|alloc.*fail|cudaMalloc|cannot make enough memory|failed during weight preparation")


def yap(istem, cikti, ilk=None, son=None, sure=5, boyut="dikey", tohum=None, taslak=False, deneme=2, soyle=lambda m: None, sinir=2400, iptal=lambda: False):
    """Bir sahne üretir. Ekran kartı ÖNCEDEN boşaltılmış olmalı (film.py / arac yapar). Döner: {"yol", "sure", "tohum", "hareket", "taslak", "uretim_sn"}"""
    from .. import medya
    istem = " ".join(str(istem or "").split())
    if len(istem) < 10:
        raise Hata("Sahnede ne olacağı yazılmamış.")
    u = resim.uygun_mu(istem)
    if u:
        raise Hata(u)
    if not kurulu():
        raise Hata("Hareketli video modeli daha inmedi (%% %d)." % yuzde())
    boyut = boyut if boyut in TABAN else "dikey"
    c = Path(cikti)
    c.parent.mkdir(parents=True, exist_ok=True)
    t0, iyi, sorun, ayarlandi = time.time(), None, "", False
    ara = c.parent / (".uretim-%s" % c.stem)
    ara.mkdir(exist_ok=True)
    try:
        i1 = kare_uydur(ilk, boyut, ara / "ilk.png") if ilk else None
        i2 = kare_uydur(son, boyut, ara / "son.png") if son else None
        for n in range(max(1, deneme)):
            t = int(tohum) + n * 7919 if tohum not in (None, "") else random.randrange(1, 2 ** 31)
            ham = ara / ("ham%d%s" % (n, uzanti()))
            ek = "" if n == 0 else " The scene is alive with clear, continuous, natural motion from the first frame to the last."
            # sırayla: iki aşamalı (büyütmeli) → doğrudan büyük → orta → küçük. Bellek yetmezse, motor çökerse ya da görüntü boşsa sıradakine geçilir; çalışan basamak hatırlanır.
            BAS, KL = [None] + DOGRUDAN[boyut], _kalkanlar()
            i_, k_ = 3 if taslak else basamak(), basamak(alan="kalkan3")
            k0 = k_
            while True:
                ham.unlink(missing_ok=True)
                kod, e = _kos(komut(istem + ek, ham, boyut, sure, t, i1, i2, bool(BAS[i_]), olcu=BAS[i_]) + KL[k_][1], sinir, iptal, KL[k_][2])
                olmadi = bool(kod) or not ham.is_file() or ham.stat().st_size < 5000
                bos = not olmadi and bos_mu(ham)
                if not olmadi and not bos[0]:
                    break
                h = [x for x in e.splitlines() if re.search(r"(?i)error|failed|out of memory|unknown|cannot", x)] if olmadi else []
                if olmadi:
                    _cokme_yaz(e, BAS[i_], KL[k_][0], kod)
                sorun = "motor üretemedi: %s" % (" / ".join(h[-2:])[:300] or "kod %s" % kod) if olmadi else "video motoru bu bilgisayarda boş görüntü üretiyor (%s); denenen ayarlar canli\\motor-ayari-olmadi.json dosyasında" % bos[1]
                if bos and bos[0] and not ayarlandi:      # hesap taştı: çalışan ayar bulunur, aynı basamak yeniden denenir
                    ayarlandi = True
                    soyle("Motor boş (düz renk) görüntü üretti (%s); çalışan ayar aranıyor." % bos[1])
                    ad = ayar_bul(soyle, iptal, motor_ayari())
                    if not ad:
                        raise Hata(sorun)
                    soyle("Video motoru «%s» ayarıyla çalışıyor; sahne yeniden üretiliyor." % ad)
                    continue
                if not (olmadi and BELLEK.search(e)) and k_ < len(KL) - 1 and not iptal():      # çöktü: önce aynı boy, daha korumalı
                    k_ += 1
                    soyle(("Video motoru çöktü" if olmadi else "Görüntü boş çıktı") + "; aynı boy «%s» ile yeniden deneniyor." % KL[k_][0])
                    continue
                if i_ == 3 or iptal():
                    break
                i_ += 1
                k_ = k0      # yeni boyda korumalar baştan
                soyle(("Ekran kartının belleği bu boya yetmedi; " if BELLEK.search(e) else "Bu boyda olmadı; ") + "sahne doğrudan %d×%d çiziliyor." % BAS[i_])
            taslak = i_ == 3
            if olmadi or bos[0]:
                continue
            basamak(i_)
            basamak(k_, "kalkan3")
            g, y = SON[boyut]
            r = subprocess.run([medya.ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(ham), "-vf", "scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d,format=yuv420p" % (g, y, g, y),
                                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-r", str(KARE_SN), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(ara / "son.mp4")],
                               capture_output=True, timeout=900, creationflags=resim.PENCERESIZ)
            if r.returncode:
                sorun = "mp4'e çevrilemedi: %s" % r.stderr.decode("utf-8", "replace")[-200:]
                continue
            o = hareket(ara / "son.mp4")
            v = {"yol": str(c), "sure": medya.sure_sn(ara / "son.mp4"), "tohum": t, "hareket": o, "taslak": taslak}
            if o and (iyi is None or o["alan"] > iyi["hareket"]["alan"]):
                os.replace(ara / "son.mp4", c)
                iyi = v
            if o and not o["donuk"]:
                break
            soyle("Sahne resim gibi durgun çıktı (hareket %s); yeniden üretiyorum." % (o or {}).get("alan"))
    finally:
        shutil.rmtree(ara, ignore_errors=True)
    if not iyi:
        raise Hata(sorun or "Sahne üretilemedi.")
    iyi["uretim_sn"] = round(time.time() - t0)
    return iyi


def main(a):
    al = lambda x, v=None: a[a.index(x) + 1] if x in a else v      # noqa: E731
    try:
        if a[:1] == ["kur"]:
            kur(lambda m: print(m, flush=True))
            return 0
        if a[:1] == ["hareket"] and len(a) == 2:
            o = hareket(a[1])
            print("✘ açılamadı" if not o else "%s hareket %.2f%s" % ("✘ DURGUN: bu video değil, yakınlaştırılmış resim;" if o["donuk"] else "✔ gerçek hareket var;", o["alan"], ""))
            return 0 if o and not o["donuk"] else 1
        if a[:1] == ["yap"] and len(a) > 1:
            ok, neden = resim._kart("birak")
            if not ok:
                raise Hata("Ekran kartı boşaltılamadı: %s" % neden)
            try:
                v = yap(a[1], al("--cikti", "sahne.mp4"), al("--resim"), al("--son"), float(al("--sure", 5)), al("--boyut", "dikey"), al("--tohum"), "--taslak" in a, soyle=lambda m: print("• " + m, flush=True))
            finally:
                resim._kart("al")
            print("✔ " + json.dumps(v, ensure_ascii=False))
            return 0
    except (Hata, OSError, RuntimeError, ValueError, IndexError) as e:
        print("✘ %s" % e)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))

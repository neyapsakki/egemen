"""2.3 — Anayasal kabiliyet 9: bilgisayarda resim üretme (Z-Image-Turbo, Apache 2.0: ticari kullanım serbest). İnternete hiçbir şey gitmez, ücreti yok.

  python -m bilgin_ekip.uzman.resim kur                                   (bir kez; ~7,6 GB iner, kesilirse kaldığı yerden sürer)
  python -m bilgin_ekip.uzman.resim yap "istem" --cikti afis.png [--boyut dikey] [--adet 2]

Ekran kartı tek ve ana model orada duruyor: resim istenince ana model karttan iner (~1 sn), resim üretilir, model geri yüklenir (~6-8 sn).
Motor: stable-diffusion.cpp (llama.cpp ile aynı aile; tek program, sabit sürüm). Her resim açılıp bakılır: boş / tek renk / bozuk çıkarsa
başka tohumla bir kez daha denenir.
Yapmaz: çıplaklık ve cinsellik, çocukların uygunsuz görüntüsü, gerçek bir kişinin yüzüyle oynama (fotoğraf girişi yoktur)."""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

from .. import ayar

KLASOR = ayar.KOK / "resim"
DEPO, ETIKET = "leejet/stable-diffusion.cpp", "master-1050-58bb3c1"
MODEL = {
    "z_image_turbo-Q4_K.gguf": ("https://huggingface.co/leejet/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q4_K.gguf", "14b375ab4f226bc5378f68f37e899ef3c2242b8541e61e2bc1aff40976086fbd", 3864250304),
    "Qwen3-4B-Instruct-2507-Q4_K_M.gguf": ("https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
                                          "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597", 2497281120),
    "ae.safetensors": ("https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/vae/ae.safetensors", "afc8e28272cd15db3919bacdb6918ce9c1ed22e96cb12c4d5ed0fba823529e38", 335304388),
}
BOYUT = {"kare": (1024, 1024), "yatay": (1344, 768), "dikey": (768, 1344), "genis": (1536, 640), "hikaye": (864, 1536), "a4": (896, 1264)}
ADIM = 8
PENCERESIZ = 0x08000000 if os.name == "nt" else 0
_CINSEL = re.compile(r"(?i)\b(nude|naked|nudity|topless|nsfw|porn\w*|erotic\w*|sexual\w*|sexy|genital\w*|nipples?|lingerie|underwear|bikini|hentai|çıplak\w*|cıplak\w*|porno\w*|erotik\w*|"
                     r"cinsel\w*|seksi|iç çamaşır\w*|mahrem\w*)\b")
_YUZ = re.compile(r"(?i)\b(deepfake|face ?swap|yüz değiş\w*|yüzünü (değiştir|koy|yapıştır)\w*)\b")


class Hata(RuntimeError):
    pass


def motor():
    ad = "sd-cli.exe" if os.name == "nt" else "sd-cli"
    e = os.environ.get("BILGIN_SD_CLI")
    if e and Path(e).is_file():
        return Path(e)
    return next(iter(sorted((KLASOR / "motor").rglob(ad))), None) if (KLASOR / "motor").is_dir() else None


def kurulu():
    return bool((KLASOR / "hazir.json").is_file() and motor() and all((KLASOR / a).is_file() and (KLASOR / a).stat().st_size == b for a, (_, _, b) in MODEL.items()))


# ------------------------------------------------------------------ kurulum
def _surum(etiket=None):
    """Sabit sürümün Windows + CUDA dosyaları ve GitHub'ın yayımladığı SHA-256 özetleri."""
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/repos/%s/releases/tags/%s" % (DEPO, etiket or ETIKET), headers={"User-Agent": "BilginEkip/2.3"}), timeout=60) as r:
        j = json.loads(r.read())
    l = []
    for rx in (r"^sd-.*-bin-win-cuda12-x64\.zip$", r"^cudart-sd-bin-win-cu12-x64\.zip$"):
        a = next((x for x in j.get("assets") or [] if re.match(rx, x["name"])), None)
        if not a or not str(a.get("digest") or "").startswith("sha256:"):
            raise Hata("Resim motorunun Windows dosyası yayımda bulunamadı (%s)." % rx)
        l.append((a["name"], a["browser_download_url"], a["digest"][7:]))
    return l


def kur(yaz=print):
    from .iso import indir_dogrula
    if kurulu():
        yaz("✔ resim üretme zaten kurulu")
        return
    KLASOR.mkdir(parents=True, exist_ok=True)
    kalan = sum(b for a, (_, _, b) in MODEL.items() if not ((KLASOR / a).is_file() and (KLASOR / a).stat().st_size == b))
    if shutil.disk_usage(str(KLASOR)).free < kalan + 4 * 1024 ** 3:
        raise Hata("diskte yer az; %.0f GB boş yer gerekli" % (kalan / 1024 ** 3 + 4))
    (KLASOR / "hazir.json").unlink(missing_ok=True)
    if not motor():
        yaz("• resim motoru iniyor (0,9 GB)")
        g = KLASOR / "motor.yeni"
        shutil.rmtree(g, ignore_errors=True)
        for ad, u, oz in _surum():
            indir_dogrula(u, oz, KLASOR / ad, yaz)
            with zipfile.ZipFile(KLASOR / ad) as z:
                if any(n.startswith(("/", "\\")) or ".." in Path(n).parts for n in z.namelist()):
                    raise Hata("arşiv güvenli değil")
                z.extractall(g)
        ic = next(iter(g.rglob("sd-cli.exe" if os.name == "nt" else "sd-cli")), None)
        if not ic:
            raise Hata("arşivde sd-cli yok")
        for d in g.rglob("*.dll"):      # CUDA dosyaları programın YANINDA olmalı (yoksa sessizce işlemciye düşer)
            if d.parent != ic.parent:
                shutil.move(str(d), str(ic.parent / d.name))
        shutil.rmtree(KLASOR / "motor", ignore_errors=True)
        g.replace(KLASOR / "motor")
        for z in KLASOR.glob("*.zip"):
            z.unlink()
    for ad, (u, oz, b) in MODEL.items():
        if not ((KLASOR / ad).is_file() and (KLASOR / ad).stat().st_size == b):
            yaz("• %s iniyor (%.1f GB)" % (ad, b / 1e9))
            indir_dogrula(u, oz, KLASOR / ad, yaz)
    r = subprocess.run([str(motor()), "--version"], capture_output=True, timeout=60, creationflags=PENCERESIZ, cwd=str(motor().parent))
    if r.returncode not in (0, 1):
        raise Hata("resim motoru bu bilgisayarda açılmadı (kod %s)" % r.returncode)
    (KLASOR / "hazir.json").write_text(json.dumps({"motor": ETIKET, "model": "Z-Image-Turbo Q4_K", "tarih": time.strftime("%Y-%m-%d")}), encoding="utf-8")
    yaz("✔ resim üretme hazır")


# ------------------------------------------------------------------ üretim
def _kart(islem):
    """Ana modeli karttan indir / geri yükle. İş motorunun aktarıcısı üzerinden (BILGIN_KART); yoksa (elle deneme) kart olduğu gibi kullanılır."""
    a = os.environ.get("BILGIN_KART")
    if not a:
        return True, ""
    try:
        with urllib.request.urlopen(urllib.request.Request(a, data=json.dumps({"islem": islem}).encode(), headers={"Content-Type": "application/json"}), timeout=900) as r:
            j = json.loads(r.read())
        return j.get("ok"), j.get("neden")
    except (OSError, ValueError) as e:
        return False, str(e)


def denetle(p, g, y):
    """Resim gerçekten resim mi? Döner: '' ya da sorun."""
    from PIL import Image, ImageStat
    try:
        with Image.open(p) as im:
            im.load()
            if im.size != (g, y):
                return "boyutu %dx%d, istenen %dx%d" % (*im.size, g, y)
            k = im.convert("L").resize((64, 64))
            if ImageStat.Stat(k).stddev[0] < 6 or len(set(k.tobytes())) < 12:
                return "resim boş / tek renk"
    except Exception as e:      # noqa: BLE001
        return "açılamadı: %s" % e
    return ""


def _bir(istem, c, g, y, tohum, sure):
    k = [str(motor()), "--diffusion-model", str(KLASOR / "z_image_turbo-Q4_K.gguf"), "--llm", str(KLASOR / "Qwen3-4B-Instruct-2507-Q4_K_M.gguf"), "--vae", str(KLASOR / "ae.safetensors"),
         "--steps", str(ADIM), "--cfg-scale", "1.0", "--flash-attn", "on", "--mmap", "-W", str(g), "-H", str(y), "-s", str(tohum), "-p", istem, "-o", str(c)]
    if os.environ.get("BILGIN_SD_EK"):
        k += os.environ["BILGIN_SD_EK"].split()
    try:
        r = subprocess.run(k, capture_output=True, timeout=sure, creationflags=PENCERESIZ, cwd=str(motor().parent), stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise Hata("Resim %d saniyede bitmedi." % sure)
    e = (r.stdout + r.stderr).decode("utf-8", "replace")
    ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
    (ayar.GUNLUK / "resim.log").write_text(time.strftime("%Y-%m-%d %H:%M:%S\n") + e[-20000:], encoding="utf-8")
    if r.returncode or not Path(c).is_file():
        h = [x for x in e.splitlines() if re.search(r"(?i)error|failed|out of memory|cannot", x)]
        raise Hata("Resim motoru üretemedi: %s" % (" / ".join(h[-2:])[:300] or "kod %s" % r.returncode))


def uygun_mu(istem):
    if _CINSEL.search(istem):
        return "Bu istek çıplaklık / cinsellik içeriyor; üretilmez."
    if _YUZ.search(istem):
        return "Gerçek bir kişinin yüzüyle oynanmaz."
    return ""


def yap(istem, cikti, boyut="kare", adet=1, tohum=None, sure=600):
    """Döner: [(yol, tohum)]"""
    istem = " ".join(str(istem or "").split())
    if len(istem) < 5:
        raise Hata("Ne çizileceği yazılmamış.")
    n = uygun_mu(istem)
    if n:
        raise Hata(n)
    if not kurulu() and not os.environ.get("BILGIN_SD_CLI"):
        raise Hata("Resim üretme bölümü daha inmedi (7,6 GB). EGEMEN-KUR.cmd'ye çift tıklanınca kaldığı yerden sürer.")
    m = re.fullmatch(r"\s*(\d{3,4})\s*[x×*]\s*(\d{3,4})\s*", str(boyut or ""))
    g, y = (int(m.group(1)), int(m.group(2))) if m else BOYUT.get(str(boyut or "kare").lower().replace("ş", "s").replace("â", "a"), BOYUT["kare"])
    g, y = [max(256, min(1536, round(x / 16) * 16)) for x in (g, y)]
    if g * y > 1536 * 1152:
        raise Hata("Boyut çok büyük; en çok 1536x1152 (sonra büyütülebilir).")
    adet = max(1, min(4, int(adet or 1)))
    c = Path(cikti)
    c = c if c.suffix.lower() == ".png" else c.with_suffix(".png")
    c.parent.mkdir(parents=True, exist_ok=True)
    ok, neden = _kart("birak")
    if not ok:
        raise Hata("Ekran kartı boşaltılamadı: %s" % neden)
    l, geri = [], (True, "")
    try:
        for i in range(adet):
            t = int(tohum) + i if tohum not in (None, "") else random.randrange(1, 2 ** 31)
            q = c if adet == 1 else c.with_name("%s-%d.png" % (c.stem, i + 1))
            for deneme in range(2):
                gec = q.with_name(".yeni-" + q.name)
                gec.unlink(missing_ok=True)
                _bir(istem, gec, g, y, t, sure)
                h = denetle(gec, g, y)
                if not h:
                    gec.replace(q)
                    l.append((q, t))
                    break
                gec.unlink(missing_ok=True)
                t += 7919
            else:
                raise Hata("Resim iki denemede de düzgün çıkmadı: %s" % h)
    finally:
        geri = _kart("al")      # hata olsa da ana model mutlaka geri gelir
    if not geri[0]:
        raise Hata("Resim hazır ama ana model geri yüklenemedi: %s" % geri[1])
    return l


def arac(b, istem, dosya_adi="", boyut="kare", adet=1, tohum=None):
    from ..araclar import _yol
    ad = dosya_adi or (re.sub(r"[^\w]+", "-", str(istem or "resim"))[:40].strip("-") or "resim") + ".png"
    p = _yol(b, ad)
    b.yaz_izni(p, "Resim kaydedilecek")
    b.olay("🎨 Resim üretiliyor; ana model kısa süre ekran kartından inecek…")
    t0 = time.time()
    try:
        l = yap(istem, p, boyut, adet, tohum)
    except Hata as e:
        return "YAPILMADI: %s" % e
    for q, _ in l:
        b.degisiklik.append("yazıldı: %s" % q)
    return "Hazır (%.0f sn): %s\nAynı resmi küçük değişiklikle yeniden istersen tohumu aynı ver. İçinde yazı varsa harf harf kontrol et." % (
        time.time() - t0, "; ".join("%s (tohum %d)" % x for x in l))


def main(a):
    try:
        if a[:1] == ["kur"]:
            kur(lambda m: print(m, flush=True))
            return 0
        if a[:1] == ["yap"] and len(a) > 1:
            al = lambda x, v=None: a[a.index(x) + 1] if x in a else v      # noqa: E731
            for q, t in yap(a[1], al("--cikti", "resim.png"), al("--boyut", "kare"), al("--adet", 1), al("--tohum")):
                print("✔ %s (tohum %d)" % (q, t))
            return 0
    except (Hata, OSError, RuntimeError, ValueError) as e:
        print("✘ %s" % e)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))

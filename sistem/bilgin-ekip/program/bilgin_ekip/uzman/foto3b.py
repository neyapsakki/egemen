"""Fotoğraftan 3 boyutlu model (GLB: telefonda döndürerek bakmak için; STL: 3 boyutlu yazıcı için).

  python -m bilgin_ekip.uzman.foto3b kur                          (bir kez; ~2,5 GB iner, kesilirse yeniden çalıştırılır)
  python -m bilgin_ekip.uzman.foto3b yap foto.jpg [--baski 80] [--hedef klasör]     (--baski: en uzun kenar kaç mm olsun)

Ekran kartını KULLANMAZ (ana yapay zekâ modeli orada duruyor); işlemcide yaklaşık bir dakika sürer. Tek fotoğraftan görünmeyen arka taraf
TAHMİNDİR: süs, oyuncak, maket, sunum için uygundur; ölçülü / birbirine geçen parça için değil (onun için «olculu-parca»)."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from .. import ayar

KLASOR = ayar.KOK / "foto3b"
KOD_SURUM = "f84354eb350eb07a108faf33a6bc564d455f9764"
KOD = {
    "tsr/models/isosurface.py": "342ffa62a02bf2d5093651b05dc2e71dd5a23fc2d78641c421d559ebe8bbc24c",
    "tsr/models/nerf_renderer.py": "847e4f7f1e767baec00c3c21a14103089ddd9019f5ecc46d0c62c2a62d518ca7",
    "tsr/models/network_utils.py": "aa903a3c4862aceeed3d86a803274821fadfc7d8daecb34e327482e6f972b4ab",
    "tsr/models/tokenizers/image.py": "0db17223e712c05fe05881c9a378bb8809f70fb225f7c9a414c97181dac7a60a",
    "tsr/models/tokenizers/triplane.py": "44811fbd53013d6f49e229ecfd0717f89dd8ebeb71608aeb1f8e5ed1d5e8e378",
    "tsr/models/transformer/attention.py": "0865a82cfd8bdca39cef543bbfa783e494244c43e8ce41ebfc9b5b452045eb11",
    "tsr/models/transformer/basic_transformer_block.py": "c497dfc3cf1ea9125645acff6906a4e1e10169c5154ccb1de850c63325fc1f49",
    "tsr/models/transformer/transformer_1d.py": "1205be249e8fd4308e9849451b84971050cca8f0b7f23850d8499174794079e7",
    "tsr/system.py": "ecd4f534a72935271271ff35cb0d309395ca52347458ea176a96f8773a49edfd",
    "tsr/utils.py": "17709177ca03261607a6582ed39f78e57de9d355f26535a251f2928ca01e7c2b",
}
AGIRLIK = {
    "model.ckpt": ("https://huggingface.co/stabilityai/TripoSR/resolve/main/model.ckpt", "429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee"),
    "config.yaml": ("https://huggingface.co/stabilityai/TripoSR/resolve/main/config.yaml", "74ca708ce086bf68e97709ea6b3d91f14717921c04691e84043f0eb8fcc68e62"),
}
DINO = "https://huggingface.co/facebook/dino-vitb16/resolve/main/config.json"      # yalnız yapı bilgisi; ağırlık model.ckpt'nin içinde
ARKA = ("https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx", "60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a")
PAKET = ["torch==2.16.0", "transformers==4.57.6", "einops==0.8.2", "omegaconf==2.4.0", "scikit-image==0.26.0", "trimesh==5.2.6", "pillow", "imageio", "rembg==2.0.95",
         "onnxruntime", "huggingface_hub<1", "scipy"]
UA = {"User-Agent": "BilginEkip/2.2"}
PENCERESIZ = 0x08000000 if os.name == "nt" else 0


def _py():
    return KLASOR / "ortam" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def kurulu():
    return (KLASOR / "hazir.json").is_file() and _py().is_file()


def _dogru(p, oz):
    if not p.is_file():
        return False
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest() == oz


def kur(yaz=print):
    from .iso import indir_dogrula
    if shutil.disk_usage(str(ayar.KOK)).free < 8 * 1024 ** 3:
        raise RuntimeError("diskte en az 8 GB boş yer gerekli")
    KLASOR.mkdir(parents=True, exist_ok=True)
    (KLASOR / "hazir.json").unlink(missing_ok=True)
    if not _py().is_file():
        yaz("• ayrı çalışma ortamı kuruluyor")
        subprocess.run([sys.executable, "-m", "venv", str(KLASOR / "ortam")], check=True, creationflags=PENCERESIZ)
    yaz("• paketler kuruluyor")
    subprocess.run([str(_py()), "-m", "pip", "install", "-q", "--disable-pip-version-check", *PAKET, "--extra-index-url", "https://download.pytorch.org/whl/cpu"],
                   check=True, creationflags=PENCERESIZ)
    for ad, oz in KOD.items():
        indir_dogrula("https://huggingface.co/spaces/stabilityai/TripoSR/resolve/%s/%s" % (KOD_SURUM, ad), oz, KLASOR / "kod" / ad, lambda m: None)
    yaz("• model iniyor (1,7 GB)")
    for ad, (u, oz) in AGIRLIK.items():
        indir_dogrula(u, oz, KLASOR / ad, yaz)
    (KLASOR / "dino").mkdir(exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(DINO, headers=UA), timeout=60) as r:
        v = r.read()
    json.loads(v)
    (KLASOR / "dino" / "config.json").write_bytes(v)
    yaz("• arka plan ayırma modeli iniyor (180 MB)")
    indir_dogrula(ARKA[0], ARKA[1], KLASOR / "arka" / "isnet-general-use.onnx", yaz)
    (KLASOR / "hazir.json").write_text(json.dumps({"surum": "TripoSR", "kod": KOD_SURUM}), encoding="utf-8")
    yaz("✔ fotoğraftan 3 boyut hazır")


def yap(resim, hedef=None, baski_mm=0, sure=900):
    if not kurulu():
        raise RuntimeError("Fotoğraftan 3 boyut kurulu değil. Kurmak için: FOTO-3B-KUR.cmd (bir kez, ~2,5 GB iner).")
    resim = Path(resim).resolve()
    if not resim.is_file():
        raise RuntimeError("resim yok: %s" % resim)
    ad = re.sub(r"[^\w\-]+", "-", resim.stem).strip("-")[:40] or "model"
    hedef = Path(hedef or resim.parent).resolve()
    r = subprocess.run([str(_py()), "-W", "ignore", str(Path(__file__).with_name("_foto3b.py"))], input=json.dumps(
        {"klasor": str(KLASOR), "resim": str(resim), "hedef": str(hedef), "ad": ad, "baski_mm": baski_mm}).encode(), capture_output=True, timeout=sure,
        env=dict({k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}, PYTHONUTF8="1", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1"),
        creationflags=PENCERESIZ)
    satir = [x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("{")]
    if r.returncode or not satir:
        h = r.stderr.decode("utf-8", "replace")
        raise RuntimeError(next((x[6:] for x in h.splitlines() if x.startswith("HATA: ")), h[-500:]))
    return dict(json.loads(satir[-1]), klasor=str(hedef))


def main(a):
    if a[:1] == ["kur"]:
        kur(lambda m: print(m, flush=True))
        return 0
    if a[:1] == ["yap"] and len(a) > 1:
        try:
            b = yap(a[1], a[a.index("--hedef") + 1] if "--hedef" in a else None, float(a[a.index("--baski") + 1]) if "--baski" in a else 0)
        except RuntimeError as e:
            print("✘ %s" % e)
            return 1
        print("✔ %s · %d üçgen · %d sn%s" % (b["glb"], b["ucgen"], b["sure"], (" · baskı: %s (%s mm)%s" % (b["stl"], " × ".join("%g" % x for x in b["olcu"]),
              "" if b["su_gecirmez"] else " — su geçiriyor, «ucboyut onar» ile kapat")) if b.get("stl") else ""))
        for u in b["uyari"]:
            print("· " + u)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))

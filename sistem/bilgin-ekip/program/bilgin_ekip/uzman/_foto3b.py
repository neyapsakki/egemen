# Fotoğraftan 3 boyut — KENDİ ortamında (BilginEkip\foto3b\ortam) çalışır; doğrudan çağırmayın, foto3b.py kullanır.
# Model: TripoSR (Stability AI + Tripo, MIT). Yöntem kodu bize ait: arka plan ayırma, kadraj, yüzey çıkarma, temizleme, zemine oturtma.
import json
import sys
import time
import types
from pathlib import Path

g = json.loads(sys.stdin.read())
kl = Path(g["klasor"])
sys.path.insert(0, str(kl / "kod"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import trimesh  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402
from skimage import measure  # noqa: E402

tm = types.ModuleType("torchmcubes")      # derleme isteyen paket yerine scikit-image


def _yuzey(hacim, esik):
    v, f, _, _ = measure.marching_cubes(hacim.cpu().numpy(), esik)
    return torch.from_numpy(v[:, ::-1].copy()).float(), torch.from_numpy(f[:, ::-1].copy()).long()


tm.marching_cubes = _yuzey
sys.modules["torchmcubes"] = tm


def de(m):
    sys.stderr.write("· %s\n" % m)
    sys.stderr.flush()


def hazirla(yol):
    im = ImageOps.exif_transpose(Image.open(yol))
    if im.mode == "RGBA" and np.asarray(im)[..., 3].min() < 250:
        kes = im
    else:
        import os
        os.environ["U2NET_HOME"] = str(kl / "arka")
        import rembg
        im = im.convert("RGB")
        im.thumbnail((1600, 1600))
        kes = rembg.remove(im, session=rembg.new_session("isnet-general-use", providers=["CPUExecutionProvider"]))
    a = np.asarray(kes).copy()
    mas = a[..., 3] > 127
    et = measure.label(mas)
    if et.max() == 0:
        raise SystemExit("HATA: fotoğrafta öne çıkan bir nesne bulunamadı. Düz arka planda, tek nesne, yandan hafif yukarıdan çekilmiş fotoğraf deneyin.")
    buyuk = np.argmax(np.bincount(et.ravel())[1:]) + 1      # yalnız en büyük parça (arka plandaki lekeler gitsin)
    oran = float((et == buyuk).sum()) / mas.size
    a[..., 3] = np.where(et == buyuk, a[..., 3], 0)
    ys, xs = np.where(et == buyuk)
    p = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    kenar = ys.min() <= 2 or xs.min() <= 2 or ys.max() >= a.shape[0] - 3 or xs.max() >= a.shape[1] - 3
    b = int(max(p.shape[:2]) / 0.85)
    k = np.zeros((b, b, 4), np.uint8)
    y, x = (b - p.shape[0]) // 2, (b - p.shape[1]) // 2
    k[y:y + p.shape[0], x:x + p.shape[1]] = p
    f = k.astype(np.float32) / 255
    rgb = f[..., :3] * f[..., 3:] + 0.5 * (1 - f[..., 3:])      # model gri arka planla eğitildi
    uyari = []
    if kenar:
        uyari.append("nesne fotoğrafın kenarına değiyor; kesilen kısım tahmin edildi")
    if oran < 0.03:
        uyari.append("nesne fotoğrafta çok küçük; yakından çekilirse sonuç iyileşir")
    return Image.fromarray((rgb * 255).astype(np.uint8)), uyari


t0 = time.time()
de("arka plan ayrılıyor")
resim, uyari = hazirla(g["resim"])
de("model yükleniyor")
import huggingface_hub  # noqa: E402

huggingface_hub.hf_hub_download = lambda repo_id, filename, **k: str(Path(repo_id) / filename)      # dosya zaten burada
from omegaconf import OmegaConf  # noqa: E402
from tsr.system import TSR  # noqa: E402

dino = str(kl / "dino")
cfg = OmegaConf.load(str(kl / "config.yaml"))
cfg.image_tokenizer.pretrained_model_name_or_path = dino      # internet istemesin
OmegaConf.resolve(cfg)
m = TSR(cfg)
m.load_state_dict(torch.load(str(kl / "model.ckpt"), map_location="cpu", weights_only=True))
m.renderer.set_chunk_size(131072)
m.eval()
ayg = "cuda" if g.get("kart") and torch.cuda.is_available() else "cpu"
m.to(ayg)
de("3 boyut hesaplanıyor (%s)" % ("ekran kartı" if ayg == "cuda" else "işlemci"))
with torch.no_grad():
    kod = m([resim], device=ayg)
    ag = m.extract_mesh(kod, resolution=int(g.get("cozunurluk") or 256))[0]
de("temizleniyor")
parca = ag.split(only_watertight=False)
if len(parca) > 1:
    hac = [len(p.faces) for p in parca]
    ag = trimesh.util.concatenate([p for p, n in zip(parca, hac) if n >= 0.02 * max(hac)])
trimesh.smoothing.filter_taubin(ag, iterations=6)
if ag.volume < 0:
    ag.invert()
# model çıktısı Z yukarı, ön yüz +X. Baskı: Z yukarı, tabana oturur. GLB: Y yukarı.
ag.apply_translation([-ag.bounds.mean(axis=0)[0], -ag.bounds.mean(axis=0)[1], -ag.bounds[0][2]])
hedef = Path(g["hedef"])
hedef.mkdir(parents=True, exist_ok=True)
ad = g["ad"]
glb = ag.copy()
glb.apply_transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
glb.apply_scale((float(g.get("baski_mm") or 0) or 100.0) / 1000 / float(max(glb.extents)))      # gerçek boy bilinmez: baskı boyu ya da 10 cm
glb.export(str(hedef / (ad + ".glb")))
cik = {"glb": ad + ".glb", "ucgen": len(ag.faces), "su_gecirmez": bool(ag.is_watertight), "uyari": uyari, "sure": 0}
mm = float(g.get("baski_mm") or 0)
if mm:
    s = ag.copy()
    s.apply_scale(mm / float(max(s.extents)))
    s.export(str(hedef / (ad + ".stl")))
    cik["stl"] = ad + ".stl"
    cik["olcu"] = [round(float(x), 1) for x in s.extents]
cik["sure"] = round(time.time() - t0)
print(json.dumps(cik, ensure_ascii=False))

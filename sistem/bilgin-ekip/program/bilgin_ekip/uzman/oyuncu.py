"""2.9.69 — SİNEMA OYUNCUSU: aynı adam, aynı ses, sözü birebir ağzından çıkar.

* Görüntü + dudak: MiniMax-H3 «ref2va» (açık ağırlık; Topluluk Lisansı AB, İngiltere, G. Kore ve ABD dışında geçerli). En çok 9 resim (oyuncu, karşısındaki, mekân) ve 3 ses verilir; verilen sesi BİREBİR kullanıp dudağı ona göre oynatır. Kurulu video motoru (canli.VIDEO_ETIKET) çalıştırır.
* Ses: VoxCPM2 (Apache-2.0, 30 dil, Türkçe dahil, 48 kHz). Uydurma ses tarifle yaratılır, sonra her cümlede aynı sese sadık kalınır. Gerçek bir insanın sesi kopyalanmaz.
  python -m bilgin_ekip.uzman.oyuncu kur | durum
Kullanıcı 25.12.2026: «Bir sinema filmi gibi olsun. Bütün insanların ağzından çıkan sözler birebir aktarılsın.»"""
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

from .. import ayar
from . import canli, resim

log = logging.getLogger("ekip.oyuncu")
Hata = resim.Hata
_S, _H = "https://huggingface.co/openbmb/VoxCPM2/resolve/main/", "https://huggingface.co/unsloth/MiniMax-H3-GGUF/resolve/main/"
SES = {"oyuncu-ses/audiovae.pth": (_S + "audiovae.pth", "94b5d51e107e0507d4acc976cfdadb64edd6fd06d1f751dadbf2fd1594274bf1", 376951122),
       "oyuncu-ses/model.safetensors": (_S + "model.safetensors", "f7f964cfa9da23653baec6e6f7750719977ad944ed9f95fe52fe3a620506891d", 4580080592)}
SES_KUCUK = ("config.json", "special_tokens_map.json", "tokenization_voxcpm2.py", "tokenizer.json", "tokenizer_config.json")
GORUNTU = {"oyuncu/ses_cozucu.safetensors": (_H + "vae/minimax_h3_audio_vae_fp32.safetensors", "8e505d95dd1561d47abd43d4238fd40d9bb1ae9e147ed0a4cba778d76ae4db48", 605254808),
           "oyuncu/lora/hizli6.safetensors": ("https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/loras/pika_h3_flex_ref2va_v1_bf16.safetensors", "de3745ceb7d8d5c20898dd8fa3a05f1c0b00089ccd55297b2a8bab95c766b0e0", 1956172304),
           "oyuncu/goruntu_cozucu.safetensors": (_H + "vae/minimax_h3_video_vae_fp16.safetensors", "7c1f131492e7eddacaac9069a61b81bdd39de5cc96561e677c5eab1cdce5e522", 5207808496),
           "oyuncu/oyuncu.gguf": (_H + "minimax_h3_ref2va_pruned-Q6_K.gguf", "4a7a3b9103844ceec6d1d47c9c099f896770130201ea41d9f5d53bbbf274d0d4", 16554313824),
           "oyuncu/yazi.gguf": (_H + "qwen3vl_32b_minimax_h3-Q4_K_M.gguf", "11e6efe70a57ce7f4838c47bdbd1a1c4b8ce10e2b7747f1b065990b70f4b05fc", 18218065024)}
canli.DIGER.update(SES)
canli.DIGER.update(GORUNTU)
PAKET = ["torch==2.11.*", "torchaudio==2.11.*", "einops", "transformers>=4.57,<5", "safetensors", "soundfile", "librosa", "pydantic", "tqdm", "huggingface-hub"]


def _ortam():
    return ayar.KOK / "oyuncu-ses" / "ortam"


def _py():
    return _ortam() / ("Scripts/python.exe" if ayar.WINDOWS else "bin/python")


def ses_hazir():
    k = canli.KLASOR / "oyuncu-ses"
    return (_ortam().parent / "hazir.json").is_file() and all(canli._tamam(a) for a in SES) and all((k / a).is_file() for a in SES_KUCUK)


def goruntu_hazir():
    return all(canli._tamam(a) for a in GORUNTU) and canli.etiket() == canli.VIDEO_ETIKET


def yuzde():
    l = {**SES, **GORUNTU}
    return int(100 * sum(b if canli._tamam(a) else min(b, len(canli._durum(a)) * canli.PARCA) for a, (_, _, b) in l.items()) / sum(b for _, _, b in l.values()))


def _ses_kur(yaz, dur):
    canli.kur(yaz, dur, SES)
    k = canli.KLASOR / "oyuncu-ses"
    for a in SES_KUCUK:
        if not (k / a).is_file():
            import urllib.request
            from .iso import UA
            v = urllib.request.urlopen(urllib.request.Request(_S + a, headers=dict(UA)), timeout=60).read()
            (k / (a + ".yeni")).write_bytes(v)
            os.replace(k / (a + ".yeni"), k / a)
    if not (_ortam().parent / "hazir.json").is_file():
        yaz("• ses ortamı kuruluyor")
        o = {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace", "creationflags": resim.PENCERESIZ}
        if not _py().is_file():
            subprocess.run([sys.executable, "-m", "venv", str(_ortam())], timeout=600, check=True, **o)
        for p in ([*PAKET, "--extra-index-url", "https://download.pytorch.org/whl/cpu"], ["--no-deps", "voxcpm==2.0.3"]):
            r = subprocess.run([str(_py()), "-m", "pip", "install", "-q", "--disable-pip-version-check", *p], timeout=3600, **o)
            if r.returncode:
                raise Hata("ses ortamı kurulamadı: %s" % (r.stderr or r.stdout)[-300:])
        r = subprocess.run([str(_py()), "-c", "from voxcpm import VoxCPM; print('TAMAM')"], timeout=600, **o)
        if "TAMAM" not in r.stdout:
            raise Hata("ses ortamı açılmadı: %s" % r.stderr[-300:])
        (_ortam().parent / "hazir.json").write_text(json.dumps({"t": time.strftime("%Y-%m-%d %H:%M")}), "utf-8")


def kur(yaz=print, dur=lambda: False):
    """Önce ses (5 GB), sonra görüntü (42,5 GB). Kesilirse kaldığı yerden sürer."""
    if not ses_hazir():
        _ses_kur(yaz, dur)
    if not dur() and not goruntu_hazir():
        canli.kur(yaz, dur, GORUNTU)


def seslendir(isler, sure=3600, iptal=lambda: False):
    """isler: [{"metin", "tarif", "ses", "cikti"}]. Döner: {çıktı: saniye}; olmayanlar listede yoktur."""
    if not ses_hazir():
        raise Hata("Oyuncu sesi daha inmedi.")
    g = json.dumps({"model": str(canli.KLASOR / "oyuncu-ses"), "isler": isler}, ensure_ascii=False)
    ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
    gi, ci, t0 = ayar.GUNLUK / "oyuncu-ses.json", ayar.GUNLUK / "oyuncu-ses.log", time.time()
    gi.write_text(g, "utf-8")
    with open(gi, "rb") as a, open(ci, "wb") as c, open(str(ci) + ".hata", "wb") as e:      # 2.9.79: «dur» denince yarım saat beklemesin
        p = subprocess.Popen([str(_py()), str(Path(__file__).with_name("_oyuncu_ses.py"))], stdin=a, stdout=c, stderr=e, creationflags=resim.PENCERESIZ, env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
        try:
            while p.poll() is None and not iptal() and time.time() - t0 < sure:
                time.sleep(.3)
        finally:
            if p.poll() is None:
                p.kill()
            p.wait(30)
    cikti, hata = ci.read_text("utf-8", "replace"), Path(str(ci) + ".hata").read_text("utf-8", "replace")
    d, h = {}, []
    for s in cikti.splitlines():
        try:
            j = json.loads(s)
        except ValueError:
            continue
        if j.get("sn"):
            d[j["cikti"]] = j["sn"]
        else:
            h.append(str(j.get("hata")))
    if not d and not iptal():
        raise Hata("Ses üretilemedi: %s" % ("; ".join(h) or hata[-300:]))
    return d


def kare_sayisi(sn):
    """Model 17k+5 kare ister (24 kare/sn); en az 3, en çok 15 saniye."""
    n = max(73, min(362, int(sn * 24 + .999)))
    return (n - 5 + 16) // 17 * 17 + 5


def main(a):
    if a[:1] == ["kur"]:
        kur()
    print(json.dumps({"ses": ses_hazir(), "goruntu": goruntu_hazir(), "yuzde": yuzde()}))


if __name__ == "__main__":
    main(sys.argv[1:])

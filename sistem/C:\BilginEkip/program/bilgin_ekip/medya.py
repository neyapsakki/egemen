"""Göz, kulak ve ses (işletme sahibi 21.12.2026 01:18 «başla»; videodaki «Claude'a göz, ses ve el» fikrinin yerel karşılığı).

* resme_bak      — fotoğraf / ekran görüntüsü / taranmış belge: yerel modelin «göz»ü (Qwen4 + mmproj). Ücretsiz, bilgisayarda.
* video_ozetle   — bilgisayardaki video: sesi yazıya (Whisper, işlemcide), belli aralıklarla kareler (ffmpeg); model ikisine birlikte
                   bakıp ZAMAN DAMGALI özet yazar. YouTube'dan indirme YAPILMAZ (kural); YouTube için youtube_ozetle.
* seslendir      — yazıyı Türkçe sese çevirir (Piper, işlemcide, ücretsiz) → .mp3 telefona gelir.
* youtube_ozetle — YouTube bağlantısını Google Gemini izler (indirme yok). KAPALI gelir; GEMINI-AC.cmd ile kullanıcı anahtarını
                   yapıştırınca açılır; yalnız ücretsiz kullanım, günlük sınır (ayar.json → gemini.gunluk_sinir)."""
import base64
import io
import json
import logging
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import ayar
from .araclar import Reddedildi, kisalt

log = logging.getLogger("ekip.medya")
RESIM_UZ = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".heic", ".heif"}
VIDEO_UZ = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".3gp", ".wmv"}
SES_UZ = {".mp3", ".m4a", ".wav", ".ogg", ".opus", ".aac", ".flac", ".amr"}
BAYRAK = 0x08000000 if ayar.WINDOWS else 0


def goz_var():
    return bool(ayar.oku()["model"].get("mmproj"))


def gozu_hazirla():
    """2.4: hızlandırıcı (MTP) açıkken model resmi göremiyordu; resim gerekince gözle yeniden açılır. Döner: hata ya da ''."""
    from . import model as M
    if M.SON is None or M.SON.surec is None:
        if os.environ.get("BILGIN_KART"):      # 2.5.5: iş sırasında araçlar AYRI süreçte çalışır; modeli açan ana süreçten istenir (önceden istenmiyor, model resmi reddediyordu)
            from .uzman.resim import _kart
            ok, neden = _kart("goz")
            return "" if ok else neden or "bilinmeyen hata"
        return ""
    M.SON.goz_iste()
    return "" if M.SON.hazirla("ana") else M.SON.son_hata[-150:] or "bilinmeyen hata"


# ------------------------------------------------------------------ resim
def resim_veri(yol_, en_uzun=1536):
    """Resmi küçültüp (model hızlı görsün) JPEG data-URI yapar. HEIC vb. açılamazsa hata verir."""
    from PIL import Image, ImageOps
    with Image.open(yol_) as r:
        r = ImageOps.exif_transpose(r)
        r = r.convert("RGB")
        r.thumbnail((en_uzun, en_uzun))
        b = io.BytesIO()
        r.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def resim_parcasi(yol_, en_uzun=1536):
    return {"type": "image_url", "image_url": {"url": resim_veri(yol_, en_uzun)}}


_OCR = {}


def ocr(yol_, en_az=0.6):
    """Resimdeki yazıları harfi harfine okur (RapidOCR, Apache-2.0; işlemcide, ~0,3 sn / resim; Türkçe harfleri tanır).
    Görme modeli yazıları bazen uyduruyor / yanlış okuyor (21.12 denemesi); OCR yalnız resmin kendisinden okur. Kurulu değilse None."""
    try:
        if "e" not in _OCR:
            import logging as _l
            from rapidocr import RapidOCR
            _OCR["e"] = RapidOCR()
            _l.getLogger("RapidOCR").setLevel(_l.WARNING)
        r = _OCR["e"](str(yol_))
    except ImportError:
        return None
    except Exception as e:      # noqa: BLE001
        log.warning("OCR okuyamadı (%s): %s", yol_, e)
        return None
    if not getattr(r, "txts", None):
        return []
    satirlar = []
    kutular = list(r.boxes) if getattr(r, "boxes", None) is not None else [None] * len(r.txts)
    for t, sk, _kt in sorted(zip(r.txts, r.scores, kutular, strict=False),
                            key=lambda x: (round(float(x[2][0][1]) / 25) if x[2] is not None else 0, float(x[2][0][0]) if x[2] is not None else 0)):
        if sk >= en_az and t.strip():  # noqa: SIM102
            satirlar.append(t.strip())
    return satirlar


_AI = {"01": ("ürün numarası (GTIN)", 14), "17": ("son kullanma tarihi", 6), "15": ("tavsiye edilen tüketim tarihi", 6), "11": ("üretim tarihi", 6), "10": ("parti no", 0), "21": ("seri no", 0)}


def gs1(m):
    """İlaç / gıda karekodundaki GS1 alanları → [(ad, değer)]. Biçim tutmuyorsa [] (tahmin yok)."""
    m = re.sub(r"^\](?:d2|C1|Q3|e0)", "", str(m or "")).replace("<GS>", "\x1d").lstrip("\x1d")
    if not re.match(r"(?:01\d{14}|\(01\)\d{14})", m):
        return []
    m, l = re.sub(r"\((\d\d)\)", lambda x: "\x1d" + x[1], m).lstrip("\x1d"), []
    while m:
        a = _AI.get(m[:2])
        if not a:
            break
        d = m[2:2 + a[1]] if a[1] else m[2:].split("\x1d", 1)[0][:20]
        m = m[2 + len(d):].lstrip("\x1d")
        if a[1] == 6:
            y, ay, g = d[:2], d[2:4], d[4:]
            if not (d.isdigit() and 1 <= int(ay) <= 12 and int(g) <= 31):
                return []
            d = ("%s.%s.20%s" % (g, ay, y)) if g != "00" else "%s.20%s" % (ay, y)
        elif a[1] and not d.isdigit():
            return []
        l.append((a[0], d))
    return l


def barkod(yol_):
    """Resimdeki barkod ve karekodlar, harfi harfine: [(tür, içerik)]. Okuyucu kurulu değilse None. Çevrimdışı; adres açılmaz, ürün adı TAHMİN EDİLMEZ."""
    from PIL import Image, ImageOps
    try:
        with Image.open(yol_) as r:
            g = ImageOps.exif_transpose(r).convert("L")
            g.thumbnail((3000, 3000))
            g.load()
    except Exception:      # noqa: BLE001 — açılamayan resim zaten sonraki adımda söylenir
        return []
    try:
        import zxingcpp
        l = []
        for x in (g, ImageOps.autocontrast(g.resize((g.width * 2, g.height * 2)))) if max(g.size) < 1500 else (g,):
            l = [(str(y.format).split(".")[-1], y.text) for y in zxingcpp.read_barcodes(x) if y.text]
            if l:
                break
        return list(dict.fromkeys(l))[:12]
    except ImportError:
        pass
    except Exception as e:      # noqa: BLE001
        log.warning("barkod okunamadı (%s): %s", yol_, e)
        return []
    try:      # yedek: rapidocr ile gelen OpenCV (QR ve market barkodu; ilaç karekodunu okuyamaz)
        import cv2
        import numpy as np
        a, l = np.asarray(g), []
        t = cv2.QRCodeDetector().detectAndDecode(a)[0]
        l += [("QRCode", t)] if t else []
        ok, ic, tur, _k = cv2.barcode.BarcodeDetector().detectAndDecodeWithType(a)
        return l + [(str(u), i) for i, u in zip(ic or [], tur or [], strict=False) if ok and i]
    except Exception:      # noqa: BLE001
        return None


def barkod_yazi(l):
    y = []
    for tur, ic in (l or []):
        k = gs1(ic)
        y.append("%s: %s" % (tur, "; ".join("%s %s" % x for x in k) if k else re.sub(r"[\x00-\x1f]", " ", ic)[:500]))
    return y


def bulanik(yol_):
    """Netlik ölçüsü düşükse True (yazı / hap / etiket için yeniden çekim istenir). Ölçülemezse False."""
    try:
        import cv2
        import numpy as np
        from PIL import Image, ImageOps
        with Image.open(yol_) as r:
            g = ImageOps.exif_transpose(r).convert("L")
            g.thumbnail((1000, 1000))
        a = np.asarray(g)
        if min(a.shape) < 60 or a.std() < 4:
            return False      # düz renk / simge: bulanıklık sorulmaz
        h, w = a.shape[0] // 4 or 1, a.shape[1] // 4 or 1      # en net parça bile bulanıksa: arka planı flu, konusu net fotoğraf yanlış yakalanmasın
        en = max(cv2.Laplacian(a[i * h:(i + 1) * h, j * w:(j + 1) * w], cv2.CV_64F).var() for i in range(4) for j in range(4))
        return bool(en < 25)
    except Exception:      # noqa: BLE001
        return False


def resme_bak(b, model, yol, soru=""):
    p = Path(yol) if os.path.isabs(str(yol)) else b.calisma / str(yol)
    if not p.is_file():
        return "Resim yok: %s" % p
    yazilar = ocr(p)
    kodlar = barkod_yazi(barkod(p))
    flu = bulanik(p)
    ocr_yazi = ("\n\nResimdeki yazılar (OCR, harfi harfine):\n" + "\n".join("  " + x for x in yazilar)) if yazilar else ""
    if kodlar:
        ocr_yazi += "\n\nBarkod / karekod (makineyle okundu, kesin):\n" + "\n".join("  " + x for x in kodlar)
    if flu:
        ocr_yazi += "\n\n⚠ Fotoğraf bulanık: okunamayan yeri söyle, daha net ve yakın bir fotoğraf iste."
    if not goz_var():
        if yazilar is None:
            return "Bu kurulumda modelin «göz» dosyası (mmproj) yok; resim okunamıyor. KUR.cmd'yi yeniden çalıştırınca eklenir."
        return "Resim (%s): görme modeli yok, yalnız yazılar okundu.%s" % (p.name, ocr_yazi or "\n(yazı bulunamadı)")
    try:
        parca = resim_parcasi(p)
    except Exception as e:      # noqa: BLE001
        return "Resim açılamadı (%s): %s" % (p.name, e)
    ipucu = ("\nOtomatik yazı okuyucu bu resimde şunları okudu (doğruluğu yüksek; yazıları buna göre aktar):\n" + "\n".join(yazilar)) if yazilar else ""
    if kodlar:
        ipucu += "\nBarkod / karekod okuyucu şunları KESİN okudu (değiştirme; ürün adını bundan tahmin etme):\n" + "\n".join(kodlar)
    if flu:
        ipucu += "\nFotoğraf bulanık ölçüldü: emin olmadığını açıkça söyle ve daha net fotoğraf iste."
    ipucu += "\nKutusu ya da üzerinde yazısı görünmeyen hapın adını SÖYLEME (benzer haplar çoktur): yalnız rengini ve şeklini anlat, kutusunu iste, eczacıya sorulmasını söyle."  if re.search(r"(?i)\bhap|ilaç|ilac|tablet|kapsül", soru or "") else ""
    h = gozu_hazirla()
    if h:
        return "Gören model açılamadı: %s%s" % (h, ocr_yazi)
    try:
        c = model.sohbet([{"role": "user", "content": [
            {"type": "text", "text": (soru or "Bu resimde ne var? Yazı varsa olduğu gibi aktar; tablo varsa satır satır yaz.") + ipucu +
             "\nTürkçe cevap ver. Gördüğünden emin olmadığın yeri «okunmuyor» diye belirt; uydurma."}, parca]}], dusunme="low", en_cok=4000, sure=150)
    except Exception as e:      # noqa: BLE001
        log.warning("resme bakılamadı (%s): %s", p.name, e)
        return "Görme modeli bu resme bakamadı; yalnız yazılar okundu. YENİDEN DENEME, elindeki yazılarla sürdür.%s" % (ocr_yazi or "\n(yazı bulunamadı)")
    b.kanitlar.append({"resim": str(p), "ocr_satir": len(yazilar or [])})
    return "Resim (%s):\n%s%s" % (p.name, c.icerik.strip(), ocr_yazi)


# ------------------------------------------------------------------ ffmpeg / whisper
def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:      # noqa: BLE001
        import shutil
        f = shutil.which("ffmpeg")
        if not f:
            raise Reddedildi("ffmpeg bulunamadı (KUR.cmd yeniden çalıştırılınca kurulur).") from None
        return f


def sure_sn(yol_):
    c = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(yol_)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       creationflags=BAYRAK)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", c.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def zaman(sn):
    sn = int(sn)
    return ("%d:%02d:%02d" % (sn // 3600, sn % 3600 // 60, sn % 60)) if sn >= 3600 else ("%d:%02d" % (sn // 60, sn % 60))


_WHISPER = {}


def yaziya_cevir(yol_, b=None):
    """Ses / video → zaman damgalı yazı parçaları [(bas, bit, yazi)]. İşlemcide çalışır (ekran kartı modelde dolu)."""
    import numpy as np
    from faster_whisper import WhisperModel
    c = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", str(yol_), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                       capture_output=True, creationflags=BAYRAK)
    if c.returncode != 0 or not c.stdout:
        return []
    ses = np.frombuffer(c.stdout, np.int16).astype(np.float32) / 32768.0
    ad = (ayar.oku().get("medya") or {}).get("whisper", "large-v3-turbo")
    if ad not in _WHISPER:
        if b:
            b.olay("👂 Ses tanıma modeli hazırlanıyor (ilk seferde ~1,6 GB indirilir)…")
        _WHISPER[ad] = WhisperModel(ad, device="cpu", compute_type="int8", cpu_threads=max(4, (os.cpu_count() or 8) // 2),
                                    download_root=str(ayar.KOK / "modeller" / "whisper"))
    parcalar, _ = _WHISPER[ad].transcribe(ses, language=None, vad_filter=True, beam_size=1)
    sonuc = [(p.start, p.end, p.text.strip()) for p in parcalar if p.text.strip()]
    if not (ayar.oku().get("medya") or {}).get("whisper_bellekte"):      # ~1,5 GB bellek boşalsın (yeniden yüklemek ~5 sn)
        _WHISPER.pop(ad, None)
    return sonuc


def _not_anlari(notlar):
    """«### 1:05» ya da «### 1:05 ile 1:30 arası» başlıklarından saniye."""
    l = []
    for n in notlar:
        m = re.match(r"### (\d+):(\d+)(?::(\d+))?", n)
        if not m:
            l.append((0.0, n))
            continue
        a = [int(x) for x in m.groups() if x is not None]
        l.append((float(a[0] * 3600 + a[1] * 60 + a[2]) if len(a) == 3 else float(a[0] * 60 + a[1]), n))
    return l


def dokum_al(p, b=None):
    """Aynı dosya (ad, boyut, değişme zamanı, ses modeli aynı) daha önce yazıya çevrildiyse o döküm kullanılır — aynı videoya ikinci soru
    sorulunca dakikalarca yeniden dinlenmez. Önbellek: BilginEkip\\modeller\\dokum-onbellek (en çok 200 döküm)."""
    import hashlib
    st = p.stat()
    ad = (ayar.oku().get("medya") or {}).get("whisper", "large-v3-turbo")
    anahtar = hashlib.sha1(("%s|%d|%d|%s" % (p.resolve(), st.st_size, int(st.st_mtime), ad)).encode("utf-8")).hexdigest()
    kl = ayar.KOK / "modeller" / "dokum-onbellek"
    f = kl / (anahtar + ".json")
    try:
        return [tuple(x) for x in json.loads(f.read_text(encoding="utf-8"))], True
    except (OSError, ValueError):
        pass
    yazi = yaziya_cevir(p, b)
    try:
        kl.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(yazi, ensure_ascii=False), encoding="utf-8")
        eski = sorted(kl.glob("*.json"), key=lambda x: x.stat().st_mtime)
        for x in eski[:-200]:
            x.unlink(missing_ok=True)
    except OSError:
        pass
    return yazi, False


def sahne_anlari(yol_, sure, esik=None):
    """Görüntünün belirgin değiştiği anlar (yeni slayt, yeni sahne, ekranda yeni yazı).
    ffmpeg'in «scene» ölçüsü renkli düz slaytlarda değişimi kaçırıyordu (21.12 denemesi: 0 bulundu); burada küçük renkli kareler
    (64×36) karşılaştırılır: değişen piksel oranı ya da ortalama fark eşiği aşarsa yeni sahne sayılır."""
    import numpy as np
    fps = 2.0 if sure <= 1800 else max(0.25, 3600.0 / max(1, sure))
    c = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-loglevel", "error", "-i", str(yol_), "-an", "-sn",
                        "-vf", "fps=%.3f,scale=64:36:flags=area,format=rgb24" % fps, "-f", "rawvideo", "-"],
                       capture_output=True, creationflags=BAYRAK, timeout=max(120, int(sure * 2)))
    boy = 64 * 36 * 3
    n = len(c.stdout) // boy
    if n < 2:
        return []
    k = np.frombuffer(c.stdout[: n * boy], dtype=np.uint8).reshape(n, 36, 64, 3).astype(np.int16)
    fark = np.abs(k[1:] - k[:-1]).max(axis=3)                  # piksel başına en büyük renk farkı
    oran = (fark > 30).mean(axis=(1, 2))                         # değişen piksellerin oranı
    ort = fark.mean(axis=(1, 2)) / 255.0
    e_oran, e_ort = (esik or (0.10, 0.06))
    anlar, son = [], -10.0
    for i in range(len(oran)):
        if (oran[i] > e_oran or ort[i] > e_ort) and (i + 1) / fps - son > 1.0:
            son = (i + 1) / fps
            anlar.append(round(son, 2))
    return anlar


def kare_anlari(sure, adet, sahneler):
    """Eşit aralıklı anlar + sahne değişimleri; birbirine çok yakın olanlar elenir, en çok «adet» kadar."""
    duzenli = [sure * (i + 0.5) / adet for i in range(adet)]
    aday = sorted([(t, 1) for t in sahneler if 0.3 < t < sure - 0.2] + [(t, 0) for t in duzenli])
    bosluk = sure / (adet * 1.6)
    secilen = []
    for t, sahne in aday:
        if secilen and t - secilen[-1][0] < bosluk:
            if sahne and not secilen[-1][1]:      # sahne değişimi eşit aralıklı noktadan değerlidir
                secilen[-1] = (t + 0.4, 1)
            continue
        secilen.append((t + (0.4 if sahne else 0), sahne))
    if len(secilen) > adet:
        adim = len(secilen) / adet
        secilen = [secilen[int(i * adim)] for i in range(adet)]
    return [min(t, sure - 0.1) for t, _ in secilen]


def kareler(yol_, hedef, adet, sure):
    hedef.mkdir(parents=True, exist_ok=True)
    try:
        sahneler = sahne_anlari(yol_, sure)
    except (subprocess.TimeoutExpired, OSError):
        sahneler = []
    boyut = int((ayar.oku().get("medya") or {}).get("kare_boyut") or 1024)
    l = []
    for i, t in enumerate(kare_anlari(sure, adet, sahneler)):
        f = hedef / ("kare-%03d-%s.jpg" % (i, zaman(t).replace(":", "-")))
        subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-ss", "%.2f" % t, "-i", str(yol_), "-frames:v", "1",
                        "-vf", "scale='min(%d,iw)':-2" % boyut, "-q:v", "4", str(f)], capture_output=True, creationflags=BAYRAK)
        if f.exists() and f.stat().st_size > 0:
            l.append((t, f))
    return l, len(sahneler)


def video_ozetle(b, model, yol, soru=""):
    p = Path(yol) if os.path.isabs(str(yol)) else b.calisma / str(yol)
    if not p.is_file():
        return "Dosya yok: %s" % p
    sure = sure_sn(p)
    if sure <= 0:
        return "Video / ses okunamadı: %s" % p.name
    if sure > 4 * 3600:
        return "Video çok uzun (%s); en çok 4 saat." % zaman(sure)
    b.olay("🎬 %s (%s): ses yazıya çevriliyor…" % (p.name, zaman(sure)))
    t0 = time.time()
    yazi, onbellek = dokum_al(p, b)
    b.olay("   ↳ %d konuşma parçası (%s)" % (len(yazi), "önceki dökümden, anında" if onbellek else "%d sn" % (time.time() - t0)))
    dokum = "\n".join("[%s] %s" % (zaman(s), t) for s, _, t in yazi)
    (b.calisma / (p.stem + "-dokum.txt")).write_text(dokum or "(konuşma yok)", encoding="utf-8")
    b.degisiklik.append("yazıldı: %s" % (b.calisma / (p.stem + "-dokum.txt")))
    notlar = []
    goz = goz_var()
    if p.suffix.lower() in VIDEO_UZ:
        m_ = ayar.oku().get("medya") or {}
        adet = int(max(8, min(int(m_.get("en_cok_kare") or 40), sure / 12)))
        kl, sahne_say = kareler(p, b.calisma / (p.stem + "-kareler"), adet, sure)
        grup_boy = max(1, int(m_.get("kare_grup") or 6))
        b.olay("🖼 %d kareye bakılıyor (%d sahne değişimi bulundu%s)…" % (len(kl), sahne_say, "" if goz else "; görme modeli yok, yalnız yazılar"))
        onceki_ocr = None
        for i in range(0, len(kl), grup_boy):
            grup = kl[i:i + grup_boy]
            bas, bit = grup[0][0], grup[-1][0]
            an = zaman(bas) if bas == bit else "%s ile %s arası" % (zaman(bas), zaman(bit))
            # 1) yazılar: OCR, harfi harfine (görme modelinden bağımsız ve daha güvenilir)
            ocr_satir = []
            for t_, f_ in grup:
                y_ = ocr(f_) or []
                if y_ and y_ != onceki_ocr:      # aynı slayt sürüyorsa tekrar yazma
                    ocr_satir.append("[%s] %s" % (zaman(t_), " · ".join(y_)))
                onceki_ocr = y_ or onceki_ocr
            ocr_yazi = ("Ekrandaki yazılar (OCR): " + " | ".join(ocr_satir)) if ocr_satir else ""
            if not goz:
                if ocr_yazi:
                    notlar.append("### %s\n%s" % (an, ocr_yazi))
                continue
            h_ = gozu_hazirla()
            if h_:
                b.olay("⚠ Gören model açılamadı (%s); yalnız yazılar alınıyor." % h_)
                goz = False
                if ocr_yazi:
                    notlar.append("### %s\n%s" % (an, ocr_yazi))
                continue
            # 2) görüntü: konuşma bilerek VERİLMEZ (21.12 denemesi: model sesi «ekranda yazıyor» diye aktardı); birleştirme özet adımında.
            icerik = [{"type": "text", "text": (
                "Bir videonun %s karesi%s. YALNIZ resimde GÖRDÜĞÜNÜ yaz (ses yok, tahmin yok):\n"
                "- Ekranda yazı varsa HARFİ HARFİNE ve kendi dilinde aktar (çevirme), tırnak içinde.\n"
                "- Ne görünüyor: kişi, nesne, yer, grafik, tablo, ekran görüntüsü, renkler; ne oluyor.\n"
                "2-6 kısa madde, Türkçe. Göremediğin bir şeyi yazma.%s") % (
                    an, (" (sırayla: %s)" % ", ".join(zaman(t) for t, _ in grup)) if len(grup) > 1 else "",
                    ("\nOtomatik yazı okuyucu bu karelerde şunları okudu (doğru kabul et): " + " | ".join(ocr_satir)) if ocr_satir else "")}]
            icerik += [resim_parcasi(f, int(m_.get("kare_model_boyut") or 768)) for _, f in grup]
            try:
                c = model.sohbet([{"role": "user", "content": icerik}], dusunme="off", en_cok=1500)
                notlar.append("### %s\n%s%s" % (an, c.icerik.strip(), ("\n" + ocr_yazi) if ocr_yazi else ""))
            except Exception as e:      # noqa: BLE001
                notlar.append("### %s\n(kareler okunamadı: %s)%s" % (an, e, ("\n" + ocr_yazi) if ocr_yazi else ""))
            if b.olay("   ↳ görüntü notu %d/%d" % (i // grup_boy + 1, (len(kl) + grup_boy - 1) // grup_boy)):
                raise Reddedildi("İş durduruldu.")
    if notlar:      # sonraki sorular için: «şu dakikada ekranda ne vardı?» → ekip bu dosyayı okur
        fn = b.calisma / (p.stem + "-goruntu-notlari.md")
        fn.write_text("# %s — görüntü notları\n\n%s\n" % (p.name, "\n\n".join(notlar)), encoding="utf-8")
        b.degisiklik.append("yazıldı: %s" % fn)
    tur_ad = "video" if p.suffix.lower() in VIDEO_UZ else "ses kaydı"
    kural = ("Konuşma dökümü (ne söylendi) ile görüntü notlarını (ekranda ne vardı) ZAMANLARINA göre birleştir; ekrandaki yazıları "
             "«ekranda: …» diye ayrıca belirt. Dökümde ve notlarda olmayan bir şeyi yazma, sayıları aynen aktar.")
    PARCA = 30000
    if len(dokum) + sum(len(x) for x in notlar) <= 45000:
        parcalar_ozeti = None
    else:      # uzun video: hiçbir yer atlanmasın diye parça parça (≈20-30 dk) özetlenir, sonra birleştirilir
        bolumler, simdiki, bas_ = [], [], 0.0
        for s_, e_, t_ in yazi:
            simdiki.append((s_, t_))
            if sum(len(t) for _, t in simdiki) > PARCA:
                bolumler.append((bas_, e_, simdiki))
                simdiki, bas_ = [], e_
        if simdiki or not bolumler:
            bolumler.append((bas_, sure, simdiki))
        parcalar_ozeti = []
        for k_, (pb, pe, pp) in enumerate(bolumler, 1):
            b.olay("📝 Uzun kayıt: %d/%d. parça özetleniyor (%s–%s)…" % (k_, len(bolumler), zaman(pb), zaman(pe)))
            pn = [n for t0_, n in _not_anlari(notlar) if pb - 1 <= t0_ <= pe + 1]
            ist = ("Bir %s kaydının %s–%s bölümü.\n\nKONUŞMA:\n%s\n\n%s\n\n%s\nBu bölümün AYRINTILI, zaman damgalı özetini yaz "
                   "(her konu [dk:sn] ile; adlar, sayılar, kararlar eksiksiz)." % (
                       tur_ad, zaman(pb), zaman(pe), "\n".join("[%s] %s" % (zaman(a_), t) for a_, t in pp) or "(konuşma yok)",
                       ("GÖRÜNTÜ NOTLARI:\n" + "\n\n".join(pn)) if pn else "", kural))
            c = model.sohbet([{"role": "user", "content": ist}], dusunme="low", en_cok=4000)
            parcalar_ozeti.append("## %s – %s\n%s" % (zaman(pb), zaman(pe), c.icerik.strip()))
            if b.olay("   ↳ parça %d/%d tamam" % (k_, len(bolumler))):
                raise Reddedildi("İş durduruldu.")
        (b.calisma / (p.stem + "-parca-ozetleri.md")).write_text("# %s — parça özetleri\n\n%s\n" % (p.name, "\n\n".join(parcalar_ozeti)),
                                                                 encoding="utf-8")
    b.olay("📝 Özet yazılıyor…")
    icerik_ = (("PARÇA PARÇA ÖZETLER:\n" + "\n\n".join(parcalar_ozeti)) if parcalar_ozeti else
               "KONUŞMA DÖKÜMÜ:\n%s\n\n%s" % (dokum or "(konuşma yok)", ("GÖRÜNTÜ NOTLARI:\n" + "\n\n".join(notlar)) if notlar else ""))
    istem = ("Aşağıda bir %s var: «%s», süre %s.\n\n%s\n\n%s\n\n"
             "Türkçe, zaman damgalı bir özet yaz:\n1) Bir paragraf genel özet\n2) «Bölümler»: her bölüm için [dk:sn] başlık + 1-2 cümle\n"
             "3) «Önemli noktalar»: madde madde (sayılar, adlar, kararlar, yapılacaklar)%s" % (
                 tur_ad, p.name, zaman(sure), icerik_, kural, ("\n4) Kullanıcının sorusunun cevabı: " + soru) if soru else ""))
    c = model.sohbet([{"role": "user", "content": istem}], dusunme="low", en_cok=6000)
    ozet = c.icerik.strip()
    f = b.calisma / (p.stem + "-ozet.md")
    f.write_text("# %s — özet\n\n%s\n" % (p.name, ozet), encoding="utf-8")
    b.degisiklik.append("yazıldı: %s" % f)
    b.kanitlar.append({"video": str(p), "konusma_parcasi": len(yazi), "kare_notu": len(notlar)})
    return "Özet (%s olarak da kaydedildi; konuşma dökümü %s):\n\n%s" % (f.name, p.stem + "-dokum.txt", kisalt(ozet, 12000))


# ------------------------------------------------------------------ seslendirme
PIPER_SES = {"varsayilan": "tr/tr_TR/dfki/medium/tr_TR-dfki-medium"}


def _piper_model():
    ad = PIPER_SES["varsayilan"]
    kl = ayar.KOK / "modeller" / "piper"
    kl.mkdir(parents=True, exist_ok=True)
    onnx = kl / (ad.split("/")[-1] + ".onnx")
    for uz in (".onnx", ".onnx.json"):
        f = kl / (ad.split("/")[-1] + uz)
        if not f.exists() or f.stat().st_size == 0:
            urllib.request.urlretrieve("https://huggingface.co/rhasspy/piper-voices/resolve/main/%s%s" % (ad, uz), str(f) + ".yeni")
            os.replace(str(f) + ".yeni", f)
    return onnx


_PIPER = {}


def seslendir(b, metin, dosya_adi="", hiz=1.0):
    from . import okunus
    metin = okunus.cevir(metin)      # 2.4: rakam, para, tarih, telefon okunuşuyla
    if not metin:
        return "Seslendirilecek yazı boş."
    if len(metin) > 60000:
        return "Yazı çok uzun (en çok 60.000 karakter)."
    import wave
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        from piper import PiperVoice
        from piper.config import SynthesisConfig
    if "v" not in _PIPER:
        _PIPER["v"] = PiperVoice.load(str(_piper_model()))
    ad = re.sub(r"[^\w-]+", "-", re.sub(r"(?i)\.(mp3|wav|ogg|m4a)$", "", str(dosya_adi or "").strip()) or "seslendirme", flags=re.U).strip("-")[:60] or "seslendirme"
    wav = b.calisma / (ad + ".wav")
    with wave.open(str(wav), "wb") as w:
        _PIPER["v"].synthesize_wav(metin, w, syn_config=SynthesisConfig(length_scale=1.0 / max(0.5, min(2.0, float(hiz or 1.0))),
                                                                        sentence_silence=0.25))
    mp3 = b.calisma / (ad + ".mp3")
    c = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav), "-b:a", "96k", str(mp3)], capture_output=True,
                       creationflags=BAYRAK)
    son = mp3 if c.returncode == 0 and mp3.exists() else wav
    if son == mp3:
        wav.unlink()
    b.degisiklik.append("yazıldı: %s" % son)
    s = sure_sn(son)
    tepe = ses_tepesi(son)      # 2.5.7 (iş 75): ses 36. saniyede hazırdı, ajan kendi doğrulama betiğiyle 6,7 dakika uğraştı → denetim aracın içinde
    if s < 0.3 or (tepe is not None and tepe < 0.02):
        return "HATA: ses dosyası yazıldı ama içi boş / sessiz (%s, %.1f sn). Yazıyı kontrol edip yeniden çağır." % (son.name, s)
    b.kanitlar.append({"ses": str(son), "sure": round(s, 1), "okunan": metin[:300]})
    return "Ses dosyası hazır: %s (%s). DENETLENDİ: dosya yeniden açıldı, ses var%s; okunan yazı birebir: «%s». Ayrıca doğrulama yapma, döküm çıkarma; işi bitir." % (
        son.name, zaman(s), "" if tepe is None else " (en yüksek düzey %%%d)" % round(tepe * 100), metin[:300] + ("…" if len(metin) > 300 else ""))


def ses_tepesi(p):
    """Dosyayı yeniden açıp en yüksek ses düzeyini ölçer (0–1); açılamazsa 0, ölçülemezse None."""
    try:
        c = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", str(p), "-t", "120", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, timeout=120, creationflags=BAYRAK)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if c.returncode or len(c.stdout) < 2:
        return 0.0
    import array
    a = array.array("h")
    a.frombytes(c.stdout[:len(c.stdout) // 2 * 2])
    return max(abs(max(a)), abs(min(a))) / 32768


# ------------------------------------------------------------------ YouTube (Gemini; kapalı gelir)
GEMINI_ADRES = "https://generativelanguage.googleapis.com/v1beta"
_YT = re.compile(r"^https?://(www\.|m\.)?(youtube\.com/(watch\?v=|shorts/|live/)|youtu\.be/)[\w-]{6,}", re.I)


def gemini_acik():
    g = ayar.oku().get("gemini") or {}
    return bool(g.get("etkin")) and bool(ayar.gizli_oku("gemini.anahtar"))


def _sayac(arttir=False):
    p = ayar.GIZLI / "gemini-sayac.json"
    try:
        s = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        s = {}
    bugun = time.strftime("%Y-%m-%d")
    if s.get("gun") != bugun:
        s = {"gun": bugun, "adet": 0}
    if arttir:
        s["adet"] += 1
        ayar.GIZLI.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(s), encoding="utf-8")
    return s["adet"]


def _gemini(yol, govde, anahtar, sure=600):
    r = urllib.request.Request(GEMINI_ADRES + yol, data=json.dumps(govde).encode() if govde is not None else None,
                               headers={"x-goog-api-key": anahtar, "Content-Type": "application/json"}, method="POST" if govde is not None else "GET")
    with urllib.request.urlopen(r, timeout=sure) as c:
        return json.loads(c.read().decode("utf-8"))


def youtube_ozetle(b, adres, soru=""):
    if not gemini_acik():
        return ("YouTube özeti kapalı. Açmak için Asıl bilgisayarda GEMINI-AC.cmd (Google AI Studio'dan ücretsiz anahtar). "
                "YouTube videoları kurallar gereği indirilmez.")
    if not _YT.match(adres or ""):
        return "Bu bir YouTube bağlantısı değil."
    g = ayar.oku().get("gemini") or {}
    sinir = int(g.get("gunluk_sinir") or 20)
    if _sayac() >= sinir:
        return "Bugünkü YouTube özeti sınırı (%d) doldu; yarın yeniden açılır." % sinir
    anahtar = ayar.gizli_oku("gemini.anahtar")
    istem = ("Bu YouTube videosunu Türkçe özetle: 1) bir paragraf genel özet, 2) «Bölümler»: [dk:sn] başlık + 1-2 cümle, "
             "3) «Önemli noktalar» madde madde.%s Videoda olmayan bir şey yazma." % ((" Ayrıca şu soruyu cevapla: " + soru) if soru else ""))
    govde = {"contents": [{"parts": [{"file_data": {"file_uri": adres}}, {"text": istem}]}]}
    model = g.get("model") or "gemini-flash-latest"
    b.olay("▶️ YouTube videosu Gemini'ye izletiliyor (ücretsiz kullanım)…")
    try:
        j = _gemini("/models/%s:generateContent" % model, govde, anahtar)
    except urllib.error.HTTPError as e:
        metin = e.read().decode("utf-8", "replace")[:400]
        if e.code == 404:      # model adı değişmiş: hesabın gördüğü «flash» modellerinden birini seç
            try:
                l = [m["name"].split("/", 1)[1] for m in _gemini("/models", None, anahtar, 30).get("models", [])
                     if "generateContent" in (m.get("supportedGenerationMethods") or []) and "flash" in m["name"] and "image" not in m["name"]
                     and "tts" not in m["name"]]
                if l:
                    model = sorted(l)[-1]
                    j = _gemini("/models/%s:generateContent" % model, govde, anahtar)
                    ayar.yaz({"gemini": {"model": model}})
                else:
                    return "Gemini modeli bulunamadı: %s" % metin
            except urllib.error.HTTPError as e2:
                return "Gemini hatası (%d): %s" % (e2.code, e2.read().decode("utf-8", "replace")[:300])
        elif e.code == 429:
            return "Gemini'nin ücretsiz kullanım sınırı doldu; biraz sonra deneyin. (Ücretli kullanıma geçilmez.)"
        else:
            return "Gemini hatası (%d): %s" % (e.code, metin)
    _sayac(True)
    yazi = "".join(p.get("text", "") for c in j.get("candidates", []) for p in (c.get("content") or {}).get("parts", []))
    if not yazi.strip():
        return "Gemini boş cevap verdi (video gizli / yaş sınırlı olabilir)."
    f = b.calisma / "youtube-ozet.md"
    f.write_text("# YouTube özeti\n\n%s\n\n%s\n" % (adres, yazi.strip()), encoding="utf-8")
    b.degisiklik.append("yazıldı: %s" % f)
    b.kanitlar.append({"youtube": adres, "model": model})
    return "YouTube özeti (Gemini, %s):\n\n%s" % (model, kisalt(yazi.strip(), 12000))

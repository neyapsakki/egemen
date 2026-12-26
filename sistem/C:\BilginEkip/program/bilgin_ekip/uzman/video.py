"""2.3 — Anayasal kabiliyet 8: video ve ses kesme / düzenleme (ffmpeg). Her sonuç kaydedildikten sonra YENİDEN okunup doğrulanır.

  python -m bilgin_ekip.uzman.video say v.mp4 --deger say.py --sayim 30   (sayma işi: video geri okunur, program gerçekten çalıştırılır)

  python -m bilgin_ekip.uzman.video bilgi v.mp4
  python -m bilgin_ekip.uzman.video kes v.mp4 --bas 1:20 --son 2:05 [--cikti kisa.mp4]
İşlemler: bilgi · kes (bas, son) · parcalar (birden çok aralığı sırayla birleştir) · sil (aralıkları çıkar) · birlestir (dosyalar) · sessiz_at
· ses_cikar (.mp3) · sustur · dikey (9:16) · boyut (yükseklik) · kucult (MB) · hiz (kat) · altyazi (.srt gömer) · kare (o andan resim) · ses_duzelt.

Kesimler kare hassasiyetindedir (yeniden kodlanır); özgün dosyaya dokunulmaz. İşlemcide çalışır, ekran kartını meşgul etmez."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from .. import ayar

BAYRAK = 0x08000000 | 0x00004000 if ayar.WINDOWS else 0
KOD_V = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
KOD_A = ["-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
SES = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".opus"}


class Hata(ValueError):
    pass


def _ff():
    from ..medya import ffmpeg
    return ffmpeg()


def _kos(arg, sure=3600):
    try:
        c = subprocess.run([_ff(), "-hide_banner", "-nostdin", "-y", *map(str, arg)], capture_output=True, timeout=sure, creationflags=BAYRAK)
    except subprocess.TimeoutExpired:
        raise Hata("Video işlemi %d dakikada bitmedi." % (sure // 60))
    return c.returncode, c.stderr.decode("utf-8", "replace")


def sn(t):
    """«1:20», «01:02:03,5», «80», «80.5», «1 dk 20 sn» → saniye"""
    if isinstance(t, (int, float)):
        return float(t)
    s = str(t or "").strip().lower().replace(",", ".")
    m = re.fullmatch(r"(?:(\d+)\s*(?:sa|saat)\w*)?\s*(?:(\d+)\s*(?:dk|dakika)\w*)?\s*(?:(\d+(?:\.\d+)?)\s*(?:sn|saniye)\w*)?", s)
    if m and any(m.groups()):
        return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + float(m.group(3) or 0)
    p = s.split(":")
    if not s or len(p) > 3 or not all(re.fullmatch(r"\d+(\.\d+)?", x) for x in p):
        raise Hata("Zaman anlaşılmadı: «%s» (örnek: 1:20 ya da 80)" % t)
    v = 0.0
    for x in p:
        v = v * 60 + float(x)
    return v


def yaz_sn(v):
    v = round(float(v), 2)
    return "%d:%02d:%05.2f" % (v // 3600, v % 3600 // 60, v % 60) if v >= 3600 else "%d:%05.2f" % (v // 60, v % 60)


def bilgi(p):
    p = Path(p)
    if not p.is_file():
        raise Hata("Dosya yok: %s" % p)
    _, e = _kos(["-i", p], 60)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e)
    v = re.search(r"Stream #\S+.*?: Video: (\w+).*?, (\d{2,5})x(\d{2,5})(.*)", e)
    a = re.search(r"Stream #\S+.*?: Audio: (\w+)", e)
    if not v and not a:
        raise Hata("Bu dosya açılamadı ya da video / ses değil: %s" % p.name)
    d = {"sure": int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0, "video": None, "ses": a.group(1) if a else None, "mb": round(p.stat().st_size / 1048576, 2)}
    if v and "attached pic" not in v.group(0):
        f = re.search(r"([\d.]+) fps", v.group(4))
        g, y = int(v.group(2)), int(v.group(3))
        r = re.search(r"rotation of (-?[\d.]+)", e)
        if r and abs(round(float(r.group(1)))) % 180 == 90:
            g, y = y, g
        d["video"] = {"kod": v.group(1), "g": g, "y": y, "fps": float(f.group(1)) if f else 0.0}
    return d


def bilgi_yazi(p, d=None):
    d = d or bilgi(p)
    v = d["video"]
    return "%s: süre %s, %s, ses %s, %.1f MB" % (Path(p).name, yaz_sn(d["sure"]), "%dx%d %s %.4g kare/sn" % (v["g"], v["y"], v["kod"], v["fps"]) if v else "görüntü yok", d["ses"] or "yok", d["mb"])


def _araliklar(l, sure):
    s = []
    for x in l or []:
        if isinstance(x, dict):
            x = [x.get("bas", 0), x.get("son")]
        elif isinstance(x, str):
            x = re.split(r"\s*(?:-|–|\.\.)\s*", x, maxsplit=1)
        a, z = sn(x[0] or 0), sn(x[1]) if len(x) > 1 and x[1] not in (None, "", "son") else sure
        if a >= sure:
            raise Hata("Başlangıç (%s) videonun sonundan sonra; video %s." % (yaz_sn(a), yaz_sn(sure)))
        z = min(z, sure)
        if z - a < 0.05:
            raise Hata("Aralık boş ya da ters: %s – %s" % (yaz_sn(a), yaz_sn(z)))
        s.append((a, z))
    if not s:
        raise Hata("Aralık verilmedi (örnek: [[\"0:10\",\"0:25\"]]).")
    return s


def _kes_birlestir(p, d, ar, c):
    """Aralıkları tek geçişte keser ve birleştirir (kare ve ses birlikte; kayma olmaz)."""
    f, et = [], ""
    for i, (a, z) in enumerate(ar):
        if d["video"]:
            f.append("[0:v]trim=start=%.4f:end=%.4f,setpts=PTS-STARTPTS[v%d]" % (a, z, i))
            et += "[v%d]" % i
        if d["ses"]:
            f.append("[0:a]atrim=start=%.4f:end=%.4f,asetpts=PTS-STARTPTS[a%d]" % (a, z, i))
            et += "[a%d]" % i
    f.append("%sconcat=n=%d:v=%d:a=%d%s%s" % (et, len(ar), 1 if d["video"] else 0, 1 if d["ses"] else 0, "[v]" if d["video"] else "", "[a]" if d["ses"] else ""))
    k = ["-i", p, "-filter_complex", ";".join(f)]
    k += (["-map", "[v]"] + KOD_V if d["video"] else []) + (["-map", "[a]"] + _sesk(c) if d["ses"] else [])
    return k + _son(c)


def _sesk(c):
    u = Path(c).suffix.lower()
    return {".mp3": ["-c:a", "libmp3lame", "-q:a", "2"], ".wav": ["-c:a", "pcm_s16le"], ".ogg": ["-c:a", "libvorbis", "-q:a", "6"], ".flac": ["-c:a", "flac"], ".opus": ["-c:a", "libopus", "-b:a", "128k"]}.get(u, KOD_A)


def _son(c):
    return (["-movflags", "+faststart"] if Path(c).suffix.lower() in (".mp4", ".mov", ".m4a", ".m4v") else []) + [c]


def _filtre_yolu(p):
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def isle(islem, yol="", cikti="", bas=None, son=None, araliklar=None, dosyalar=None, deger=None, hedef_kl=None, sayim=None):
    """Döner: (çıktı yolu ya da None, yazı). Doğrulama geçmezse çıktı silinir ve Hata.
    «say» işleminde yol=<üretilen video>, deger=<say.py>, sayim=bilinen nesne sayısı (ground truth):
    video geri okunup kare farkı ölçülür, say.py gerçekten çalıştırılır; çıktı eşleşmezse Hata."""
    islem = str(islem or "bilgi").lower().translate(str.maketrans("ışğüöç", "isguoc")).strip()
    esk = {"kirp": "kes", "birlestirme": "birlestir", "sessizlik": "sessiz_at", "sessizligi_at": "sessiz_at", "cikar": "sil", "dondur": "dikey", "ses": "ses_cikar", "sikistir": "kucult", "hizlandir": "hiz", "resim": "kare"}
    islem = esk.get(islem, islem)
    p = Path(yol) if yol else (Path((dosyalar or [""])[0]))
    kl = Path(hedef_kl or p.parent)
    if islem == "say":
        return sayma_dogrula(p, deger, sayim, kl)
    d = bilgi(p)
    if islem == "bilgi":
        return None, bilgi_yazi(p, d)
    v = d["video"]
    uz = {"ses_cikar": ".mp3", "kare": ".png"}.get(islem, ".mp4" if v else p.suffix.lower())
    c = Path(cikti) if cikti else kl / ("%s-%s%s" % (p.stem, islem.replace("_", "-"), uz))
    c = c if c.is_absolute() else kl / c
    c = c.with_suffix(uz) if not c.suffix else c
    if any(c.resolve() == Path(x).resolve() for x in [p] + list(dosyalar or [])):
        raise Hata("Özgün dosyanın üstüne yazılmaz; başka ad ver.")
    c.parent.mkdir(parents=True, exist_ok=True)
    bek, tol, ek = d["sure"], 0.35, ""
    gvar, svar = bool(v), bool(d["ses"])
    if islem in ("dikey", "boyut", "kucult", "altyazi", "kare", "sustur") and not v:
        raise Hata("Bu dosyada görüntü yok; «%s» yapılamaz." % islem)
    with tempfile.TemporaryDirectory(prefix="bilgin-video-") as g:
        if islem == "kes":
            ar = _araliklar([[bas or 0, son]], d["sure"])
            k, bek = _kes_birlestir(p, d, ar, c), ar[0][1] - ar[0][0]
        elif islem == "parcalar":
            ar = _araliklar(araliklar, d["sure"])
            k, bek = _kes_birlestir(p, d, ar, c), sum(z - a for a, z in ar)
        elif islem == "sil":
            ar, k0, kal = sorted(_araliklar(araliklar or [[bas or 0, son]], d["sure"])), 0.0, []
            for a, z in ar:
                if a - k0 > 0.05:
                    kal.append((k0, a))
                k0 = max(k0, z)
            if d["sure"] - k0 > 0.05:
                kal.append((k0, d["sure"]))
            if not kal:
                raise Hata("Geriye hiçbir şey kalmıyor.")
            k, bek = _kes_birlestir(p, d, kal, c), sum(z - a for a, z in kal)
        elif islem == "sessiz_at":
            if not d["ses"]:
                raise Hata("Bu videoda ses yok.")
            db, en = -35, float(deger or 0.8)
            _, e = _kos(["-i", p, "-af", "silencedetect=noise=%ddB:d=%.2f" % (db, en), "-f", "null", "-"])
            ss = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", e)]
            se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)] + [d["sure"]]
            kal, k0 = [], 0.0
            for a, z in zip(ss, se):
                a = max(0.0, a) + 0.15      # sözün kuyruğu kesilmesin
                z = z - 0.15 if z < d["sure"] - 0.05 else z
                if z <= a:
                    continue
                if a - k0 > 0.1:
                    kal.append((k0, a))
                k0 = z
            if d["sure"] - k0 > 0.1:
                kal.append((k0, d["sure"]))
            if not ss:
                return None, "%.1f sn'den uzun sessizlik bulunamadı; değişiklik yapılmadı." % en
            if not kal:
                raise Hata("Dosyanın tamamı sessiz görünüyor.")
            k, bek = _kes_birlestir(p, d, kal, c), sum(z - a for a, z in kal)
            tol, ek = 0.6, " · %d sessiz bölüm atıldı (%s kısaldı)" % (len(ss), yaz_sn(d["sure"] - bek))
        elif islem == "birlestir":
            l = [Path(x) for x in (dosyalar or [])]
            if yol and Path(yol) not in l:
                l.insert(0, Path(yol))
            if len(l) < 2:
                raise Hata("Birleştirmek için en az iki dosya gerekir.")
            b = [bilgi(x) for x in l]
            gvar, svar = all(x["video"] for x in b), any(x["ses"] for x in b)
            if any(x["video"] for x in b) and not gvar:
                raise Hata("Görüntülü ve görüntüsüz dosyalar birlikte birleştirilemez.")
            k, f, et = [], [], ""
            for x in l:
                k += ["-i", x]
            if gvar:
                G, Y = b[0]["video"]["g"] // 2 * 2, b[0]["video"]["y"] // 2 * 2
                fps = min(60, max(24, b[0]["video"]["fps"] or 30))
            for i, x in enumerate(b):
                if gvar:
                    f.append("[%d:v]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=%.4f,format=yuv420p,setpts=PTS-STARTPTS[v%d]" % (i, G, Y, G, Y, fps, i))
                    et += "[v%d]" % i
                if svar:
                    f.append(("[%d:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a%d]" % (i, i)) if x["ses"] else
                             "anullsrc=r=48000:cl=stereo,atrim=0:%.4f[a%d]" % (x["sure"], i))
                    et += "[a%d]" % i
            f.append("%sconcat=n=%d:v=%d:a=%d%s%s" % (et, len(l), int(gvar), int(svar), "[v]" if gvar else "", "[a]" if svar else ""))
            k += ["-filter_complex", ";".join(f)] + (["-map", "[v]"] + KOD_V if gvar else []) + (["-map", "[a]"] + _sesk(c) if svar else []) + _son(c)
            bek, tol = sum(x["sure"] for x in b), 0.3 * len(l) + 0.3
        elif islem == "ses_cikar":
            if not d["ses"]:
                raise Hata("Bu videoda ses yok.")
            k, gvar = ["-i", p, "-vn"] + _sesk(c) + _son(c), False
        elif islem == "sustur":
            k, svar = ["-i", p, "-an", "-c:v", "copy"] + _son(c), False
        elif islem == "ses_duzelt":
            if not d["ses"]:
                raise Hata("Bu dosyada ses yok.")
            k = ["-i", p, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000"] + (["-c:v", "copy"] if v else []) + _sesk(c) + _son(c)
        elif islem == "dikey":
            G, Y = 1080, 1920
            if str(deger or "").lower().startswith("k"):      # kırp
                vf = "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1" % (G, Y, G, Y)
                k = ["-i", p, "-vf", vf]
            else:      # arkası bulanık, görüntünün tamamı görünür
                k = ["-i", p, "-filter_complex", "[0:v]split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=12:2,scale=%d:%d[z];"
                     "[b]scale=%d:%d:force_original_aspect_ratio=decrease[o];[z][o]overlay=(W-w)/2:(H-h)/2,setsar=1[v]" % (G, Y, G, Y), "-map", "[v]", "-map", "0:a?"]
            k += KOD_V + KOD_A + _son(c)
        elif islem == "boyut":
            h = int(float(deger or 720)) // 2 * 2
            if not 120 <= h <= 4320:
                raise Hata("Yükseklik 120–4320 arasında olmalı.")
            k = ["-i", p, "-vf", "scale=-2:%d" % h] + KOD_V + KOD_A + _son(c)
        elif islem == "kucult":
            mb = float(str(deger or 15).replace(",", "."))
            top = mb * 8 * 1024 * 0.94 / max(0.5, d["sure"])      # kbit/sn
            ses = 0 if not d["ses"] else (96 if top > 400 else 48)
            gor = int(top - ses)
            if gor < 60:
                raise Hata("%.0f MB bu uzunluktaki (%s) video için çok küçük; en az %.0f MB ver ya da kısalt." % (mb, yaz_sn(d["sure"]), (60 + ses) * d["sure"] / 8 / 1024 / 0.94 + 1))
            h = min(v["y"], 1080 if gor > 2500 else 720 if gor > 900 else 480 if gor > 350 else 360) // 2 * 2
            ort = ["-vf", "scale=-2:%d" % h, "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-b:v", "%dk" % gor, "-passlogfile", str(Path(g) / "gec")]
            r, e = _kos(["-i", p] + ort + ["-pass", "1", "-an", "-f", "null", "-"])
            if r:
                raise Hata("Küçültme olmadı: %s" % e[-300:])
            k = ["-i", p] + ort + ["-pass", "2"] + (["-c:a", "aac", "-b:a", "%dk" % ses, "-ac", "2"] if ses else ["-an"]) + _son(c)
        elif islem == "hiz":
            h = float(str(deger or 1.5).replace(",", "."))
            if not 0.25 <= h <= 8:
                raise Hata("Hız 0,25–8 kat arasında olmalı.")
            at, y = [], h
            while y > 2:
                at.append("atempo=2.0")
                y /= 2
            while y < 0.5:
                at.append("atempo=0.5")
                y /= 0.5
            at.append("atempo=%.5f" % y)
            k = ["-i", p] + (["-filter:v", "setpts=PTS/%.5f" % h] + KOD_V if v else []) + (["-filter:a", ",".join(at)] + _sesk(c) if d["ses"] else []) + _son(c)
            bek = d["sure"] / h
        elif islem == "altyazi":
            s = Path(str(deger or ""))
            s = s if s.is_absolute() else kl / s
            if not s.is_file() or s.suffix.lower() not in (".srt", ".vtt", ".ass"):
                raise Hata("Altyazı dosyası (.srt) gerekli: deger=<dosya>. Yoksa önce video_ozetle ile dökümü al.")
            t = Path(g) / ("a" + s.suffix.lower())      # yol / harf sorunu olmasın diye kısa adla kopya
            ham = s.read_bytes()
            try:
                t.write_text(ham.decode("utf-8-sig"), encoding="utf-8")
            except UnicodeDecodeError:
                t.write_text(ham.decode("cp1254"), encoding="utf-8")
            if not re.search(r"\d+:\d{2}[:.,]\d", t.read_text(encoding="utf-8")):
                raise Hata("Altyazı dosyasında zaman satırı yok.")
            k = ["-i", p, "-vf", "subtitles='%s':force_style='FontName=Arial,FontSize=20,Outline=2,MarginV=28'" % _filtre_yolu(t)] + KOD_V + (["-c:a", "copy"] if d["ses"] in ("aac", "mp3") else KOD_A if d["ses"] else []) + _son(c)
        elif islem == "kare":
            a = sn(bas if bas not in (None, "") else (deger or 0))
            if a >= d["sure"]:
                raise Hata("O an videonun sonundan sonra (video %s)." % yaz_sn(d["sure"]))
            k = ["-ss", "%.3f" % a, "-i", p, "-frames:v", "1", c]
        else:
            raise Hata("Bilinmeyen işlem «%s». Olanlar: bilgi, kes, parcalar, sil, birlestir, sessiz_at, ses_cikar, sustur, ses_duzelt, dikey, boyut, kucult, hiz, altyazi, kare, say" % islem)
        r, e = _kos(k)
        if r or not c.is_file() or c.stat().st_size < 100:
            c.unlink(missing_ok=True)
            raise Hata("ffmpeg yapamadı: %s" % " ".join([x for x in e.splitlines() if re.search(r"(?i)error|invalid|unable|no such|could not", x)][-3:] or e.splitlines()[-2:])[:500])
    if islem == "kare":
        from PIL import Image
        with Image.open(c) as im:
            return c, "Kare kaydedildi: %s (%dx%d, an %s)" % (c, *im.size, yaz_sn(a))
    s = dogrula(c, bek, tol + bek * 0.004, gvar, svar)
    if islem == "kucult" and bilgi(c)["mb"] > float(str(deger or 15).replace(",", ".")) * 1.02:
        ek += " · hedefi biraz aştı"
    return c, "Hazır: %s%s\nÖnceki: %s\nDoğrulama: %s" % (bilgi_yazi(c), ek, bilgi_yazi(p, d), s)


def _kare_farki_hareket(c, fps=8):
    """Üretilen videoyu geri okur; sabit piksel yerine kareler arası farkla hareket anlarını sayar."""
    from PIL import Image, ImageChops
    with tempfile.TemporaryDirectory(prefix="bilgin-kare-") as g:
        r, e = _kos(["-i", c, "-vf", "scale=160:-2,fps=%d" % fps, str(Path(g) / "k%04d.png")], 900)
        k = sorted(Path(g).glob("k*.png"))
        if r or not k:
            raise Hata("Video geri okunamadı: %s" % e[-200:])
        im = [Image.open(x).convert("L") for x in k]
        n = im[0].size[0] * im[0].size[1]
        fark = [sum(ImageChops.difference(a, z).getdata()) / n for a, z in zip(im, im[1:])]
        for x in im:
            x.close()
        acik, sure, an = False, 0, 0
        for f in fark:
            if f > 3.0:
                acik = True
                sure += 1
            else:
                if acik and sure >= 2:
                    an += 1
                acik, sure = False, 0
        if acik and sure >= 2:
            an += 1
        return an, (max(fark) if fark else 0.0)


def _say_bul(yazi):
    """Sayma programının çıktısından ground truth adayı sayısı çekilir."""
    sat = [s for s in re.split(r"[\r\n]+", yazi) if re.search(r"(?i)ekmek|adet|nesne|obje|say[ıi]|count|total|toplam", s)]
    for s in sat[::-1]:
        m = re.findall(r"(?<![\w.])(\d+)(?![\w.])", s)
        if m:
            return int(m[-1])
    m = re.findall(r"(?<![\w.])(\d+)(?![\w.])", yazi)
    return int(m[-1]) if m else None


def sayma_dogrula(p, deger=None, sayim=None, kl=None):
    """Sayma işi: üretilen videoyu geri okuyup kare farkını ölçer, sayma programını GERÇEKTEN
    çalıştırır; çıktısı bilinen sayıyla (ground truth) eşleşmezse Hata verir, geçmez."""
    p = Path(p)
    if not p.is_file():
        raise Hata("Sayma işinin ürettiği video yok: %s" % p)
    try:
        b = int(re.search(r"\d+", str(sayim)).group(0) if isinstance(sayim, str) else sayim)
    except (ValueError, TypeError, AttributeError):
        raise Hata("Bilinen nesne sayısı verilmeli: sayim=<sayı>.")
    if b < 1:
        raise Hata("Bilinen sayı 1'den küçük olamaz.")
    d = bilgi(p)
    if not d["video"]:
        raise Hata("%s dosyasında görüntü yok; kare farkıyla sayılamaz." % p.name)
    t, fark = _kare_farki_hareket(p)
    if not t or fark < 2.0:
        raise Hata("%s geri okundu ama kare farkı yok (en yüksek %s); videoda sayılacak nesne ya da geçiş görünmüyor." % (p.name, round(fark, 2)))
    if not deger:
        raise Hata("Sayma programı verilmeli: deger=<say.py>.")
    sk = Path(str(deger))
    sk = sk if sk.is_absolute() else Path(kl or p.parent) / sk
    if not sk.is_file():
        raise Hata("Sayma programı yok: %s" % sk)
    try:
        r = subprocess.run([sys.executable, str(sk), str(p)], capture_output=True, timeout=900, cwd=str(sk.parent), creationflags=BAYRAK)
    except subprocess.TimeoutExpired:
        raise Hata("Sayma programı 15 dakikada bitmedi: %s" % sk.name)
    y = (r.stdout or b"").decode("utf-8", "replace") + (r.stderr or b"").decode("utf-8", "replace")
    if r.returncode:
        raise Hata("Sayma programı hata verdi (çıkış %d): %s" % (r.returncode, y.strip()[-300:]))
    f = _say_bul(y)
    if f is None:
        raise Hata("Sayma programının çıktısında sayı yok; ground truth ile eşleştiği doğrulanamadı.")
    if f != b:
        raise Hata("Doğrulama geçmedi: sayma programı %d buldu, bilinen sayı %d (kare farkıyla %d hareket anı). Çıktı: %s" % (f, b, t, y.strip()[-200:]))
    return p, "Sayma doğrulandı: program %d buldu, bilinen sayı %d; video geri okundu, %d kare-farkı hareket anı ölçüldü." % (f, b, t)


def dogrula(c, bek, tol, gvar, svar):
    """Çıktı baştan sona çözülebiliyor mu, süresi beklenen mi, görüntü / ses yerinde mi? Değilse dosya silinir."""
    try:
        d = bilgi(c)
        if gvar != bool(d["video"]) or svar != bool(d["ses"]):
            raise Hata("görüntü / ses eksik")
        if abs(d["sure"] - bek) > tol:
            raise Hata("süre %s çıktı, %s olmalıydı" % (yaz_sn(d["sure"]), yaz_sn(bek)))
        r, e = _kos(["-v", "error", "-xerror", "-i", c, "-f", "null", "-"])
        if r or e.strip():
            raise Hata("dosya baştan sona oynatılamıyor: %s" % e.strip()[:200])
    except Hata as h:
        Path(c).unlink(missing_ok=True)
        raise Hata("Sonuç doğrulanamadı, dosya silindi: %s" % h)
    return "süre tuttu (%s), baştan sona sorunsuz çözüldü" % yaz_sn(d["sure"])


def arac(b, yol="", islem="bilgi", cikti="", bas=None, son=None, araliklar=None, dosyalar=None, deger=None, sayim=None):
    from ..araclar import _yol
    if isinstance(araliklar, str):
        try:
            araliklar = json.loads(araliklar)
        except ValueError:
            araliklar = [x for x in re.split(r"[;\n]+", araliklar) if x.strip()]
    c = str(_yol(b, cikti)) if cikti else ""
    if c:
        b.yaz_izni(c, "Video kaydedilecek")
    try:
        c, s = isle(islem, str(_yol(b, yol)) if yol else "", c, bas, son, araliklar, [str(_yol(b, x)) for x in dosyalar or []], deger, b.calisma, sayim)
    except Hata as e:
        return "YAPILMADI: %s" % e
    if c:
        b.degisiklik.append("yazıldı: %s" % c)
        b.kanitlar.append({"komut": "video %s%s" % (islem, " sayim=%s" % sayim if sayim is not None else ""), "kod": 0, "cikti": s[:1000]})
    return s


if __name__ == "__main__":
    import argparse
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("islem")
    a.add_argument("dosyalar", nargs="+")
    for x in ("--cikti", "--bas", "--son", "--deger"):
        a.add_argument(x)
    a.add_argument("--aralik", action="append", help="0:10-0:25 (birden çok kez)")
    a.add_argument("--sayim", help="say işlemi: bilinen nesne sayısı (ground truth)")
    g = a.parse_args()
    try:
        print(isle(g.islem, g.dosyalar[0], g.cikti or "", g.bas, g.son, g.aralik, g.dosyalar if len(g.dosyalar) > 1 else None, g.deger, sayim=g.sayim)[1])
    except Hata as e:
        sys.exit("YAPILMADI: %s" % e)

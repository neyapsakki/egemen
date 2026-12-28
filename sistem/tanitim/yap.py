"""Depo → Ayarlar → «Özellikler / Tanıtım» için kısa tanıtım videoları (dikey 720×1280, Türkçe sesli, ciddi / düzenli görünüm).
Her sahne: tek resim + Piper anlatımı; sahne içinde yumuşak giriş/çıkış; sahneler -c copy ile birleşir."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("BILGIN_EKIP_KOK", "/tmp/tanitim_kok")
sys.path.insert(0, "/home/claude/ekip/program")
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from bilgin_ekip import araclar as A, ayar, medya  # noqa: E402

W, H = 720, 1280
LACIVERT, KOYU, ALTIN, BEYAZ, GRI = (14, 27, 45), (9, 18, 31), (201, 162, 75), (245, 246, 248), (168, 180, 196)
F = "/usr/share/fonts/opentype/inter/"
f_bas = ImageFont.truetype(F + "Inter-Bold.otf", 62)
f_alt = ImageFont.truetype(F + "Inter-Regular.otf", 40)
f_kucuk = ImageFont.truetype(F + "Inter-Medium.otf", 22)
f_ornek = ImageFont.truetype(F + "Inter-Medium.otf", 34)


def sar(d, metin, font, gen):
    satir, s = [], ""
    for k in metin.split():
        t = (s + " " + k).strip()
        if d.textlength(t, font=font) <= gen:
            s = t
        else:
            satir.append(s)
            s = k
    if s:
        satir.append(s)
    return satir


def sahne_resmi(p, video_ad, no, toplam, baslik, satirlar, ornek=None):
    im = Image.new("RGB", (W, H), LACIVERT)
    d = ImageDraw.Draw(im)
    for y in range(H):      # hafif dikey geçiş
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(LACIVERT[i] * (1 - k) + KOYU[i] * k) for i in range(3)))
    d.text((60, 90), "BİLGİN ASİSTAN · TANITIM", font=f_kucuk, fill=ALTIN)
    d.text((60, 122), video_ad.replace("i", "İ").replace("ı", "I").upper(), font=f_kucuk, fill=GRI)
    d.rectangle([60, 170, 140, 174], fill=ALTIN)
    y = 380
    for s in sar(d, baslik, f_bas, W - 120):
        d.text((60, y), s, font=f_bas, fill=BEYAZ)
        y += 76
    y += 30
    for madde in satirlar:
        ilk, vurgu = True, madde.startswith("!")
        for s in sar(d, madde.lstrip("!"), f_alt, W - 150):
            if ilk:
                d.rectangle([62, y + 19, 73, y + 30], fill=ALTIN)
                ilk = False
            d.text((94, y), s, font=f_alt, fill=BEYAZ if vurgu else GRI)
            y += 54
        y += 22
    if ornek:
        y += 20
        kut = sar(d, "«" + ornek + "»", f_ornek, W - 180)
        d.rounded_rectangle([60, y, W - 60, y + 44 + 46 * len(kut)], radius=18, outline=ALTIN, width=2)
        d.text((84, y - 14), " ÖRNEK ", font=f_kucuk, fill=ALTIN, stroke_width=6, stroke_fill=KOYU)
        for i, s in enumerate(kut):
            d.text((90, y + 24 + 46 * i), s, font=f_ornek, fill=BEYAZ)
    for i in range(toplam):      # alt ilerleme çizgileri
        x = 60 + i * ((W - 120) // toplam)
        d.rectangle([x, H - 110, x + (W - 120) // toplam - 10, H - 106], fill=ALTIN if i <= no else (40, 55, 78))
    im.save(p, quality=92)


VIDEOLAR = json.loads(Path("/home/claude/tanitim/senaryo.json").read_text(encoding="utf-8"))


def yap(cikti_kl, yalniz_resim=False):
    ayar.klasorleri_hazirla()
    ff = medya.ffmpeg()
    cikti_kl.mkdir(parents=True, exist_ok=True)
    secili = [x for x in sys.argv[2:] if not x.startswith("--")]
    for v in VIDEOLAR:
        if secili and v["ad"] not in secili:
            continue
        g = Path(tempfile.mkdtemp())
        b = A.Baglam("t", g, olay=lambda *a, **k: False)
        parca = []
        for i, s in enumerate(v["sahneler"]):
            r = g / ("s%d.jpg" % i)
            sahne_resmi(r, v["baslik"], i, len(v["sahneler"]), s["baslik"], s["maddeler"], s.get("ornek"))
            if yalniz_resim:
                os.replace(r, cikti_kl / ("%s-%d.jpg" % (v["ad"], i)))
                continue
            medya.seslendir(b, s["anlatim"], "a%d" % i, hiz=1.0)
            sure = medya.sure_sn(g / ("a%d.mp3" % i)) + 0.9
            gecici = g / ("p%d.yeni.mp4" % i)
            subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", str(r), "-i", str(g / ("a%d.mp3" % i)),
                            "-filter_complex", "[0:v]format=yuv420p,loop=-1:1,trim=duration=%.2f,fade=t=in:st=0:d=0.35,fade=t=out:st=%.2f:d=0.35[v];"
                            "[1:a]adelay=350|350,apad,atrim=duration=%.2f,aformat=sample_rates=44100:channel_layouts=mono[a]" % (sure, sure - 0.35, sure),
                            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p",
                            "-r", "30", "-c:a", "aac", "-b:a", "64k", "-t", "%.2f" % sure, str(gecici)], check=True)
            os.replace(gecici, g / ("p%d.mp4" % i))
            parca.append(g / ("p%d.mp4" % i))
        if yalniz_resim:
            continue
        (g / "l.txt").write_text("".join("file '%s'\n" % p for p in parca))
        son = cikti_kl / (v["ad"] + ".mp4")
        subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(g / "l.txt"), "-c", "copy",
                        "-movflags", "+faststart", str(son) + ".yeni.mp4"], check=True)
        os.replace(str(son) + ".yeni.mp4", son)
        print("%s: %.1f sn, %d KB" % (son.name, medya.sure_sn(son), son.stat().st_size // 1024))


if __name__ == "__main__":
    yap(Path(sys.argv[1]), yalniz_resim="--resim" in sys.argv)

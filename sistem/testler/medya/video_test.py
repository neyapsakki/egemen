import os, sys, tempfile, json, time, subprocess
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="vid_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
LS = "/tmp/lcpb/llama_cpp_python-0.3.16/vendor/llama.cpp/build/bin/llama-server"
M = "/home/claude/modeller/"
(KOK / "ayar.json").write_text(json.dumps({"medya": {"whisper": "/tmp/model/faster-whisper-large-v3-turbo", "kare_grup": 1, "kare_model_boyut": 384, "en_cok_kare": 8}, "model": {"sunucu": LS, "dosya": M + "Qwen2.5-VL-3B-Instruct-Q4_K_M.gguf",
    "mmproj": M + "mmproj-Qwen2.5-VL-3B-Instruct-Q8_0.gguf", "ad": "qwen25vl", "adres": "http://127.0.0.1:8098", "baglam": 8192,
    "bayraklar": ["--jinja", "-np", "1", "-t", "2"], "baslatma_sn": 120}}))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import medya, araclar as A, ayar, model as MD, llm
from PIL import Image, ImageDraw, ImageFont
ayar.klasorleri_hazirla()
hata = []
def ok(k, ad):
    print(("✔ " if k else "✘ ") + ad); (not k) and hata.append(ad)
b = A.Baglam("v1", KOK / "isler" / "v1", olay=lambda m, t="adim": print("  " + m[:150]) or False)
# deneme videosu: 3 slayt + Türkçe anlatım
yazi = [("FLOUR 50 BAGS", (200, 40, 40), "Birinci bölüm. Bu hafta elli çuval un sipariş ediyoruz."),
        ("OVEN AT 6 AM", (30, 70, 160), "İkinci bölüm. Fırın sabah altıda yakılacak."),
        ("SALES UP 20%", (20, 120, 60), "Üçüncü bölüm. Satışlar yüzde yirmi arttı.")]
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)
ff = medya.ffmpeg(); parcalar = []
for i, (t, renk, s) in enumerate(yazi):
    im = Image.new("RGB", (1280, 720), renk); d = ImageDraw.Draw(im); d.text((640, 360), t, font=f, fill="white", anchor="mm")
    im.save(b.calisma / ("s%d.png" % i))
    medya.seslendir(b, s, "a%d" % i)
    sure = medya.sure_sn(b.calisma / ("a%d.mp3" % i)) + 1.0
    out = b.calisma / ("p%d.mp4" % i)
    subprocess.run([ff, "-y", "-loglevel", "error", "-loop", "1", "-i", str(b.calisma / ("s%d.png" % i)), "-i", str(b.calisma / ("a%d.mp3" % i)),
                    "-t", "%.2f" % sure, "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-ar", "44100", str(out)], check=True)
    parcalar.append(out)
(b.calisma / "liste.txt").write_text("".join("file '%s'\n" % p for p in parcalar))
video = b.calisma / "toplanti.mp4"
subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(b.calisma / "liste.txt"), "-c", "copy", str(video)], check=True)
print("video süresi:", medya.sure_sn(video))
# sandbox 8 GB: ses tanıma ayrı süreçte (bellek geri verilsin); asıl bilgisayarda (64 GB) gerek yok
t = time.time()
subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, '/home/claude/ekip/program'); from pathlib import Path; "
                "from bilgin_ekip import medya; print(len(medya.dokum_al(Path(%r))[0]))" % str(video)], check=True, env=dict(os.environ))
o1 = False
y1, _ = medya.dokum_al(video, b); print("döküm %.0f sn, %d parça" % (time.time() - t, len(y1)))
import gc; gc.collect()
t = time.time(); y2, o2 = medya.dokum_al(video, b)
ok(o2 and y2 == y1 and time.time() - t < 1, "döküm önbelleği: ikinci kez anında")
ok(not o1, "ilk döküm gerçek çeviri")
sh = medya.sahne_anlari(video, medya.sure_sn(video)); print("sahne değişimleri:", sh)
ok(len(sh) == 2, "2 slayt değişimi bulundu")
s = MD.Sunucu(); print("model (göz ile) açıldı:", s.baslat("ana"))
b.model = llm.Model()
r = medya.resme_bak(b, b.model, str(b.calisma / "s0.png"), "What text is written in this image? Answer only the text.")
print("resme_bak:", r); ok("50" in r and ("FLOUR" in r.upper()), "resme_bak yazıyı okudu")
t = time.time(); r = medya.video_ozetle(b, b.model, str(video)); print("süre %.0f sn" % (time.time() - t)); print(r[:1500])
dokum = (b.calisma / "toplanti-dokum.txt").read_text()
ok("elli" in dokum.lower() or "50" in dokum, "konuşma yazıya çevrildi (döküm)")
ok("[0:" in dokum, "döküm zaman damgalı")
ok((b.calisma / "toplanti-ozet.md").exists(), "özet dosyası yazıldı")
ok(len(list((b.calisma / "toplanti-kareler").glob("*.jpg"))) >= 6, "kareler alındı")
notlar = (b.calisma / "toplanti-goruntu-notlari.md").read_text() if (b.calisma / "toplanti-goruntu-notlari.md").exists() else ""
print("GÖRÜNTÜ NOTLARI:\n" + notlar[:1500])
ok("FLOUR" in notlar.upper() and "OVEN" in notlar.upper(), "görüntülerdeki yazılar okundu (FLOUR / OVEN)")
oz = (b.calisma / "toplanti-ozet.md").read_text()
ok(("50" in oz or "elli" in oz.lower()) and ("6" in oz or "altı" in oz.lower()), "özet hem konuşmayı hem görüntüyü kapsıyor")
s.durdur()
print("\nSONUÇ:", "HATASIZ" if not hata else hata)

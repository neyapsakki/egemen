"""2.7: sinematik sahneler — hazırlar geçer, bilerek bozulanlar yakalanır, ses ve video ölçülerinde, beceri doğru işte açılır."""
import os, re, shutil, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip/program"; sys.path.insert(0, str(R)); K = Path(tempfile.mkdtemp()); os.environ.setdefault("BILGIN_EKIP_KOK", str(K / "kok")); os.chdir(K)
from bilgin_ekip import beceri, uzman; from bilgin_ekip.uzman import sinema as S
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
HZ = S.sahneler(); d("hazır sahneler ve açıklamaları", set(HZ) == {"balik", "dalga", "urun", "kalp", "motor", "oyun-uzay"} and all(len(x) > 60 for x in HZ.values()), HZ)
from PIL import Image, ImageDraw; im = Image.new('RGB', (1600, 2000), '#5a3a22'); ImageDraw.Draw(im).ellipse((250, 850, 1350, 1350), fill='#c98438'); im.save('urun.jpg')
for ad in [x for x in HZ if not x.startswith("oyun")]:
    assert S.main(["sablon", ad, ad + ".js"]) == 0; t = time.time(); ok, s, b, l = S.yap(ad + ".js"); d("%s geçer (%.1f sn) %s" % (ad, time.time() - t, b), ok and [x.suffix for x in l] == [".html", ".jpg"] and "data:audio/mpeg" in l[0].read_text("utf-8")[:60000] + l[0].read_text("utf-8"), s)
    d("  tek dosya, internetsiz", not re.search(r"https?://", l[0].read_text("utf-8")))
d("üstüne yazmaz", S.main(["sablon", "balik", "balik.js"]) == 1); d("denetçi sahneyi tanır", uzman.denetle(K / "balik.html")[:2] == (True, "sinema")); Path("duz.html").write_text("<!doctype html><body>merhaba</body>", "utf-8"); d("başka sayfa kendi denetçisinde", uzman._modul("duz.html") == "html")
B = Path("balik.js").read_text("utf-8"); E = Path("urun.js").read_text("utf-8")
def boz(ad, ara, *c, k=B):
    for a, b in c: assert k.count(a) >= 1, (ad, a); k = k.replace(a, b, 1)
    Path("x.js").write_text(k, "utf-8"); t = time.time(); ok, s, _, _ = S.yap("x.js"); d("yakalanır: %s (%.1f sn)" % (ad, time.time() - t), not ok and any(re.search(ara, x) for x in s), (ok, s)); return s
s = boz("yanlış ad", r"yanlisAd.*\(satır \d+\)", ("Y.toz(c, S.toz, t);", "yanlisAd(3);")); n = int(re.search(r"satır (\d+)", " ".join(s))[1]) if "satır" in " ".join(s) else 0; d("satır numarası sahne dosyasında doğru (%d)" % n, "yanlisAd" in Path("x.js").read_text("utf-8").splitlines()[n - 1], s)
boz("yazım hatası", r"(?i)unexpected|syntax|açılmadı", ("kur(r) {", "kur(r {")); boz("siyah ekran", "boş ya da tek renk", ("  arka(c, S, t) {", "  arka(c) { c.fillStyle = '#000'; c.fillRect(0, 0, Y.W, Y.H); }, arka2(c, S, t) {"), ("  ciz(c, S, t) {", "  ciz() {}, ciz2(c, S, t) {"))
boz("donuk", "donuk", ("  adim(S, dt, t, olay) {", "  adim() {}, adim2(S, dt, t, olay) {"), ("Y.isinlar(c, t);", ""), ("Y.toz(c, S.toz, t);", ""), ("Math.sin(t * 9 - 2.2) * .35", "0"), (".25 * Math.sin(t * 5 + yn)", "0"), ("Math.sin(t * 2.1 + i * 2.4)", "0"))
boz("kadraj dışı", "kadrajdan taşıyor", ("return [Math.min(...x) - 90, Math.min(...y) - 95, Math.max(...x) + 60, Math.max(...y) + 95];", "return [Math.min(...x) - 90, Math.min(...y) - 95, Math.max(...x) + 60, Math.max(...y) + 95].map(v => v + Math.sin(S.hiz + S.o[0][0] * .05) * 1800);"))
boz("yinelenemeyen", "iki kez farklı|gerçek saat", ("const N = 22", "let sayac = 0; const N = 22"), ("Y.toz(c, S.toz, t);", "sayac += 40; Y.toz(c, S.toz, t + sayac); Y.parilti(c, sayac % 900, 0, 300);")); boz("Math.random", "Math.random", ("S.r() < dt * 5", "Math.random() < dt * 5"))
boz("internet", "dışarıdan", ("Y.toz(c, S.toz, t);", "fetch('https://ornek.com/a.png');")); boz("sürekli olay", "ses olayı", ("if (v > 330 && S.hiz <= 330) olay", "olay")); boz("üst üste yazı", "üst üste", ("Y.vinyet(c, .42);", "Y.vinyet(c, .42); Y.yazi(c, 'Bu yazı orada', Y.W / 2, Y.H * .87, { boy: 60 });"), k=E); boz("küçük yazı", "küçük", ("Y.vinyet(c, .42);", "Y.vinyet(c, .42); Y.yazi(c, 'minik', 400, 90, { boy: 12 });"), k=E); boz("olmayan ses türü", "tur şunlardan", ("tur: 'hisirti'", "tur: 'keman'"))
Path("u.js").write_text(E.replace("'Fırından yeni çıktı'", "'Bu yazı ekrana sığmayacak kadar uzun ama kendiliğinden küçülüp bütün hâliyle görünmeli, hiçbir yeri kesilmemeli'"), "utf-8"); r = S.yap("u.js"); d("uzun yazı küçülür; dikey telefon boyu", r[0], r)
shutil.copy('u-kareler.jpg', '/tmp/u-kareler.jpg') if os.name != 'nt' and Path('u-kareler.jpg').is_file() else None
from bilgin_ekip.uzman import html as H; r = H.denetle(K / 'kalp.html', 1200); d('canlı sayfa açılır, düğmesi çalışır, telefonda taşmaz', r[0] and any('1 düğme' in x for x in r[2]), r)
Path('fy').mkdir(); shutil.copy('urun.js', 'fy/urun.js'); hy = ''
try: S.yap('fy/urun.js')
except ValueError as h: hy = str(h)
d('fotoğraf yoksa ne yapacağını söyler', 'Fotoğraf yok' in hy and 'resim_uret' in hy, hy); d('fotoğraf sayfanın içinde', 'FOTO_VERI={"urun": "data:image/jpeg' in Path('urun.html').read_text('utf-8') and uzman.denetle(K / 'urun.html')[0] is True)
V = B.replace("sure: 8", "sure: 3"); Path("v.js").write_text(V, "utf-8"); t = time.time(); r = S.yap("v.js", True); d("video: 60 kare, −14 LUFS, süre doğru (%.0f sn) %s" % (time.time() - t, r[2]), r[0] and Path("v.mp4").stat().st_size > 200000, r)
Path("z.js").write_text(V.replace("ses: {", "ses: null, ses2: {"), "utf-8"); r = S.yap("z.js", True); d("sessiz sahne", r[0] and "SES_VERI=" not in Path("z.html").read_text("utf-8"), r)
for m, bek in (("yüzen balık animasyonu yap", "sinematik"), ("Kalbin nasıl attığını gösteren animasyon yap", "sinematik"), ("Fırın için 10 saniyelik reklam videosu yap", "sinematik"), ("Elektromanyetik dalgayı sinematik göster", "sinematik"), ("Pisagor teoremini animasyonla anlat", "ders-animasyonu"), ("Bu videoyu kısalt, ilk 10 saniyeyi kes", "video-kurgu")):
    l = beceri.sec(m); d("beceri: %s → %s" % (m, l[:2]), l and l[0] == bek, l)
d("işsiz açılmaz", all("sinematik" not in beceri.sec(m) for m in ("vardiya çizelgesi yap", "Haftalık un hesabını Excel'e dök", "Merhaba nasılsın", "Claude'u aç", "Dönen işçi maaşlarını hesapla")), [beceri.sec(m) for m in ("Dönen işçi maaşlarını hesapla", "vardiya çizelgesi yap")])
s = (R / "bilgin_ekip/yetenekler/sinematik/SKILL.md").read_text("utf-8"); c = (R / "bilgin_ekip/uzman/kit/sinema/cekirdek.js").read_text("utf-8"); yok = [x for x in set(re.findall(r"\bY\.(\w+)", s)) if not re.search(r"(?m)^\s*(?:TAU, )?%s\b|\b%s: \d|, %s,|%s\(|\b%s: \{" % (x, x, x, x, x), c)]; d("becerideki her yardımcı gerçekten var", not yok, yok); d("becerideki ses türleri doğru", set(re.search(r"Ses türleri: `([^`]+)`", s)[1].split()) == set(S.TURLER))
print("HATASIZ" if not hata else "HATA %d" % hata); os.chdir("/"); shutil.rmtree(K, ignore_errors=True); sys.exit(bool(hata))

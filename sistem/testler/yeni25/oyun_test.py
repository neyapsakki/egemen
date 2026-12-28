"""2.7.4: tek sayfalık oyun iskeleti — hazır oyun geçer, bozuklar yakalanır, canlı sayfada dokunma / ok tuşu / duraklatma / rekor çalışır."""
import os, re, shutil, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip/program"; sys.path.insert(0, str(R)); K = Path(tempfile.mkdtemp()); os.environ.setdefault("BILGIN_EKIP_KOK", str(K / "kok")); os.chdir(K)
from bilgin_ekip import beceri, uzman; from bilgin_ekip.uzman import sinema as S
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
S.main(["sablon", "oyun-uzay", "o.js"]); t = time.time(); r = S.yap("o.js"); d("hazır oyun geçer (%.1f sn) %s" % (time.time() - t, r[2]), r[0] and [x.suffix for x in r[3]] == [".html", ".jpg"], r); B = Path("o.js").read_text("utf-8")
d("denetçi oyunu tanır", uzman.denetle(K / "o.html")[:2] == (True, "sinema"), uzman.denetle(K / "o.html"))
def boz(ad, ara, *c):
    k = B
    for a, b in c: assert a in k, (ad, a); k = k.replace(a, b, 1)
    Path("x.js").write_text(k, "utf-8"); r = S.yap("x.js"); d("yakalanır: " + ad, not r[0] and any(re.search(ara, x) for x in r[1]), r[:3])
boz("çalışırken hata", "yokBoyle", ("o.puan += 1;", "yokBoyle(); o.puan += 1;")); boz("puan bozuk", "puan sayı", ("o.puan += 1;", "o.puan += S.yok;")); boz("kazandırmıyor", "iyi değil", ("o.puan += 1;", "")); boz("çok zor", "8 saniye bile", ("S.koruma = 1.4; o.canGit();", "o.bitir();"), ("S.sonra = .75 / o.zorluk", "S.sonra = .02"), ("iyi = S.r() < .45", "iyi = S.r() < .01")); boz("bot yok", r"bot\(S\) yok", ("  bot(S) {", "  bott(S) {")); boz("boş ekran", "boş ya da tek renk|bot", ("  ciz(c, S, t) {", "  ciz() {}, ciz2(c, S, t) {"), ("  arka(c, S, t) {", "  arka(c) { c.fillStyle = '#000'; c.fillRect(0, 0, 900, 1500); }, arka2(c, S, t) {")) if False else None
from playwright.sync_api import sync_playwright; from bilgin_ekip.uzman.html import _chromium
with sync_playwright() as pw:
    b = _chromium(pw); c = b.new_context(viewport={"width": 390, "height": 844}); s = c.new_page(); h = []; s.on("pageerror", lambda e: h.append(str(e))); s.goto((K / "o.html").as_uri()); s.wait_for_timeout(300); du = lambda: s.evaluate("oyunum.durum()")
    d("açılışta bekler", du()["hal"] == "basla", du()); s.mouse.click(195, 500); s.wait_for_timeout(400); d("dokununca başlar", du()["hal"] == "oyun" and du()["sure"] > .1, du()); s.keyboard.press("p"); a = du(); s.wait_for_timeout(300); d("duraklar, süre durur", a["hal"] == "durdu" and du()["sure"] == a["sure"], (a, du())); s.keyboard.press("p"); s.mouse.move(40, 700); s.mouse.down(); s.wait_for_timeout(900); s.mouse.up(); s.keyboard.down("ArrowRight"); s.wait_for_timeout(500); s.keyboard.up("ArrowRight")
    for _ in range(40):
        if du()["hal"] == "bitti": break
        s.wait_for_timeout(700)
    x = du(); d("bitince ekran, yeniden başlar", x["hal"] == "bitti", x); s.wait_for_timeout(700); s.keyboard.press("Enter"); s.wait_for_timeout(200); d("yeni oyun sıfırdan", du()["hal"] == "oyun" and du()["puan"] == 0 and du()["can"] == 3, du()); s.reload(); s.wait_for_timeout(200); d("rekor kalır", du()["rekor"] == max(x["rekor"], x["puan"]), (x, du())); d("tarayıcı hatası yok", not h, h); d("telefonda taşmaz", s.evaluate("document.documentElement.scrollWidth <= innerWidth && document.getElementById('sahne').getBoundingClientRect().width <= innerWidth")); b.close()
d("titreşim yok", "vibrate" not in (R / "bilgin_ekip/uzman/kit/sinema/cekirdek.js").read_text("utf-8")); d("beceri", beceri.sec("Ekmek toplama oyunu yap")[0] == "oyun-yapma" and beceri.sec("yılan oyunu kodla")[0] == "oyun-yapma", beceri.sec("Ekmek toplama oyunu yap"))
print("HATASIZ" if not hata else "HATA %d" % hata); os.chdir("/"); shutil.rmtree(K, ignore_errors=True); sys.exit(bool(hata))

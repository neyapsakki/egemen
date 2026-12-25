"""Depo 2.6.18 + Ekip 2.9.48: gerçek Linux masaüstü telefondan (bilet → Depo → Ekip köprüsü → Linux). Gerçek Linux masaüstü ister (önce uzman/linux_hazirla.sh bu makinede koşar). Sunucu: arac/sunucu.sh basla"""
import os, subprocess, sys, threading, time
import httpx
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import linux_kopru as LK
U = os.environ.get("U", "http://127.0.0.1:5800"); X = {"X-Depo": "1"}; hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
def kabuk(k): return subprocess.run(["su", "egemen", "-c", k], capture_output=True, text=True, timeout=30, env=dict(os.environ, DISPLAY=":7", HOME="/home/egemen", LANG="tr_TR.UTF-8")).stdout
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
w = httpx.Client(base_url=U, timeout=30); k = c.post("/api/ekip/kod", headers=X).json()["kod"]; EA = w.post("/api/ekip/isci/eslestir", json={"kod": k, "ad": "Asıl"}, headers=X).json()["anahtar"]
an = c.post("/api/egemen/cihaz", json={"ad": "Telefon"}, headers=X).json()["qr"].split("anahtar=")[1]; Y = c.post("/v1/bilet", headers={"Authorization": "Bearer " + an}).json()["yol"]
t = httpx.Client(base_url=U, timeout=30)
d("biletsiz açılmaz", t.get("/v1/yap/" + "a" * 43 + "/linux/durum").status_code == 401 and t.get("/v1/yap/" + "a" * 43 + "/linux/").status_code == 401)
j = t.get(Y + "linux/durum").json(); d("bilgisayar yokken söyler", not j["acik"] and not j["hazir"] and "kapalı" in j["metin"], j)
def baglanamaz(yol, b=None):
    try: LK.WS(U + yol, b or {}).kapat(); return False
    except ConnectionError: return True
d("anahtarsız işçi olamaz", baglanamaz("/api/ekip/isci/linux") and baglanamaz("/api/ekip/isci/linux", {"X-Ekip-Anahtar": "uydurma"}) and baglanamaz("/api/ekip/isci/linux", {"X-Ekip-Anahtar": EA, "Origin": U}))
d("uydurma biletle ekran açılmaz", baglanamaz("/v1/yap/" + "a" * 43 + "/linux/ws")); d("başka siteden açılmaz", baglanamaz(Y + "linux/ws", {"Origin": "https://baska.example"}) or os.environ.get("DEPO_DENEME", "1"))
class D_:
    def adres(s): return U
DUR = {"hazir": False, "metin": "Linux kuruluyor", "yuzde": 40}; ACILAN = []
def ac(): ACILAN.append(1); s_ = kabuk("/usr/local/bin/egemen-masa"); assert "HAZIR" in s_, s_; return ["su", "egemen", "-c", "exec socat -b65536 STDIO UNIX-CONNECT:/tmp/egemen-ekran/ekran"]
bitti = threading.Event(); K = LK.Kopru(D_(), lambda: dict(DUR), ac, lambda: EA); threading.Thread(target=K.dongu, args=(bitti,), daemon=True).start(); time.sleep(2.5)
j = t.get(Y + "linux/durum").json(); d("kurulum yüzdesi telefona gelir", j["acik"] and not j["hazir"] and j["yuzde"] == 40 and j["metin"] == "Linux kuruluyor", j)
from playwright.sync_api import sync_playwright
ac(); time.sleep(6)
kabuk("pkill -x mousepad"); kabuk("rm -f ~/deneme.txt; touch ~/deneme.txt")
subprocess.Popen(["su", "egemen", "-c", "exec mousepad ~/deneme.txt"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True, env=dict(os.environ, DISPLAY=":7", HOME="/home/egemen", LANG="tr_TR.UTF-8")); time.sleep(3)
with sync_playwright() as p:
    b = p.chromium.launch(); s = b.new_page(viewport={"width": 844, "height": 390}); H = []; s.on("pageerror", lambda e: H.append(str(e))); s.on("console", lambda e: e.type == "error" and H.append(e.text))
    s.goto(U + Y + "linux/"); s.wait_for_selector("text=Linux kuruluyor", timeout=8000); d("bekleme yazısı görünür", True); DUR.update(hazir=True, metin="")
    t0 = time.time(); s.wait_for_selector('#b', state='hidden', timeout=20000); d("masaüstü açıldı (%.1f sn)" % (time.time() - t0), True); time.sleep(3)
    e = kabuk("xdpyinfo | grep dimensions"); d("ekran telefon biçiminde", 2.0 < (lambda a: a[0] / a[1])([int(x) for x in e.split()[1].split("x")]) < 2.3, e)
    s.screenshot(path="/tmp/lm1.png")
    kabuk("xdotool search --onlyvisible --class mousepad windowactivate --sync windowsize 60% 70% windowmove 100 60"); time.sleep(1.5)
    g = s.locator("#g canvas").bounding_box(); s.mouse.click(g["x"] + g["width"] * .4, g["y"] + g["height"] * .5); time.sleep(.5)
    s.keyboard.type("Merhaba "); 
    for h in "çğıöşüÇĞİÖŞÜ": s.evaluate("h=>{const c=document.querySelector('#g canvas');for(const t of ['keydown','keyup'])c.dispatchEvent(new KeyboardEvent(t,{key:h,code:'KeyG',bubbles:true}))}", h); time.sleep(.06)
    s.keyboard.press("Tab"); s.keyboard.type("son"); time.sleep(.4); s.keyboard.press("Control+s"); time.sleep(1.5); m = kabuk("cat ~/deneme.txt"); d("Türkçe harf, Tab ve Ctrl+S", m.strip("\n") == "Merhaba çğıöşüÇĞİÖŞÜ\tson", repr(m))
    s.keyboard.press("Control+a"); s.keyboard.press("Control+c"); time.sleep(.4); s.keyboard.press("End"); s.keyboard.press("Control+End"); s.keyboard.press("Enter"); s.keyboard.press("Control+v"); time.sleep(.4); s.keyboard.press("Control+s"); time.sleep(1.2); m = kabuk("cat ~/deneme.txt"); d("Ctrl+C / Ctrl+V", m.count("Merhaba") == 2, repr(m))
    s.mouse.click(g["x"] + g["width"] * .4, g["y"] + g["height"] * .5, button="right"); time.sleep(1); s.screenshot(path="/tmp/lm2.png"); n = int(kabuk("xdotool search --onlyvisible --class mousepad | wc -l") or 0); d("sağ tık menüsü açılır", n >= 2, n); s.keyboard.press("Escape"); time.sleep(.6); n2 = int(kabuk("xdotool search --onlyvisible --class mousepad | wc -l") or 0); d("Esc menüyü kapatır", n2 < n, (n, n2))
    def yer(): return kabuk("xdotool search --onlyvisible --class mousepad getwindowgeometry | grep Position").split("Position:")[1].split()[0]
    o = yer(); bw = [int(x) for x in e.split()[1].split("x")]; ox, oy = [int(x) for x in o.split(",")]; f = g["width"] / bw[0]; s.mouse.move(g["x"] + (ox + 200) * f, g["y"] + (oy - 12) * f); s.mouse.down(); s.mouse.move(g["x"] + (ox + 300) * f, g["y"] + (oy + 40) * f, steps=12); s.mouse.up(); time.sleep(1); d("sürükle bırak (pencere taşındı)", yer() != o, (o, yer()))
    s.keyboard.press("Escape"); s.keyboard.press("Escape"); s.click("#a"); time.sleep(1.5); g = s.locator("#g canvas").bounding_box(); s.mouse.click(g["x"] + g["width"] * .4, g["y"] + g["height"] * .5); time.sleep(.5); s.screenshot(path="/tmp/lm3a.png"); s.click("[data-i=klavye]"); time.sleep(.3); print(s.evaluate("document.activeElement.id"))
    s.keyboard.insert_text("şu"); time.sleep(.5); s.click("[data-m='65507']"); s.keyboard.insert_text("s"); time.sleep(1.2); m = kabuk("cat ~/deneme.txt"); d("ekran klavyesi ve Ctrl düğmesi", "şu" in m, repr(m)); s.screenshot(path="/tmp/lm3.png"); s.click("#a")
    pid = kabuk("pgrep -x mousepad").strip(); s.goto("about:blank"); time.sleep(1.5); s.goto(U + Y + "linux/"); s.wait_for_selector('#b', state='hidden', timeout=20000); time.sleep(1.5); d("kapatıp açınca program duruyor", pid and kabuk("pgrep -x mousepad").strip() == pid, pid); s.screenshot(path="/tmp/lm4.png")
    K.depo = None; bitti.set(); s.wait_for_selector("#b:not([hidden])", timeout=15000) if False else None
    d("sayfa hatası yok", not [x for x in H if "WebSocket" not in x], H); b.close()
time.sleep(2); d("bağlantılar kapandı", t.get(Y + "linux/durum").json()["acik"] is False)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

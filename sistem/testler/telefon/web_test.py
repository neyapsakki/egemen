"""Chrome'daki sohbet sayfaları (Gemini / Claude / ChatGPT gibi zengin yazı kutuları): soluk yazı gerçek sanılmaz, gönderilen geri yazılmaz, «Dinliyorum» yazısı ekranda kalmaz. /tmp/deneme.apk"""
import os, threading, http.server
BU = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(BU, "mikrofon_don.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("def senaryo(")], __file__, "exec"))
SAYFA = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Sohbet</title><style>#d{white-space:nowrap;overflow:hidden}body{font:18px sans-serif;margin:16px}#k,textarea{border:1px solid #999;border-radius:16px;padding:14px;min-height:60px;outline:0;width:90%;font:18px sans-serif}.bos::before{content:attr(data-placeholder);color:#888;float:left;height:0;pointer-events:none}button{font-size:20px;padding:12px 26px;margin-top:12px}</style>
<div id=g></div><p id=d>KUTU=[]</p>EDITOR<br><button onclick="yolla()">Yolla</button><script>
const k=document.getElementById('k'),tur=TUR,SOLUK="PH";const oku=()=>tur==3?k.value:k.innerText.replace(/\\n+$/,'').replace(/\\u00a0/g,' ');
let sonD='';const haber=()=>{const d=JSON.stringify([oku(),[...document.querySelectorAll('#g p')].map(x=>x.textContent)]);if(d!==sonD){sonD=d;fetch('/d',{method:'POST',body:d})}};setInterval(haber,100);
function sol(){if(tur==1||tur==4)k.classList.toggle('bos',!oku().trim());if(tur==2){const p=k.querySelector('p');if(p)p.classList.toggle('bos',!oku().trim())};document.getElementById('d').textContent='KUTU=['+oku()+']'}
function bosalt(){if(tur==3)k.value='';else if(tur==1||tur==4)k.innerHTML='<p><br></p>';else k.innerHTML='<p data-placeholder="'+SOLUK+'"><br></p>';sol()}
function yolla(){const m=oku();if(!m.trim())return;const e=document.createElement('p');e.textContent='GITTI: '+m;document.getElementById('g').append(e);bosalt()}
// Gerçek sohbet kutuları değişikliği sayfanın içinden izler; «4» izlemeyen sayfadır (soluk yazı üstünde kalır)
if(tur==1)new MutationObserver(sol).observe(k,{childList:true,subtree:true,characterData:true});
k.addEventListener('input',()=>{if(tur==2&&!k.querySelector('p')){const m=k.innerText;k.innerHTML='<p data-placeholder="'+SOLUK+'"></p>';k.firstChild.textContent=m}sol()});bosalt()</script>"""
D = {'kutu': None, 'gitti': [], 'iz': []}      # sayfanın kendi bildirdiği hâl: ekran okuyucu araca gerek kalmaz (o araç yardımcı servisi susturuyor)
class S(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0)))); D['kutu'], D['gitti'] = j[0].strip(), j[1]; D['iz'].append(j[0].strip()); self.send_response(204); self.end_headers()
    def do_GET(self):
        t, ph = self.path.strip("/").split("/")[:2] if self.path.count("/") > 1 else ("1", "x"); from urllib.parse import unquote; ph = unquote(ph); ed = {"4": '<div id=k contenteditable=true role=textbox data-placeholder="%s"></div>' % ph, "1": '<div id=k contenteditable=true role=textbox aria-multiline=true data-placeholder="%s"></div>' % ph, "2": '<div id=k contenteditable=true role=textbox></div>', "3": '<textarea id=k placeholder="%s"></textarea>' % ph}.get(t, "")
        b = SAYFA.replace("EDITOR", ed).replace("TUR", t).replace("PH", ph).encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 8099), S).serve_forever, daemon=True).start()
def ekran(): sh("uiautomator dump --compressed /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
def dug(u, m):
    for t in re.findall(r"<node[^>]*>", u):
        if re.search(m, t): a = [int(q) for q in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', t).groups()]; return {"x": (a[0] + a[2]) // 2, "y": (a[1] + a[3]) // 2, "ham": t}
def wbul(m, s=10):
    b = time.time()
    while time.time() - b < s:
        x = dug(ekran(), m)
        if x: return x
        time.sleep(.4)
def kutu(): return D['kutu']
def yazilar(): return re.findall(r"EgemenMikYazi", sh("dumpsys window windows | grep 'Window #'"))      # ekranda gerçekten duran pencere
def acik_mik(): return bool(re.search(r"com\.bilgin[^\n]*", "\n".join(x for x in sh("dumpsys audio | grep -iE 'rec update|session:.*pack:com.bilgin'").splitlines() if "rec start" in x)))
def konus(dosya): adb("push", BU + "/" + dosya, "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm; run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
from urllib.parse import quote
def hazirla(ilk=False):
    if ilk: sh('am start -W -n com.android.settings/.Settings'); time.sleep(2)      # uygulamanın kendi içinde kenar düğmesi görünmez
    for i in range(12):
        anr()
        if dokum(): return True
        sh("settings put secure accessibility_enabled 0; settings delete secure enabled_accessibility_services; sleep 1; settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(5)
    return False
def ac(t, ph):
    D.update(kutu=None, gitti=[], iz=[]); anr(); sh("am start -a android.intent.action.VIEW -d 'http://10.0.2.2:8099/%s/%s/%d' com.android.chrome" % (t, quote(ph, safe=""), int(time.time()))); time.sleep(4)
    for _ in range(4):
        x = dug(ekran(), r'text="(?:Close app|No thanks|Use without an account|No, thanks|Got it|Accept &amp; continue|Skip|Not now)"')
        if not x: break
        sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(2)
    e = None
    for t_ in re.findall(r"<node[^>]*>", ekran()):
        if "EditText" in t_ and "url_bar" not in t_: a = [int(q) for q in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', t_).groups()]; e = {"x": (a[0] + a[2]) // 2, "y": (a[1] + a[3]) // 2, "ham": t_}
    if e: sh("input tap %d %d" % (e["x"], e["y"])); time.sleep(2.5); print("SNC not: kutu", re.findall(r'(?:text|hint)="[^"]*"', e["ham"]), flush=True)
    global YO; YO = dug(ekran(), r'text="Yolla"'); time.sleep(3.5); x = bul("Konuşarak yaz", 12)      # ekranı okuyan araç yardımcı servisi bir an kapatıyor; düğme yerine otursun
    if not x: hazirla(); e and sh("input tap %d %d" % (e["x"], e["y"])); x = bul("Konuşarak yaz", 10)
    return x
def yolla(): YO and sh("input tap %d %d" % (YO["x"], YO["y"]))
def izle(ad, s=9):
    b = time.time()
    while time.time() - b < 3 and not D["gitti"]: time.sleep(.1)
    n = len(D["iz"]); time.sleep(s); gor(ad); g = [x for x in D["iz"][n:] if x]; d(ad + " · gönderilen kutuya dönmedi", not kutu() and not g, (kutu(), g[:2])); d(ad + " · bir kez gitti", len(D["gitti"]) == 1, D["gitti"]); d(ad + " · «Dinliyorum» ekranda kalmadı", not yazilar(), dokum())
try:
    sh("pm disable-user --user 0 com.google.android.googlesdksetup; settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO" % PK); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); servis(); d("yardımcı bağlandı", hazirla(True)); b = time.time()
    while time.time() - b < 280 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s find . -name tamam" % PK))
    konus("ad.pcm")
    for t, ph, ad in (("1", "Gemini'a sorun", "Gemini gibi"), ("2", "Claude'a sorun", "Claude gibi"), ("1", "Buyurun efendim nedir", "bilinmeyen soluk yazı"), ("1", "Buyurun efendim nedir", "bilinmeyen, 2. kez"), ("1", "Buyurun efendim nedir", "bilinmeyen, 3. kez"), ("3", "Mesaj yazın", "düz kutu")):
        m = ac(t, ph); d(ad + " · dikte düğmesi çıktı", m, dokum()); 
        if not m: gor(ad); continue
        bas(m); time.sleep(6); y = kutu(); d(ad + " · yazı alta kaymadı", y and "\n" not in y, repr(y)); gor(ad + "-konustu"); say = "bilinmeyen soluk" not in ad and "2. kez" not in ad; print("SNC not:", ad, "→", y, flush=True); d(ad + " · yazdı", y, y); say and d(ad + " · soluk yazı başa eklenmedi", y and ph.split()[0] not in y, y); yolla(); izle(ad)
    # konuşurken çıkıp gitmek: yazı da mikrofon da kalmaz
    for ad, k_ in (("ana ekrana dönünce", "input keyevent HOME"), ("klavye kapanınca", "input keyevent BACK"), ("başka uygulamaya geçince", "am start -n com.android.settings/.Settings")):
        sh("input keyevent HOME"); time.sleep(1); m = ac("1", "Gemini'a sorun") or ac("1", "Gemini'a sorun"); d(ad + " · düğme çıktı", m, sh("dumpsys input_method | grep -m3 -iE 'mInputShown|mServedView|mCurFocusedWindow'")); m and bas(m); time.sleep(3); d(ad + " · dinliyordu", bul("Bitir", 3), dokum()); d(ad + " · yazısı kısa sürede çekildi", not yazilar(), dokum()); sh(k_); time.sleep(4); gor(ad); d(ad + " · «Dinliyorum» gitti", not yazilar(), dokum()); time.sleep(12); d(ad + " · geri de gelmedi", not yazilar(), dokum())
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
print('SNC not: iz', adb('logcat', '-d', '-s', 'EgemenYaz').splitlines()[-8:], flush=True)
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

"""1.0.50: yazı ilk andan telefondan çıkar, Sunucu beklenmez; söz bitince Sunucu'nun yazısı yerine konur; koparsa ya da hiç gelmezse telefonunki kalır. Sunucu sahtedir. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
import threading, asyncio, websockets, json
YAZI = "Bunu sunucu yazdı denk geldim kaç kişi geldi görmedim bile"; KIP = {"gec": 3.5, "kop": 0}
async def ws_(w):
    n = 0; await asyncio.sleep(KIP["gec"]); await w.send(json.dumps({"t": "hazir"})); b = time.time()
    async def canli():
        while True:
            await asyncio.sleep(.6); await w.send(json.dumps({"t": "canli", "kesin": YAZI, "gecici": ""}))
            if KIP["kop"] and time.time() - b > KIP["kop"]: print("SNC not: bağlantı koparıldı", flush=True); w.transport.abort(); return
    g = asyncio.create_task(canli())
    try:
        async for x in w:
            if isinstance(x, bytes): n += len(x)
            elif json.loads(x).get("t") == "bitir": g.cancel(); print("SNC not: sunucuya gelen ses", n, flush=True); await w.send(json.dumps({"t": "son", "metin": YAZI + "."})); await asyncio.sleep(.5); return
    except Exception as h: print("SNC not: ws", type(h).__name__, flush=True)
    finally: g.cancel()
async def sun():
    async with websockets.serve(ws_, "0.0.0.0", 8124, max_size=None): await asyncio.Future()
threading.Thread(target=lambda: asyncio.run(sun()), daemon=True).start()
def bekle(f, s):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(.2)
def basla(ad, gec, kop=0):
    KIP.update(gec=gec, kop=kop); m = ac("1", "Gemini'a sorun"); d(ad + " · mikrofon var", m, dokum()); m and bas(m); return m
try:
    sh("settings put global window_animation_scale 0; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); kurulum(); b = time.time()
    while time.time() - b < 300 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    if "tamam" not in sh("run-as %s find . -name tamam" % PK): d("ses tanıma inmedi (ortam), deneme yapılamadı", False); bitir_()
    yay("--es qr 'http://10.0.2.2:8124/v1#anahtar=egm_%s'" % ("d" * 24)); konus("ad.pcm")
    var_ = lambda x: x in (kutu() or "").lower()
    if basla("açık sunucu", 1):
        t0 = time.time(); x = bekle(lambda: kutu(), 20); print("SNC not: ilk yazı %.1f sn" % (time.time() - t0), x, flush=True); d("konuşurken telefon yazdı", bekle(lambda: var_("geldi"), 20) and not var_("sunucu"), kutu()); gor("konusurken"); d("sunucunun yazısı araya girmedi", not any(q and "sunucu" in q.lower() for q in D["iz"]), D["iz"][-4:])
        x = bul("Bitir", 3); x and bas(x); d("bitince sunucu düzeltti", bekle(lambda: var_("denk geldim"), 12), kutu()); time.sleep(5); gor("duzeltti"); d("yazı bir kez", (kutu() or "").lower().count("denk") == 1 and not var_("ugreen"), kutu()); print("SNC not: geçmiş", [q for q in D["iz"] if q][-6:], flush=True); yolla(); izle("açık sunucu")
    if basla("hemen gönderince", 1):
        bekle(lambda: var_("geldi"), 25); yolla(); time.sleep(2); d("telefonunki gitti", D["gitti"] and "geldi" in str(D["gitti"][0]).lower(), D["gitti"]); izle("hemen gönderince")
    if basla("sonra kopan", 1, 2):
        d("telefon yazmayı sürdürdü", bekle(lambda: var_("geldi"), 25), kutu()); x = bul("Bitir", 3); x and bas(x); time.sleep(6); gor("koptu"); d("söz tamam, bir kez", (kutu() or "").lower().count("geldi") == 1, kutu()); yolla(); time.sleep(2)
    if basla("hiç gelmeyen", 90):
        d("telefon yazdı", bekle(lambda: var_("geldi"), 25), kutu()); x = bul("Bitir", 3); x and bas(x); time.sleep(10); gor("gelmedi"); d("yazı duruyor", var_("geldi"), kutu()); d("düğme yeniden hazır", bul("Konuşarak yaz", 5), dokum())
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()

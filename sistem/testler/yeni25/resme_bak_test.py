"""2.5.5 «resme bak» donması (24.12.2026: iki iş 10'ar dakika bekledi). Gerçek MCP sunucusu + gerçek aktarıcı + gerçek Sunucu sınıfı, sahte llama-server.
Kullanım: python resme_bak_test.py [program klasörü] [süre sınırı]    (Windows'ta ve Linux'ta çalışır; eski sürümle karşılaştırmak için klasör verilir)"""
import asyncio, json, os, sys, tempfile, threading, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); SINIR = int(sys.argv[2]) if len(sys.argv) > 2 else 120
KOK = Path(tempfile.mkdtemp(prefix="resme_")); os.environ.update(BILGIN_EKIP_KOK=str(KOK), no_proxy="127.0.0.1,localhost", PYTHONUTF8="1"); sys.path.insert(0, P)
KAPI = 20000 + os.getpid() % 20000      # donan eski denemenin sunucusu arkada kalırsa karışmasın
SAHTE = KOK / "llama.py"; SAHTE.write_text('''
import http.server, json, sys, time
a = sys.argv[1:]; goz = "--mmproj" in a; port = int(a[a.index("--port") + 1]); time.sleep(1)
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *x): pass
    def _y(s, o, k=200): b = json.dumps(o).encode(); s.send_response(k); s.send_header("Content-Type", "application/json"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s._y({"status": "ok"})
    def do_POST(s):
        g = s.rfile.read(int(s.headers["Content-Length"]))
        if b"image_url" in g and not goz: return s._y({"error": {"code": 500, "message": "image input is not supported", "type": "server_error"}}, 500)
        s._y({"choices": [{"message": {"content": "Resimde bir un takip tablosu var."}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 9, "completion_tokens": 4}})
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
''', "utf-8")
for x in ("m.gguf", "goz.gguf"): (KOK / x).write_text("x")
(KOK / "ayar.json").write_text(json.dumps({"model": {"adres": "http://127.0.0.1:%d" % KAPI, "ad": "yerel", "sunucu": sys.executable, "dosya": str(KOK / "m.gguf"), "mmproj": str(KOK / "goz.gguf"), "baglam": 32768, "guvenli_surum": "9", "bayrak_surum": "2.1", "bayraklar": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "1"]}}), "utf-8")
import bilgin_ekip
from bilgin_ekip import ayar, bilgin_mcp, kodcu, model as MO, motor
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "TAMAM" if k else "HATA", ad, "" if k else str(e)[:900], flush=True)
ko = MO.Sunucu.komut; MO.Sunucu.komut = lambda s, *a, **k: [sys.executable, str(SAHTE)] + ko(s, *a, **k)[1:]; MO.Sunucu.cuda_denetle = lambda s, taban=None: ""; MO.nvidia = lambda: None
sv = MO.Sunucu(); assert sv.baslat("ana"), sv.son_hata
M = motor.Motor(sv, None); V = kodcu.Vekil("http://127.0.0.1:%d" % KAPI, kart=M._kart); IS = KOK / "isler" / "1"; IS.mkdir(parents=True)
from PIL import Image, ImageDraw, ImageFont
r = Image.new("RGB", (900, 300), "white"); ImageDraw.Draw(r).text((40, 90), "HAFTALIK UN TAKIBI 435 KG", fill="black", font=ImageFont.load_default(48)); r.save(IS / "a.png")
T = bilgin_mcp.tarif(1, IS, "belge", V.adres + "/_bilgin/kart")
if "resme_bak" not in T["command"]: T = bilgin_mcp.tarif(1, IS, "genis", V.adres + "/_bilgin/kart")
print("SNC sürüm", bilgin_ekip.SURUM, flush=True)
async def ana():
    e = dict(os.environ, **T["environment"]); e["PYTHONPATH"] = P
    async with stdio_client(StdioServerParameters(command=T["command"][0], args=T["command"][1:], env=e)) as (o, y), ClientSession(o, y) as s:
        await s.initialize(); ad = [t.name for t in (await s.list_tools()).tools]; d("resme_bak listede", "resme_bak" in ad, ad)
        for n in (1, 2):
            t = time.time()
            try: c = await asyncio.wait_for(s.call_tool("resme_bak", {"yol": str(IS / "a.png"), "soru": "Ne var?"}), SINIR); m = c.content[0].text
            except asyncio.TimeoutError: m = "DONDU"
            print("SNC %d. çağrı %.1f sn" % (n, time.time() - t), flush=True)
            d("%d. çağrı: resme bakıldı" % n, "un takip tablosu" in m, m); d("%d. çağrı: yazı okundu" % n, "435" in m, m)
            if m == "DONDU": os._exit(1)
        d("model gözüyle açık kaldı", sv.goz_acik); sv.goz_t = 1; sv.hazirla("ana"); d("sonra hızlı hâline döner", not sv.goz_acik and "draft-mtp" in " ".join(sv.komut()))
        if hasattr(bilgin_mcp, "_sureli"):      # göz dosyası bozuksa: iş yine modelsiz kalmaz, araç yazıları verir
            a = sv.komut; sv.komut = lambda *x, **k: (_ for _ in ()).throw(RuntimeError("göz bozuk")) if sv._goz_gerek("ana") else a(*x, **k); b = sv.baslat
            def bs(*x, **k):
                try: return b(*x, **k)
                except RuntimeError as h: sv.son_hata = str(h); return False
            sv.baslat = bs; m = (await asyncio.wait_for(s.call_tool("resme_bak", {"yol": str(IS / "a.png")}), SINIR)).content[0].text
            d("göz açılamazsa yazılar yine gelir, model açık kalır", "435" in m and sv.calisiyor_mu(), m)
asyncio.run(ana()); sv.durdur(); V.kapat()
async def yavas():
    bilgin_mcp.SURE_SN["x"] = 1; return await bilgin_mcp._sureli("x", time.sleep, 3)
if hasattr(bilgin_mcp, "_sureli"): d("donan araç süresi dolunca bırakılır", "YENİDEN DENEME" in asyncio.run(yavas()))
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

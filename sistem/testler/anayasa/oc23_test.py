"""2.3 — GERÇEK OpenCode + sahte model: anayasal kabiliyetler uçtan uca. Model sunucusu taklit; ajan programı, aktarıcı, araç sunucusu gerçektir."""
import http.server, json, os, re, sys, tempfile, threading, shutil, time
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="oc23_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
gelen, PLAN, ADIM = [], [], [0]
def olay(d, f=None):
    return b"data: " + json.dumps({"id": "x", "object": "chat.completion.chunk", "created": 1, "model": "m", "choices": [{"index": 0, "delta": d, "finish_reason": f}]}).encode() + b"\n\n"
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_GET(self):
        v = b'{"data":[{"id":"m"}]}'; self.send_response(200); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); gelen.append(j)
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
        def y(v): self.wfile.write(b"%x\r\n%s\r\n" % (len(v), v)); self.wfile.flush()
        if not j.get("tools"): x = {"yaz": "başlık"}
        else:
            x = PLAN[ADIM[0]] if ADIM[0] < len(PLAN) else {"yaz": "tamam"}
            ADIM[0] += 1
            x = x(j) if callable(x) else x
        try:
            if "dongu" in x:
                for i in range(4000):      # model takıldı: durdurulmazsa 4000 satır yazar
                    y(olay({"content": x["dongu"]})); self.server.yazilan = i
            elif "arac" in x:
                y(olay({"role": "assistant", "tool_calls": [{"index": 0, "id": "c%d" % len(gelen), "type": "function", "function": {"name": x["arac"], "arguments": json.dumps(x["g"], ensure_ascii=False)}}]})); y(olay({}, "tool_calls"))
            else:
                y(olay({"role": "assistant", "content": x["yaz"]})); y(olay({}, "stop"))
            y(b"data: [DONE]\n\n"); self.wfile.write(b"0\r\n\r\n")
        except OSError:
            self.server.kesildi = True; self.close_connection = True
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); s.kesildi, s.yazilan = False, 0; threading.Thread(target=s.serve_forever, daemon=True).start()
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"))
(T / "ayar.json").write_text(json.dumps({"model": {"ad": "m", "adres": "http://127.0.0.1:%d" % s.server_port, "baglam": 65536}, "kod": {"opencode": os.environ.get("OC", "/tmp/bkok/opencode/1.19.3/opencode")}}))
from bilgin_ekip import ayar, motor as M, araclar as A, cikti as C
ayar.klasorleri_hazirla()
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:1500], flush=True)
def son_arac(j): return next(m for m in reversed(j["messages"]) if m["role"] == "tool")["content"]
def kos(ad, plan, dosya=None, metin="iş", **k):
    PLAN[:] = plan; ADIM[0] = 0; gelen.clear(); ol = []
    b = A.Baglam(ad, T / "isler" / ad, olay=lambda x, t="adim": ol.append(x) or False)
    for a, i in (dosya or {}).items(): (b.calisma / a).write_text(i, encoding="utf-8")
    for x, v in k.items(): setattr(b, x, v)
    return b, M.opencode(b, metin, b.calisma, profil="kod" if not k else "medya", sure=150), ol

# 1 — şaşırmadan düzeltme
def isaretle(j):
    s = son_arac(j); i = re.search(r"(\d+:[a-z0-9]{3})│     return a \* b", s).group(1)
    return {"arac": "bilgin_satir_duzenle", "g": {"yol": "h.py", "islemler": [{"islem": "degistir", "bas": i, "yeni": "    return round(a * b, 2)"}]}}
b, c, _ = kos("sat", [{"arac": "bilgin_satir_oku", "g": {"yol": "h.py"}}, isaretle, {"arac": "bilgin_satir_duzenle", "g": {"yol": "h.py", "islemler": [{"islem": "sil", "bas": "1:zzz"}]}}],
              {"h.py": "def kdv(a, b):\n    return a * b\n"})
d("1 satır işaretiyle düzeltti; yanlış işaret hiçbir şey yazmadı", (b.calisma / "h.py").read_text() == "def kdv(a, b):\n    return round(a * b, 2)\n" and "YAZILMADI" in son_arac(gelen[-1]), (c.hatalar, c.stderr[-500:], (b.calisma / "h.py").read_text()))
# 2 — uzun çıktı
b, c, _ = kos("uzun", [{"arac": "bash", "g": {"command": "python3 -c \"print('\\n'.join('satır %d normal çıktı yazısı' % i if i != 900 else 'HATA: 900. satırda kasa açığı' for i in range(1500)))\"", "description": "x"}},
                       lambda j: {"arac": "bilgin_cikti_oku", "g": {"no": re.search(r"no: ([0-9a-f]{10})", son_arac(j)).group(1), "ara": "satır 777 "}}])
t = son_arac([j for j in gelen if j.get("tools")][1])
if os.environ.get("BAK"): print(t[:900], "\n....\n", t[-1500:])
d("2 uzun çıktı kısaldı, aradaki hata satırı ve yeri verildi", len(t) < 8000 and "ÇIKTI UZUN" in t and "900. satırda kasa açığı" in t, (len(t), t[:600], c.hatalar))
d("2 tamamı dosyada; cikti_oku ortadan buldu", "778: satır 777 normal" in son_arac(gelen[-1]) and any("satır 1499" in p.read_text() for p in C.klasor(b.calisma).glob("*.txt")), son_arac(gelen[-1])[:300])
x = [json.dumps(j["messages"][3], ensure_ascii=False) for j in gelen if j.get("tools") and len(j["messages"]) > 3]
d("2 aynı çıktı her istekte aynı metne kısalıyor (önbellek bozulmaz)", len(set(x)) == 1, x[:2])
# 3 — tekrar
t0 = time.time(); b, c, _ = kos("dongu", [{"dongu": "Şimdi dosyayı yeniden kontrol ediyorum ve düzeltiyorum.\n"}])
d("3 döngüye giren yazma kesildi (4000 satır yerine %d), süreç düzgün bitti" % s.yazilan, c.vekil["tekrar_kesildi"] == 1 and s.yazilan < 2500 and not c.durma and time.time() - t0 < 60, (c.vekil, s.yazilan, c.durma))
b, c, _ = kos("ayni", [{"arac": "bash", "g": {"command": "echo ayni", "description": "x"}}] * 6)
d("3 aynı adım: 3. seferde uyarıldı, 4. seferde durdu", c.durma == "tekrar_eylem" and any("aynen 3 kez" in json.dumps(j, ensure_ascii=False) for j in gelen), (c.durma, len(gelen)))
y = lambda k: {"arac": "write", "g": {"filePath": str(T / "isler" / "sal" / "a.py"), "content": k}}      # noqa: E731
b, c, _ = kos("sal", [y("x = 1\n"), y("x = 2\n")] * 5)
d("3 iki hâl arasında gidip gelen dosya: durdu", c.durma in ("tekrar_salinim", "tekrar_eylem"), (c.durma, len(c.araclar), c.hatalar))
b, c, _ = kos("istendi", [{"dongu": "Merhaba dünya, bu satır isteğe göre yazıldı.\n"}], metin="Bu cümleyi 200 kez yaz")
d("3 kullanıcı tekrarı kendisi istediyse kesilmez", c.vekil["tekrar_kesildi"] == 0, c.vekil)
# 9 — ekran kartı sırası: resim aracı çalışırken model inip geri geliyor
kart = []
sd = T / "sd-cli"; sd.write_text("#!%s\nimport sys\nfrom PIL import Image\nimport os\na=sys.argv; p=a[a.index('-o')+1]; w,h=int(a[a.index('-W')+1]),int(a[a.index('-H')+1])\nn=os.path.join(os.path.dirname(a[0]),'say'); k=int(open(n).read()) if os.path.exists(n) else 0; open(n,'w').write(str(k+1))\nim=Image.linear_gradient('L').resize((w,h)) if k else Image.new('L',(w,h),0)\nim.save(p)\n" % sys.executable); os.chmod(sd, 0o755)
os.environ["BILGIN_SD_CLI"] = str(sd)
b, c, _ = kos("resim", [{"arac": "bilgin_resim_uret", "g": {"istem": "a bakery sign that says 'SICAK EKMEK'", "dosya_adi": "tabela.png", "boyut": "dikey"}}], kart=lambda i: kart.append(i) or True)
from PIL import Image
im = b.calisma / "tabela.png"
d("9 resim üretildi; model karttan indi ve geri geldi; ilk boş resim atılıp yenilendi", im.is_file() and Image.open(im).size == (768, 1344) and kart == ["birak", "al"] and (T / "say").read_text() == "2", (kart, son_arac(gelen[-1])[:400], c.stderr[-300:]))
kart.clear(); sd.write_text("#!/bin/bash\necho 'error: out of memory' >&2; exit 1\n")
b, c, _ = kos("resim2", [{"arac": "bilgin_resim_uret", "g": {"istem": "a red apple on a table"}}], kart=lambda i: kart.append(i) or True)
d("9 resim motoru çökse de ana model geri geldi, neden yazıldı", kart == ["birak", "al"] and "out of memory" in son_arac(gelen[-1]), (kart, son_arac(gelen[-1])))
kart.clear()
b, c, _ = kos("resim3", [{"arac": "bilgin_resim_uret", "g": {"istem": "nude woman"}}], kart=lambda i: kart.append(i) or True)
d("9 uygunsuz istek: üretilmedi, kart hiç boşaltılmadı", not kart and "üretilmez" in son_arac(gelen[-1]), (kart, son_arac(gelen[-1])))
shutil.rmtree(T, ignore_errors=True)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); os._exit(bool(hata))

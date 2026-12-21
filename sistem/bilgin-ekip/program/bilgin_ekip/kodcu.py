"""Kod ajanı — OpenCode (açık kaynak, MIT) başsız çalıştırılır ve AYNI yerel modeli (llama-server) kullanır.
Araştırma 21.12.2026: kod işlerinde «tek güçlü kod ajanı + test çalıştıran denetçi», birden çok ajandan iyi sonuç veriyor.
Bu yüzden kod uzmanı büyük bir kodlama işini «kod_ajani» aracıyla OpenCode'a verir; sonucu kendi komut aracıyla (testler) dener,
denetçi de ayrıca doğrular. OpenCode yoksa ya da kapalıysa uzman kendi araçlarıyla çalışmaya devam eder.

Güvenlik:
* İndirilen bir projenin içindeki OpenCode ayarları OKUNMAZ (OPENCODE_DISABLE_PROJECT_CONFIG) — yapılandırmayı biz veririz.
* Yalnız işin klasöründe çalışır (external_directory: deny). Tehlikeli komutlar (biçimlendirme, kayıt defteri, toplu silme,
  kapatma…) kesin yasak; geri kalanı kendiliğinden onaylanır (--auto yalnız «yasaklanmamış» olanları onaylar).
* Kendiliğinden güncelleme ve model listesi indirme kapalı (ömürlük, sabit sürüm)."""
import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

from . import ayar, guvenlik

YASAK_KOMUT = ["format *", "diskpart*", "reg add*", "reg delete*", "bcdedit*", "shutdown*", "Restart-Computer*", "Stop-Computer*",
               "rm -rf /*", "rm -rf ~*", "Remove-Item * -Recurse*C:\\*", "del /s*", "rd /s*", "rmdir /s*", "cipher /w*",
               "Set-ExecutionPolicy*", "net user*", "netsh*", "sc delete*", "schtasks*", "takeown*", "icacls*", "vssadmin*",
               "wmic*", "Invoke-Expression*", "iex *", "curl * | *", "irm * | iex*", "git push*", "npm publish*"]


KAYIT = os.environ.get("BILGIN_VEKIL_KAYIT")      # sorun ayıklama: son isteği bu dosyaya yazar (yalnız elle açılır)


class Vekil:
    """OpenCode ile model sunucusu arasında, YALNIZ bu bilgisayarın içinden erişilen (127.0.0.1, rastgele kapı) geçici aktarıcı.
    Neden: 21.12 denemesinde OpenCode, yalnız araç çağrısı içeren asistan mesajını «content: null» diye yolladı; Qwen'in sohbet
    şablonu bunu kaldıramayıp 500 hatası verdi ve kod ajanı ikinci adımda durdu. Aktarıcı mesajları düzeltir (null → ""), yanıtı
    olduğu gibi (akış hâlinde) geri verir. Yalnız kod ajanı çalışırken açıktır; iş bitince kapanır."""

    def __init__(self, hedef, dusunme=None, sure=3600):
        """dusunme: None = modele dokunma; False / True = Qwen'in düşünme kipini her istekte kapat / aç (2.0 kademe merdiveni).
        sure: tek model çağrısının en uzun süresi (sn)."""
        import http.server
        import socketserver
        import urllib.request
        hedef = hedef.rstrip("/")

        class Isleyici(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):      # sessiz
                pass

            def _ilet(self, yontem):
                uzunluk = int(self.headers.get("Content-Length") or 0)
                govde = self.rfile.read(uzunluk) if uzunluk else None
                if govde and "json" in (self.headers.get("Content-Type") or ""):
                    try:
                        j = json.loads(govde)
                        Vekil.duzelt(j)
                        if dusunme is not None and isinstance(j, dict) and "messages" in j:
                            ef = "high" if dusunme else "off"      # llm.py ile aynı yol (Qwen sohbet şablonu iki anahtarı da okur)
                            k_ = dict(j.get("chat_template_kwargs") or {})
                            k_.update(enable_thinking=bool(dusunme), reasoning_effort=ef)
                            j["chat_template_kwargs"] = k_
                            j["reasoning_effort"] = ef
                        govde = json.dumps(j, ensure_ascii=False).encode("utf-8")
                        if KAYIT:
                            Path(KAYIT).write_bytes(govde)
                    except ValueError:
                        pass
                bas = {k: v for k, v in self.headers.items() if k.lower() in ("content-type", "accept", "authorization")}
                r = urllib.request.Request(hedef + self.path, data=govde, method=yontem, headers=bas)
                try:
                    c = urllib.request.urlopen(r, timeout=sure)
                except urllib.error.HTTPError as e:
                    c = e
                except OSError as e:
                    self.send_response(502)
                    v = json.dumps({"error": {"message": "model sunucusuna ulaşılamadı: %s" % e}}).encode()
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(v)))
                    self.end_headers()
                    self.wfile.write(v)
                    return
                self.send_response(c.status if hasattr(c, "status") else c.code)
                self.send_header("Content-Type", c.headers.get("Content-Type", "application/json"))
                self.send_header("Transfer-Encoding", "chunked")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                try:
                    while True:
                        parca = c.read1(65536) if hasattr(c, "read1") else c.read(65536)
                        if not parca:
                            break
                        self.wfile.write(b"%x\r\n%s\r\n" % (len(parca), parca))
                        self.wfile.flush()
                    self.wfile.write(b"0\r\n\r\n")
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    c.close()

            def do_POST(self):      # noqa: N802
                self._ilet("POST")

            def do_GET(self):      # noqa: N802
                self._ilet("GET")

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        self.sunucu = S(("127.0.0.1", 0), Isleyici)
        self.adres = "http://127.0.0.1:%d" % self.sunucu.server_address[1]
        threading.Thread(target=self.sunucu.serve_forever, daemon=True, name="kod-vekil").start()

    @staticmethod
    def duzelt(j):
        for m in j.get("messages") or []:
            if not isinstance(m, dict):
                continue
            if m.get("content") is None:
                m["content"] = ""
            elif isinstance(m["content"], list) and not m["content"]:
                m["content"] = ""
            for k in ("reasoning_content", "reasoning"):
                # Araç çağıran asistan mesajındaki düşünce geri yollanınca llama.cpp içeriği null yapıyor ve Qwen şablonu 500 veriyor
                # (21.12, ikinci deneme). Eski düşünceler modele zaten gerekmez: atılır.
                if k in m and (m[k] is None or m.get("tool_calls") or m.get("role") == "assistant"):
                    del m[k]
            for tc in m.get("tool_calls") or []:
                f = tc.get("function") or {}
                if f.get("arguments") is None:
                    f["arguments"] = "{}"
        return j

    def kapat(self):
        self.sunucu.shutdown()
        self.sunucu.server_close()


def yol():
    a = (ayar.oku().get("kod") or {}).get("opencode") or ""
    if a and Path(a).is_file():
        return a
    for aday in ([ayar.KOK / "opencode" / "node_modules" / ".bin" / ("opencode.cmd" if ayar.WINDOWS else "opencode")]):
        if aday.is_file():
            return str(aday)
    return shutil.which("opencode") or ""


def acik():
    return (ayar.oku().get("kod") or {}).get("kip", "arac") != "kapali" and bool(yol())


def yapilandirma(a=None, adres=None, mcp=None, disari=False):
    a = a or ayar.oku()
    m = a["model"]
    ad = m.get("ad") or "yerel"
    baglam = int(m.get("baglam") or 32768)
    izin = {"*": "allow"}
    izin.update({k: "deny" for k in YASAK_KOMUT})
    return {
        "$schema": "https://opencode.ai/config.json",
        "model": "bilgin/%s" % ad,
        "small_model": "bilgin/%s" % ad,
        "autoupdate": False,
        "share": "disabled",
        "provider": {"bilgin": {
            "npm": "@ai-sdk/openai-compatible", "name": "Bilgin yerel model",
            "options": {"baseURL": (adres or m["adres"]).rstrip("/") + "/v1", "apiKey": "yerel"},
            "models": {ad: {"name": ad, "tool_call": True, "reasoning": True,
                            "limit": {"context": baglam, "output": min(32768, baglam // 4)}}}}},
        "permission": {"edit": "allow", "read": "allow", "bash": izin, "webfetch": "allow",
                       "external_directory": "allow" if disari else "deny", "doom_loop": "deny"},
        **({"mcp": mcp} if mcp else {}),
    }


def ortam(a=None, adres=None, mcp=None, disari=False):
    e = dict(os.environ)
    e.update(OPENCODE_CONFIG_CONTENT=json.dumps(yapilandirma(a, adres, mcp, disari), ensure_ascii=False), OPENCODE_DISABLE_PROJECT_CONFIG="1",
             OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1", OPENCODE_DISABLE_CLAUDE_CODE="1",
             PYTHONUTF8="1", NO_COLOR="1")
    e.pop("OPENCODE_CONFIG", None)
    return e


def _olay_ozeti(o):
    """`opencode run --format json` olayından kısa ilerleme yazısı (biçim sürümden sürüme değişebilir; esnek okunur)."""
    t = o.get("type", "")
    p = o.get("part") or o.get("properties", {}).get("part") or {}
    if t in ("tool_use", "tool") or p.get("type") == "tool":
        arac = p.get("tool") or o.get("tool") or "?"
        st = p.get("state") or {}
        girdi = st.get("input") or {}
        hedef = girdi.get("filePath") or girdi.get("path") or girdi.get("command") or girdi.get("pattern") or ""
        return "⌨ %s %s" % (arac, str(hedef)[:120])
    return ""


def calistir(b, gorev, klasor="", sure=1800):
    """OpenCode'a işi verir; değişen dosyaları ve son yanıtı döner."""
    oc = yol()
    if not oc:
        return "Kod ajanı (OpenCode) kurulu değil; kendi araçlarınla devam et."
    from .araclar import _yol
    kl = _yol(b, klasor) if klasor else b.calisma
    kl.mkdir(parents=True, exist_ok=True)
    once = {str(p): p.stat().st_mtime for p in kl.rglob("*") if p.is_file() and ".git" not in p.parts}
    k = [oc, "run", "--format", "json", "--auto", "--pure", "--dir", str(kl), "--title", "Bilgin %s" % b.is_id,
         "--", guvenlik.gizli_temizle(gorev)]
    if ayar.WINDOWS and oc.lower().endswith(".cmd"):
        k = ["cmd", "/c"] + k
    t0 = time.time()
    metinler, araclar, hata, hata_olay = [], [], [], []
    vekil = Vekil(ayar.oku()["model"]["adres"])
    try:
        p = subprocess.Popen(k, cwd=str(kl), stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                             env=ortam(adres=vekil.adres), creationflags=0x08000000 if ayar.WINDOWS else 0)
        return _izle(b, p, kl, once, t0, metinler, araclar, hata, hata_olay, sure)
    finally:
        vekil.kapat()


def _izle(b, p, kl, once, t0, metinler, araclar, hata, hata_olay, sure):
    hata_okuyucu = threading.Thread(target=lambda: hata.append(p.stderr.read().decode("utf-8", "replace")), daemon=True)
    hata_okuyucu.start()
    son_bildirim = 0.0
    zaman_asimi = threading.Timer(max(60, int(sure)), p.kill)
    zaman_asimi.start()
    try:
        for satir in p.stdout:
            try:
                o = json.loads(satir)
            except ValueError:
                continue
            pp = o.get("part") or {}
            if pp.get("type") == "text" and pp.get("text"):
                metinler.append(pp["text"])
            elif o.get("type") == "text" and o.get("text"):
                metinler.append(o["text"])
            if o.get("type") == "error" or o.get("error"):
                hata_olay.append(str(o.get("error") or o)[:500])
            oz = _olay_ozeti(o)
            if oz:
                araclar.append(oz)
                if time.time() - son_bildirim > 8 and getattr(b, "olay", None):
                    son_bildirim = time.time()
                    b.olay("🧑‍💻 Kod ajanı: %s" % oz)
        p.wait()
    finally:
        zaman_asimi.cancel()
    hata_okuyucu.join(5)
    degisen = sorted(str(Path(x).relative_to(kl)) for x in
                     [str(q) for q in kl.rglob("*") if q.is_file() and ".git" not in q.parts]
                     if x not in once or Path(x).stat().st_mtime != once[x])
    for d in degisen:
        b.degisiklik.append("kod ajanı: %s" % d)
    b.kanitlar.append({"komut": "opencode run (kod ajanı)", "kod": p.returncode, "cikti": ("\n".join(araclar[-30:]))[:3000]})
    sure_ = time.time() - t0
    if p.returncode not in (0, None) and not metinler:
        return ("Kod ajanı yarıda kaldı (çıkış %s, %.0f sn, %d araç adımı).\nDeğişen / yeni dosyalar: %s\nHata: %s\n\n"
                "Yapılanı kontrol et (dosyaları oku, test et); eksik kalanı kendin tamamla." % (
                    p.returncode, sure_, len(araclar), ", ".join(degisen) or "(yok)",
                    ((hata_olay[-1] if hata_olay else "") + " " + (hata[0] if hata else ""))[-1500:].strip() or "(ayrıntı yok)"))
    return ("Kod ajanı bitti (%.0f sn, %d araç adımı).\nDeğişen / yeni dosyalar: %s\n\nSon yanıtı:\n%s\n\n"
            "ŞİMDİ kendin doğrula: testleri / programı komut aracıyla çalıştır, çıktıya bak." %
            (sure_, len(araclar), ", ".join(degisen) or "(yok)", ("\n".join(metinler))[-6000:] or "(yazı yok)"))

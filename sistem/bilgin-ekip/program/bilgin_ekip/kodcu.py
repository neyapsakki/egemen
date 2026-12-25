"""Kod ajanı — OpenCode (açık kaynak, MIT) başsız çalıştırılır ve AYNI yerel modeli (llama-server) kullanır.
Araştırma 21.12.2026: kod işlerinde «tek güçlü kod ajanı + test çalıştıran denetçi», birden çok ajandan iyi sonuç veriyor.
Bu yüzden kod uzmanı büyük bir kodlama işini «kod_ajani» aracıyla OpenCode'a verir; sonucu kendi komut aracıyla (testler) dener,
denetçi de ayrıca doğrular. OpenCode yoksa ya da kapalıysa uzman kendi araçlarıyla çalışmaya devam eder.

Güvenlik:
* İndirilen bir projenin içindeki OpenCode ayarları OKUNMAZ (OPENCODE_DISABLE_PROJECT_CONFIG) — yapılandırmayı biz veririz.
* Yalnız işin klasöründe çalışır (external_directory: deny). Tehlikeli komutlar (biçimlendirme, kayıt defteri, toplu silme,
  kapatma…) kesin yasak; geri kalanı kendiliğinden onaylanır (--auto yalnız «yasaklanmamış» olanları onaylar).
* Kendiliğinden güncelleme ve model listesi indirme kapalı (ömürlük, sabit sürüm)."""
import http.client
import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import ayar, cikti, gizli, guvenlik, tekrar

YASAK_KOMUT = ["format *", "diskpart*", "reg add*", "reg delete*", "bcdedit*", "shutdown*", "Restart-Computer*", "Stop-Computer*",
               "rm -rf /*", "rm -rf ~*", "Remove-Item * -Recurse*C:\\*", "del /s*", "rd /s*", "rmdir /s*", "cipher /w*",
               "Set-ExecutionPolicy*", "net user*", "netsh*", "sc delete*", "schtasks*", "takeown*", "icacls*", "vssadmin*",
               "wmic*", "Invoke-Expression*", "iex *", "curl * | *", "irm * | iex*", "git push*", "npm publish*",
               "*winget install*", "*winget uninstall*", "*winget upgrade*", "*choco install*", "*scoop install*", "msiexec*", "*install-package*", "*Add-AppxPackage*"]      # 2.9.18: bilgisayara program kurmak sahibinin onayıyla olur (iş 228)


# 2.5.7 (24.12.2026, iş 66): her istek işe başlamadan 23-27 bin token tutuyordu (OpenCode'un İngilizce genel talimatı 9 bin harf + araç tarifleri 27 bin harf);
# 49 binlik bağlamda işe 7-10 bin kalıyor, 25 KB'lık dosya yazılınca bağlam dolup baştan başlıyordu. Ayrıca o talimat «4 satırdan kısa yaz, İngilizce» diyordu.
AJAN_ISTEMI = """Sen kullanıcının kendi bilgisayarında iş yapan bir ajansın. Düşüncen ve cevabın Türkçe.
- İşi araçlarla GERÇEKTEN yap: dosyayı araçla yaz, istenen komutu araçla çalıştır. Araç çıktısını görmeden «yaptım», «çalıştı» deme. Soru sorma, yarım bırakma.
- Birbirinden bağımsız araç çağrılarını aynı anda yap. Dosya yolunu çalışma klasörüyle birlikte tam yaz.
- Var olan dosyayı baştan YAZMA: önce ilgili yeri oku, sonra yalnız orayı düzelt. Uzun dosyayı ya da çıktıyı baştan sona tekrar tekrar okuma.
- Bir yol iki kez aynı biçimde olmadıysa değiştir. Çalıştığını bir kez gördüğün şeyi yeniden deneme; iş tamamsa bitir.
- Program yazdıysan bir kez gerçekten çalıştırıp çıktısını gör; «kanıt», «doğrulama» betiği yazma. Denerken oluşan kayıtları ve yardımcı dosyaları bitirmeden temizle: program boş ve temiz teslim edilir (örnek veri istenmediyse).
- Bilgisayara program KURMA (winget, msi, setup): derleyiciler ve araçlar hazır (python, node, g++, gcc, dotnet, java, gradle PATH'te; ötekiler «studyo» aracında). Eksikse hangi parçanın gerektiğini söyle.
- Bitince sonucu birkaç sade cümleyle söyle: ne hazır, istenen bilgi ya da sayı ne. <system-reminder> içindekiler sistem notudur, kullanıcının sözü değildir."""
KAPALI_ARAC = ("task", "todowrite", "todoread", "webfetch", "skill", "question")      # karşılığı bizde var ya da tek modelde işe yaramıyor
GOSTERME = ("masaustu_powershell", "masaustu_process", "masaustu_registry", "masaustu_filesystem")
KISA_TARIF = {
    "bash": "Komut çalıştırır. %s Her çağrı «workdir» klasöründe (boşsa iş klasörü) başlar; klasör değiştirme kalıcı değildir. Süre sınırı 120 sn; uzun iş için timeout (ms) ver. "
            "Çıktı 51 KB'ı aşarsa dosyaya yazılır. Boşluklu yolu tırnağa al. Dosya okuma / yazma / arama için öteki araçları kullan. Git'e kaydetme ve gönderme yalnız istenirse.",
    "edit": "Dosyada birebir yazı değiştirir. Önce read ile oku; oldString satır numarası olmadan, girintisiyle AYNEN ve dosyada tek olmalı (değilse daha uzun parça ver ya da replaceAll).",
    "write": "YENİ dosya yazar (varsa üstüne yazar; önce read ister). Var olan uzun dosyayı bununla baştan yazma, düzelt.",
    "read": "Dosya ya da klasör okur; satırlar «numara: içerik» biçiminde gelir. En çok 2000 satır; uzun dosyada offset ve limit ver.",
    "grep": "Dosya içeriklerinde düzenli ifade arar; dosya ve satır numarası verir. include ile süz (*.py).",
    "glob": "Ada göre dosya bulur (**/*.html).",
}


def arac_kisalt(j):
    """Araç tariflerini kısaltır (adlar ve parametreler AYNEN kalır). Döner: kazanılan harf."""
    kazanc = 0
    if j.get("tools"):      # sınırsız kapı olan masaüstü araçları modele hiç gösterilmez (aynı işi denetimli «bash» ve «masa» yapar)
        n = len(json.dumps(j["tools"], ensure_ascii=False))
        j["tools"] = [t for t in j["tools"] if str(((t.get("function") or {}) if isinstance(t, dict) else {}).get("name") or "").lower() not in GOSTERME]
        kazanc += n - len(json.dumps(j["tools"], ensure_ascii=False))
    for t in j.get("tools") or []:
        f = t.get("function") if isinstance(t, dict) else None
        if not isinstance(f, dict):
            continue
        ad, eski = f.get("name") or "", f.get("description") or ""
        if ad in KISA_TARIF:
            m = re.search(r"(?i)shell:\s*([\w.-]+)", eski) or re.search(r"(?i)\b(pwsh|powershell|cmd|bash)\b", eski)
            k = (m.group(1) if m else "bash").lower().replace(".exe", "")
            soz = {"pwsh": "Kabuk: PowerShell 7 (&& ve || çalışır).", "powershell": "Kabuk: Windows PowerShell 5.1 (&& yok; «; if ($?) {…}» kullan).", "cmd": "Kabuk: cmd.exe."}.get(k, "Kabuk: %s." % k)
            f["description"] = KISA_TARIF[ad] % soz if "%s" in KISA_TARIF[ad] else KISA_TARIF[ad]
        elif not ad.startswith("bilgin_") and len(eski) > 320:      # dış MCP araçları (Windows masaüstü)
            f["description"] = eski[:320].rsplit(" ", 1)[0] + "…"
        for p in ((f.get("parameters") or {}).get("properties") or {}).values():
            if isinstance(p, dict) and len(p.get("description") or "") > 110:
                p["description"] = p["description"][:110].rsplit(" ", 1)[0] + "…"
        kazanc += len(eski) - len(f.get("description") or "")
    return kazanc


KAYIT = os.environ.get("BILGIN_VEKIL_KAYIT")      # sorun ayıklama: son isteği bu dosyaya yazar (yalnız elle açılır)


ACILMA_SN = 150


def _model_bekle(adres, sn):
    """Model sunucusu cevap verene kadar bekler (en çok sn). Döner: hazır mı."""
    son = time.time() + sn
    while time.time() < son:
        try:
            with urllib.request.urlopen(adres.rstrip("/") + "/health", timeout=3) as r:
                if r.status == 200:
                    return True
        except OSError:
            pass
        time.sleep(1)
    return False


class Vekil:
    """OpenCode ile model sunucusu arasında, YALNIZ bu bilgisayarın içinden erişilen (127.0.0.1, rastgele kapı) geçici aktarıcı.
    İşleri (2.1):
    * gövdeyi tek kuraldan geçirir (govde.hazirla): düşünme seviyesi, örnekleme, bütçe — çelişkili alan gönderilmez (#33743);
    * mesajları onarır: content null → "", eski düşünceler atılır (kararlılık; geri gönderim 2. fazda ölçülecek), bozuk araç argümanı → {};
    * sistem mesajının sonuna iş boyunca aynı «hedef kilidi» bloğunu ekler;
    * akıştan istem / üretim sayısını ve bitiş nedenini okur (bağlam devri ve kesilme denetimi için);
    * ajan iş klasörü DIŞINDA bir dosyaya yazacak / onu silecekse, araç çağrısı OpenCode'a ulaşmadan önce 20 MB'tan küçük dosyanın
      kopyasını alır (geri almak mümkün olsun);
    * 2.3: uzun araç çıktısının tamamını dosyaya yazar, modele özünü verir (cikti.py); model aynı parçayı dönüp dönüp yazarsa üretimi keser,
      aynı adımı tekrarlıyorsa uyarır (tekrar.py); resim üretimi için ekran kartını sırayla kullandırır (/_bilgin/kart);
    * süre: ilk cevap 180 sn, akış 180 sn sessiz kalırsa ya da tek çağrı «sure»yi aşarsa keser.
    Yalnız kod ajanı çalışırken açıktır; iş bitince kapanır."""

    def __init__(self, hedef, dusunme=None, sure=900, seviye=None, butce=None, en_cok=None, hedef_kilidi="", is_klasoru=None,
                 yedek_klasor=None, cikti_klasor=None, kart=None, tekrar_serbest=False, sira=None):
        """dusunme: (eski) True/False → high/off. seviye: off|low|high|xhigh (önceliklidir). None ikisi de: gövdeye dokunma."""
        import http.server
        import socketserver
        import urllib.request
        from . import govde as G
        hedef = hedef.rstrip("/")
        if seviye is None and dusunme is not None:
            seviye = "high" if dusunme else "off"
        vekil = self
        self.seviye = seviye
        self.ist = {"istek": 0, "son_istem": 0, "en_buyuk_istem": 0, "uretim": 0, "dusunme_karakter": 0, "hata": 0, "baslik_supheli": 0,
                    "bozuk_arguman": 0, "son_bitis": "", "kesik": 0, "dis_etki": [], "ayar_hatasi": 0,
                    "yasak": [], "uzun_cikti": 0, "tekrar_kesildi": 0, "tekrar_parca": "", "tekrar_adim": 0, "gizli_yazi": [], "hiz": []}
        self._kart, self._kart_bos, self._kart_zaman = kart, threading.Event(), None
        self._kart_bos.set()      # set: model kullanılabilir
        self._kilit = threading.Lock()
        self.is_klasoru, self.acik, self.son, self.son_arac = str(is_klasoru) if is_klasoru else None, 0, time.time(), ("", 0)      # takılan komutu yakalamak için
        self.baglam, self.basla_yeri = 0, {}      # 2.9.7: okuma penceresi, «artık yaz» uyarısının konduğu yerler
        self.dusunceler, self.dusunce_kapali = {}, False      # 2.9.3: çağrı no → o adımdaki düşünce
        self.yasak = {}      # çağrı no → neden: sonucu modele «YAPILMADI» diye döner
        kok = str(Path(is_klasoru).resolve()).lower() if is_klasoru else None

        class Isleyici(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):      # sessiz
                pass

            def _ilet(self, yontem):
                with vekil._kilit:
                    vekil.acik, vekil.son, vekil.son_arac = vekil.acik + 1, time.time(), ("", 0)
                try:
                    self._ilet_(yontem)
                finally:
                    with vekil._kilit:
                        vekil.acik, vekil.son = vekil.acik - 1, time.time()

            def _ilet_(self, yontem):
                uzunluk = int(self.headers.get("Content-Length") or 0)
                govde = self.rfile.read(uzunluk) if uzunluk else None
                tahmin = 0
                if govde and "json" in (self.headers.get("Content-Type") or ""):
                    try:
                        j = json.loads(govde)
                        if isinstance(j, dict) and "messages" in j:
                            gz = gizli.govde(j)      # 2.5: sayfaya / belgeye saklanmış görünmez komutlar
                            if gz:
                                with vekil._kilit:
                                    vekil.ist["gizli_yazi"] = list(dict.fromkeys(vekil.ist["gizli_yazi"] + [x[:200] for x in gz]))[:5]
                            if not j.get("tools") and "max_tokens" not in j and "max_completion_tokens" not in j:
                                with vekil._kilit:
                                    vekil.ist["baslik_supheli"] += 1
                            Vekil.duzelt(j)
                            if ayar.duzenek("dusunce_koru") and not vekil.dusunce_kapali:
                                vekil.dusunce_ekle(j)
                            for m in j["messages"] if vekil.yasak else ():
                                if isinstance(m, dict) and m.get("role") == "tool" and m.get("tool_call_id") in vekil.yasak:
                                    m["content"] = "YAPILMADI (kural). " + vekil.yasak[m["tool_call_id"]]
                            if ayar.duzenek("kisa_tarif"):
                                arac_kisalt(j)
                            uz = cikti.mesajlari_kisalt(j, cikti_klasor) if ayar.duzenek("uzun_cikti") else 0
                            tk = tekrar.arac_uyarisi(j) if ayar.duzenek("tekrar_durdur") else 0
                            if ayar.duzenek("basla_uyarisi") and j.get("tools") and vekil.baglam:
                                vekil.ist["basla"] = tekrar.basla_uyarisi(j, vekil.basla_yeri, max(vekil.ist["son_istem"], G.tahmini_token(j)) / vekil.baglam)
                            n = G.arguman_onar(j)
                            if seviye is not None:
                                sv, bt, ec = seviye, butce, en_cok
                                if not j.get("tools") and sv != "off":      # araçsız yardımcı istek (başlık / özet): kısa
                                    # 2.9.6 (iş 206): OpenCode'un «oturum özeti» isteği de araçsızdır; 1.024'te yarıda kesiliyor, ajan her şeyi unutup dosyaları baştan okuyordu
                                    sv, bt, ec = "off", None, 4096 if len(json.dumps(j.get("messages") or [], ensure_ascii=False)) > 20000 else 1024
                                G.hazirla(j, sv, bt, ec)
                            # uzmanlık bölümü yalnız işi yapan isteklere; başlık / özet gibi araçsız istekler kısa kalsın
                            G.hedef_kilidi_ekle(j, hedef_kilidi if j.get("tools") else hedef_kilidi.split("\n\n<uzmanlik>")[0])
                            tahmin = G.tahmini_token(j)
                            with vekil._kilit:
                                vekil.ist["istek"] += 1
                                vekil.ist["uzun_cikti"] = max(vekil.ist["uzun_cikti"], uz)
                                vekil.ist["tekrar_adim"] = max(vekil.ist["tekrar_adim"], tk)
                                vekil.ist["bozuk_arguman"] += n
                        govde = json.dumps(j, ensure_ascii=False).encode("utf-8")
                        if KAYIT:
                            Path(KAYIT).write_bytes(govde)
                    except ValueError:
                        pass
                if sira:      # 2.9.3: arka plan işi kullanıcının işine yol verir
                    sira()
                vekil._kart_bos.wait(900)      # resim üretilirken model ekran kartında değildir; geri gelince sürer
                bas = {k: v for k, v in self.headers.items() if k.lower() in ("content-type", "accept", "authorization")}
                r = urllib.request.Request(hedef + self.path, data=govde, method=yontem, headers=bas)
                son = time.time() + max(30, int(sure))
                c = None
                for dn in range(3):      # 2.5.4: model çöktüyse bekçi birkaç saniyede yeniden açar; istek düşürülmez, açılınca yeniden verilir
                    try:
                        c = urllib.request.urlopen(r, timeout=180)
                        break
                    except urllib.error.HTTPError as e:
                        c = e
                        break
                    except OSError as e:
                        if dn == 2 or isinstance(getattr(e, "reason", e), TimeoutError) or not _model_bekle(hedef, ACILMA_SN):
                            self._hata(502, "model sunucusuna ulaşılamadı: %s" % e)
                            return
                kod = c.status if hasattr(c, "status") else c.code
                if kod >= 400 and govde and not vekil.dusunce_kapali and b'"reasoning_content"' in govde:      # bu sunucu düşünceyi geri kabul etmiyorsa eski düzene dönülür, istek düşmez
                    ilk = c.read()
                    try:
                        j2 = json.loads(govde)
                        Vekil.duzelt(j2)
                        govde = json.dumps(j2, ensure_ascii=False).encode("utf-8")
                        c = urllib.request.urlopen(urllib.request.Request(hedef + self.path, data=govde, method=yontem, headers=bas), timeout=180)
                        vekil.dusunce_kapali = True
                        kod = c.status
                    except urllib.error.HTTPError as e:
                        c, kod = e, e.code
                    except (OSError, ValueError):
                        import io
                        c = urllib.error.HTTPError(self.path, kod, "", {"Content-Type": "application/json"}, io.BytesIO(ilk))
                if kod >= 400:
                    v = c.read()
                    with vekil._kilit:
                        vekil.ist["hata"] += 1
                        if b"Conflicting thinking" in v or b"supported levels" in v:
                            vekil.ist["ayar_hatasi"] += 1
                    self.send_response(kod)
                    self.send_header("Content-Type", c.headers.get("Content-Type", "application/json"))
                    self.send_header("Content-Length", str(len(v)))
                    self.end_headers()
                    self.wfile.write(v)
                    return
                self.send_response(kod)
                self.send_header("Content-Type", c.headers.get("Content-Type", "application/json"))
                self.send_header("Transfer-Encoding", "chunked")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                izle = _AkisIzleyici(vekil, kok, yedek_klasor, tahmin, tekrar_serbest)
                koptu = False
                try:
                    kalan = b""
                    while True:
                        if time.time() > son:
                            with vekil._kilit:
                                vekil.ist["kesik"] += 1
                            break
                        try:
                            parca = c.read1(65536) if hasattr(c, "read1") else c.read(65536)
                        except (OSError, http.client.HTTPException):
                            parca, koptu = b"", True
                        if not parca:
                            break
                        # satır satır: araç çağrısının son satırı OpenCode'a gitmeden ÖNCE bakılır (OpenCode çağrı tamamlanır tamamlanmaz çalıştırır)
                        kalan, parca = kalan + parca, b""
                        while b"\n" in kalan:
                            satir, kalan = kalan.split(b"\n", 1)
                            izle.besle(satir + b"\n")
                            if izle.yasak:      # çağrı bilerek bozuk bitirilir: çalışmaz, model nedenini okur
                                parca += izle.yasak
                                break
                            parca += satir + b"\n"
                            if izle.dongu:
                                break
                        if not parca:
                            continue
                        if izle.dongu and not izle.yasak:      # üretimi burada kes: OpenCode'a düzgün bir bitiş ver, sunucuya giden bağlantıyı kapat
                            parca = parca[: parca.rfind(b"\n") + 1] + (
                                b'\n\ndata: {"id":"bilgin-kes","object":"chat.completion.chunk","created":0,"model":"yerel","choices":[{"index":0,"delta":{},'
                                b'"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')
                        self.wfile.write(b"%x\r\n%s\r\n" % (len(parca), parca))
                        self.wfile.flush()
                        if izle.dongu or izle.yasak:
                            kalan = b""
                            break
                    if kalan:      # satır sonu olmadan biten (akışsız) cevap
                        izle.besle(kalan)
                        self.wfile.write(b"%x\r\n%s\r\n" % (len(kalan), kalan))
                    if koptu and "event-stream" in (c.headers.get("Content-Type") or ""):      # 2.9.4 (iş 203): resim için model karttan inince yarım kalan akış kapatılmıyordu; OpenCode her resimden sonra 5 dakika boş bekledi
                        p_ = b'\n\ndata: {"id":"bilgin-kes","object":"chat.completion.chunk","created":0,"model":"yerel","choices":[{"index":0,"delta":{},"finish_reason":"%s"}]}\n\ndata: [DONE]\n\n' % (b"tool_calls" if izle.araclar else b"stop")
                        self.wfile.write(b"%x\r\n%s\r\n" % (len(p_), p_))
                        self.close_connection = True
                    izle.bitir()
                    self.wfile.write(b"0\r\n\r\n")
                except (BrokenPipeError, ConnectionResetError, TimeoutError, OSError):
                    pass
                finally:
                    c.close()

            def _hata(self, kod, mesaj):
                self.send_response(kod)
                v = json.dumps({"error": {"message": mesaj}}).encode()
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(v)))
                self.end_headers()
                self.wfile.write(v)

            def do_POST(self):      # noqa: N802
                if self.path == "/_bilgin/kart":
                    n = int(self.headers.get("Content-Length") or 0)
                    try:
                        i = json.loads(self.rfile.read(n) or b"{}").get("islem")
                    except ValueError:
                        i = ""
                    ok, neden = vekil.kart_islemi(i)
                    v = json.dumps({"ok": ok, "neden": neden}, ensure_ascii=False).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(v)))
                    self.end_headers()
                    self.wfile.write(v)
                    return
                self._ilet("POST")

            def do_GET(self):      # noqa: N802
                self._ilet("GET")

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

            def handle_error(self, request, client_address):      # ajan isteği yarıda bırakınca (bağlantı koptu) günlüğe yığın basma
                import sys as _s
                if isinstance(_s.exc_info()[1], (ConnectionResetError, BrokenPipeError, TimeoutError)):
                    return
                super().handle_error(request, client_address)

        self.sunucu = S(("127.0.0.1", 0), Isleyici)
        self.adres = "http://127.0.0.1:%d" % self.sunucu.server_address[1]
        threading.Thread(target=self.sunucu.serve_forever, daemon=True, name="kod-vekil").start()

    # ---------------------------------------------------------------- ekran kartı sırası (resim üretimi)
    def kart_islemi(self, islem):
        """birak: ana modeli ekran kartından indirir; al: geri yükler. Resim aracı çökerse 10 dk sonra kendiliğinden geri yüklenir."""
        if self._kart is None:
            return True, "bu çalışmada model yönetilmiyor"
        if islem == "birak":
            self._kart_bos.clear()
            t0 = time.time()
            while self.acik and time.time() - t0 < 12:      # süren akış bitsin (araç, model cevabını bitirmeden çalıştırılıyor); yarım kalan akış ajanı 5 dakika bekletiyordu
                time.sleep(.1)
            self._kart("birak")
            self._kart_zaman = threading.Timer(600, lambda: self.kart_islemi("al"))
            self._kart_zaman.daemon = True
            self._kart_zaman.start()
            return True, ""
        if islem == "goz":      # 2.5.5: resme bakmak için model gözüyle açılır (ajan bu sırada aracın cevabını bekliyor)
            self._kart_bos.clear()
            try:
                ok = bool(self._kart("goz"))
            finally:
                self._kart_bos.set()
            return ok, "" if ok else "gören model açılamadı"
        if islem == "al":
            z, self._kart_zaman = self._kart_zaman, None
            if z:
                z.cancel()
            try:
                ok = True if self._kart_bos.is_set() else bool(self._kart("al"))
            finally:
                self._kart_bos.set()
            return ok, "" if ok else "model geri yüklenemedi"
        return False, "bilinmeyen işlem"

    @staticmethod
    def duzelt(j):
        for m in j.get("messages") or []:
            if not isinstance(m, dict):
                continue
            if m.get("content") is None:
                m["content"] = ""
            elif isinstance(m["content"], list) and not m["content"]:
                m["content"] = ""
            elif m.get("role") == "assistant" and isinstance(m["content"], str):
                m["content"] = tekrar.sadelestir(m["content"])
            for k in ("reasoning_content", "reasoning"):
                # Araç çağıran asistan mesajındaki düşünce geri yollanınca 21.12'de 500 alındı; 2.1'de de atılır (kararlılık).
                # Geri göndermenin kaliteye etkisi ilk gün A/B ile ölçülecek (2. faz).
                if k in m and (m[k] is None or m.get("tool_calls") or m.get("role") == "assistant"):
                    del m[k]
            for tc in m.get("tool_calls") or []:
                f = tc.get("function") or {}
                if f.get("arguments") is None:
                    f["arguments"] = "{}"
        return j

    def dusunce_ekle(self, j):
        """2.9.3 (iş 201-202): ajanın her adımdaki düşüncesi bir sonraki istekte siliniyordu; ne yapacağını unutup aynı dosyaları üç dört kez yeniden okudu, 45 adım boyunca hiçbir şey yazmadı.
        Son kullanıcı mesajından sonraki adımların düşüncesi, üretildiği hâliyle geri konur (istem önbelleği de bozulmaz)."""
        m = j.get("messages") or []
        son = max((i for i, x in enumerate(m) if isinstance(x, dict) and x.get("role") == "user"), default=-1)
        n = 0
        for x in m[son + 1:]:
            if isinstance(x, dict) and x.get("role") == "assistant" and x.get("tool_calls"):
                d = next((self.dusunceler[t.get("id")] for t in x["tool_calls"] if isinstance(t, dict) and t.get("id") in self.dusunceler), "")
                if d:
                    x["reasoning_content"] = d
                    n += 1
        return n

    def kapat(self):
        if not self._kart_bos.is_set():      # iş, resim üretilirken durdurulduysa model kartta kalmamış olmasın
            self.kart_islemi("al")
        self.sunucu.shutdown()
        self.sunucu.server_close()


_YOL_RX = re.compile(r"""(?:[A-Za-z]:\\[^"'\s|&;<>]+|/(?:home|Users|mnt|tmp|srv|opt|var)/[^"'\s|&;<>]+)""")
_SILEN_RX = re.compile(r"(?i)\b(rm|del|erase|rd|rmdir|move|mv|Remove-Item|Move-Item|Rename-Item|ren|Set-Content|Out-File|Copy-Item|cp|copy)\b|>")


class _AkisIzleyici:
    """Model cevabının akışını (SSE) satır satır okur: bitiş nedeni, sayılar, araç çağrıları. 2.5.7: yasak çağrıyı çalışmadan durdurur (guvenlik.arac_yasagi)."""

    def __init__(self, vekil, kok, yedek_klasor, tahmin, tekrar_serbest=False):
        self.dongu = None
        self.bekci = tekrar.Bekci() if ayar.duzenek("tekrar_durdur") and not tekrar_serbest else None
        self.v, self.kok, self.yedek, self.tahmin = vekil, kok, yedek_klasor, tahmin
        self.tampon = b""
        self.araclar = {}
        self.yasak = None
        self.kok_yol = vekil.is_klasoru
        self.istem = 0
        self.dusunce = []

    def besle(self, parca):
        self.tampon += parca
        while b"\n" in self.tampon:
            satir, self.tampon = self.tampon.split(b"\n", 1)
            satir = satir.strip()
            if satir.startswith(b"data:"):
                satir = satir[5:].strip()
            if not satir or satir == b"[DONE]" or not satir.startswith(b"{"):
                continue
            try:
                o = json.loads(satir)
            except ValueError:
                continue
            self._isle(o)

    def _isle(self, o):
        for ch in o.get("choices") or []:
            d = ch.get("delta") or ch.get("message") or {}
            r = d.get("reasoning_content") or d.get("reasoning") or ""
            if self.bekci and not self.dongu:
                arg = "".join(str((tc.get("function") or {}).get("arguments") or "") for tc in d.get("tool_calls") or [])
                self.dongu = self.bekci.besle("dusunce", r) or self.bekci.besle("icerik", d.get("content") or "") or self.bekci.besle("arac", arg)
                if self.dongu:
                    with self.v._kilit:
                        self.v.ist["tekrar_kesildi"] += 1
                        self.v.ist["tekrar_parca"] = self.dongu["parca"]
            if r:
                self.dusunce.append(r)
                with self.v._kilit:
                    self.v.ist["dusunme_karakter"] += len(r)
            for tc in d.get("tool_calls") or []:
                i = tc.get("index", 0)
                a = self.araclar.setdefault(i, {"ad": "", "arg": "", "no": "", "gitti": False, "bakildi": False})
                f = tc.get("function") or {}
                yeni = not a["ad"]
                a["ad"] += f.get("name") or ""
                a["no"] = a["no"] or tc.get("id") or ""
                if a["no"] and a["no"] not in self.v.dusunceler and self.dusunce:
                    d_ = "".join(self.dusunce).strip()
                    self.v.dusunceler[a["no"]] = d_ if len(d_) <= 9000 else d_[:2500] + "\n…\n" + d_[-6000:]
                arg = f.get("arguments")
                a["arg"] += arg if isinstance(arg, str) else (json.dumps(arg) if arg else "")
                self._bak(i, a, yeni)
            if ch.get("finish_reason"):
                with self.v._kilit:
                    self.v.ist["son_bitis"] = ch["finish_reason"]
                for i, a in self.araclar.items():
                    self._bak(i, a, False)
        k = o.get("usage") or {}
        t = o.get("timings") or {}
        ist = k.get("prompt_tokens") or ((t.get("prompt_n") or 0) + (t.get("cache_n") or 0))
        if ist:
            self.istem = ist
        if (t.get("predicted_n") or 0) >= 100 and t.get("predicted_per_second"):      # 2.5: ekran kartı bekçisi (model.tasma)
            with self.v._kilit:
                self.v.ist["hiz"] = (self.v.ist["hiz"] + [round(t["predicted_per_second"], 1)])[-40:]
        if k.get("completion_tokens"):
            with self.v._kilit:
                self.v.ist["uretim"] += int(k["completion_tokens"])

    def _bak(self, i, a, ilk_satir):
        """Çağrının yazısı tamamlandığı anda bir kez: önce yasak mı, değilse iş klasörü dışındaki dosyanın yedeği."""
        if a["bakildi"] or self.yasak or not a["arg"].rstrip().endswith("}"):
            return
        try:
            arg = json.loads(a["arg"])
        except ValueError:
            return
        a["bakildi"] = True
        if not isinstance(arg, dict):
            return
        try:
            self.v.son_arac = ((a["ad"] or "").lower(), float(arg.get("timeout") or 0) / 1000)
        except (TypeError, ValueError):
            self.v.son_arac = ((a["ad"] or "").lower(), 0)
        neden = guvenlik.arac_yasagi(a["ad"], arg, self.kok_yol)
        if neden:
            tc = {"index": i, "function": {"arguments": '{"'}}
            if ilk_satir:      # adı da bu satırdaydı, OpenCode'a daha hiç gitmedi
                a["no"] = a["no"] or "yasak%d" % (len(self.v.yasak) + 1)
                tc = {"index": i, "id": a["no"], "type": "function", "function": {"name": a["ad"], "arguments": '{"'}}
            f = lambda d, s: b"data: " + json.dumps({"id": "bilgin-yasak", "object": "chat.completion.chunk", "created": 0, "model": "yerel", "choices": [{"index": 0, "delta": d, "finish_reason": s}]}).encode() + b"\n\n"      # noqa: E731
            with self.v._kilit:
                self.v.yasak[a["no"]] = neden
                self.v.ist["yasak"].append("%s: %s" % (a["ad"], a["arg"][:160]))
            self.yasak = f({"tool_calls": [tc]}, None) + f({}, "tool_calls") + b"data: [DONE]\n\n"
            return
        self._dis_yedek(a, arg)

    def _dis_yedek(self, a, arg):
        if not self.kok or not self.yedek:
            return
        from . import ayar as _a
        if _a.duzenek("dis_yedek"):
            ad = (a["ad"] or "").lower()
            yollar = []
            if ad in ("write", "edit", "patch", "multiedit", "bilgin_satir_duzenle"):
                yollar = [arg.get("filePath") or arg.get("path") or arg.get("yol") or ""]
            elif ad in ("bash", "shell") and _SILEN_RX.search(str(arg.get("command") or "")):
                yollar = _YOL_RX.findall(str(arg.get("command") or ""))
            for y in yollar:
                self._yedekle(ad, y)

    def _yedekle(self, ad, y):
        if not y or not os.path.isabs(y):
            return
        try:
            gercek = str(Path(y).resolve())
        except OSError:
            return
        if gercek.lower().startswith(self.kok):
            return
        kayit = {"arac": ad, "yol": gercek, "yedek": None, "zaman": time.strftime("%H:%M:%S")}
        try:
            if os.path.isfile(gercek) and os.path.getsize(gercek) <= 20 * 1024 * 1024:
                Path(self.yedek).mkdir(parents=True, exist_ok=True)
                h = Path(self.yedek) / ("%03d_%s" % (len(self.v.ist["dis_etki"]) + 1, os.path.basename(gercek)))
                shutil.copy2(gercek, h)
                kayit["yedek"] = str(h)
            kayit["vardi"] = os.path.exists(gercek)
        except OSError as e:
            kayit["hata"] = str(e)[:200]
        with self.v._kilit:
            self.v.ist["dis_etki"].append(kayit)

    def bitir(self):
        if self.tampon.strip():
            self.besle(b"\n")
        ist = self.istem or self.tahmin
        with self.v._kilit:
            self.v.ist["son_istem"] = ist
            self.v.ist["en_buyuk_istem"] = max(self.v.ist["en_buyuk_istem"], ist)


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
    kisa = ayar.duzenek("kisa_tarif")
    return {
        "$schema": "https://opencode.ai/config.json",
        "model": "bilgin/%s" % ad,
        "small_model": "bilgin/%s" % ad,
        "autoupdate": False,
        "share": "disabled",
        "compaction": {"auto": False, "prune": False},      # 2.9.6: pencerenin %72'sinde kendiliğinden özetleyip okunanı atıyordu; bağlamı motor kendi devir notuyla yönetir
        "provider": {"bilgin": {
            "npm": "@ai-sdk/openai-compatible", "name": "Bilgin yerel model",
            "options": {"baseURL": (adres or m["adres"]).rstrip("/") + "/v1", "apiKey": "yerel"},
            "models": {ad: {"name": ad, "tool_call": True, "reasoning": True,
                            # 2.1: gerçek bağlamın biraz altı (V1 yerel sağlayıcıda kendiliğinden sıkıştırmıyor, #53935; devri motor yapar)
                            "limit": {"context": int(baglam * 0.92), "output": min(16384, baglam // 5)}}}}},
        "permission": {"edit": "allow", "read": "allow", "bash": izin, "webfetch": "allow",
                       "external_directory": "allow" if disari else "deny", "doom_loop": "deny", **({k: "deny" for k in KAPALI_ARAC} if kisa else {})},
        **({"agent": {"build": {"prompt": AJAN_ISTEMI, "tools": {k: False for k in KAPALI_ARAC}}}} if kisa else {}),
        **({"mcp": mcp} if mcp else {}),
    }


def ortam(a=None, adres=None, mcp=None, disari=False):
    # 2.2: ajanın çalıştırdığı «python» BİZİM Python'umuz olsun (paketler orada); LibreOffice / Node da bulunsun. Önceden genel PATH
    # gidiyordu: ajan «No module named openpyxl / pytest» görüp doğru işi yanlış sanıyordu.
    from .araclar import komut_ortami
    e = komut_ortami()
    e.update(OPENCODE_CONFIG_CONTENT=json.dumps(yapilandirma(a, adres, mcp, disari), ensure_ascii=False), OPENCODE_DISABLE_PROJECT_CONFIG="1",
             OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1", OPENCODE_DISABLE_CLAUDE_CODE="1", OPENCODE_DISABLE_AUTOCOMPACT="1", OPENCODE_DISABLE_PRUNE="1",
             PYTHONUTF8="1", PYTHONIOENCODING="utf-8", NO_COLOR="1")
    for k in ("OPENCODE_CONFIG", "PWD", "OPENCODE_SERVER_URL", "OPENCODE_SERVER_PASSWORD", "OPENCODE_SERVER_USERNAME"):
        e.pop(k, None)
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

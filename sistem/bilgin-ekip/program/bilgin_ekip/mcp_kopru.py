"""MCP köprüsü — başkalarının yazdığı hazır araçları («MCP sunucuları») uzmanlara el olarak takar.
Resmî Python SDK (mcp>=1.27,<2), stdio bağlantısı. İşletme sahibi 21.12.2026: «platformal bir sistem olsun».

Kurallar (araştırma 21.12.2026):
* Yerel model aynı anda 10–15'ten fazla araç görünce yanlış seçer → her sunucu yalnız kendi uzmanlarına verilir ve uzman başına
  en çok `en_cok_arac` MCP aracı eklenir (işe en yakın olanlar).
* Araç adları «sunucu__arac» biçiminde (çakışma olmasın).
* Bir sunucu «onay» listesindeki araçlarda (ya da "hepsi") her çağrıda telefondan onay ister. Dosya yazma, tıklama, yazma gibi
  dış dünyayı değiştiren araçlar varsayılan olarak onaylıdır (adında write/edit/move/delete/click/type/run/exec… geçenler).
* Sunucular varsayılan KAPALI; ayar.json → mcp.sunucular.<ad>.etkin = true ile açılır. Gizli değerler (anahtar) ayar.json'a değil
  gizli kasaya yazılır ve «${gizli:ad}» diye anılır.
* Sunucu çökerse o işte bir kez yeniden başlatılır; olmazsa araçları «şu an kullanılamıyor» der (iş durmaz).

Hazır sunucular kendi ayrı Python ortamlarına sürümü sabit kurulur (platform.py; «KUR» yapar) — birbirlerini ve işçiyi bozmazlar.
Elle eklenen bir npx sunucusu Windows'ta «cmd /c npx …» diye başlatılır (doğrudan npx bulunmaz)."""
import asyncio
import logging
import re
import shutil
import threading
from concurrent.futures import TimeoutError as BeklemeAsimi

from . import ayar, guvenlik

log = logging.getLogger("bilgin_ekip.mcp")
DEGISTIREN = re.compile(r"(?i)(write|edit|create|move|rename|delete|remove|click|type|press|drag|fill|select_option|upload|run|exec|"
                        r"shell|powershell|launch|kill|install|commit|push|send|post|set_|update|clipboard|(^|_)add($|_)|checkout|reset|merge|rebase|stash|revert|"
                        r"cherry|(^|_)init($|_)|clone|pull|apply|save|restore|drop|truncate|insert)")

KADEMELI_SERBEST = {"Snapshot", "Scrape", "Wait", "WaitFor", "DisplayInventory", "ControlStatus", "Click", "Scroll", "Move"}

# Hazır gelen (kapalı) sunucu tarifleri — KUR bunları ayar.json'a yazar; kullanıcı açar.
HAZIR = {
    "git": {"aciklama": "Git depoları (durum, fark, geçmiş; kayıt / dal değişikliği onaylı)", "paket": "mcp-server-git==2026.12.18",
            "modul": "mcp_server_git", "uzmanlar": ["kod"], "onay": "degistiren", "etkin": True},
    "getir": {"aciklama": "Web sayfasını temiz Markdown olarak getirir (robots.txt'ye uyar)", "paket": "mcp-server-fetch==2026.12.18",
              "modul": "mcp_server_fetch", "uzmanlar": ["arastirma", "soru", "not"], "onay": [], "etkin": True},
    "context7": {"aciklama": "Kütüphanelerin GÜNCEL kullanım belgeleri (kod yazarken eski bilgiyle hata yapmasın; Upstash, MIT). Giden: yalnız "
                 "kütüphane adı ve soru (kod gitmez). Ücretsiz: ayda ~1.000 çağrı (anahtarla).",
                 "npm": "@upstash/context7-mcp@4.9.15", "giris": "node_modules/@upstash/context7-mcp/dist/index.js",
                 "ortam": {"CONTEXT7_API_KEY": "${gizli:context7.anahtar}"}, "uzmanlar": ["kod"], "onay": [], "etkin": True},
    "masaustu": {"aciklama": "Windows masaüstü: program aç, tıkla, yaz, ekranı oku (Windows-MCP). Yalnız oturum açıkken çalışır.",
                 "paket": "windows-mcp==0.9.1", "modul": "windows_mcp", "arg": ["serve"], "python": "3.14", "etkin": False,
                 "uzmanlar": ["bilgisayar"], "onay": "hepsi",
                 "onaysiz": ["Snapshot", "Scrape", "Wait", "WaitFor", "DisplayInventory", "ControlStatus"],
                 "ortam": {"ANONYMIZED_TELEMETRY": "false"}},      # bu araç varsayılan olarak kullanım verisi gönderiyor: kapalı
}


class _Sunucu:
    def __init__(self, ad, tarif):
        self.ad, self.tarif = ad, tarif
        self.oturum, self.araclar, self.hata = None, [], ""
        self.kuyruk = self.gorev = self.hazir = None


class Kopru:
    """Arka planda tek bir asyncio döngüsü; sunucu oturumları açık tutulur, eşzamansız çağrılar senkron sarılır."""

    def __init__(self, sunucular=None, onay=None):
        self.ayar = ayar.oku().get("mcp", {}) if sunucular is None else {"sunucular": sunucular}
        self.onay = onay          # onay(soru, ayrıntı) → None ise reddedildi (Baglam.onay ile aynı)
        self.sunucular = {}
        self._dongu = asyncio.new_event_loop()
        self._is = threading.Thread(target=self._dongu.run_forever, daemon=True, name="mcp")
        self._is.start()

    # ------------------------------------------------------------------ başlatma
    def _komut(self, t):
        k = list(t["komut"])
        if t.get("izinli_klasor_ekle"):
            k += [x for x in ayar.oku().get("izinli_klasorler", [])]
        k = [self._gizli(x) for x in k]
        if ayar.WINDOWS and k and k[0].lower() in ("npx", "npm", "pnpm", "yarn"):
            k = ["cmd", "/c"] + k
        elif k and not shutil.which(k[0]):
            raise FileNotFoundError("«%s» bulunamadı (kurulu değil)" % k[0])
        return k

    @staticmethod
    def _gizli(x):
        m = re.fullmatch(r"\$\{gizli:([\w.-]+)\}", str(x))
        if not m:
            return str(x)
        try:
            from . import ayar as a
            return a.gizli_oku(m.group(1)) or ""
        except Exception:      # noqa: BLE001
            return ""

    async def _ac(self, s):
        """Sunucuyu kendi uzun ömürlü görevinde açar (anyio bağlamları aynı görevde açılıp kapanmalı); hazır olunca döner."""
        s.hazir = asyncio.Event()
        s.kuyruk = asyncio.Queue()
        s.gorev = asyncio.ensure_future(self._sunucu_gorevi(s))
        bekle = asyncio.ensure_future(s.hazir.wait())
        await asyncio.wait([bekle, s.gorev], timeout=s.tarif.get("baslatma_sn", 90), return_when=asyncio.FIRST_COMPLETED)
        bekle.cancel()
        if s.oturum is None and not s.hata:
            s.hata = "açılış zaman aşımı"
            s.gorev.cancel()

    async def _sunucu_gorevi(self, s):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        try:
            k = self._komut(s.tarif)
            ortam = {kk: self._gizli(v) for kk, v in (s.tarif.get("ortam") or {}).items()}
            p = StdioServerParameters(command=k[0], args=k[1:], env=(dict(__import__("os").environ, **ortam) if ortam else None),
                                      cwd=s.tarif.get("klasor") or None)
            async with stdio_client(p) as (oku, yaz), ClientSession(oku, yaz) as oturum:
                await oturum.initialize()
                l = await oturum.list_tools()
                izinli = s.tarif.get("araclar")      # yalnız bu araçlar (isteğe bağlı)
                s.araclar = [x for x in l.tools if not izinli or x.name in izinli]
                s.oturum, s.hata = oturum, ""
                s.hazir.set()
                while True:
                    is_ = await s.kuyruk.get()
                    if is_ is None:
                        break
                    ad, arg, sure, sonuc = is_
                    try:
                        r = await asyncio.wait_for(oturum.call_tool(ad, arg), sure)
                        sonuc.set_result(r)
                    except Exception as e:      # noqa: BLE001
                        sonuc.set_exception(e)
                        if "closed" in str(e).lower() or type(e).__name__ in ("ClosedResourceError", "BrokenResourceError", "EndOfStream"):
                            raise
        except asyncio.CancelledError:
            pass
        except BaseException as e:      # noqa: BLE001
            s.hata = s.hata or "%s: %s" % (type(e).__name__, str(e)[:300])
        finally:
            s.oturum = None
            while not s.kuyruk.empty():      # bekleyen çağrılar boşa beklemesin
                x = s.kuyruk.get_nowait()
                if x and not x[3].done():
                    x[3].set_exception(ConnectionError("sunucu kapandı"))

    async def _istek(self, s, ad, arg, sure):
        f = asyncio.get_running_loop().create_future()
        await s.kuyruk.put((ad, arg, sure, f))
        return await f

    def _calistir(self, coro, sure):
        return asyncio.run_coroutine_threadsafe(coro, self._dongu).result(sure)

    def baslat(self):
        """Etkin sunucuları açar; {ad: (araç sayısı, hata)} döner."""
        r = {}
        for ad, t in (self.ayar.get("sunucular") or {}).items():
            if not t.get("etkin") or ad in self.sunucular:
                continue
            s = self.sunucular[ad] = _Sunucu(ad, t)
            try:
                self._calistir(self._ac(s), t.get("baslatma_sn", 90) + 40)
            except (BeklemeAsimi, Exception) as e:      # noqa: BLE001
                s.hata = s.hata or "%s: %s" % (type(e).__name__, e)
            r[ad] = (len(s.araclar), s.hata)
            if s.hata:
                log.warning("MCP %s açılamadı: %s", ad, s.hata)
        return r

    def kapat(self):
        for s in self.sunucular.values():
            if s.kuyruk is not None and s.oturum is not None:
                try:
                    self._dongu.call_soon_threadsafe(s.kuyruk.put_nowait, None)
                except RuntimeError:
                    pass
        t0 = __import__("time").time()
        while any(s.oturum is not None for s in self.sunucular.values()) and __import__("time").time() - t0 < 10:
            __import__("time").sleep(0.1)
        self.sunucular = {}
        self._dongu.call_soon_threadsafe(self._dongu.stop)

    # ------------------------------------------------------------------ araç tanımları
    @staticmethod
    def arac_adi(sunucu, arac):
        return re.sub(r"[^A-Za-z0-9_-]", "_", "%s__%s" % (sunucu, arac))[:64]

    def _onay_gerekir(self, s, arac):
        o = s.tarif.get("onay", "degistiren")
        if arac.name in (s.tarif.get("onaysiz") or []):
            return False
        if o == "hepsi":
            return True
        if o == "kademeli":      # masaüstü için «az uğraştıran» seçenek: bakmak / kaydırmak / tıklamak serbest; yazmak, program açmak,
            return arac.name not in KADEMELI_SERBEST      # kısayol, komut, dosya, pano, kayıt defteri → telefona onay
        if o == "degistiren":
            return bool(DEGISTIREN.search(arac.name))
        return arac.name in (o or [])

    def tanimlar(self, uzman, metin="", en_cok=None):
        en_cok = en_cok or int(self.ayar.get("en_cok_arac", 10))
        l = []
        for s in self.sunucular.values():
            if s.oturum is None or uzman not in (s.tarif.get("uzmanlar") or []):
                continue
            for a in s.araclar:
                sema = a.inputSchema or {"type": "object", "properties": {}}
                sema = {"type": "object", "properties": sema.get("properties") or {}, "required": sema.get("required") or []}
                l.append({"ad": self.arac_adi(s.ad, a.name), "aciklama": "[%s] %s" % (s.ad, (a.description or a.name)[:700]),
                          "parametreler": sema, "islev": self._islev(s, a), "mcp": True})
        if len(l) > en_cok:      # işe en yakın olanlar
            from .beceri import _bm25, kelimeler
            p = _bm25(kelimeler(metin), [kelimeler(x["ad"].replace("_", " ") + " " + x["aciklama"]) for x in l])
            l = [l[i] for _, i in p[:en_cok]]
        return l

    def _islev(self, s, a):
        def cagir(b, /, **arg):      # «b» konumsal: aracın kendi «b» parametresiyle çakışmasın
            if self._onay_gerekir(s, a):
                ozet = guvenlik.gizli_temizle(str(arg))[:1500]
                o = (b.onay if b is not None else self.onay)
                if o is None or o("Hazır araç kullanılacak: %s → %s" % (s.ad, a.name), ozet) is None:
                    from .araclar import Reddedildi
                    raise Reddedildi("Kullanıcı onaylamadı.")
            return self.cagir(s.ad, a.name, arg)
        return cagir

    def cagir(self, sunucu, arac, arg, sure=None):
        s = self.sunucular.get(sunucu)
        if s is None:
            return "Bu araç şu an kullanılamıyor (sunucu kapalı)."
        sure = sure or s.tarif.get("arac_sn", 300)
        for deneme in range(2):
            if s.oturum is None:
                try:
                    self._calistir(self._ac(s), s.tarif.get("baslatma_sn", 90) + 40)
                except Exception:      # noqa: BLE001
                    pass
                if s.oturum is None:
                    return "Bu araç şu an kullanılamıyor: %s" % s.hata
            try:
                r = self._calistir(self._istek(s, arac, arg, sure), sure + 10)
                return self._metin(r)
            except (BeklemeAsimi, asyncio.TimeoutError):
                return "ZAMAN AŞIMI (%d sn): %s" % (sure, arac)
            except Exception as e:      # noqa: BLE001 — bağlantı koptuysa bir kez yeniden aç
                s.hata = "%s: %s" % (type(e).__name__, str(e)[:300])
                for _ in range(30):      # bağlantı koptuysa görev birazdan biter; ona fırsat ver
                    if s.gorev is None or s.gorev.done():
                        break
                    __import__("time").sleep(0.1)
                if deneme == 0 and s.oturum is None:
                    continue
                return "HATA: %s" % s.hata
        return "HATA: %s" % s.hata

    @staticmethod
    def _metin(r):
        parca = []
        for c in r.content or []:
            t = getattr(c, "type", "")
            if t == "text":
                parca.append(c.text)
            elif t == "image":
                parca.append("[resim: %s, %d bayt base64]" % (getattr(c, "mimeType", ""), len(getattr(c, "data", "") or "")))
            elif t == "resource":
                rs = getattr(c, "resource", None)
                parca.append(getattr(rs, "text", None) or "[kaynak: %s]" % getattr(rs, "uri", ""))
            else:
                parca.append(str(c)[:500])
        if getattr(r, "structuredContent", None) and not parca:
            parca.append(str(r.structuredContent))
        m = "\n".join(parca) or "(boş yanıt)"
        if getattr(r, "isError", False):
            m = "ARAÇ HATASI: " + m
        return m[:20000]

    def durum(self):
        return {ad: {"arac": len(s.araclar), "acik": s.oturum is not None, "hata": s.hata} for ad, s in self.sunucular.items()}


_tek = {"k": None, "kilit": threading.Lock()}


def kopru():
    """İşçi ömrü boyunca tek köprü (sunucular bir kez açılır; her işte yeniden başlatılmaz)."""
    with _tek["kilit"]:
        if _tek["k"] is None:
            if not any(t.get("etkin") for t in (ayar.oku().get("mcp", {}).get("sunucular") or {}).values()):
                return None
            try:
                import mcp  # noqa: F401
            except ImportError:
                log.warning("mcp paketi kurulu değil; MCP araçları kapalı")
                return None
            _tek["k"] = Kopru()
            _tek["k"].baslat()
        return _tek["k"]

"""2.0 — Yeni çalışma motoru: TEK çalışkan ajan + sert test kapısı + kademe merdiveni (araştırma 21.12.2026).

Neden (ölçülmüş bulgular, kaynaklar sistem/belgeler'de):
* Sıralı işlerde çoklu ajan (yönetici → uzman → denetçi → danışman) sonucu %39–70 kötüleştiriyor; «yazma tek elden» çalışıyor.
* Hazır ajan iskeletleri arasındaki fark küçük; döngüyü kendimiz yazmak yerine bakımı yapılan OpenCode kullanılır.
* Başarısız işlerin 8'de 7'si «tamamlandı» diyerek bitiyor → «bitti» sözüne güvenilmez: zorunlu kontrol turu + test kapısı.
* Test geçmezse aynı modeli «düşünme» kipinde temiz sayfayla denemek, ikinci model eklemekten verimli.

Merdiven:
  1  Ajan işi yapar → «bitti» → ZORUNLU kontrol turu (isteğin her maddesini araçla kanıtla) → TEST KAPISI
  2  Kapı geçmezse: aynı oturumda kapının bulduklarıyla en çok 3 düzeltme
  3  Hâlâ geçmezse: düşünme kipi, TEMİZ oturum, kısa devir notu; en çok 2 deneme
  4  «Kritik» işte ve testi varsa: boş kopyada bağımsız ikinci aday; seçim: tüm testler → en çok test → en küçük değişiklik
  5  Hâlâ olmazsa: danışman (kullanıcının Claude / Gemini aboneliği, günlük sınırlı) → talimatla son bir deneme → danışma dosyası
Test kapısı: önce kesin (deterministik) kontroller — istenen dosyalar var mı, talimattaki doğrulama komutları, gizli sınav testi,
projedeki testler; hiçbiri yoksa TEMİZ BAĞLAMLI inceleme (ajanın sohbetini / «bitti» özetini görmez; yalnız istek + üretilen şey).
Frenler: ajan çalıştırması başına süre (hızlı 15 dk, düşünme 20 dk), iş başına toplam süre (normal 40 dk, kritik 70 dk), aynı araç
çağrısı 4 kez / aynı hata 3 kez → durdur, model sunucusu düşerse bir kez yeniden başlat (altyapı hatası «başarısız deneme» sayılmaz)."""
import difflib
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

from . import ayar, bilgin_mcp, danisma, dis_akil, guvenlik, hafiza, kodcu
from .ajan import beklenen_ciktilar, cikti_var_mi

log = logging.getLogger("ekip.motor")

FREN = {"hizli_sn": 900, "dusun_sn": 1200, "is_sn": 2400, "kritik_is_sn": 4200, "duzeltme": 3, "dusunme_deneme": 2,
        "ayni_arac": 4, "ayni_hata": 3, "cagri_sn": 600, "dusun_cagri_sn": 1800}

TALIMAT = """Sen kullanıcının kişisel bilgisayarında çalışan yardımcısın. Her zaman Türkçe yaz. İşi gerçekten yap; soru sorma, onay bekleme.
Kurallar:
- İsteği satır satır oku; «yalnız», «tam olarak», «her biri», sayı, biçim ve dosya adı gibi ayrıntıları kaçırma.
- Bitirdiğini söylemeden önce sonucu kendin dene (programı / testi çalıştır, dosyayı aç). Kanıtsız «yaptım» deme.
- PDF, Word, Excel, taranmış belge, resim, video için «bilgin_» ile başlayan araçları kullan (senin kendi okuma aracın bunları açamaz).
- İnternetten bilgi gerekiyorsa bilgin_web_ara ve bilgin_web_oku kullan; kaynak adresini yaz.
- Kullanıcının notları için bilgin_notlarda_ara / bilgin_not_oku / bilgin_nota_ekle.
- Yapamadığın bir şey varsa açıkça söyle; uydurma.
Son mesajında kısaca: ne yaptın, hangi dosyalar, nasıl doğruladın."""

KONTROL = """Şimdi bitirmeden önce ZORUNLU kontrol yap:
1) Kullanıcının isteğindeki her maddeyi tek tek listele.
2) Her maddenin gerçekten yapıldığını ARAÇLA kanıtla: dosyayı aç ve içine bak, programı / testi çalıştır, çıktıyı karşılaştır.
3) Eksik ya da yanlış bulduğun her şeyi ŞİMDİ düzelt ve yeniden dene.
En sonda tek satır yaz: «KONTROL: TAMAM» (hepsi kanıtlandıysa) ya da «KONTROL: EKSİK — <ne eksik>»."""

INCELEME = """Sen bağımsız bir denetçisin. Aşağıda kullanıcının İSTEĞİ ve yapılan işin ÇIKTISI var (işi yapanın açıklamalarını görmüyorsun).
Yalnız şunu yargıla: çıktı, isteğin HER maddesini gerçekten ve doğru karşılıyor mu? Eksik dosya, yanlış hesap, atlanan madde,
uydurma bilgi, yanlış biçim ara. Emin olmadığın şeyi «eksik» sayma; somut olanı yaz.
Yalnız JSON ver: {"gecti": true|false, "eksikler": ["…"], "gerekce": "kısa"}"""


class Iptal(Exception):
    pass


# ------------------------------------------------------------------ yardımcılar
def _ozet(x):
    return hashlib.sha1(json.dumps(x, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:16]


def _anlik(kl):
    """Klasördeki dosyaların içerik özeti (değişeni bulmak için). Büyük dosyalarda yalnız boy + zaman."""
    d = {}
    kl = Path(kl)
    if not kl.is_dir():
        return d
    for p in kl.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "node_modules" in p.parts:
            continue
        try:
            st = p.stat()
            d[str(p)] = (st.st_size, st.st_mtime) if st.st_size > 2_000_000 else hashlib.sha1(p.read_bytes()).hexdigest()
        except OSError:
            continue
    return d


def _metin_mi(p):
    return Path(p).suffix.lower() in {".py", ".txt", ".md", ".csv", ".json", ".js", ".ts", ".html", ".css", ".cs", ".cpp", ".c", ".h",
                                     ".java", ".xml", ".yml", ".yaml", ".ini", ".cfg", ".toml", ".ps1", ".cmd", ".bat", ".sql", ".log",
                                     ".tsv", ".sh", ".go", ".rs", ".php", ".rb", ".kt", ".swift", ".vue", ".jsx", ".tsx", ".srt"}


def _belge_yazisi(p, sinir=4000):
    try:
        from .araclar import belge_metni      # PDF / Word / Excel yazısı (taranmışsa OCR)
        return (belge_metni(Path(p)) or "")[:sinir]
    except Exception:      # noqa: BLE001
        return ""


def mcp_tarifi(is_id, klasor):
    """OpenCode'a verilecek MCP sunucuları: Bilgin'in kendi araçları + ayarda açık hazır sunucular (git, fetch, context7, masaüstü)."""
    m = {"bilgin": bilgin_mcp.tarif(is_id, klasor)}
    try:
        from .mcp_kopru import Kopru
        for ad, t in ((ayar.oku().get("mcp") or {}).get("sunucular") or {}).items():
            if not t.get("etkin") or not t.get("komut"):
                continue
            try:
                k = Kopru._komut(Kopru.__new__(Kopru), t)
            except Exception:      # noqa: BLE001  (kurulu değil)
                continue
            m[re.sub(r"[^a-z0-9_]", "_", ad.lower())] = {"type": "local", "enabled": True, "command": k, "timeout": 120000,
                                                          "environment": {kk: Kopru._gizli(v) for kk, v in (t.get("ortam") or {}).items()}}
    except Exception:      # noqa: BLE001
        log.warning("hazır MCP sunucuları eklenemedi", exc_info=True)
    return m


# ------------------------------------------------------------------ tek OpenCode çalıştırması
class Calisma:
    def __init__(self):
        self.metin, self.araclar, self.hatalar, self.stderr = [], [], [], ""
        self.oturum, self.cikis, self.durma, self.sure = None, None, "", 0.0


def opencode(b, mesaj, klasor, oturum=None, dusun=False, sure=900, sinav=False):
    """OpenCode'a bir mesaj verir (oturum verilirse aynı sohbette devam). Döner: Calisma."""
    oc = kodcu.yol()
    if not oc:
        raise RuntimeError("OpenCode kurulu değil (KUR.cmd → platform hazırlığı).")
    kl = Path(klasor)
    kl.mkdir(parents=True, exist_ok=True)
    k = [oc, "run", "--format", "json", "--auto", "--pure", "--dir", str(kl), "--title", "Bilgin %s" % b.is_id]
    if oturum:
        k += ["--session", oturum]
    k += ["--", guvenlik.gizli_temizle(mesaj)]
    if ayar.WINDOWS and oc.lower().endswith(".cmd"):
        k = ["cmd", "/c"] + k
    c = Calisma()
    vekil = kodcu.Vekil(ayar.oku()["model"]["adres"], dusunme=dusun, sure=FREN["dusun_cagri_sn" if dusun else "cagri_sn"])
    mcp = None if sinav and os.environ.get("BILGIN_MCP_KAPALI") else mcp_tarifi(b.is_id, kl)
    t0 = time.time()
    try:
        p = subprocess.Popen(k, cwd=str(kl), stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                             env=kodcu.ortam(adres=vekil.adres, mcp=mcp, disari=True), creationflags=0x08000000 if ayar.WINDOWS else 0)
        _izle(b, p, c, sure)
    finally:
        vekil.kapat()
    c.sure = time.time() - t0
    return c


def _izle(b, p, c, sure):
    hata_ok = threading.Thread(target=lambda: setattr(c, "stderr", p.stderr.read().decode("utf-8", "replace")), daemon=True)
    hata_ok.start()
    durdur = {"neden": ""}

    def kes(neden):
        if not durdur["neden"]:
            durdur["neden"] = neden
            try:
                p.kill()
            except OSError:
                pass
    zaman = threading.Timer(max(30, int(sure)), lambda: kes("sure_siniri"))
    zaman.start()

    def bekci():      # ajan uzun süre sessiz kalsa da (model düşünürken) «Durdur» bir saniyede işlesin
        while p.poll() is None and not durdur["neden"]:
            if b.iptal:
                kes("iptal")
                return
            time.sleep(1)
    threading.Thread(target=bekci, daemon=True).start()
    sayac, hata_sayac, gorulen, son_bildirim = {}, {}, set(), 0.0
    try:
        for satir in p.stdout:
            if b.iptal:
                kes("iptal")
                break
            try:
                o = json.loads(satir)
            except ValueError:
                continue
            c.oturum = c.oturum or o.get("sessionID") or (o.get("part") or {}).get("sessionID")
            pp = o.get("part") or {}
            if pp.get("type") == "text" and pp.get("text"):
                c.metin.append(pp["text"])
            elif o.get("type") == "text" and o.get("text"):
                c.metin.append(o["text"])
            if o.get("type") == "error" or o.get("error"):
                c.hatalar.append(str(o.get("error") or o)[:600])
            st = pp.get("state") or {}
            if pp.get("type") == "tool" and st.get("status") in ("completed", "error") and pp.get("id") not in gorulen:
                gorulen.add(pp.get("id"))
                arac = pp.get("tool") or "?"
                girdi = st.get("input") or {}
                imza = _ozet([arac, girdi])
                sayac[imza] = sayac.get(imza, 0) + 1
                cikti = str(st.get("output") or st.get("error") or "")
                hatali = st.get("status") == "error" or bool(re.match(r"(?i)^(error|hata|traceback)", cikti.strip())) or \
                    bool(re.search(r"(?i)exit code[: ]+[1-9]|çıkış kodu [1-9]", cikti[:300]))
                hedef = girdi.get("filePath") or girdi.get("path") or girdi.get("command") or girdi.get("pattern") or girdi.get("url") or ""
                c.araclar.append({"arac": arac, "hedef": str(hedef)[:200], "hata": hatali, "cikti": cikti[:1500]})
                if hatali:
                    h = _ozet(re.sub(r"\d+(\.\d+)?\s*(ms|s|sn)\b", "", cikti[-600:]))
                    hata_sayac[h] = hata_sayac.get(h, 0) + 1
                    if hata_sayac[h] >= FREN["ayni_hata"]:
                        b.olay("⛔ Aynı hata %d kez tekrarlandı; bu deneme durduruldu." % hata_sayac[h])
                        kes("tekrar_hata")
                        break
                if sayac[imza] >= FREN["ayni_arac"]:
                    b.olay("⛔ Aynı adım %d kez aynen tekrarlandı; bu deneme durduruldu." % sayac[imza])
                    kes("tekrar_eylem")
                    break
                if time.time() - son_bildirim > 6:
                    son_bildirim = time.time()
                    if b.olay("🔧 %s %s%s" % (arac, str(hedef)[:140], " ✗" if hatali else "")):
                        kes("iptal")
                        break
        p.wait()
    finally:
        zaman.cancel()
    hata_ok.join(5)
    c.cikis = p.returncode
    c.durma = durdur["neden"]


def _altyapi_hatasi(c):
    t = " ".join(c.hatalar) + " " + (c.stderr or "")[-2000:]
    return bool(re.search(r"(?i)model sunucusuna ulaşılamadı|ECONNREFUSED|ECONNRESET|socket hang up|502|503 |fetch failed|"
                          r"out of memory|CUDA error|connection refused", t)) and not c.araclar


# ------------------------------------------------------------------ motor
class Motor:
    def __init__(self, sunucu=None, model=None):
        self.sunucu = sunucu
        self.model = model

    # ---------------------------------------------------------------- test kapısı
    def kapi(self, is_, b, t0, son_cevap, once):
        """Döner: {"gecti", "test_var", "gecen", "toplam", "kanit", "eksikler"}."""
        sonuc = {"gecti": True, "test_var": False, "gecen": 0, "toplam": 0, "kanit": [], "eksikler": []}

        def ekle(ad, ok, kanit):
            sonuc["test_var"] = True
            sonuc["toplam"] += 1
            sonuc["gecen"] += 1 if ok else 0
            sonuc["kanit"].append("%s %s: %s" % ("✔" if ok else "✘", ad, str(kanit)[:600]))
            if not ok:
                sonuc["gecti"] = False
                sonuc["eksikler"].append("%s: %s" % (ad, str(kanit)[:400]))
        for ad in beklenen_ciktilar(is_["metin"], once["_kok"]) if once.get("_kok") else []:
            ekle("istenen dosya «%s»" % ad, cikti_var_mi(ad, b, t0), "var" if cikti_var_mi(ad, b, t0) else "oluşmamış")
        for p, hata_ in self._sozdizimi(once):      # ucuz ve kesin: bozuk kod / bozuk JSON «bitti» sayılmaz
            ekle("sözdizimi «%s»" % os.path.basename(p), False, hata_)
        for kmt in self._dogrulama_komutlari(is_):
            r = self._komut(kmt, b.calisma)
            ekle("doğrulama komutu «%s»" % kmt[:80], r[0] == 0, r[1])
        if callable(is_.get("_gizli_test")):      # sınav / ölçüm: ajanın göremediği test
            try:
                ok, not_ = is_["_gizli_test"](b.calisma, son_cevap)
            except Exception as e:      # noqa: BLE001
                ok, not_ = False, "test hatası: %s" % e
            if ok is not None:
                ekle("gizli test", bool(ok), not_)
        pt = self._proje_testi(b.calisma, once)
        if pt:
            r = self._komut(pt, b.calisma, sure=600)
            ekle("proje testleri («%s»)" % pt, r[0] == 0, r[1][-1500:])
        if sonuc["test_var"]:
            return sonuc
        inc = self.inceleme(is_, b, son_cevap, once)
        sonuc.update(gecti=inc["gecti"], eksikler=list(inc.get("eksikler") or []), kanit=["inceleme: " + str(inc.get("gerekce", ""))[:600]])
        return sonuc

    def _sozdizimi(self, once):
        """Değişen .py / .json / .js dosyalarında sözdizimi hatası (programı ÇALIŞTIRMADAN). Döner: [(yol, hata)]."""
        l = []
        for p in self._degisenler(once)[:40]:
            u = Path(p).suffix.lower()
            try:
                if u == ".py":
                    import ast
                    ast.parse(Path(p).read_text(encoding="utf-8-sig", errors="strict"), p)
                elif u == ".json":
                    json.loads(Path(p).read_text(encoding="utf-8-sig"))
                elif u in (".js", ".mjs", ".cjs") and shutil.which("node"):
                    r = subprocess.run(["node", "--check", p], capture_output=True, timeout=30, creationflags=0x08000000 if ayar.WINDOWS else 0)
                    if r.returncode:
                        l.append((p, r.stderr.decode("utf-8", "replace")[-600:]))
            except SyntaxError as e:
                l.append((p, "satır %s: %s" % (e.lineno, e.msg)))
            except ValueError as e:
                l.append((p, str(e)[:300]))
            except (OSError, subprocess.SubprocessError):
                pass
        return l

    @staticmethod
    def _dogrulama_komutlari(is_):
        t = is_.get("talimat") or ""
        i = t.lower().find("## doğrulama")
        if i < 0:
            return []
        blok = t[i:i + 4000]
        return [x.strip() for x in re.findall(r"```(?:\w+)?\n(.*?)```", blok, re.S) for x in x.strip().splitlines() if x.strip()][:6]

    @staticmethod
    def _proje_testi(kl, once):
        """İşte değişen ya da var olan bir Python test dosyası varsa pytest; package.json'da test betiği varsa npm test."""
        kl = Path(kl)
        testler = [p for p in kl.rglob("test_*.py") if ".git" not in p.parts] + [p for p in kl.rglob("*_test.py") if ".git" not in p.parts]
        if testler and shutil.which("python" if ayar.WINDOWS else "python3"):
            return "%s -m pytest -q -x --no-header -p no:cacheprovider" % ("python" if ayar.WINDOWS else "python3")
        pj = kl / "package.json"
        if pj.is_file():
            try:
                if (json.loads(pj.read_text(encoding="utf-8")).get("scripts") or {}).get("test"):
                    return "npm test --silent"
            except ValueError:
                pass
        return ""

    @staticmethod
    def _komut(kmt, kl, sure=300):
        try:
            if ayar.WINDOWS:
                k = ["powershell", "-NoProfile", "-NonInteractive", "-Command", kmt]
            else:
                k = ["bash", "-lc", kmt]
            r = subprocess.run(k, cwd=str(kl), capture_output=True, timeout=sure, creationflags=0x08000000 if ayar.WINDOWS else 0)
            return r.returncode, (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-3000:]
        except subprocess.TimeoutExpired:
            return 124, "zaman aşımı (%d sn)" % sure
        except OSError as e:
            return 127, str(e)

    def inceleme(self, is_, b, son_cevap, once):
        """Temiz bağlamlı inceleme: yalnız istek + üretilen dosyalar / değişiklikler + son cevap (ajanın sohbeti yok)."""
        parca, toplam = [], 0
        disari = [d.split(": ", 1)[1] for d in b.degisiklik if d.startswith(("yazıldı: ", "değiştirildi: "))]
        liste = list(dict.fromkeys(self._degisenler(once) + [x for x in disari if os.path.isfile(x)]))
        for yol_ in liste[:12]:
            p = Path(yol_)
            if _metin_mi(p):
                try:
                    yeni = p.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                eski = once.get("_icerik", {}).get(str(p))
                if eski is not None:
                    d = "".join(difflib.unified_diff(eski.splitlines(True), yeni.splitlines(True), "önce/" + p.name, "sonra/" + p.name, n=2))
                    x = "### %s (değişiklik)\n```diff\n%s\n```" % (p.name, d[:6000])
                else:
                    x = "### %s (yeni)\n```\n%s\n```" % (p.name, yeni[:6000])
            else:
                x = "### %s (%d bayt)\n%s" % (p.name, p.stat().st_size if p.exists() else 0, _belge_yazisi(p) or "(ikili dosya)")
            toplam += len(x)
            if toplam > 40000:
                break
            parca.append(x)
        istek = is_["metin"] + (("\n\nEk talimat:\n" + is_["talimat"]) if is_.get("talimat") else "")
        komutlar = "\n\n".join("$ %s\n(çıkış %s)\n%s" % (x["komut"][:300], x["kod"], x["cikti"][:800]) for x in b.kanitlar[-6:])
        kullanici = ("İSTEK:\n%s\n\nÜRETİLEN / DEĞİŞEN DOSYALAR:\n%s\n\nGERÇEKTEN ÇALIŞTIRILAN KOMUTLAR VE ÇIKTILARI:\n%s\n\n"
                     "SON CEVAP (kullanıcıya gösterilecek metin; içindeki iddialara değil dosyalara ve komut çıktılarına güven):\n%s") % (
            istek, "\n\n".join(parca) or "(dosya değişmedi)", komutlar or "(hiç komut çalıştırılmadı)", (son_cevap or "")[-4000:])
        try:
            from .llm import Model, json_cikar
            m = self.model or Model()
            c = m.sohbet([{"role": "system", "content": INCELEME}, {"role": "user", "content": kullanici}], dusunme="off", en_cok=1200,
                         sure=FREN["cagri_sn"], json_kip=True)
            j = json_cikar(c.icerik) or {}
            return {"gecti": bool(j.get("gecti")), "eksikler": [str(x) for x in (j.get("eksikler") or [])][:8], "gerekce": j.get("gerekce", "")}
        except Exception as e:      # noqa: BLE001  inceleme yapılamazsa «geçti» denmez
            return {"gecti": False, "eksikler": ["inceleme yapılamadı: %s" % e], "gerekce": ""}

    @staticmethod
    def _degisenler(once):
        sonra = _anlik(once["_kok"]) if once.get("_kok") else {}
        l = [p for p, v in sonra.items() if once.get("_ozet", {}).get(p) != v]
        return sorted(l, key=lambda p: -Path(p).stat().st_mtime if Path(p).exists() else 0)

    # ---------------------------------------------------------------- ana akış
    def calistir(self, is_, b):
        t0 = time.time()
        kritik = bool(is_.get("kritik"))
        bitis = t0 + FREN["kritik_is_sn" if kritik else "is_sn"]
        kayit = {"kademe": 0, "denemeler": [], "durma_nedeni": "", "test_sonucu": "yok"}
        once = {"_kok": str(b.calisma), "_ozet": _anlik(b.calisma), "_icerik": {}}
        for p in list(once["_ozet"])[:200]:
            if _metin_mi(p) and os.path.getsize(p) < 300_000:
                try:
                    once["_icerik"][p] = Path(p).read_text(encoding="utf-8", errors="replace")
                except OSError:
                    pass
        istek = is_["metin"] + (("\n\nKULLANICININ GETİRDİĞİ TALİMAT (buna uy):\n" + is_["talimat"]) if is_.get("talimat") else "")
        ekler = "".join("\n- ek dosya: %s" % p for p in is_.get("ek_yollari") or [])
        gecmis = ""
        try:
            h = hafiza.bul(is_["metin"], n=3)
            if h:
                gecmis = "\n\nGeçmiş işlerden notlar (yalnız bağlam):\n" + "\n".join("- [%s] %s" % (t, m.replace("\n", " | ")[:300]) for t, m in h)
        except Exception:      # noqa: BLE001
            pass
        ilk_mesaj = "%s\n\nİŞ:\n%s%s%s\n\nÇalışma klasörü: %s" % (TALIMAT, istek, ekler, gecmis, b.calisma)
        son_cevap, k_ = "", None
        try:
            # ---------------------------------------------- Kademe 1: yap + zorunlu kontrol + kapı
            kayit["kademe"] = 1
            b.olay("🛠 Ajan çalışıyor (hızlı kip)…")
            c = self._calistir_guvenli(b, ilk_mesaj, None, False, bitis, kayit, is_)
            oturum = c.oturum
            son_cevap = "\n".join(c.metin)
            if c.durma != "iptal" and not self._sure_bitti(bitis):
                b.olay("🔎 Zorunlu kontrol turu…")
                c2 = self._calistir_guvenli(b, KONTROL, oturum, False, bitis, kayit, is_)
                son_cevap = "\n".join(c2.metin) or son_cevap
            k_ = self._kapi_olay(b, self.kapi(is_, b, t0, son_cevap, once))
            # ---------------------------------------------- Kademe 2: aynı oturumda düzeltme
            n = 0
            while not k_["gecti"] and n < FREN["duzeltme"] and not self._sure_bitti(bitis) and oturum:
                n += 1
                kayit["kademe"] = 2
                b.olay("🔁 Düzeltme %d/%d…" % (n, FREN["duzeltme"]))
                c = self._calistir_guvenli(b, "Kontrol şu sorunları buldu; düzelt, kendin yeniden dene:\n%s\n\nKanıt:\n%s" % (
                    "\n".join("- " + e for e in k_["eksikler"]), "\n".join(k_["kanit"])[-3000:]), oturum, False, bitis, kayit, is_)
                son_cevap = "\n".join(c.metin) or son_cevap
                k_ = self._kapi_olay(b, self.kapi(is_, b, t0, son_cevap, once))
            # ---------------------------------------------- Kademe 3: düşünme kipi, temiz oturum
            n = 0
            while not k_["gecti"] and n < FREN["dusunme_deneme"] and not self._sure_bitti(bitis):
                n += 1
                kayit["kademe"] = 3
                b.olay("🧠 Derin düşünme kipi, temiz sayfa (%d/%d)…" % (n, FREN["dusunme_deneme"]))
                devir = ("%s\n\nÖNEMLİ: Bu işi daha önce hızlı kipte denedin, kontrolü geçemedi. Klasördeki dosyalar o denemelerden kalma; "
                         "gerekirse düzelt ya da baştan yap. Son kontrolün bulduğu sorunlar:\n%s\n\nSon kanıt:\n%s\n\nÖnce sorunu iyice düşün, "
                         "sonra yap, sonra kendin test et." % (ilk_mesaj, "\n".join("- " + e for e in k_["eksikler"]),
                                                               "\n".join(k_["kanit"])[-2500:]))
                c = self._calistir_guvenli(b, devir, None, True, bitis, kayit, is_)
                son_cevap = "\n".join(c.metin) or son_cevap
                if c.oturum and not self._sure_bitti(bitis):
                    c2 = self._calistir_guvenli(b, KONTROL, c.oturum, True, bitis, kayit, is_)
                    son_cevap = "\n".join(c2.metin) or son_cevap
                k_ = self._kapi_olay(b, self.kapi(is_, b, t0, son_cevap, once))
            # ---------------------------------------------- Kademe 4: kritik + testli → bağımsız ikinci aday
            if kritik and k_["test_var"] and not (k_["gecti"] and k_["gecen"] == k_["toplam"]) and not self._sure_bitti(bitis):
                kayit["kademe"] = 4
                k_, son_cevap = self._ikinci_aday(is_, b, t0, once, ilk_mesaj, k_, son_cevap, bitis, kayit)
            # ---------------------------------------------- Kademe 5: danışman
            if not k_["gecti"] and not is_.get("talimat") and not is_.get("_sinav") and not self._sure_bitti(bitis):
                kayit["kademe"] = 5
                md = danisma.hazirla(is_, {"tur": is_.get("tur"), "ozet": "", "adimlar": []}, [], k_["eksikler"], k_["eksikler"],
                                     self._ilgili(once))
                d_ = dis_akil.otomatik_danis(b, md)
                if d_:
                    b.olay("🧭 %s talimat geldi; son bir deneme." % dis_akil.KAYNAK[d_[0]])
                    is2 = dict(is_, talimat="(%s gelen talimat)\n%s" % (dis_akil.KAYNAK[d_[0]], d_[1]))
                    istek2 = is2["metin"] + "\n\nKULLANICININ GETİRDİĞİ TALİMAT (buna uy):\n" + is2["talimat"]
                    c = self._calistir_guvenli(b, "%s\n\nİŞ:\n%s\n\nÇalışma klasörü: %s" % (TALIMAT, istek2, b.calisma), None, True, bitis, kayit, is_)
                    son_cevap = "\n".join(c.metin) or son_cevap
                    k_ = self._kapi_olay(b, self.kapi(is2, b, t0, son_cevap, once))
            if not kayit["durma_nedeni"]:
                kayit["durma_nedeni"] = "bitti" if k_["gecti"] else ("sure_siniri" if self._sure_bitti(bitis) else "denemeler_bitti")
            return self._son(b, is_, k_, son_cevap, t0, kayit, once)
        except Iptal:
            kayit["durma_nedeni"] = "iptal"
            return self._son(b, is_, {"gecti": False, "test_var": False, "kanit": [], "eksikler": ["iptal"]},
                             "İş kullanıcı isteğiyle durduruldu.", t0, kayit, once, durum="iptal")
        except Exception as e:      # noqa: BLE001
            log.exception("motor hatası")
            kayit["durma_nedeni"] = "altyapi_hatasi"
            return self._son(b, is_, {"gecti": False, "test_var": False, "kanit": [], "eksikler": [str(e)]},
                             "Beklenmeyen hata: %s: %s" % (type(e).__name__, e), t0, kayit, once, durum="basarisiz")

    def _sure_bitti(self, bitis):
        return time.time() >= bitis - 30

    def _calistir_guvenli(self, b, mesaj, oturum, dusun, bitis, kayit, is_):
        """Tek ajan çalıştırması; süre işin kalanıyla sınırlı. Model sunucusu düşmüşse bir kez yeniden başlatıp tekrarlar
        (altyapı hatası «başarısız deneme» sayılmaz)."""
        if b.iptal:
            raise Iptal()
        for deneme in range(2):
            kalan = max(60, int(bitis - time.time()))
            sure = min(FREN["dusun_sn" if dusun else "hizli_sn"], kalan)
            c = opencode(b, mesaj, b.calisma, oturum, dusun, sure, sinav=bool(is_.get("_sinav")))
            kayit["denemeler"].append({"kademe": kayit["kademe"], "dusun": dusun, "sure_sn": round(c.sure), "durma": c.durma or "bitti",
                                       "arac": len(c.araclar), "cikis": c.cikis})
            if c.durma == "iptal" or b.iptal:
                raise Iptal()
            if c.durma in ("tekrar_hata", "tekrar_eylem", "sure_siniri"):
                kayit["durma_son"] = c.durma
            if _altyapi_hatasi(c) and deneme == 0:
                b.olay("⚠ Model sunucusuna ulaşılamadı; yeniden başlatılıp tekrar deneniyor (bu sayılmaz).")
                if self.sunucu:
                    self.sunucu.baslat(self.sunucu.hangisi or "ana")
                kayit["denemeler"][-1]["durma"] = "altyapi_hatasi"
                continue
            for x in c.araclar:      # telefona gidecek dosyalar ve «ne yaptım» listesi için
                if x["arac"] in ("write", "edit", "patch", "multiedit") and x["hedef"]:
                    p = x["hedef"] if os.path.isabs(x["hedef"]) else str(Path(b.calisma) / x["hedef"])
                    b.degisiklik.append(("değiştirildi: " if x["arac"] != "write" else "yazıldı: ") + p)
                elif x["arac"] == "bash" and x["hedef"]:
                    b.degisiklik.append("komut: " + x["hedef"][:200])
                    b.kanitlar.append({"komut": x["hedef"][:300], "kod": 1 if x["hata"] else 0, "cikti": x["cikti"][:1200]})
            return c
        return c

    def _kapi_olay(self, b, k):
        if k["test_var"]:
            b.olay("%s Test kapısı: %d/%d geçti." % ("✅" if k["gecti"] else "❗", k["gecen"], k["toplam"]))
        else:
            b.olay("%s Bağımsız inceleme: %s" % ("✅" if k["gecti"] else "❗", "uygun" if k["gecti"] else "; ".join(k["eksikler"])[:400]))
        return k

    def _ikinci_aday(self, is_, b, t0, once, ilk_mesaj, k1, cevap1, bitis, kayit):
        """Kritik iş: başlangıç hâlinin kopyasında bağımsız ikinci deneme; testlere göre iyisi kalır (birleştirme yok)."""
        if k1["gecti"] and k1["gecen"] == k1["toplam"]:
            return k1, cevap1
        kok = Path(b.calisma)
        aday = kok.parent / (kok.name + "-aday2")
        try:
            if aday.exists():
                shutil.rmtree(aday)
            aday.mkdir(parents=True)
            for p, v in once["_ozet"].items():      # yalnız işin başındaki hâl (ilk adayın değişiklikleri değil)
                hedef = aday / Path(p).relative_to(kok)
                hedef.parent.mkdir(parents=True, exist_ok=True)
                if p in once["_icerik"]:
                    hedef.write_text(once["_icerik"][p], encoding="utf-8")
                elif Path(p).exists():
                    shutil.copy2(p, hedef)
        except OSError as e:
            b.olay("⚠ İkinci aday hazırlanamadı: %s" % e)
            return k1, cevap1
        b.olay("🥈 Kritik iş: bağımsız ikinci aday deneniyor…")
        b2 = type(b)(b.is_id, aday, olay=b._olay, onay_islevi=getattr(b, "_onay", None), depo=getattr(b, "depo", None))
        b2.model = getattr(b, "model", None)
        c = self._calistir_guvenli(b2, ilk_mesaj.replace(str(kok), str(aday)) + "\n\nYaklaşım: önce testi / beklenen sonucu yaz, sonra en küçük "
                                   "değişiklikle yap.", None, True, bitis, kayit, is_)
        cevap2 = "\n".join(c.metin)
        once2 = dict(once, _kok=str(aday), _ozet={str(aday / Path(p).relative_to(kok)): v for p, v in once["_ozet"].items()})
        k2 = self.kapi(is_, b2, t0, cevap2, once2)
        b.olay("🥈 İkinci aday: %d/%d test (birinci: %d/%d)." % (k2["gecen"], k2["toplam"], k1["gecen"], k1["gecen"] and k1["toplam"] or k1["toplam"]))

        def puan(k, kok_):
            boyut = sum(len(Path(p).read_bytes()) for p in self._degisenler(dict(once, _kok=kok_, _ozet=once["_ozet"] if kok_ == str(kok) else once2["_ozet"]))
                        if Path(p).is_file())
            return (1 if k["gecti"] else 0, k["gecen"], -boyut)
        if puan(k2, str(aday)) > puan(k1, str(kok)):
            b.olay("🥈 İkinci aday daha iyi; o kullanılıyor.")
            for p in kok.rglob("*"):
                if p.is_file() and str(p) not in once["_ozet"]:
                    p.unlink()
            for p in aday.rglob("*"):
                if p.is_file():
                    h = kok / p.relative_to(aday)
                    h.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, h)
            b.degisiklik += b2.degisiklik
            b.kanitlar += b2.kanitlar
            kayit["kazanan_aday"] = 2
            shutil.rmtree(aday, ignore_errors=True)
            return self.kapi(is_, b, t0, cevap2, once), cevap2
        kayit["kazanan_aday"] = 1
        shutil.rmtree(aday, ignore_errors=True)
        return k1, cevap1

    def _ilgili(self, once):
        l = []
        for p in self._degisenler(once)[:8]:
            if _metin_mi(p):
                try:
                    l.append((os.path.basename(p), Path(p).read_text(encoding="utf-8", errors="replace")[:20000]))
                except OSError:
                    pass
        return l

    # ---------------------------------------------------------------- sonuç
    def _son(self, b, is_, k_, cevap, t0, kayit, once, durum=None):
        sure = time.time() - t0
        degisen = self._degisenler(once)
        if durum is None:
            if k_["gecti"]:
                durum = "dogrulandi" if (k_["test_var"] or degisen) else "cevap"
            else:
                durum = "danisma"
        kayit["test_sonucu"] = ("gecti" if k_["gecti"] else "kaldi") if k_["test_var"] else ("inceleme_gecti" if k_["gecti"] else "inceleme_kaldi")
        cevap = re.sub(r"(?m)^\s*KONTROL:\s*(TAMAM|EKSİK.*)$", "", cevap or "").strip()
        md = None
        if durum == "danisma":
            md = danisma.hazirla(is_, {"tur": is_.get("tur"), "ozet": "", "adimlar": []}, [], k_["eksikler"], k_["eksikler"], self._ilgili(once))
            cevap = (cevap + "\n\n" if cevap else "") + "⚠ Kontrolden geçemedi: " + "; ".join(k_["eksikler"])[:800] + "\nDanışma dosyası hazır."
        dogrulama = "\n".join(k_.get("kanit") or [])
        if b.kanitlar:
            dogrulama += "\n\n" + "\n\n".join("$ %s\n(çıkış %s)\n%s" % (x["komut"][:300], x["kod"], x["cikti"][:800]) for x in b.kanitlar[-8:])
        gercek = list(dict.fromkeys(d for d in b.degisiklik if d.startswith(("yazıldı: ", "değiştirildi: ", "komut: "))))
        ek = ""
        if gercek:
            ek = "\n\n**Kayıtlı işlemler (%d):**\n" % len(gercek) + "\n".join("- " + g[:200] for g in gercek[-20:])
        alt = "\n\n— ⏱ %d dk %02d sn · kademe %d · %d ajan çalıştırması · %s" % (
            sure // 60, sure % 60, kayit["kademe"], len(kayit["denemeler"]),
            {"gecti": "testler geçti", "kaldi": "test kaldı", "inceleme_gecti": "bağımsız inceleme: uygun",
             "inceleme_kaldi": "bağımsız inceleme: eksik"}[kayit["test_sonucu"]])
        try:
            with open(b.calisma / "kayit.json", "w", encoding="utf-8") as f:
                json.dump({"is": {k: v for k, v in is_.items() if not callable(v)}, "durum": durum, "cevap": cevap, "kapi": k_, "motor": kayit,
                           "degisiklik": b.degisiklik, "sure_sn": round(sure, 1)}, f, ensure_ascii=False, indent=1, default=str)
            if md:
                (b.calisma / "DANISMA.md").write_text(md, encoding="utf-8")
        except OSError:
            pass
        dosyalar = []
        for d in b.degisiklik:
            if d.startswith(("yazıldı: ", "değiştirildi: ")):
                p = d.split(": ", 1)[1]
                if os.path.isfile(p) and os.path.getsize(p) <= 15 * 1024 * 1024 and p not in dosyalar:
                    dosyalar.append(p)
        for p in degisen:
            if os.path.isfile(p) and os.path.getsize(p) <= 15 * 1024 * 1024 and p not in dosyalar and not p.endswith("kayit.json"):
                dosyalar.append(p)
        try:
            hafiza.kaydet(is_, is_.get("tur", ""), durum, cevap[:2000], [os.path.basename(x) for x in dosyalar])
        except Exception:      # noqa: BLE001
            pass
        return {"durum": durum, "sonuc": (cevap or "(cevap yok)") + ek + alt, "dogrulama": dogrulama, "dogrulama_gecti": bool(k_["gecti"]),
                "danisma": md, "dosyalar": dosyalar[-20:], "motor": {"kademe": kayit["kademe"], "durma_nedeni": kayit["durma_nedeni"],
                                                                      "test_sonucu": kayit["test_sonucu"], "deneme": len(kayit["denemeler"]),
                                                                      "egitime_uygun": bool(k_["test_var"])}}

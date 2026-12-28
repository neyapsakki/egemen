"""Dış akıl — «Claude'a sor», «Gemini'ye sor» (API YOK: kullanıcının kendi aboneliği / Google hesabıyla, resmî komut satırı programları).
İşletme sahibi 21.12.2026: «Claude aboneliğimle bir kez giriş yapacağım… Claude'a sor derim, Gemini'ye sor derim; sorup cevabını ve
çıktılarını kendisi alsın. API ile olmasın.»

* Claude Code (`claude -p`, aboneliğe giriş: `claude auth login`) — kullanım, Claude aboneliğinin hakkından düşer.
* Gemini: Google'ın Antigravity CLI'si (`agy -p`, Google hesabıyla giriş). Gemini CLI 18.06.2026'dan beri ücretsiz hesaplara hizmet
  vermiyor; Antigravity'nin 01.12.2026 SSS'si değiştirilmemiş `agy -p`'nin başka bir sistemden «araç / alt ajan» olarak çağrılmasına izin
  veriyor, ama her adımda «ham model vekili» olarak kullanılmasını yasaklıyor → burada her çağrı BÜTÜN bir görevdir (kullanıcı «Gemini'ye
  sor» dediğinde ya da ekip takılınca bir kez). Haftalık ücretsiz kota; dolarsa iş yerel modelle sürer.
* Web sayfaları (claude.ai, gemini.google.com) programla KULLANILMAZ: iki şirketin koşullarına aykırı, hesap kapatılabilir.

Güvenlik: her soru geçici bir klasörde çalışır; yalnız verilen dosyaların KOPYALARI oraya konur. «oku» kipinde dış akıl hiçbir dosyayı
değiştiremez; «yaz» kipinde yalnız o geçici klasöre yazabilir, komut çalıştıramaz. Üretilen dosyalar işin klasörüne geri alınır.
Metindeki parola / anahtar / IBAN vb. gönderilmeden temizlenir. Günlük soru sınırı vardır (varsayılan 10 / gün / servis)."""
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from . import ayar, guvenlik

SERVISLER = ("claude", "gemini")
AD = {"claude": "Claude", "gemini": "Gemini"}
YONELME = {"claude": "Claude'a", "gemini": "Gemini'ye"}
CEVAP = {"claude": "Claude'un cevabı", "gemini": "Gemini'nin cevabı"}
KAYNAK = {"claude": "Claude'dan", "gemini": "Gemini'den"}


def _yol(servis):
    a = (ayar.oku().get("dis_akil") or {}).get(servis + "_yol") or ""
    if a and Path(a).is_file():
        return a
    adlar = {"claude": ["claude.exe", "claude.cmd", "claude"], "gemini": ["agy.exe", "agy"]}[servis]
    for ad in adlar:
        w = shutil.which(ad)
        if w:
            return w
    if ayar.WINDOWS:
        ev = Path(os.environ.get("USERPROFILE") or Path.home())
        for p in ([ev / ".local" / "bin" / "claude.exe"] if servis == "claude" else
                  [Path(os.environ.get("LOCALAPPDATA") or ev / "AppData" / "Local") / "agy" / "bin" / "agy.exe"]):
            if p.is_file():
                return str(p)
    return ""


def ayarlar():
    v = {"etkin": True, "gunluk_sinir": {"claude": 10, "gemini": 40}, "otomatik": ["gemini", "claude"], "sure_sn": 900}
    v.update(ayar.oku().get("dis_akil") or {})
    return v


def _giris_dosya():
    return ayar.KOK / "dis-akil-giris.json"


def giris_yaz(servis, var):
    try:
        d = json.loads(_giris_dosya().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    d[servis] = bool(var)
    _giris_dosya().write_text(json.dumps(d), encoding="utf-8")


def giris_var(servis):
    """2.9.3: Gemini'ye giriş hiç yapılmamıştı; her soruda bilgisayarda yeni bir «Google ile oturum aç» sekmesi açılıyor, iş bir dakika boş bekliyordu (günde 34 kez).
    Yalnız girişi bir kez kanıtlanmış servis çağrılır: CLAUDE-GEMINI-BAGLA.cmd sonunda ya da başarılı bir cevapta yazılır. Claude'un durumu tarayıcı açmadan sorulabilir."""
    try:
        d = json.loads(_giris_dosya().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    if servis not in d and servis == "claude" and _yol("claude"):
        try:
            y = _yol("claude")
            c = subprocess.run((["cmd", "/c"] if y.lower().endswith(".cmd") else []) + [y, "auth", "status"], capture_output=True, timeout=30, stdin=subprocess.DEVNULL, creationflags=0x08000000 if ayar.WINDOWS else 0)
            var = c.returncode == 0 and b'"loggedIn": false' not in c.stdout.replace(b'":f', b'": f')
        except (OSError, subprocess.SubprocessError):
            var = False
        giris_yaz(servis, var)
        return var
    return bool(d.get(servis))


def hazir_mi(servis):
    a = ayarlar()
    return giris_var(servis) and bool(a.get("etkin")) and servis in a.get("gunluk_sinir", {}) and bool(_yol(servis))


def durum():
    return {s: {"kurulu": bool(_yol(s)), "acik": hazir_mi(s), "bugun": _sayac().get(s, 0),
                "sinir": ayarlar()["gunluk_sinir"].get(s, 0)} for s in SERVISLER}


# ------------------------------------------------------------------ günlük sayaç
def _sayac_dosya():
    return ayar.KOK / "dis-akil-sayac.json"


def _sayac():
    try:
        d = json.loads(_sayac_dosya().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    return d.get(time.strftime("%Y-%m-%d"), {})


def _say(servis):
    try:
        d = json.loads(_sayac_dosya().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    g = time.strftime("%Y-%m-%d")
    d = {g: d.get(g, {})}      # yalnız bugün tutulur
    d[g][servis] = d[g].get(servis, 0) + 1
    _sayac_dosya().write_text(json.dumps(d), encoding="utf-8")


# ------------------------------------------------------------------ sorma
GIRIS = "Standart girdideki isteği yerine getir."      # asıl soru stdin'den gider: Windows komut satırı 32 bin karakterle sınırlı ve
                                                      # .cmd üzerinden geçen satır sonu / tırnak / % işaretleri bozulur


def komut(servis, soru, kip):
    """soru burada yalnız kısa giriş cümlesidir; asıl metin stdin'den verilir (bkz. sor)."""
    y = _yol(servis)
    if servis == "claude":
        k = [y, "-p", soru, "--output-format", "json", "--no-session-persistence",
             "--permission-mode", "acceptEdits" if kip == "yaz" else "plan",
             "--disallowedTools", "Bash", "PowerShell", "--append-system-prompt",
             "Türkçe cevap ver. Yalnız bu klasördeki dosyalarla çalış. Kesin olmadığın bilgiyi kesinmiş gibi yazma."]
    else:      # Antigravity: başsız çalışmada onay isteyen her eylem kendiliğinden reddedilir (dosya yazamaz, komut çalıştıramaz)
        k = [y, "-p", soru, "--output-format", "json", "--print-timeout", "15m"]
    if ayar.WINDOWS and y.lower().endswith(".cmd"):
        k = ["cmd", "/c"] + k
    return k


def cevap_ayikla(servis, cikti):
    """`claude -p --output-format json` → {"result": …, "is_error": …}; `gemini -o json` → {"response": …, "error": …}."""
    j = None
    for satir in reversed([x for x in (cikti or "").strip().splitlines() if x.strip()]):
        try:
            j = json.loads(satir)
            break
        except ValueError:
            continue
    if j is None:
        try:
            j = json.loads(cikti)
        except ValueError:
            return None, (cikti or "").strip()[-3000:] or "boş çıktı"
    if servis == "claude":
        if j.get("is_error") or j.get("subtype", "success") not in ("success",):
            return None, str(j.get("result") or j.get("error") or j.get("subtype"))[:2000]
        return str(j.get("result") or ""), None
    if j.get("error") or str(j.get("status", "SUCCESS")).upper() != "SUCCESS":
        e = j.get("error") or j.get("status")
        return None, str(e.get("message") if isinstance(e, dict) else e)[:2000]
    return str(j.get("response") or ""), None


def sor(b, servis, soru, dosyalar=(), kip="oku", sure=None):
    """Döner: metin (cevap + geri alınan dosyalar). Hata olursa açıklayan metin (iş durmaz)."""
    if servis not in SERVISLER:
        return "Bilinmeyen servis: %s" % servis
    a = ayarlar()
    if not a.get("etkin"):
        return "Dış akıl (Claude / Gemini) ayarlardan kapalı."
    if not _yol(servis):
        return ("%s bu bilgisayarda kurulu değil ya da giriş yapılmamış. Asıl bilgisayarda «CLAUDE-GEMINI-BAGLA.cmd» bir kez çalıştırılmalı."
                % AD[servis])
    if not giris_var(servis):
        return "%s hesabına bu bilgisayarda giriş yapılmamış; sorulmadı. İstenirse «CLAUDE-GEMINI-BAGLA.cmd» bir kez çalıştırılır. İşe kendi bilginle devam et." % AD[servis]
    sinir = int(a["gunluk_sinir"].get(servis, 0))
    if _sayac().get(servis, 0) >= sinir:
        return "%s için bugünkü soru sınırı doldu (%d). Yarın yeniden açılır; sınır ayar.json → dis_akil.gunluk_sinir." % (AD[servis], sinir)
    from .araclar import _yol as is_yolu
    g = Path(tempfile.mkdtemp(prefix="bilgin-%s-" % servis))
    try:
        verilen = []
        for d in dosyalar or []:
            p = is_yolu(b, d)
            if p.is_file():
                shutil.copy2(p, g / p.name)
                verilen.append(p.name)
            elif p.is_dir():
                shutil.copytree(p, g / p.name, dirs_exist_ok=True)
                verilen.append(p.name + "/")
        once = {q.relative_to(g): q.stat().st_mtime for q in g.rglob("*") if q.is_file()}
        metin = guvenlik.gizli_temizle(soru)
        if verilen:
            metin += "\n\n(Klasördeki dosyalar: %s)" % ", ".join(verilen)
        if kip == "yaz" and servis == "claude":
            metin += "\n\nİstenen dosyaları BU klasöre yaz."
        giris, girdi = GIRIS, metin.encode("utf-8")
        if servis == "gemini":
            (g / "_istek.md").write_text(metin, encoding="utf-8")
            giris, girdi = "Bu klasördeki _istek.md dosyasını oku ve oradaki isteği eksiksiz yerine getir. Cevabı Türkçe yaz.", None
            once[Path("_istek.md")] = (g / "_istek.md").stat().st_mtime
        b.olay("💬 %s soruluyor… (%s)" % (YONELME[servis], "dosya üretebilir" if kip == "yaz" else "yalnız okur"))
        t0 = time.time()
        try:
            c = subprocess.run(komut(servis, giris, kip), cwd=str(g), capture_output=True, timeout=int(sure or a.get("sure_sn", 900)),
                               input=girdi, stdin=None if girdi is not None else subprocess.DEVNULL,
                               env=dict(os.environ, NO_COLOR="1", PYTHONUTF8="1"),
                               creationflags=0x08000000 if ayar.WINDOWS else 0)
        except subprocess.TimeoutExpired:
            return "%s zamanında cevap vermedi (%d sn)." % (AD[servis], int(sure or a.get("sure_sn", 900)))
        _say(servis)
        cevap, hata = cevap_ayikla(servis, c.stdout.decode("utf-8", "replace"))
        if hata is not None:
            err = c.stderr.decode("utf-8", "replace")[-800:]
            if any(x in (hata + err).lower() for x in ("login", "log in", "sign in", "authenticat", "authoriz", "oauth", "credential", "accounts.google", "401")):
                giris_yaz(servis, False)
            ipucu = " Giriş süresi dolmuş olabilir: «CLAUDE-GEMINI-BAGLA.cmd»." if any(
                x in (hata + err).lower() for x in ("login", "auth", "credential", "oturum", "401", "403")) else ""
            return "%s hata verdi: %s%s" % (AD[servis], (hata or err)[:1500], ipucu)
        giris_yaz(servis, True)
        # üretilen / değişen dosyaları işin klasörüne al
        alinan = []
        hedef = b.calisma / ("%s-cikti" % servis)
        for q in g.rglob("*"):
            r = q.relative_to(g) if q.is_file() else None
            if r is None or (r in once and q.stat().st_mtime == once[r]):
                continue
            h = hedef / r
            h.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(q, h)
            alinan.append(str(h.relative_to(b.calisma)))
            b.degisiklik.append("yazıldı: %s" % h)
        b.kanitlar.append({"dis_akil": servis, "sure_sn": round(time.time() - t0), "dosya": alinan})
        b.olay("💬 %s cevap verdi (%d sn)%s" % (AD[servis], time.time() - t0, (", %d dosya" % len(alinan)) if alinan else ""))
        return "%s:\n%s%s" % (CEVAP[servis], cevap.strip()[:20000],
                                        ("\n\nÜrettiği dosyalar (işin klasöründe): " + ", ".join(alinan)) if alinan else "")
    finally:
        shutil.rmtree(g, ignore_errors=True)


def otomatik_danis(b, danisma_md):
    """Ekip takılınca (denetçi doğrulayamadı) danışma dosyasını sırayla Gemini / Claude'a verir; talimat döner (ya da None)."""
    for s in ayarlar().get("otomatik") or []:
        if not hazir_mi(s):
            continue
        r = sor(b, s, "Bir yapay zekâ ekibi aşağıdaki işte takıldı. Ne yapması gerektiğini ADIM ADIM, uygulanabilir bir talimat olarak yaz "
                      "(komut / dosya adlarıyla). Yalnız talimatı yaz.\n\n" + danisma_md[:60000])
        if r.startswith(CEVAP[s] + ":"):
            return s, r.split("\n", 1)[1].strip()
    return None

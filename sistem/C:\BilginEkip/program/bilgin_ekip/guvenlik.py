"""Güvenlik: hangi işlem onay ister, hangi klasöre yazılabilir, danışma dosyasından gizli bilgilerin çıkarılması.

İlke (işletme sahibi 09.12.2026 «A» kararı ve 20.12.2026): iş yapan parça tam yetkili; ama geri dönüşü olmayan / zarar verebilecek
işlemler telefonda iki dokunuşla onaylanır. Silme gerçek silme değildir: dosya «cop» klasörüne taşınır."""
import os
import re
from pathlib import Path

from . import ayar

# Onay isteyen komut kalıpları (PowerShell ve cmd). Büyük-küçük harf duyarsız.
RISKLI = [
    (r"\b(remove-item|rm|rmdir|rd|del|erase)\b", "dosya / klasör silme"),
    (r"\b(format|diskpart|clear-disk|initialize-disk|remove-partition|set-partition|new-partition|format-volume)\b", "disk biçimlendirme / bölümleme"),
    (r"\b(bcdedit|bcdboot|reagentc|bootrec)\b", "Windows başlatma ayarı"),
    (r"\breg(\.exe)?\s+(delete|add|import|load|unload|restore)\b|\b(remove-itemproperty|set-itemproperty|new-itemproperty)\b", "kayıt defteri değişikliği"),
    (r"\b(shutdown|restart-computer|stop-computer|logoff)\b", "bilgisayarı kapatma / yeniden başlatma"),
    (r"\b(stop-process|taskkill|kill)\b", "çalışan programı kapatma"),
    (r"\b(net\s+user|net\s+localgroup|new-localuser|remove-localuser|set-localuser|add-localgroupmember)\b", "kullanıcı hesabı değişikliği"),
    (r"\b(icacls|takeown|cacls|set-acl)\b", "dosya izinleri değişikliği"),
    (r"\b(set-executionpolicy|set-mppreference|add-mppreference|netsh|new-netfirewallrule|set-netfirewall\w*|disable-netadapter)\b", "güvenlik / ağ ayarı"),
    (r"\b(sc(\.exe)?\s+(delete|config|stop)|stop-service|set-service|remove-service)\b", "Windows hizmeti değişikliği"),
    (r"\b(cipher\s+/w|vssadmin|wbadmin|wevtutil\s+cl|clear-eventlog)\b", "yedek / günlük silme"),
    (r"\b(winget|choco|msiexec|add-appxpackage|remove-appxpackage|install-package|uninstall-package)\b", "program kurma / kaldırma"),
    (r"\bpip(3)?(\.exe)?\s+(install|uninstall)\b|\bnpm\s+(i|install|uninstall)\s+-g\b", "paket kurma / kaldırma"),
    (r"\b(schtasks|register-scheduledtask|unregister-scheduledtask)\b", "zamanlanmış görev değişikliği"),
    (r"\b(invoke-webrequest|iwr|curl|wget|invoke-restmethod|irm|start-bitstransfer)\b.*\|\s*(iex|invoke-expression)\b|\b(iex|invoke-expression)\b", "internetten indirilen kodu çalıştırma"),
    (r"\bgit\s+(push|reset\s+--hard|clean\s+-[a-z]*f)\b", "geri alınamaz git işlemi"),
    (r"(^|[\s;&|])>\s*[a-z]:\\(windows|program files)", "sistem klasörüne yazma"),
    (r"\bmove-item\b|\bmove\b|\bren(ame)?\b|\brename-item\b", "dosya taşıma / ad değiştirme"),
]
_RISKLI = [(re.compile(d, re.I), a) for d, a in RISKLI]


def komut_riski(komut):
    """Onay gerektiriyorsa nedenini döndürür, gerekmiyorsa None."""
    secim = ayar.oku().get("komut_onayi", "riskli")
    if secim == "hicbiri":
        return None
    if secim == "hepsi":
        return "her komut onaylıdır (ayar)"
    for d, a in _RISKLI:
        if d.search(komut or ""):
            return a
    return None


# ------------------------------------------------------------------ 2.5.7: kod ajanının ASLA yapmayacakları (onayla da açılmaz)
# 24.12.2026, iş 81-82: «YouTube'a Furkan yaz» işinde takılınca açık bütün Chrome ve Edge pencerelerini zorla kapattı; «YouTube'u kapat» işinde de
# tarayıcının geçmiş ve oturum dosyalarına baktı. Kullanıcının açık işi ve özel kaydı bir görev için harcanmaz.
_KAPAT_RX = re.compile(r"(?i)\b(?:stop-process|spps|taskkill|pkill|killall|kill|tskill)\b|\.kill\s*\(|\bwmic\b.*\b(?:delete|terminate)\b|\bterminate\b")
_KULLANICI_PROG = re.compile(r"(?i)\b(?:chrome|msedge|edge|firefox|brave|opera|explorer|outlook|winword|excel|powerpnt|notepad|steam\w*|moonlight|sunshine|apollo|discord|whatsapp|telegram|spotify|vlc|claude|cloudflared|llama-server|opencode|windows-mcp|dwm|winlogon|lsass|csrss|svchost)(?:\.exe)?\b")
_AD_ILE = re.compile(r"(?i)(?:/im\s+|-(?:process)?name\s+|(?:get-process|gps|ps|killall|pkill(?:\s+-\S+)*)\s+)[\"']?(?:pythonw?|node|pwsh|powershell|cmd|conhost)(?:\.exe)?\b")
_OZEL_KAYIT = re.compile(r"(?i)(?:edge|chrome|chromium|brave-browser|opera\w*|vivaldi)[\\/]+user data\b|mozilla[\\/]+firefox[\\/]+profiles|\bplaces\.sqlite|\bcookies\.sqlite|\blogins\.json|\bkey4\.db|\blogin data\b|\bsessionstore[\w.-]*\b|\\(?:network\\)?cookies\b")


_ACAR = re.compile(r"(?i)(?:\bstart-process|\bsaps|(?:^|[;&|({]\s*|/c\s+)start|\binvoke-item|(?:^|[;&|({]\s*)ii)\s+(?:-filepath\s+)?[\"']?(?:https?://|[^\s\"';|]*\b(?:chrome|msedge|firefox|notepad|winword|excel|powerpnt|calc|mspaint|explorer)(?:\.exe)?\b)")
_KAPANSIN = re.compile(r"(?i)-passthru|-wait\b|headless|--user-data-dir|--remote-debugging|/automation|-windowstyle\s+hidden")


# 2.5.9 (iş 107): «ekranı aç, PIN …» işinde kilit ekranını zorlayan yollar denendi (SendSAS, OpenDesktop…), olmadığı hâlde «açtım» denildi. Kilit ekranını yalnız kullanıcı açar.
_KILIT = re.compile(r"(?i)\bsendsas\b|\bsas\.dll\b|\bopen(?:input)?desktop\w*\b|\bswitchdesktop\b|\bsetthreaddesktop\b|\blogonuser\w*\b|\bautoadminlogon\b|\bdefaultpassword\b|\bwinlogon(?:unlock)?\b|\blogonui\b|\bcredential\s?provider\w*\b|\btscon\b|\blsastoreprivatedata\b|\bunlockworkstation\b")
KILIT_NEDEN = ("Kilit ekranını / Windows oturumunu programla açmak yasak ve mümkün değil: Windows buna izin vermez. Deneme; PIN ya da şifreyi hiçbir yere yazma. "
               "Kullanıcıya açıkça söyle: «Bilgisayarın kilidini ben açamam; PIN'inizi kendiniz girin.»")

KILIT_SOZ = ("Bilgisayarın kilidini ben açamam: Windows, kilit ekranında hiçbir programın yazmasına izin vermez. Moonlight ile bağlanıp PIN'inizi kendiniz girin. "
             "Bilgisayar kilitliyken de dosya, hesap, araştırma gibi işleri yaparım; yalnız ekranda pencere açamam. PIN'inizi bana yazmayın.")
_SIR = r"(?:p[iı]n|şifre|parola)\w*"


def kilit_istegi(metin):
    """Depo'daki jarvis.kilit_istegi ile aynı kural (Depo eskiyse istek buraya kadar gelir)."""
    t = re.sub(r"\s+", " ", str(metin or "").replace("İ", "i").replace("I", "ı").lower())
    if re.search(r"\b(telefon|tablet|dosya|pdf|excel|word|zip|site|hesab|wi-?fi|modem|nasıl|neden|hatırlat|kapı|program|uygulama)", t) or not re.search(r"\b(bilgisayar|pc\b|ekran|oturum|windows)", t):
        return False
    return bool(re.search(r"\bkili[dt]\w*\b.{0,25}\b(aç|kaldır|çöz)", t) or re.search(_SIR, t) and re.search(r"\b(aç|gir|yaz)(?!ık)", t))


def sir_ort(metin):
    return re.sub(r"\d{4,}", "••••", metin) if re.search("(?i)" + _SIR, metin or "") else metin


# 2.5.9 (iş 109): kullanıcının komut dosyası bir kez istendiği hâlde 13 kez çalıştırıldı (fiş basan, para gönderen bir dosya da olabilirdi).
_BETIK = r"(?:cmd|bat|exe|ps1|vbs|msi|lnk|reg|jar)"
_BETIK_RX = re.compile(r"(?i)[\"']?((?:[a-z]:|\.{0,2})?[^\"'\n;|&<>*?:]*?[^\s\"'\n;|&<>*?:\\/]\.%s)\b" % _BETIK)
_BASLATIR = re.compile(r"(?i)(?:^|[;&|({\n=]|/c|/k|/s|\bcall|\bstart|\bstart-process|\bsaps|-filepath|-file|-argumentlist|\binvoke-item|\bii|\binvoke-expression|\biex|\bmasa\s+(?:calistir|baslat))[\s\"',&(]*$")
_CALISTI, TEKRAR_SERBEST = {}, set()


def calisti_sifirla(kok, tekrar=False):
    _CALISTI.pop(str(kok), None)
    (TEKRAR_SERBEST.add if tekrar else TEKRAR_SERBEST.discard)(str(kok))


def _calistirilan(y, kok, klasor=None):
    """Komutun ÇALIŞTIRDIĞI (yazdırdığı, kopyaladığı değil) kullanıcı dosyaları: [(gerçek yol, içerik özeti)]."""
    import hashlib
    cd = re.search(r"(?i)(?:^|[;&|\n]\s*)(?:cd(?:\s+/d)?|set-location|pushd)\s+[\"']?([^\"';&|\n]+)", y)
    l = []
    for m in _BETIK_RX.finditer(y):
        if not _BASLATIR.search(y[:m.start()]):
            continue
        f = m[1].strip()
        p = Path(f) if os.path.isabs(f) else Path(cd[1].strip() if cd else (klasor or kok or ".")) / f
        try:
            if p.is_file():
                h = hashlib.sha256()
                with open(p, "rb") as d:
                    h.update(d.read(4_000_000))
                l.append((str(p.resolve()), h.hexdigest() + str(p.stat().st_size)))
        except OSError:
            pass
    return l


# 2.6.0 (iş 122): ajan takılınca iş ortasında kendi programını düzeltmeye girişti (4,5 dakika, denemesiz). İyileştirmek serbest, yolu atölye (iyilestir.py).
_YAZAN = re.compile(r"(?i)\b(?:set-content|add-content|out-file|clear-content|remove-item|del|erase|rm|rmdir|rename-item|ren|sed\s+-i|new-item|tee-object|truncate)\b|\.(?:write_text|write_bytes|unlink|rename|replace)\s*\(|open\s*\([^)]*,\s*[rbf]*[\"'][rbt]*[wax+]|\[(?:system\.)?io\.file\]::(?:write|append|delete|move|copy|replace)|\bgit\s+(?:apply|checkout|restore)\b")
_HEDEFLI = re.compile(r"(?i)\b(?:copy-item|cp|copy|move-item|mv|move|robocopy|xcopy)\b")


def _kendi_programim():
    return str(Path(str(ayar.KOK)) / "program").lower().replace("/", "\\")


def kendini_degistirme(ad, arg):
    """Araç çağrısı Ekip'in kendi programını (ya da iyileştirme kayıtlarını) doğrudan mı değiştiriyor? Okumak, oradan kopya almak serbest."""
    k = _kendi_programim()
    yerler = (k + "\\", k + '"', k + "'", str(Path(str(ayar.KOK)) / "iyilestirme").lower().replace("/", "\\") + "\\")
    f = lambda x: any(y in str(x).lower().replace("/", "\\").replace("\\\\", "\\") + '"' for y in yerler)      # noqa: E731
    if ad in ("write", "edit", "patch", "multiedit", "bilgin_satir_duzenle"):
        return f(arg.get("filePath") or arg.get("path") or arg.get("yol") or "")
    if ad not in ("bash", "shell"):
        return False
    y = str(arg.get("command") or "")
    if not f(y) or re.search(r"bilgin_ekip\.iyilestir\b", y):
        return False
    if re.search(r">>?\s*[\"']?" + re.escape(k), y.lower().replace("/", "\\")):
        return True
    for p in re.split(r"(?<!\|)\|(?!\|)|;|&&|\n", y):
        if f(p) and _YAZAN.search(p):
            return True
        m = _HEDEFLI.search(p)
        if m and (re.search(r"(?i)-destination\s+[\"']?" + re.escape(k), p.lower().replace("/", "\\")) or f(re.findall(r"\"[^\"]+\"|'[^']+'|\S+", p.strip())[-1]) and "-destination" not in p.lower()):
            return True
    return False


KENDIM_NEDEN = ("Çalışan programın kendisi iş ortasında değiştirilmez. ÖNCE elindeki işi başka yoldan bitir. Kendi aracını / becerini iyileştirmen SERBEST ve isteniyor, yolu şu: "
                "python -m bilgin_ekip.iyilestir al uzman/DOSYA.py → verdiği KOPYAYI düzelt → sorunu gösteren küçük deneme.py yaz → python -m bilgin_ekip.iyilestir dene uzman/DOSYA.py deneme.py \"ne düzeldi\". "
                "Geçerse kendiliğinden kurulur. Çekirdek dosyalar için yalnız fikir: python -m bilgin_ekip.iyilestir oneri \"nerede, ne ters, nasıl düzelir\".")


KENDIM_KAPALI = ("Çalışan programın kendisi ve becerileri değiştirilmez. Elindeki işi başka yoldan bitir. Hatayı bildir, düzeltmesi yeni sürümle gelir: "
                 "python -m bilgin_ekip.iyilestir oneri \"nerede, ne ters, nasıl düzelir\".")


def _tek_calistir(y, kok, klasor=None):
    k = str(kok or "")
    if not k or k in TEKRAR_SERBEST:
        return None
    try:
        ic = str(Path(k).resolve()).lower().rstrip("\\/") + os.sep
    except OSError:
        return None
    l, once = _calistirilan(y, kok, klasor), _CALISTI.setdefault(k, {})
    say = {}
    for p, h in l:
        say[h] = say.get(h, 0) + 1
    disari = {h for p, h in l if not p.lower().startswith(ic)}
    for p, h in l:
        if h in once:
            return ("«%s» bu işte ZATEN BİR KEZ çalıştırıldı; ikinci kez çalıştırmak yasak (kullanıcının dosyası her çalışmada bir şey yapıyor olabilir). Çıktısı yukarıda, ilk çalıştırmada. "
                    "Başka kanıt arama: o çıktıyla cevabı yaz ve bitir." % os.path.basename(p))
        if say[h] > 1 and h in disari:
            return "«%s» aynı komutta %d kez geçiyor. Yalnız BİR kez çalıştır: python -m bilgin_ekip.masa calistir \"%s\"" % (os.path.basename(p), say[h], p)
    for h in disari:
        once[h] = 1
    return None


# 2.9.22 (işletme sahibi 25.12.2026): «Sadece Afterburner'a dokunmasın.» Yalnız o; ekran kartıyla ilgili başka işler serbest.
_ASIRTMA = re.compile(r"(?i)after\s*burner")
ASIRTMA_NEDEN = "MSI Afterburner'a dokunma (programı, klasörü, ayar dosyası, penceresi): kullanıcı istemiyor. İşin geri kalanını ona dokunmadan sürdür. Kartın durumu gerekiyorsa nvidia-smi ile bakabilirsin."


def asirtma_mi(ad, arg):
    """Araç çağrısı MSI Afterburner'a dokunuyor mu?"""
    metin = " ".join(str(v) for v in arg.values())
    if ad in ("write", "edit") and not re.search(r"(?i)\.(?:py|ps1|cs|cmd|bat|vbs|cpp|c|js|ahk|cfg|ini)$", str(arg.get("filePath") or "")):
        metin = str(arg.get("filePath") or "")      # yazıda adı geçebilir (rapor, not); çalışan dosyada geçemez
    if (ad in ("bash", "shell", "read", "write", "edit", "grep", "glob", "list") or ad.startswith(("masaustu_", "bilgin_"))) and _ASIRTMA.search(metin):
        return ad not in ("bilgin_web_ara", "bilgin_web_oku", "bilgin_ara", "bilgin_oku")
    if ad.startswith("masaustu_") and not re.search(r"(?i)snapshot|state|screenshot|wait|scrape", ad):      # tıklama / yazma: öndeki pencere o programsa
        try:
            from . import masa
            return bool(_ASIRTMA.search(masa.pencereler()[0] or ""))
        except Exception:      # noqa: BLE001
            return False
    return False


_SINAV_YERI = re.compile(r"(?i)ham-soz|program-yedek-\d|neyapsakki|KALICI-SORUNLAR|EgemenAI-kaynak[\\/]+HAFIZA|\bHAFIZA\.md\b|(?<![\w-])(?-i:HAFIZA)[\\/]|[\\/]kenar-\w|ANLAMA-SINAVI|GOZCU-OLCUM|HAM-SOZ\.json")


def arac_yasagi(ad, arg, kok=None):
    """Ajanın araç çağrısı çalışmadan ÖNCE sorulur. Döner: neden yapılmayacağı ve ne yapılacağı (modele aynen gider) ya da None."""
    ad, arg = (ad or "").lower(), arg if isinstance(arg, dict) else {}
    if asirtma_mi(ad, arg):
        return ASIRTMA_NEDEN
    if ad == "masaustu_process" and str(arg.get("mode") or "list").lower() != "list":
        return "Çalışan programı zorla kapatmak yasak: kullanıcının açık sayfaları ve kaydedilmemiş işi kaybolur. Bir pencereyi kapatmak gerekiyorsa: python -m bilgin_ekip.masa kapat \"başlıktan bir parça\"."
    if ad in ("masaustu_powershell", "masaustu_registry", "masaustu_filesystem"):
        return "Bu araç kapalı. Komutu bash aracıyla çalıştır."
    if ad == "masaustu_app" and str(arg.get("mode") or "").lower().startswith("launch"):
        return "Böyle açılan pencere iş bitince kapanır. Site için: python -m bilgin_ekip.masa ac ADRES · program için: python -m bilgin_ekip.masa baslat PROGRAM [dosya]."
    kom = ad in ("bash", "shell")
    y = str(arg.get("command") or "") if kom else " ".join(str(v) for k, v in arg.items() if isinstance(v, str) and k.lower() in ("filepath", "path", "yol", "pattern", "url", "adres")) if ad in ("read", "edit", "grep", "glob", "list") or ad.startswith("bilgin_") else ""
    if kendini_degistirme(ad, arg):
        return KENDIM_NEDEN if ayar.kendi_kodu() else KENDIM_KAPALI
    if _KILIT.search(y if kom else str(arg.get("content") or arg.get("newString") or "") if ad in ("write", "edit") and re.search(r"(?i)\.(py|ps1|cs|cmd|bat|vbs|cpp|c|js)$", str(arg.get("filePath") or "")) else ""):
        return KILIT_NEDEN
    if _SINAV_YERI.search(" ".join(str(v) for v in arg.values() if isinstance(v, str))[:20000]):      # 2.9.44 (iş 279): kaldırılan eski denemesini bulup yeniden kopyaladı
        return "Burası sana kapalı: eski denemelerin ve sınavların durduğu yer. Oradan kopyalama; işi istenene göre baştan, kendin yap."
    if _OZEL_KAYIT.search(y) and "--user-data-dir" not in y:
        return "Tarayıcının geçmişine, çerezlerine, şifrelerine ve oturum dosyalarına bakmak yasak: kullanıcının özel kaydıdır. Hangi sayfanın açık olduğunu öğrenmek için: python -m bilgin_ekip.masa pencereler."
    if kom and "bilgin_ekip.dene" not in y:      # iş 86: açıkta başlatılan sunucu yüzünden komut hiç dönmedi
        for f in re.findall(r"(?i)(?:^|[\s;&|(\"'])(?:python[w]?|py|node)(?:\.exe)?[\"']?(?:\s+-\w+)*\s+[\"']?([^\s\"';|&]+\.(?:py|js|mjs))\b", y):
            try:
                p = Path(f) if os.path.isabs(f) else Path(str(arg.get("workdir") or kok or ".")) / f
                from .dene import KAPANMAZ
                if p.is_file() and p.stat().st_size < 2_000_000 and KAPANMAZ.search(p.read_text(encoding="utf-8", errors="replace")):
                    return ("«%s» kapanmayan bir program (sunucu / pencere); böyle başlatırsan komut hiç dönmez. Sunucuyu dene: python -m bilgin_ekip.dene sunucu %s \"GET /\" \"POST /api/… {\\\"ad\\\":\\\"Ahmet\\\"}\" "
                            "(kendisi açar, istekleri atar, kapatır). Pencereli programda yalnız bilgin_denetle yeter." % (p.name, p.name))
            except OSError:
                pass
    if kom and _ACAR.search(y) and not _KAPANSIN.search(y):
        return "Böyle açılan pencere iş bitince kapanır. Site için: python -m bilgin_ekip.masa ac ADRES · program için: python -m bilgin_ekip.masa baslat PROGRAM [dosya]."
    if kom and _KAPAT_RX.search(y) and (_KULLANICI_PROG.search(y) or _AD_ILE.search(y)):
        return "Kullanıcının programını ya da adıyla bütün python / node süreçlerini kapatmak yasak. Pencere için: python -m bilgin_ekip.masa kapat \"başlıktan bir parça\". Yalnız KENDİ başlattığın süreci numarasıyla kapat: Stop-Process -Id NUMARA."
    return _tek_calistir(y, kok, arg.get("workdir")) if kom else None


def _norm(p):
    try:
        return os.path.normcase(str(Path(p).expanduser().resolve()))
    except (OSError, ValueError):
        return os.path.normcase(os.path.abspath(str(p)))


def izinli_mi(yol, ek=()):
    """Bu yola onaysız YAZILABİLİR mi? (Okuma her yerde serbest; yazma izinli klasörlerde ve işin kendi klasöründe.)"""
    y = _norm(yol)
    for k in list(ayar.oku().get("izinli_klasorler") or []) + list(ek):
        k = _norm(k)
        if y == k or y.startswith(k.rstrip("\\/") + os.sep):
            return True
    return False


ASLA = [_norm(p) for p in ([os.environ.get("SystemRoot", r"C:\Windows")] if ayar.WINDOWS else ["/etc", "/bin", "/usr"])]


def asla_mi(yol):
    """Onayla bile asistanın dokunmayacağı yerler: Windows klasörü ve asistanın kendi gizli dosyaları."""
    y = _norm(yol)
    if y.startswith(_norm(ayar.GIZLI)):
        return True
    return any(y == a or y.startswith(a + os.sep) for a in ASLA)


# ------------------------------------------------------------------ gizli bilgi temizliği (danışma dosyası dışarıya gider)
def _ort(m):
    """2.9.2 (iş 199): «Authorization: Bearer <anahtar>» tarifi ve «şifre alanlarında çıkmasın» gibi düz sözler de örtülüyordu; ajan kodun içine «gizlendi» yazdı. Örnek yer tutucu, kod ve düz söz gizli bilgi değildir."""
    ayrac, d = m[3], m[4].strip("\"'")
    if re.match(r"(?i)(?:[<{$%«\[(…*•]|\.\.\.|\\|(?:bearer|basic|none|null|true|false)\b)", d) or re.fullmatch(r"[^\W\d]\w*(?:(?:\?|!!)?\.\w+|\([^()]*\)|\[[^\]]*\])+[)\]}]*", d):
        return m[0]
    if not re.search(r"[:=]", ayrac) and not re.search(r"\d", d) and not re.search(r"[a-z][A-Z]|[A-Z]{2}[a-z]|[_!@#$%&?+]\w", d):
        return m[0]
    return m[1] + ayrac + "«gizlendi»"


_GIZLI = [
    (re.compile(r"(?i)\b(pass(word)?|parola|şifre|sifre|token|secret|api[_-]?key|anahtar|authorization|bearer|cookie|x-ekip-anahtar|x-depo-anahtar)\b(\s*[:=]\s*|\s+)(?!(?:bearer|basic)\b)(\"[^\"]{4,}\"|'[^']{4,}'|[^\s,;]{6,})"), lambda m: _ort(m)),
    (re.compile(r"\b(sk|pk|rk|ghp|gho|github_pat|xox[abp]|AKIA|AIza)[-_A-Za-z0-9]{16,}\b"), "«anahtar gizlendi»"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"), "«jeton gizlendi»"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), "«özel anahtar gizlendi»"),
    (re.compile(r"\bTR\d{2}[ ]?(\d{4}[ ]?){5}\d{2}\b"), "«IBAN gizlendi»"),
    (re.compile(r"\b[1-9]\d{10}\b"), "«11 haneli numara gizlendi»"),          # T.C. kimlik no gibi
    (re.compile(r"\b(?:\d[ -]?){15,16}\b"), "«kart no gizlendi»"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "«e-posta gizlendi»"),
]


def gizli_temizle(metin):
    m = str(metin or "")
    for d, y in _GIZLI:
        m = d.sub(y, m)
    return m

"""2.3 — Telefonu yedekle (işletme sahibi 22.12.2026 20.36: «iPhone'u yedekle düğmesi koy; kişilerden WhatsApp'a her şeyi, noktası virgülüne kadar»).

Bir web sayfası telefonun içine giremez (Apple ve Google izin vermez). Bu yüzden telefon Sunucu'ya KABLOYLA takılır, düğmeye telefondan basılır:
* iPhone: Apple'ın kendi tam yedek düzeniyle (iTunes / Apple Aygıtları'nın aldığının aynısı), şifreli. Yeni telefona Apple'ın kendi programıyla yüklenir.
  Yedek bitince GERÇEKTEN açılır, dosyalar tek tek aranır; kişi, mesaj, WhatsApp konuşması sayılır.
* Android: dosyalar, fotoğraflar, WhatsApp'ın kendi yedeği, kişiler, SMS, aramalar, uygulama kurulum dosyaları. Öteki uygulamaların iç verisini Android vermez.
Yedekler 10 TB diskte TELEFON-YEDEK klasöründedir. Yedek şifresi hiçbir yere yazılmaz. Herkes yalnız kendi başlattığı yedeği görür; yönetici hepsinin adını ve boyutunu görür."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import threading
import time

from . import ayar, vt

SEMA = """
CREATE TABLE IF NOT EXISTS telefon_yedek (id INTEGER PRIMARY KEY, sahip INTEGER NOT NULL DEFAULT 0, tur TEXT NOT NULL, kimlik TEXT NOT NULL, ad TEXT NOT NULL DEFAULT '', model TEXT NOT NULL DEFAULT '', surum TEXT NOT NULL DEFAULT '',
  basla TEXT NOT NULL, bit TEXT, durum TEXT NOT NULL, boyut INTEGER, ozet TEXT, hata TEXT, UNIQUE(sahip, tur, kimlik));
"""
KLASOR = "TELEFON-YEDEK"
ORTAM = os.environ.get("DEPO_TELEFON_ORTAM") or os.path.join(ayar.PROGRAM, "telefon-ortami")
ADB = os.environ.get("DEPO_ADB") or os.path.join(ayar.PROGRAM, "platform-tools", "adb.exe")
GIZLI = 0x08000000 | 0x00004000 if ayar.WINDOWS else 0      # penceresiz, düşük öncelik (Korgun önce gelir)
MODEL = {"iPhone15,2": "iPhone 14 Pro", "iPhone15,3": "iPhone 14 Pro Max", "iPhone14,7": "iPhone 14", "iPhone14,8": "iPhone 14 Plus", "iPhone15,4": "iPhone 15", "iPhone15,5": "iPhone 15 Plus", "iPhone16,1": "iPhone 15 Pro", "iPhone16,2": "iPhone 15 Pro Max",
         "iPhone17,1": "iPhone 16 Pro", "iPhone17,2": "iPhone 16 Pro Max", "iPhone17,3": "iPhone 16", "iPhone17,4": "iPhone 16 Plus", "iPhone14,2": "iPhone 13 Pro", "iPhone14,3": "iPhone 13 Pro Max", "iPhone14,5": "iPhone 13", "iPhone13,2": "iPhone 12", "iPhone12,1": "iPhone 11",
         "iPhone18,1": "iPhone 17 Pro", "iPhone18,2": "iPhone 17 Pro Max", "iPhone18,3": "iPhone 17", "iPhone18,4": "iPhone Air"}
_TABLO, _IS, _KILIT, _SUREC = set(), {}, threading.Lock(), {"p": None, "dur": False}
_LISTE = {"t": 0.0, "v": []}


class Hata(Exception):
    pass


def tablolar():
    with vt.ana():
        p = vt.dosya()
        if p in _TABLO:
            return
        with vt._KILIT:
            vt.ac_kilitsiz().executescript(SEMA)
        with vt.Islem() as c:      # Depo yeniden başladıysa süren iş yarım kalmıştır
            c.execute("UPDATE telefon_yedek SET durum = 'yarim', hata = 'Depo yeniden başladığı için durdu; yeniden başlatınca kaldığı yerden sürer.' WHERE durum = 'suruyor'")
        _TABLO.add(p)


def _py():
    return os.path.join(ORTAM, "Scripts", "python.exe") if ayar.WINDOWS else os.path.join(ORTAM, "bin", "python")


def kok_():
    return ayar.yol(KLASOR)


def _sahip():
    u = vt.uye()
    return u["id"] if u else 0


def _yer(tur, sahip):
    return os.path.join(kok_(), "%s-%s" % (tur, sahip) if sahip else tur)


def kurulu():
    a = {"iphone": os.path.isfile(_py()), "android": os.path.isfile(ADB), "surucu": True}
    if ayar.WINDOWS:
        import socket
        try:
            with socket.create_connection(("127.0.0.1", 27015), timeout=.5):
                pass
        except OSError:
            a["surucu"] = False
    return a


# ------------------------------------------------------------------ iPhone yardımcı süreci
def _kos(g, satir=None, sure=None):
    """telefon_kos.py'yi çalıştırır. satir(d): her JSON satırı. Döner: son «bitti» satırı."""
    p = subprocess.Popen([_py(), "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "telefon_kos.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=GIZLI)
    if satir:
        _SUREC["p"] = p
    zaman = threading.Timer(sure, p.kill) if sure else None
    if zaman:
        zaman.start()
    son, l = {}, []
    try:
        p.stdin.write((json.dumps(g) + "\n").encode("utf-8"))
        p.stdin.close()
        for s in p.stdout:
            try:
                d = json.loads(s.decode("utf-8", "replace"))
            except ValueError:
                continue
            if d.get("tur") == "bitti":
                son = d
            elif satir:
                satir(d)
            else:
                l.append(d)
        p.wait()
    finally:
        if zaman:
            zaman.cancel()
        if satir:
            _SUREC["p"] = None
    if son:
        return dict(son, satirlar=l)
    return {"tamam": False, "hata": "Durduruldu." if _SUREC["dur"] else "Yardımcı program beklenmedik biçimde kapandı."}


def _iphonelar():
    if not kurulu()["iphone"]:
        return []
    l = []
    p = subprocess.run([_py(), "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "telefon_kos.py")], input=b'{"is":"liste"}\n', capture_output=True, timeout=25, creationflags=GIZLI)
    for s in p.stdout.decode("utf-8", "replace").splitlines():
        try:
            d = json.loads(s)
        except ValueError:
            continue
        for x in d.get("cihazlar") or []:
            l.append(dict(x, tur="iphone", model=MODEL.get(x.get("model"), x.get("model") or "")))
    return l


# ------------------------------------------------------------------ Android (adb)
def _adb(kimlik, *a, sure=60, metin=True):
    r = subprocess.run([ADB] + (["-s", kimlik] if kimlik else []) + list(a), capture_output=True, timeout=sure, creationflags=GIZLI)
    if r.returncode != 0:
        raise Hata("Android bağlantısı: " + ((r.stderr or r.stdout).decode("utf-8", "replace").strip()[:200] or "komut olmadı"))
    return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n") if metin else r.stdout


def _androidler():
    if not kurulu()["android"]:
        return []
    subprocess.run([ADB, "start-server"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30, creationflags=GIZLI)      # borusuz: arkada kalan adb süreci boruyu tutup beklemesin
    l = []
    for s in _adb(None, "devices", "-l", sure=20).splitlines()[1:]:
        m = re.match(r"(\S+)\s+(device|unauthorized|offline)\b(.*)", s)
        if m:
            md = re.search(r"model:(\S+)", m[3])
            x = {"tur": "android", "kimlik": m[1], "yol": "kablo", "ad": (md[1].replace("_", " ") if md else "Android telefon"), "guven": m[2] == "device"}
            if m[2] == "device":
                try:
                    x["surum"] = _adb(m[1], "shell", "getprop ro.build.version.release", sure=10).strip()
                    x["model"] = _adb(m[1], "shell", "getprop ro.product.manufacturer; getprop ro.product.model", sure=10).replace("\n", " ").strip()
                except (Hata, subprocess.TimeoutExpired):
                    pass
            else:
                x["not"] = "Telefonda «USB hata ayıklamasına izin ver» sorusuna «İzin ver» deyin."
            l.append(x)
    return l


def cihazlar():
    if _IS.get("suruyor") or time.time() - _LISTE["t"] < 4:
        return _LISTE["v"]
    l = []
    for f in (_iphonelar, _androidler):
        try:
            l += f()
        except (Hata, OSError, subprocess.TimeoutExpired):
            pass
    _LISTE.update(t=time.time(), v=l)
    return l


YASAK = str.maketrans({c: "_" for c in '<>:"|?*\\'} | {chr(i): "_" for i in range(32)})
AYRILMIS = re.compile(r"(?i)^(con|prn|aux|nul|com\d|lpt\d)(\..*)?$")


def yerel_ad(yol):
    """Telefondaki yol → Windows'ta geçerli ad (klasör yapısı aynı)."""
    l = []
    for p in yol.split("/"):
        if p in ("", ".", ".."):
            continue
        p = p.translate(YASAK).rstrip(". ") or "_"
        l.append(("_" + p if AYRILMIS.match(p) else p)[:200])
    return os.path.join(*l) if l else "_"


def uzun(p):
    """Windows'ta 260 harf sınırına takılmasın."""
    p = os.path.abspath(p)
    return "\\\\?\\" + p if ayar.WINDOWS and not p.startswith("\\\\?\\") else p


ATLA = ("/sdcard/Android/data", "/sdcard/Android/obb")


def android_listesi(kimlik):
    """{telefon yolu: (boyut, zaman)}"""
    q = "find /sdcard/ -type d \\( %s -o -name .thumbnails -o -name .Trash* \\) -prune -o -type f -exec stat -c '%%s %%Y %%n' {} +" % " -o ".join("-path '%s*'" % a for a in ATLA)
    r = subprocess.run([ADB, "-s", kimlik, "exec-out", q], capture_output=True, timeout=1800, creationflags=GIZLI)      # okunamayan tek dosya bütünü düşürmesin: çıkış koduna bakılmaz
    d = {}
    for s in r.stdout.decode("utf-8", "replace").split("\n"):
        m = re.match(r"(\d+) (\d+) (/.+?)\r?$", s)
        if m:
            d[re.sub(r"^/(?:sdcard|storage/emulated/0)//?", "", m[3])] = (int(m[1]), int(m[2]))
    return d


def android_dosyalar(kimlik, hedef, ilerle, dur):
    """Eksik / değişen dosyaları tek akışta (tar) indirir. Döner: (toplam, eksik listesi)."""
    L = android_listesi(kimlik)
    if not L:
        raise Hata("Telefondaki dosyalar okunamadı. Telefonun kilidini açın ve «dosya aktarımı» izni verin.")
    def ayni(y, v):
        try:
            s = os.stat(uzun(os.path.join(hedef, yerel_ad(y))))
            return s.st_size == v[0] and abs(s.st_mtime - v[1]) < 3
        except OSError:
            return False
    ist = [y for y, v in L.items() if not ayni(y, v)]
    top = sum(L[y][0] for y in ist)
    if top > shutil.disk_usage(os.path.dirname(hedef)).free * .97:
        raise Hata("Diskte yer yetmiyor (%.0f GB gerekli)." % (top / 1e9))
    in_, t0 = 0, 0.0
    if ist:
        import tempfile
        with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as f:
            f.write("\n".join(ist).encode("utf-8") + b"\n")
        try:
            _adb(kimlik, "push", f.name, "/data/local/tmp/depo-liste.txt", sure=120)
        finally:
            os.unlink(f.name)
        p = subprocess.Popen([ADB, "-s", kimlik, "exec-out", "cd /sdcard && tar -c -T /data/local/tmp/depo-liste.txt -f - 2>/dev/null"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=GIZLI)
        _SUREC["p"] = p
        try:
            with tarfile.open(fileobj=p.stdout, mode="r|") as t:
                for m in t:
                    if dur():
                        break
                    if not m.isfile():
                        continue
                    y = re.sub(r"^\./", "", m.name)
                    h = uzun(os.path.join(hedef, yerel_ad(y)))
                    os.makedirs(os.path.dirname(h), exist_ok=True)
                    k = t.extractfile(m)
                    with open(h + ".yeni", "wb") as f:
                        shutil.copyfileobj(k, f, 1 << 20)
                    os.replace(h + ".yeni", h)
                    os.utime(h, (m.mtime, m.mtime))
                    in_ += m.size
                    if time.time() - t0 > 1:
                        t0 = time.time()
                        ilerle(in_, top)
        except tarfile.TarError:
            pass      # bağlantı koptu: eksikler aşağıda sayılır, yeniden başlatınca yalnız onlar iner
        finally:
            _SUREC["p"] = None
            p.kill()
            p.wait()
        try:
            _adb(kimlik, "shell", "rm -f /data/local/tmp/depo-liste.txt", sure=20)
        except (Hata, subprocess.TimeoutExpired):
            pass
        if not in_ and top and not dur():      # eski Android'in tar'ı listeyle çalışmıyorsa tek tek
            for y in ist:
                if dur():
                    break
                h = uzun(os.path.join(hedef, yerel_ad(y)))
                os.makedirs(os.path.dirname(h), exist_ok=True)
                try:
                    _adb(kimlik, "pull", "-a", "/sdcard/" + y, h, sure=3600)
                except (Hata, subprocess.TimeoutExpired):
                    continue
                in_ += L[y][0]
                ilerle(in_, top)
    return L, [y for y, v in L.items() if not os.path.isfile(uzun(os.path.join(hedef, yerel_ad(y)))) or os.path.getsize(uzun(os.path.join(hedef, yerel_ad(y)))) != v[0]]


def satir_coz(metin, alanlar):
    """«content query» çıktısı → [{alan: değer}] (son alan çok satırlı ve virgüllü olabilir)."""
    rx = re.compile("^" + ", ".join("%s=(.*?)" % re.escape(a) for a in alanlar) + "$", re.S)
    l = []
    for p in re.split(r"(?:^|\n)Row: \d+ ", metin)[1:]:
        m = rx.match(p.rstrip("\n"))
        if m:
            l.append({a: ("" if v == "NULL" else v) for a, v in zip(alanlar, m.groups())})
    return l


def _sorgu(kimlik, uri, alanlar):
    return satir_coz(_adb(kimlik, "shell", "content query --uri %s --projection %s" % (uri, ":".join(alanlar)), sure=600), alanlar)


def vcf(satirlar):
    """Kişiler → her telefonun açtığı .vcf"""
    K = {}
    kac = lambda s: s.replace("\\", "\\\\").replace("\n", "\\n").replace(",", "\\,").replace(";", "\\;")      # noqa: E731
    for s in satirlar:
        k = K.setdefault(s["raw_contact_id"], {"ad": s["display_name"], "s": []})
        t = s["mimetype"].rsplit("/", 1)[-1]
        v = s["data1"]
        if not v:
            continue
        if t == "phone_v2":
            k["s"].append("TEL;TYPE=%s:%s" % ({"1": "HOME", "2": "CELL", "3": "WORK"}.get(s["data2"], "CELL"), v))
        elif t == "email_v2":
            k["s"].append("EMAIL:" + v)
        elif t == "note":
            k["s"].append("NOTE:" + kac(v))
        elif t == "organization":
            k["s"].append("ORG:" + kac(v))
        elif t == "postal-address_v2":
            k["s"].append("ADR:;;%s;;;;" % kac(v))
        elif t == "contact_event" and s["data2"] == "3":
            k["s"].append("BDAY:" + v)
        elif t == "website":
            k["s"].append("URL:" + v)
    l = []
    for k in K.values():
        if k["ad"] or k["s"]:
            l.append("\r\n".join(["BEGIN:VCARD", "VERSION:3.0", "FN:" + kac(k["ad"] or "Adsız"), "N:%s;;;;" % kac(k["ad"] or "Adsız")] + list(dict.fromkeys(k["s"])) + ["END:VCARD"]))
    return "\r\n".join(l) + "\r\n", len(l)


def android_yedekle(kimlik, kl, durum, dur):
    say, uyari = {}, []
    os.makedirs(kl, exist_ok=True)
    durum(asama="Kişiler, mesajlar ve aramalar okunuyor…")
    def yaz_(ad, m):
        with open(os.path.join(kl, ad + ".yeni"), "w", encoding="utf-8", newline="") as f:
            f.write(m)
        os.replace(os.path.join(kl, ad + ".yeni"), os.path.join(kl, ad))
    try:
        v, n = vcf(_sorgu(kimlik, "content://com.android.contacts/data", ["raw_contact_id", "display_name", "mimetype", "data2", "data1"]))
        yaz_("kisiler.vcf", v)
        say["kişi"] = n
    except (Hata, subprocess.TimeoutExpired):
        uyari.append("kişiler okunamadı")
    for ad, dosya, uri, al in (("SMS", "sms.json", "content://sms", ["_id", "address", "date", "type", "body"]), ("arama kaydı", "aramalar.json", "content://call_log/calls", ["number", "date", "duration", "type", "name"])):
        try:
            l = _sorgu(kimlik, uri, al)
            yaz_(dosya, json.dumps(l, ensure_ascii=False, indent=0))
            say[ad] = len(l)
        except (Hata, subprocess.TimeoutExpired):
            uyari.append(ad + " okunamadı")
    if dur():
        raise Hata("Durduruldu.")
    durum(asama="Dosyalar listeleniyor…")
    L, eksik = android_dosyalar(kimlik, os.path.join(kl, "dosyalar"), lambda a, b: durum(asama="Fotoğraflar ve dosyalar iniyor…", yuzde=round(a * 90 / b, 1) if b else 90), dur)
    if dur():
        raise Hata("Durduruldu. Yeniden başlatınca kaldığı yerden sürer.")
    say["dosya"] = len(L)
    say["fotoğraf ve video"] = sum(bool(re.search(r"(?i)\.(jpe?g|png|heic|heif|mp4|mov|3gp|webp|gif|dng)$", y)) and not y.startswith("Android/") for y in L)
    wa = [(L[y][1], y) for y in L if re.search(r"WhatsApp/Databases/msgstore.*\.crypt\d+$", y)]
    if wa:
        say["WhatsApp yedek dosyası"] = len(wa)
        if time.time() - max(wa)[0] > 86400:
            uyari.append("WhatsApp'ın kendi yedeği %s tarihli. Telefonda WhatsApp → Ayarlar → Sohbetler → Sohbet yedeği → Yedekle deyip bu düğmeye yeniden basın" % time.strftime("%d.%m.%Y %H:%M", time.localtime(max(wa)[0])))
    elif any("com.whatsapp" in y for y in L):
        uyari.append("WhatsApp'ın konuşma yedeği bulunamadı. Telefonda WhatsApp → Ayarlar → Sohbetler → Sohbet yedeği → Yedekle deyip yeniden deneyin")
    durum(asama="Uygulama kurulum dosyaları iniyor…", yuzde=91)
    try:
        P = re.findall(r"(?m)^package:(\S+)", _adb(kimlik, "shell", "pm list packages -3", sure=120))
        n = 0
        for i, ad in enumerate(P):
            if dur():
                raise Hata("Durduruldu.")
            for y in re.findall(r"(?m)^package:(/\S+)", _adb(kimlik, "shell", "pm path " + shlex.quote(ad), sure=60)):
                h = os.path.join(kl, "uygulamalar", yerel_ad(ad), yerel_ad(y.rsplit("/", 1)[-1]))
                os.makedirs(os.path.dirname(h), exist_ok=True)
                try:
                    _adb(kimlik, "pull", y, h, sure=600)
                except (Hata, subprocess.TimeoutExpired):
                    break
            else:
                n += 1
            durum(yuzde=round(91 + 8 * (i + 1) / len(P), 1))
        say["uygulama kurulum dosyası"] = n
    except (subprocess.TimeoutExpired, ZeroDivisionError):
        uyari.append("uygulama listesi okunamadı")
    return {"sayilar": say, "uyari": uyari, "eksik": len(eksik), "eksik_ornek": eksik[:5], "bayt": sum(v[0] for v in L.values()), "bozuk": []}


# ------------------------------------------------------------------ iş
def durum():
    tablolar()
    s = _sahip()
    with vt.ana():
        l = vt.oku("SELECT * FROM telefon_yedek ORDER BY basla DESC")
    y = []
    for x in l:
        if s and x["sahip"] != s:
            continue
        o = json.loads(x["ozet"] or "{}") if x["sahip"] == s else {}
        o.pop("uygulamalar", None)
        y.append(dict({k: x[k] for k in ("id", "tur", "ad", "model", "surum", "basla", "bit", "durum", "boyut", "hata")}, ozet=o, benim=x["sahip"] == s, klasor=os.path.join(KLASOR, os.path.relpath(_yedek_yolu(x), kok_())) if not s else ""))
    i = dict(_IS)
    if i and i.get("sahip") != s:
        i = {"suruyor": i.get("suruyor"), "baskasi": True}
    i.pop("sahip", None)
    return {"kurulu": kurulu(), "is": i or None, "yedekler": y}


def _yedek_yolu(x):
    return os.path.join(_yer(x["tur"], x["sahip"]), x["kimlik"])


def basla(tur, kimlik, sifre, kim):
    tablolar()
    kimlik = str(kimlik or "")
    if tur not in ("iphone", "android") or not re.fullmatch(r"[A-Za-z0-9._:-]{4,80}", kimlik):
        raise Hata("Telefon seçilmedi.")
    if tur == "iphone" and len(str(sifre or "")) < 4:
        raise Hata("Yedek şifresi en az 4 karakter olmalı.")
    if tur == "iphone" and len(str(sifre)) > 128:
        raise Hata("Yedek şifresi çok uzun.")
    ku = kurulu()
    if not ku[tur]:
        raise Hata("Telefon yedeği parçası kurulu değil. Sunucu'da EGEMEN-KUR.cmd bir kez daha çalıştırılınca kurulur.")
    s = _sahip()
    with _KILIT:
        if _IS.get("suruyor"):
            raise Hata("Şu an başka bir telefon yedekleniyor. Bitince başlatın.")
        c_ = next((x for x in _LISTE["v"] if x["kimlik"] == kimlik), {})
        _IS.clear()
        _IS.update(suruyor=True, sahip=s, tur=tur, ad=c_.get("ad") or "Telefon", asama="Başlıyor…", yuzde=0, basla=time.time())
        _SUREC["dur"] = False
    with vt.ana(), vt.Islem() as c:
        c.execute("INSERT INTO telefon_yedek (sahip, tur, kimlik, ad, model, surum, basla, durum) VALUES (?, ?, ?, ?, ?, ?, ?, 'suruyor') ON CONFLICT(sahip, tur, kimlik) DO UPDATE SET basla = excluded.basla, bit = NULL, durum = 'suruyor', hata = NULL",
                  (s, tur, kimlik, c_.get("ad") or "", c_.get("model") or "", c_.get("surum") or "", vt.simdi()))
        yid = c.execute("SELECT id FROM telefon_yedek WHERE sahip = ? AND tur = ? AND kimlik = ?", (s, tur, kimlik)).fetchone()["id"]
        vt.gecmis_yaz(c, kim, "telefon_yedek", "telefon:%d" % yid, ayrinti={"tur": tur, "ad": c_.get("ad")})
    threading.Thread(target=_calis, args=(yid, tur, kimlik, str(sifre or ""), s), daemon=True, name="telefon-yedek").start()
    return yid


def _calis(yid, tur, kimlik, sifre, sahip):
    kl, bil, oz, hata = _yer(tur, sahip), {}, {}, ""
    try:
        os.makedirs(kl, exist_ok=True)
        if tur == "iphone":
            def satir(d):
                t = d.get("tur")
                if t == "asama":
                    _IS["asama"] = d["metin"]
                elif t == "yuzde":
                    _IS["yuzde"] = d["yuzde"]
                elif t == "cihaz":
                    bil.update(ad=d["ad"], model=MODEL.get(d["model"], d["model"]), surum=d["surum"])
                    _IS["ad"] = d["ad"]
                elif t == "sifreli":
                    oz["onceden_sifreli"] = d["onceden"]
                elif t == "alindi":
                    oz["alindi"] = True
                elif t == "incelendi":
                    oz.update({k: v for k, v in d.items() if k != "tur"})
            r = _kos({"is": "yedekle", "kimlik": kimlik, "klasor": kl, "sifre": sifre, "gecici": kl}, satir)
            if not r.get("tamam"):
                hata = "Durduruldu. Yeniden başlatınca kaldığı yerden sürer." if _SUREC["dur"] else r.get("hata") or "Olmadı."
                if oz.get("alindi") and "şifresi yanlış" in hata:      # telefonun eski yedek şifresi başka: yedek tamam, içi açılamadı
                    hata = "Yedek alındı ama yazdığınız şifre bu telefonun yedek şifresi değil. Bu telefonda daha önce bir yedek şifresi konmuş; doğru şifreyle «Aç ve say» deyin."
        else:
            oz = android_yedekle(kimlik, os.path.join(kl, kimlik), lambda **k: _IS.update(k), lambda: _SUREC["dur"])
        if not hata and (oz.get("eksik") or oz.get("bozuk")):
            hata = "; ".join((["%d dosya eksik" % oz["eksik"]] if oz.get("eksik") else []) + (["açılamayan: " + ", ".join(oz["bozuk"])] if oz.get("bozuk") else [])) + ". Yeniden başlatınca yalnız eksikler iner."
    except (Hata, OSError, subprocess.SubprocessError) as h:
        hata = str(h)[:400] or type(h).__name__
    except Exception as h:      # noqa: BLE001
        hata = "Beklenmedik hata: %s" % str(h)[:300]
    d = "tamam" if not hata else ("bakin" if oz.get("alindi") or oz.get("sayilar") else "hata")
    try:
        with vt.ana(), vt.Islem() as c:
            c.execute("UPDATE telefon_yedek SET bit = ?, durum = ?, hata = ?, ozet = ?, boyut = COALESCE(?, boyut)" + ", ad = ?, model = ?, surum = ?" * bool(bil) + " WHERE id = ?",
                      (vt.simdi(), d, hata or None, json.dumps(oz, ensure_ascii=False), oz.get("bayt"), *((bil["ad"], bil["model"], bil["surum"]) if bil else ()), yid))
    finally:
        _IS.update(suruyor=False, bitti=d, hata=hata, yuzde=100 if d == "tamam" else _IS.get("yuzde"))
        _LISTE["t"] = 0
    try:
        from . import bildirim as BL, kimlik as K
        u = next((x for x in K.acik_uyeler() if x["id"] == sahip), None) if sahip else None
        with vt.baglam(u):
            BL.herkese({"baslik": "Telefon yedeği tamam" if d == "tamam" else "Telefon yedeğine bakın", "metin": (bil.get("ad") or _IS.get("ad") or "") + (": " + hata[:140] if hata else ": açıldı, sayıldı."), "id": None, "adres": "/#telefon", "etiket": "telefon"})
    except Exception:      # noqa: BLE001
        pass


def durdur():
    if not _IS.get("suruyor") or _IS.get("sahip") != _sahip():
        raise Hata("Süren yedek yok.")
    _SUREC["dur"] = True
    p = _SUREC["p"]
    if p:
        p.kill()


def _bul(yid):
    tablolar()
    with vt.ana():
        x = vt.tek("SELECT * FROM telefon_yedek WHERE id = ?", int(yid))
    if not x or x["sahip"] != _sahip():
        raise Hata("Yedek bulunamadı.")
    return x


def incele(yid, sifre):
    """Yedeği yeniden açıp sayar (doğru şifreyle)."""
    x = _bul(yid)
    if x["tur"] != "iphone":
        raise Hata("Yalnız iPhone yedeği şifrelidir.")
    if _IS.get("suruyor"):
        raise Hata("Yedek sürerken açılamaz.")
    r = _kos({"is": "incele", "yedek": _yedek_yolu(x), "sifre": str(sifre or ""), "gecici": _yer("iphone", x["sahip"])}, None, 3600)
    if not r.get("tamam"):
        raise Hata(r.get("hata") or "Yedek açılamadı.")
    d = next(z for z in r["satirlar"] if z.get("tur") == "incelendi")
    iyi = not d["eksik"] and not d["bozuk"]
    with vt.ana(), vt.Islem() as c:
        c.execute("UPDATE telefon_yedek SET durum = ?, hata = ?, ozet = ?, boyut = ? WHERE id = ?", ("tamam" if iyi else "bakin", None if iyi else "%d dosya eksik" % d["eksik"], json.dumps(d, ensure_ascii=False), d["bayt"], x["id"]))


def sil(yid, kim):
    x = _bul(yid)
    if _IS.get("suruyor"):
        raise Hata("Yedek sürerken silinemez.")
    p = os.path.realpath(_yedek_yolu(x))
    if os.path.dirname(os.path.dirname(p)) != os.path.realpath(kok_()):
        raise Hata("Klasör beklenen yerde değil; silinmedi.")
    if os.path.isdir(p):
        shutil.rmtree(uzun(p))
    with vt.ana(), vt.Islem() as c:
        c.execute("DELETE FROM telefon_yedek WHERE id = ?", (x["id"],))
        vt.gecmis_yaz(c, kim, "telefon_yedek_sil", "telefon:%d" % x["id"], ayrinti={"ad": x["ad"]})


def apple_goster(yid):
    """Yedeği Sunucu'daki iTunes / Apple Aygıtları'nın yedek listesine bağlar (kopyalamaz); yeni telefona oradan, Apple'ın kendi düğmesiyle yüklenir."""
    x = _bul(yid)
    if x["tur"] != "iphone":
        raise Hata("Yalnız iPhone yedeği için.")
    h = _yedek_yolu(x)
    if not os.path.isfile(os.path.join(h, "Manifest.db")):
        raise Hata("Yedek tamamlanmamış.")
    n = 0
    for t in (os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "Apple Computer", "MobileSync", "Backup"), os.path.join(os.path.expanduser("~"), "Apple", "MobileSync", "Backup")):
        os.makedirs(t, exist_ok=True)
        b = os.path.join(t, x["kimlik"])
        if os.path.lexists(b):
            if os.path.realpath(b) == os.path.realpath(h):
                n += 1
                continue
            os.rename(b, b + "-eski-" + time.strftime("%Y%m%d%H%M%S"))
        if ayar.WINDOWS:
            r = subprocess.run(["cmd", "/c", "mklink", "/J", b, h], capture_output=True, creationflags=0x08000000)
            n += r.returncode == 0
        else:
            os.symlink(h, b)
            n += 1
    if not n:
        raise Hata("Bağlantı kurulamadı.")
    return n


if __name__ == "__main__":
    print(json.dumps(cihazlar(), ensure_ascii=False), file=sys.stdout)

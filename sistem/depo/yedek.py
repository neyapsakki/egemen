"""Yedekler.

1) KORGUN BİREBİR YEDEĞİ  →  <10 TB disk>\\KORGUN-YEDEK\\
   * program\\   : C:\\guncel-firin-app'in birebir kopyası (program, çalıştırıcılar: python313, venv, pgsql; ayarlar; gizli anahtarlar;
                   Korgun'un KENDİ veritabanı yedekleri: yedekler\\pg tam yedek + işlem günlüğü, veri-*.db.gz).
                   Yalnız çalışan veritabanı klasörü (pgveri) kopyalanmaz: çalışırken kopyası tutarsız olur. Yerine Korgun'un kendi
                   tutarlı yedeği (yedekler\\pg) gelir; Korgun yeni bilgisayarda açılınca kümeyi o yedekten KENDİSİ kurar.
   * gecmis\\    : her yedekte en yeni veritabanı yedeğinin (veri-*.db.gz) ayrı kopyası. Saklama: son 2 gün hepsi, 90 gün günlük, sonra aylık.
   * KORGUN-BASLAT.cmd + BENI-OKU.md : tek tıkla başka bilgisayarda açma.
   Varsayılan: günde bir (03:00). Saatleri «Yedekler» sayfasından siz ayarlarsınız. Kopya düşük öncelikle yapılır; Korgun durmaz.
   Her yedekten sonra denetim: dosya sayısı/boyutu kaynağa eşit mi; en yeni veritabanı yedeği açılıyor ve kayıt sayıları okunuyor mu.
   Denetimden geçmeyen yedek «son sağlam yedek» sayılmaz.

2) BİLGİN DEPO'NUN KENDİ VERİTABANI → .sistem\\yedek\\depo-<tarih>.sqlite (her gece; 60 gün)."""
import asyncio
import glob
import gzip
import json
import os
import shutil
import sqlite3
import subprocess
import time

from . import ayar, vt

VARSAYILAN_SAATLER = ["03:00"]
_CALISIYOR = {"tur": None, "basla": None, "asama": "", "yuzde": 0}


def saatler():
    s = vt.ayar_oku("yedek_saatler", VARSAYILAN_SAATLER)
    return sorted({x for x in s if isinstance(x, str) and len(x) == 5 and x[2] == ":"})


def saatleri_yaz(liste, kim):
    temiz = []
    for x in liste:
        x = (x or "").strip()
        try:
            h, m = int(x[:2]), int(x[3:5])
            if 0 <= h < 24 and 0 <= m < 60 and x[2] == ":":
                temiz.append("%02d:%02d" % (h, m))
        except (ValueError, IndexError):
            continue
    if not temiz:
        raise ValueError("En az bir saat seçin.")
    with vt.Islem() as c:
        vt.ayar_yaz(c, "yedek_saatler", sorted(set(temiz))[:12])
        vt.gecmis_yaz(c, kim, "yedek_saatleri", ayrinti=sorted(set(temiz)))


def durum():
    son = vt.oku("SELECT * FROM yedek_kayit WHERE tur <> 'depo_deneme' ORDER BY id DESC LIMIT 30")
    sag = vt.tek("SELECT * FROM yedek_kayit WHERE tur = 'korgun' AND durum = 'tamam' ORDER BY id DESC LIMIT 1")
    dn = vt.tek("SELECT basla, durum, ayrinti FROM yedek_kayit WHERE tur = 'depo_deneme' ORDER BY id DESC LIMIT 1")
    return {"deneme": dict(dn, ayrinti=json.loads(dn["ayrinti"] or "{}")) if dn else None, "saatler": saatler(), "son": son, "son_saglam": sag, "calisiyor": dict(_CALISIYOR) if _CALISIYOR["tur"] else None,
            "korgun_klasor": ayar.KORGUN_KLASOR, "korgun_var": os.path.isdir(ayar.KORGUN_KLASOR)}


def _hedef():
    return os.path.join(ayar.kok(), ayar.KLASOR_KORGUN)


def _dusuk_oncelik():
    if ayar.WINDOWS:
        return {"creationflags": 0x00004000 | 0x08000000}       # BELOW_NORMAL_PRIORITY_CLASS | CREATE_NO_WINDOW
    return {}


def _kopyala_aynasi(kaynak, hedef, gunluk):
    """Windows'ta robocopy (yalnız değişenler, kopan dosyada yeniden dener); deneme ortamında rsync / shutil."""
    os.makedirs(hedef, exist_ok=True)
    haric_kl = ["pgveri", "__pycache__", "onbellek"]
    if ayar.WINDOWS:
        komut = ["robocopy", kaynak, hedef, "/MIR", "/R:2", "/W:2", "/MT:4", "/NP", "/NDL", "/NFL", "/XJ", "/COPY:DAT", "/DCOPY:T",
                 "/XD"] + [os.path.join(kaynak, k) for k in haric_kl] + ["/XF", "*.lock", "postmaster.pid", "/LOG:" + gunluk]
        r = subprocess.run(komut, capture_output=True, text=True, **_dusuk_oncelik())
        if r.returncode >= 16:         # robocopy: 0-7 başarı; 8-15 bazı dosyalar kopyalanamadı (o an açık olan geçici dosya);
            raise RuntimeError("robocopy ciddi hata (kod %d, ayrıntı: %s)" % (r.returncode, gunluk))   # 16+ ciddi hata
        # 8-15: birkaç dosya atlandı. Yedek yine de denetlenir (dosya sayısı/boyutu %1 içinde mi, veritabanı yedeği açılıyor mu);
        # denetimden geçerse geçerli sayılır, atlanan dosya bir sonraki yedekte kopyalanır. Kod kayda yazılır.
        return r.returncode
    return _ayna_python(kaynak, hedef, haric_kl)


def _ayna_python(kaynak, hedef, haric_ust):
    """Windows dışında (deneme ortamı) robocopy /MIR karşılığı: değişen dosyalar kopyalanır, kaynakta olmayanlar silinir."""
    gorulen = set()
    for d, alt, fs in os.walk(kaynak):
        g = os.path.relpath(d, kaynak)
        if g == ".":
            alt[:] = [a for a in alt if a not in haric_ust]
        hd = os.path.join(hedef, g)
        os.makedirs(hd, exist_ok=True)
        gorulen.add(os.path.normpath(hd))
        for f in fs:
            if f.endswith(".lock") or f == "postmaster.pid":
                continue
            k, h = os.path.join(d, f), os.path.join(hd, f)
            gorulen.add(os.path.normpath(h))
            ks = os.stat(k)
            try:
                hs = os.stat(h)
                if hs.st_size == ks.st_size and int(hs.st_mtime) == int(ks.st_mtime):
                    continue
            except OSError:
                pass
            shutil.copy2(k, h)
    for d, alt, fs in os.walk(hedef, topdown=False):
        for f in fs:
            p = os.path.normpath(os.path.join(d, f))
            if p not in gorulen:
                os.remove(p)
        if os.path.normpath(d) not in gorulen and os.path.normpath(d) != os.path.normpath(hedef):
            shutil.rmtree(d, ignore_errors=True)
    return 0


def _sayim(kok_, haric=("pgveri", "__pycache__", "onbellek")):
    """Kaynak ile kopyanın dosya sayısı / toplam boyutu (yalnız en üst düzeydeki hariç klasörler sayılmaz; kopyadaki gibi)."""
    n = b = 0
    for d, alt, dosyalar in os.walk(kok_):
        if os.path.normpath(d) == os.path.normpath(kok_):
            alt[:] = [a for a in alt if a not in haric]
        for f in dosyalar:
            if f.endswith(".lock") or f == "postmaster.pid":
                continue
            try:
                b += os.path.getsize(os.path.join(d, f))
                n += 1
            except OSError:
                pass
    return n, b


def en_yeni_veri_yedegi(kok_):
    adaylar = glob.glob(os.path.join(kok_, "yedekler", "veri-*.db.gz")) + glob.glob(os.path.join(kok_, "yedekler", "*", "veri-*.db.gz"))
    adaylar = [a for a in adaylar if "anlik" in a or "gunluk" in a or "elle" in a]
    return max(adaylar, key=os.path.getmtime) if adaylar else None


def veri_yedegi_denetle(yol_):
    """gzip bütünlüğü + SQLite açılıyor mu + müşteri / satış sayıları. Geçici dosya denetimden sonra silinir."""
    gec = yol_ + ".denetim.db"
    try:
        with gzip.open(yol_, "rb") as g, open(gec, "wb") as f:
            shutil.copyfileobj(g, f, 1 << 20)
        c = sqlite3.connect(gec)
        try:
            if c.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                return False, "veritabanı iç denetimi geçmedi"
            say = {}
            for t in ("musteriler", "teslimatlar", "odemeler", "urunler"):
                try:
                    say[t] = c.execute("SELECT COUNT(*) FROM %s" % t).fetchone()[0]
                except sqlite3.Error:
                    pass
            if not say.get("musteriler"):
                return False, "müşteri tablosu boş ya da yok"
            return True, say
        finally:
            c.close()
    except (OSError, EOFError, sqlite3.Error) as h:
        return False, "%s: %s" % (type(h).__name__, h)
    finally:
        try:
            os.remove(gec)
        except OSError:
            pass


def _sakla_gecmis(kl):
    """Son 2 gün hepsi; 90 güne kadar günde bir (en yenisi); daha eski: ayda bir."""
    dosyalar = sorted(glob.glob(os.path.join(kl, "*", "veri-*.db.gz")))
    simdi = time.time()
    tutulan_gun, tutulan_ay = set(), set()
    for f in sorted(dosyalar, key=os.path.getmtime, reverse=True):
        t = os.path.getmtime(f)
        gun, ay = time.strftime("%Y-%m-%d", time.localtime(t)), time.strftime("%Y-%m", time.localtime(t))
        yas = (simdi - t) / 86400
        tut = yas <= 2 or (yas <= 90 and gun not in tutulan_gun) or (ay not in tutulan_ay)
        tutulan_gun.add(gun)
        tutulan_ay.add(ay)
        if not tut:
            shutil.rmtree(os.path.dirname(f), ignore_errors=True)


GIZLI_ADLAR = ("gizli.key", "isbasi_gizli.json", "cloudflare_gizli.json", "https-anahtar.pem", "yerel-anahtar.pem", "yerel-acme-hesap.pem",
               "veritabani.ini", "veritabani.ini.ikiz")


def gizlileri_agdan_kapat(h):
    """Windows: yedekteki anahtar dosyaları ve tünel klasörü AĞ KLASÖRÜNDEN okunamaz (yalnız bu laptopta / diski takan bilgisayarda
    açılır). Ağdan bağlanan herkes (NETWORK, S-1-5-2) için okuma yasaklanır. Döner: kilitlenen sayısı."""
    if not ayar.WINDOWS:
        return 0
    n = 0
    hedefler = [os.path.join(h, "program", a) for a in GIZLI_ADLAR] + [os.path.join(h, "tunel")]
    for p in hedefler:
        if os.path.exists(p):
            ek = ["(OI)(CI)(R)"] if os.path.isdir(p) else ["(R)"]
            r = subprocess.run(["icacls", p, "/deny", "*S-1-5-2:" + ek[0], "/Q"], capture_output=True, **_dusuk_oncelik())
            n += r.returncode == 0
    return n


def tunel_yedekle(h):
    """Windows: Korgun'un internet adresini taşıyan tünel hizmeti (cloudflared) — yeni bilgisayarda tek tıkla kurulabilsin diye
    hizmetin programı ve bağlantı anahtarı KORGUN-YEDEK\\tunel\\ altına konur (kullanıcı kararı 12.12.2026: anahtarlar dahil her şey
    yedeklensin, parola sorulmasın). Anahtar hiçbir ekrana / kayda yazılmaz. Döner: «var» / «yok» / hata yazısı."""
    if not ayar.WINDOWS:
        return "yok"
    import re as _re
    r = subprocess.run(["sc", "qc", "cloudflared"], capture_output=True, text=True, **_dusuk_oncelik())
    if r.returncode != 0:
        return "yok"
    m = _re.search(r"BINARY_PATH_NAME\s*:\s*(.+)", r.stdout)
    if not m:
        return "yok"
    satir = m.group(1).strip()
    exe = _re.match(r'"([^"]+cloudflared\.exe)"|(\S+cloudflared\.exe)', satir, _re.I)
    belirtec = _re.search(r"--token\s+(\S+)", satir)
    if not exe or not belirtec:
        return "yerel yapılandırmalı tünel (anahtar hizmet satırında değil)"
    kl = os.path.join(h, "tunel")
    os.makedirs(kl, exist_ok=True)
    try:
        shutil.copy2(exe.group(1) or exe.group(2), os.path.join(kl, "cloudflared.exe"))
    except OSError:
        pass
    with open(os.path.join(kl, "cloudflared-hizmet.txt"), "w", encoding="utf-8") as f:
        f.write(belirtec.group(1))
    with open(os.path.join(kl, "TUNEL-KUR.cmd"), "w", encoding="utf-8", newline="") as f:
        f.write("@echo off\r\ncd /d \"%~dp0\"\r\nset /p T=<cloudflared-hizmet.txt\r\n"
                "cloudflared.exe service uninstall >nul 2>&1\r\ncloudflared.exe service install %T%\r\n"
                "echo Tunel kuruldu. korgunekmek.com bu bilgisayara baglanir.\r\ntimeout /t 5 >nul\r\n")
    return "var"


def korgun_yedekle(kim="zamanlayici"):
    """Bütün iş (iş parçacığında çalışır). Sonuç yedek_kayit'a yazılır."""
    if _CALISIYOR["tur"]:
        return {"durum": "zaten_calisiyor"}
    if not ayar.kok_hazir():
        return {"durum": "disk_yok"}
    kaynak = ayar.KORGUN_KLASOR
    basla = vt.simdi()
    _CALISIYOR.update(tur="korgun", basla=basla, asama="hazırlanıyor", yuzde=0)
    with vt.Islem() as c:
        c.execute("INSERT INTO yedek_kayit (tur, basla, durum) VALUES ('korgun', ?, 'calisiyor')", (basla,))
        kid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    ayr = {"kim": kim}
    try:
        if not os.path.isdir(kaynak):
            raise RuntimeError("Korgun klasörü bulunamadı: " + kaynak)
        h = _hedef()
        os.makedirs(os.path.join(h, "kayitlar"), exist_ok=True)
        _CALISIYOR.update(asama="program ve veriler kopyalanıyor", yuzde=10)
        b = time.time()
        kod = _kopyala_aynasi(kaynak, os.path.join(h, "program"), os.path.join(h, "kayitlar", "kopya-%s.log" % time.strftime("%Y%m%d-%H%M")))
        ayr["kopya_sn"] = round(time.time() - b, 1)
        ayr["robocopy"] = kod
        _CALISIYOR.update(asama="denetleniyor", yuzde=70)
        n1, b1 = _sayim(kaynak)
        n2, b2 = _sayim(os.path.join(h, "program"))
        ayr.update(kaynak_dosya=n1, kopya_dosya=n2, kaynak_bayt=b1, kopya_bayt=b2)
        # kopyalarken Korgun'un yazdığı birkaç dosya farkı olağandır (işlem günlüğü, durum dosyaları); %1'den büyük fark hata
        if n2 < n1 * 0.99 or b2 < b1 * 0.98:
            raise RuntimeError("kopya eksik: kaynak %d dosya / %d bayt, kopya %d / %d" % (n1, b1, n2, b2))
        en_yeni = en_yeni_veri_yedegi(os.path.join(h, "program"))
        if not en_yeni:
            raise RuntimeError("Korgun'un veritabanı yedeği (veri-*.db.gz) bulunamadı")
        ok, sonuc = veri_yedegi_denetle(en_yeni)
        ayr["veri_yedegi"] = os.path.basename(en_yeni)
        ayr["denetim"] = sonuc
        if not ok:
            raise RuntimeError("en yeni veritabanı yedeği denetimden geçmedi: %s" % sonuc)
        pg_taban = glob.glob(os.path.join(h, "program", "yedekler", "pg", "taban", "*"))
        ayr["pg_tam_yedek"] = len(pg_taban)
        _CALISIYOR.update(asama="geçmiş kopyası", yuzde=85)
        gk = os.path.join(h, "gecmis", time.strftime("%Y-%m-%d_%H%M"))
        os.makedirs(gk, exist_ok=True)
        shutil.copy2(en_yeni, gk)
        with open(os.path.join(gk, "denetim.json"), "w", encoding="utf-8") as f:
            json.dump({"zaman": vt.simdi(), "dosya": os.path.basename(en_yeni), "sayilar": sonuc}, f, ensure_ascii=False, indent=1)
        _sakla_gecmis(os.path.join(h, "gecmis"))
        try:
            ayr["tunel"] = tunel_yedekle(h)
        except Exception as h_:      # noqa: BLE001
            ayr["tunel"] = "hata: %s" % type(h_).__name__
        ayr["gizli_kilit"] = gizlileri_agdan_kapat(h)
        from . import kurtarma
        kurtarma.yaz(h)
        with open(os.path.join(h, "SON-SAGLAM-YEDEK.txt"), "w", encoding="utf-8") as f:
            f.write("Son sağlam yedek: %s\nVeritabanı yedeği: %s\nKayıt sayıları: %s\n" % (vt.simdi(), os.path.basename(en_yeni), json.dumps(sonuc, ensure_ascii=False)))
        _CALISIYOR.update(asama="Bilgin Depo programı kopyalanıyor", yuzde=92)
        ayr["depo_program"] = depo_programi_yedekle()      # 13.12: kişisel sitenin programı da (tek tıkla başka bilgisayarda)
        boyut = b2
        durum_ = "tamam"
    except Exception as hata:      # noqa: BLE001
        ayr["hata"] = str(hata)[:500]
        boyut = None
        durum_ = "hata"
    finally:
        _CALISIYOR.update(tur=None, asama="", yuzde=0)
    with vt.Islem() as c:
        c.execute("UPDATE yedek_kayit SET bit = ?, durum = ?, boyut = ?, ayrinti = ? WHERE id = ?",
                  (vt.simdi(), durum_, boyut, json.dumps(ayr, ensure_ascii=False), kid))
    return {"durum": durum_, **ayr}


def depo_programi_yedekle():
    """C:\\BilginDepo → <disk>\\BILGIN-DEPO-YEDEK\\program + BILGIN-DEPO-BASLAT.cmd. Hata Korgun yedeğini bozmaz; sonucu yazı olarak döner."""
    try:
        from . import depo_kurtarma as DK
        h = os.path.join(ayar.kok(), DK.KLASOR)
        os.makedirs(os.path.join(h, "kayitlar"), exist_ok=True)
        b = time.time()
        kod = _kopyala_aynasi(ayar.PROGRAM, os.path.join(h, "program"), os.path.join(h, "kayitlar", "kopya-%s.log" % time.strftime("%Y%m%d-%H%M")))
        n1, b1 = _sayim(ayar.PROGRAM, haric=("__pycache__",))
        n2, b2 = _sayim(os.path.join(h, "program"), haric=("__pycache__",))
        if n2 < n1 * 0.99:
            return "eksik: %d / %d dosya" % (n2, n1)
        DK.yaz(h)
        with open(os.path.join(h, "SON-YEDEK.txt"), "w", encoding="utf-8") as f:
            f.write("Son yedek: %s\n%d dosya, %d bayt\n" % (vt.simdi(), n2, b2))
        return "tamam: %d dosya · %.1f GB · %d sn (kod %s)" % (n2, b2 / 1e9, round(time.time() - b), kod)
    except Exception as h_:      # noqa: BLE001
        return "hata: %s" % str(h_)[:200]


def depo_yedekle():
    if not ayar.kok_hazir():
        return
    kl = ayar.yol(ayar.KLASOR_SISTEM, "yedek")
    vt.yedekle(os.path.join(kl, "depo-%s.sqlite" % time.strftime("%Y%m%d")))
    for f in sorted(glob.glob(os.path.join(kl, "depo-*.sqlite")))[:-60]:
        try:
            os.remove(f)
        except OSError:
            pass
    # 1.6: üyelerin C'deki veritabanları (notları, ayarları) her gün HDD'ye de kopyalanır; Sunucu giderse onların notları da kurtarılır.
    from . import kimlik as K, dosya as D
    for u in K.acik_uyeler():
        try:
            with vt.baglam(u):
                if not vt.var_mi():
                    continue
                ukl = os.path.join(kl, "kullanicilar", "u%d" % u["id"])
                vt.yedekle(os.path.join(ukl, "depo-%s.sqlite" % time.strftime("%Y%m%d")))
                for f in sorted(glob.glob(os.path.join(ukl, "depo-*.sqlite")))[:-30]:
                    os.remove(f)
                D.cop_temizle()
        except Exception as h_:      # noqa: BLE001
            print("Üye yedeği (%s): %s" % (u.get("ad"), h_), flush=True)


# ------------------------------------------------------------------ 2.3: Depo'nun kendi yedeği GERÇEKTEN geri yüklenebiliyor mu? (haftada bir)
DENEME_GUN = 7


def _depo_yedekleri():
    """[(kişi adı, üye kaydı ya da None, en yeni yedek dosyası)]"""
    from . import kimlik as K
    kl = ayar.yol(ayar.KLASOR_SISTEM, "yedek")
    son = lambda k: max(glob.glob(os.path.join(k, "depo-*.sqlite")), key=os.path.getmtime, default=None)      # noqa: E731
    l = [("yönetici", None, son(kl))]
    for u in K.acik_uyeler():
        with vt.baglam(u):
            if vt.var_mi():
                l.append((u.get("ad") or "üye", u, son(os.path.join(kl, "kullanicilar", "u%d" % u["id"]))))
    return l


def _geri_yukle_dene(yedek_, klasor):
    """Yedeği ayrı bir klasöre açar, iç denetimden geçirir, sayar ve şimdiki kayıtlarla karşılaştırır. Şimdiki veriye DOKUNMAZ. Döner: (sayılar, [sorun])."""
    h = os.path.join(klasor, "geri.sqlite")
    shutil.copy2(yedek_, h)
    sorun, say = [], {}
    an = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(yedek_) - 120))
    c = sqlite3.connect(h)
    try:
        r = c.execute("PRAGMA integrity_check").fetchone()[0]
        if r != "ok":
            return say, ["dosyanın iç denetimi geçmedi: %s" % str(r)[:120]]
        var = {x[0] for x in c.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        for t, ad in (("not_", "not"), ("satir", "not satırı"), ("yazi", "blog yazısı"), ("hatirlatma", "hatırlatma"), ("ekip_is", "iş"), ("fis", "fiş")):
            try:
                canli = {x["id"] for x in vt.oku("SELECT id FROM %s WHERE olusturma < ?" % t, an)}
            except Exception:      # noqa: BLE001 — bu tablo bu kişide hiç açılmamış
                continue
            if t not in var:
                if canli:
                    sorun.append("%s tablosu yedekte yok" % ad)
                continue
            y = {x[0] for x in c.execute("SELECT id FROM %s" % t)}
            say[ad] = len(y)
            if canli - y:
                sorun.append("yedekte %d %s eksik" % (len(canli - y), ad))
        if "satir" in var:      # yazılar gerçekten okunuyor mu; nota eklenen dosyalar diskte duruyor mu
            n = sum(len(x[0] or "") for x in c.execute("SELECT metin FROM satir"))
            say["harf"] = n
            D = [x[0] for x in c.execute("SELECT dosya FROM satir WHERE dosya IS NOT NULL AND dosya <> '' AND silindi IS NULL")]
            u = vt.uye()
            kk = [ayar.kok()] + ([str(u.get("klasor"))] if u and u.get("klasor") else [])
            yok = [d for d in D if not any(os.path.exists(os.path.join(k, d)) for k in kk)]
            say["dosya"] = len(D)
            if yok:
                say["bulunamayan_dosya"] = len(yok)
    finally:
        c.close()
    return say, sorun


def depo_dene(kim="zamanlayici"):
    """Haftalık deneme. Sonuç yedek_kayit'a (tur = depo_deneme) yazılır; sorun varsa telefona bildirim gider."""
    import tempfile
    basla, ayr, sorun = vt.simdi(), {"kim": kim, "kisiler": {}}, []
    try:
        for ad, u, y in _depo_yedekleri():
            if not y:
                sorun.append("%s: hiç yedek yok" % ad)
                continue
            if time.time() - os.path.getmtime(y) > 3 * 86400:
                sorun.append("%s: son yedek %d günlük" % (ad, (time.time() - os.path.getmtime(y)) / 86400))
            with tempfile.TemporaryDirectory(prefix="depo-geri-") as g, vt.baglam(u):
                say, s = _geri_yukle_dene(y, g)
            ayr["kisiler"][ad] = dict(say, yedek=os.path.basename(y))
            sorun += ["%s: %s" % (ad, x) for x in s]
    except Exception as h_:      # noqa: BLE001
        sorun.append("yedek açılamadı (%s: %s)" % (type(h_).__name__, str(h_)[:160]))
    ayr["sorun"] = sorun
    with vt.ana(), vt.Islem() as c:
        c.execute("INSERT INTO yedek_kayit (tur, basla, bit, durum, ayrinti) VALUES ('depo_deneme', ?, ?, ?, ?)", (basla, vt.simdi(), "hata" if sorun else "tamam", json.dumps(ayr, ensure_ascii=False)))
    if sorun:
        try:
            from . import bildirim as BL
            BL.herkese({"baslik": "Depo yedeğinde sorun var", "metin": "; ".join(sorun)[:180], "id": None, "adres": "/#yedek", "etiket": "yedek-deneme"})
        except Exception:      # noqa: BLE001
            pass
    return ayr


def depo_deneme_zamani(simdi=None):
    s = vt.tek("SELECT basla FROM yedek_kayit WHERE tur = 'depo_deneme' ORDER BY id DESC LIMIT 1")
    return not s or time.mktime(time.strptime(s["basla"], "%Y-%m-%d %H:%M:%S")) < (simdi or time.time()) - DENEME_GUN * 86400 + 3600


async def zamanlayici():
    """Dakikada bir bakar: ayarlanan saat geldiyse ve o gün o saatte yedek alınmadıysa başlatır. Disk takılı değilse bekler;
    takılınca kaçırılan yedek hemen alınır."""
    son_depo = None
    while True:
        await asyncio.sleep(30)
        try:
            if not ayar.kok_hazir():
                continue
            simdi = time.localtime()
            hhmm = time.strftime("%H:%M", simdi)
            bugun = time.strftime("%Y-%m-%d", simdi)
            gecmis_saatler = [s for s in saatler() if s <= hhmm]
            if gecmis_saatler and not _CALISIYOR["tur"]:
                hedef_an = bugun + " " + gecmis_saatler[-1] + ":00"
                yapildi = vt.deger("SELECT 1 FROM yedek_kayit WHERE tur = 'korgun' AND basla >= ? AND durum IN ('tamam', 'calisiyor')", hedef_an)
                yeni_hata = vt.deger("SELECT 1 FROM yedek_kayit WHERE tur = 'korgun' AND durum = 'hata' AND basla >= ?",
                                     time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 3600)))
                if not yapildi and not yeni_hata:          # hata olduysa saatte bir yeniden dener (sürekli denemez)
                    await asyncio.to_thread(korgun_yedekle)
            if son_depo != bugun and hhmm >= "02:30":
                await asyncio.to_thread(depo_yedekle)
                from . import dosya
                await asyncio.to_thread(dosya.cop_temizle)
                son_depo = bugun
                from . import dugme, fis
                await asyncio.to_thread(fis.temizle)
                if dugme.acik("yedek_denetim") and await asyncio.to_thread(depo_deneme_zamani):
                    await asyncio.to_thread(depo_dene)
        except Exception as h:      # noqa: BLE001
            print("Zamanlayıcı:", h, flush=True)

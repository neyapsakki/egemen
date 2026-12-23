"""Çevrimdışı Linux / sanal bilgisayar belgeleri: indir, dizinle, ara. İnternet kesikken de çalışır; model ezberden değil belgeden konuşur.

  python -m bilgin_ekip.uzman.belge kur            (indirir + dizinler; ~25 MB iner, kesilirse yeniden çalıştırılır)
  python -m bilgin_ekip.uzman.belge ara systemd timer
  python -m bilgin_ekip.uzman.belge oku 123        (aramada çıkan parçanın tamamı)

Kaynaklar: Arch Wiki (GFDL — dağıtımdan bağımsız en ayrıntılı Linux kaynağı, İngilizce + Türkçe), tldr sayfaları (CC BY 4.0 — komut örnekleri),
VirtualBox kullanma kılavuzu (GPL). Dosyalar yalnız bu bilgisayarda durur."""
import io
import re
import sqlite3
import sys
import tarfile
import urllib.request
import zipfile
from html import unescape

from .. import ayar

KLASOR = ayar.KOK / "belgeler"
VT = KLASOR / "belgeler.db"
UA = {"User-Agent": "BilginEkip/2.2"}
ARCH = ["https://geo.mirror.pkgbuild.com/extra/os/x86_64/", "https://mirror.rackspace.com/archlinux/extra/os/x86_64/"]
TLDR = "https://github.com/tldr-pages/tldr/releases/latest/download/tldr-pages%s.zip"
VBOX = "https://www.virtualbox.org/manual/UserManual.html"


def _al(adres, sure=300):
    with urllib.request.urlopen(urllib.request.Request(adres, headers=UA), timeout=sure) as r:
        return r.read()


def html_bolumler(h):
    """[(bölüm yolu, yazı)] — başlıklara göre; komut blokları korunur."""
    h = re.sub(r"(?is)<(script|style|nav|noscript|svg)\b.*?</\1>", "", h)
    h = re.sub(r"(?is)<pre[^>]*>(.*?)</pre>", lambda m: "\n```\n%s\n```\n" % re.sub(r"<[^>]+>", "", m.group(1)).strip().replace("\n", "\x01"), h)
    h = re.sub(r"(?is)<code[^>]*>(.*?)</code>", lambda m: "`%s`" % re.sub(r"<[^>]+>", "", m.group(1)), h)
    l, yol, son = [], {}, 0
    parca = list(re.finditer(r"(?is)<h([1-5])\b[^>]*>(.*?)</h\1>", h)) or []

    def yazi(p):
        p = re.sub(r"(?i)<li[^>]*>", "\n- ", p)
        p = re.sub(r"(?i)</?(p|div|br|tr|ul|ol|dl|dt|dd|table|section|blockquote)\b[^>]*>", "\n", p)
        p = re.sub(r"(?i)</t[dh]>", " | ", p)
        p = unescape(re.sub(r"<[^>]+>", "", p)).replace("\x01", "\n")
        return re.sub(r"[ \t]+\n", "\n", re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]{2,}", " ", p))).strip()
    if parca:
        l.append(("", yazi(h[:parca[0].start()])))
    else:
        l.append(("", yazi(h)))
    for i, m in enumerate(parca):
        d = int(m.group(1))
        yol = {k: v for k, v in yol.items() if k < d}
        yol[d] = unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        son = parca[i + 1].start() if i + 1 < len(parca) else len(h)
        l.append((" › ".join(yol[k] for k in sorted(yol)), yazi(h[m.end():son])))
    return [(a, b) for a, b in l if len(b) > 30 and not re.search(r"(?i)(^|› )see also$", a)]


def _kes(b, n=3500):
    """Uzun bölümü paragraf sınırından böler."""
    while len(b) > n:
        k = b.rfind("\n\n", 800, n)
        k = k if k > 0 else n
        yield b[:k]
        b = b[k:].strip()
    if b:
        yield b


def _arch():
    import zstandard
    ham = ad = None
    for kok in ARCH:
        try:
            ad = sorted(re.findall(r'href="(arch-wiki-docs-[^"]+\.pkg\.tar\.zst)"', _al(kok, 60).decode("utf-8", "replace")))[-1]
            ham = _al(kok + ad)
            break
        except Exception as e:      # noqa: BLE001
            print("  %s olmadı (%s), sıradaki yansı" % (kok.split("/")[2], e))
    if not ham:
        raise RuntimeError("Arch Wiki paketi indirilemedi")
    with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(ham)) as d, tarfile.open(fileobj=d, mode="r|") as t:
        for m in t:
            y = m.name.split("/html/", 1)
            if len(y) == 2 and y[1][:3] in ("en/", "tr/") and y[1].endswith(".html") and not re.match(r"../(Category|ArchWiki|Special|Help|File|Template|Main_page)[:_.]", y[1]):
                h = t.extractfile(m).read().decode("utf-8", "replace")
                b = re.search(r'(?is)<div[^>]+id="mw-content-text"[^>]*>(.*)', h)
                bas = y[1][3:-5].replace("_", " ")
                for bolum, yazi in html_bolumler(re.split(r'(?i)<div[^>]+class="printfooter"', b.group(1) if b else h)[0]):
                    yield "Arch Wiki", bas, bolum, yazi


def _tldr():
    for ek, dil in (("", "en"), (".tr", "tr")):
        with zipfile.ZipFile(io.BytesIO(_al(TLDR % ek))) as z:
            for n in z.namelist():
                m = re.fullmatch(r"(?:.*/)?(common|linux|windows|osx|freebsd|openbsd|netbsd|android)/([^/]+)\.md", n)
                if m and m.group(1) in ("common", "linux", "windows"):
                    yield "tldr", m.group(2), m.group(1), z.read(n).decode("utf-8", "replace")


def _vbox():
    for bolum, yazi in html_bolumler(_al(VBOX).decode("utf-8", "replace")):
        yield "VirtualBox kılavuzu", bolum.split(" › ")[-1], bolum, yazi


def kur(kaynaklar=None):
    """Her kaynak ayrı işlenir; biri inmezse ötekiler yine girer. Yeni dizin bitmeden eskisine dokunulmaz."""
    KLASOR.mkdir(parents=True, exist_ok=True)
    yeni = VT.with_suffix(".yeni")
    yeni.unlink(missing_ok=True)
    c = sqlite3.connect(yeni)
    c.executescript("PRAGMA journal_mode=OFF;PRAGMA synchronous=OFF;CREATE VIRTUAL TABLE b USING fts5(baslik,bolum,metin,kaynak UNINDEXED,"
                    "tokenize=\"unicode61 remove_diacritics 2 tokenchars '_-.'\");")
    sayim, olmayan = {}, []
    for ad, f in (kaynaklar or {"Arch Wiki": _arch, "tldr": _tldr, "VirtualBox kılavuzu": _vbox}).items():
        try:
            print("• %s indiriliyor…" % ad, flush=True)
            for k, bas, bolum, yazi in f():
                for p in _kes(yazi):
                    c.execute("INSERT INTO b(baslik,bolum,metin,kaynak) VALUES(?,?,?,?)", (bas, bolum, p, k))
                    sayim[ad] = sayim.get(ad, 0) + 1
        except Exception as e:      # noqa: BLE001
            olmayan.append("%s: %s" % (ad, e))
    c.execute("INSERT INTO b(b) VALUES('optimize')")
    c.commit()
    c.close()
    if not sayim:
        yeni.unlink(missing_ok=True)
        raise RuntimeError("; ".join(olmayan))
    if olmayan and VT.exists():      # eksik kaynakla dolu dizini ezme
        eski = sqlite3.connect(VT)
        n = eski.execute("SELECT COUNT(DISTINCT kaynak) FROM b").fetchone()[0]
        eski.close()
        if n > len(sayim):
            yeni.unlink(missing_ok=True)
            return {"parca": sayim, "olmayan": olmayan, "eski_korundu": True}
    yeni.replace(VT)
    return {"parca": sayim, "olmayan": olmayan}


def var():
    return VT.is_file()


DURAK = set("bir ve ile için nasıl nedir ne mi mı the a an to of in how is on for and or yapılır kurulur what do i".split())


def bul(sorgu, adet=6):
    """[(no, kaynak, başlık, bölüm, metin)] — önce bütün sözcükler, yetmezse herhangi biri; başlık eşleşmesi ağır basar."""
    if not var():
        return []
    s = [x for x in re.findall(r"[\w.\-]+", sorgu.lower()) if x.strip(".-") and x not in DURAK][:10] or re.findall(r"\w+", sorgu.lower())[:3]
    if not s:
        return []
    c = sqlite3.connect("file:%s?mode=ro" % VT.as_posix(), uri=True)
    try:
        l, gor = [], set()
        for bag in (" AND ", " OR "):
            q = bag.join('"%s"%s' % (x.replace('"', ""), "*" if len(x) > 4 else "") for x in s)
            for r in c.execute("SELECT rowid,kaynak,baslik,bolum,metin FROM b WHERE b MATCH ? ORDER BY bm25(b,9.0,4.0,1.0) LIMIT ?", (q, adet * 3)):
                if r[0] not in gor and sum(1 for y in l if y[2] == r[2]) < 2:      # aynı sayfadan en çok 2 parça
                    gor.add(r[0])
                    l.append(r)
            if len(l) >= adet:
                break
        return l[:adet]
    finally:
        c.close()


def oku(no):
    c = sqlite3.connect("file:%s?mode=ro" % VT.as_posix(), uri=True)
    try:
        r = c.execute("SELECT kaynak,baslik,bolum,metin FROM b WHERE rowid=?", (int(no),)).fetchone()
        return "[%s] %s — %s\n\n%s" % r if r else "böyle parça yok"
    finally:
        c.close()


def ara_yazi(sorgu, adet=5, uzun=1400):
    if not var():
        return "Çevrimdışı belgeler kurulu değil (python -m bilgin_ekip.uzman.belge kur). web_ara kullan."
    l = bul(sorgu, adet)
    if not l:
        return "Belgelerde bulunamadı. Belgeler İngilizce ağırlıklı: İngilizce komut / kavram adıyla dene ya da web_ara kullan."
    return "\n\n———\n\n".join("#%d [%s] %s%s\n%s%s" % (n, k, b, (" — " + o) if o else "", m[:uzun], " …(devamı: belge_oku %d)" % n if len(m) > uzun else "")
                              for n, k, b, o, m in l)


def main(a):
    if a[:1] == ["kur"]:
        print(kur())
    elif a[:1] == ["ara"] and len(a) > 1:
        print(ara_yazi(" ".join(a[1:])))
    elif a[:1] == ["oku"] and len(a) > 1:
        print(oku(a[1]))
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))

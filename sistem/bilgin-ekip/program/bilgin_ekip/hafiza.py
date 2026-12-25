"""Yerel hafıza — «geçen hafta ne konuşmuştuk?» (claude-mem fikri, ama tamamen yerel: telemetri yok, abonelik kotası harcanmaz).
Her iş bitince 2-3 satırlık bir not (iş, karar, sonuç, üretilen dosyalar) SQLite tam metin aramasına yazılır; yeni işte en ilgili 5 not
ekibe «geçmişten» diye verilir. Notlarda parola / anahtar / IBAN gibi bilgiler tutulmaz. Kullanıcı «… unut» diyerek silebilir."""
import re
import sqlite3
import threading
import time

from . import ayar, guvenlik

_kilit = threading.Lock()


def _vt():
    v = sqlite3.connect(str(ayar.KOK / "hafiza.db"), timeout=10)
    v.execute("CREATE VIRTUAL TABLE IF NOT EXISTS notlar USING fts5(icerik, is_id UNINDEXED, tarih UNINDEXED, tur UNINDEXED, "
              "tokenize='unicode61 remove_diacritics 2')")
    return v


def kaydet(is_, tur, durum, ozet, dosyalar=()):
    if durum in ("iptal",) or not (ozet or "").strip():
        return
    ozet = re.sub(r"\n— ⏱.*$", "", ozet.strip(), flags=re.S)
    metin = "İş: %s\nSonuç (%s): %s%s" % (is_.get("metin", "")[:300].replace("\n", " "), durum, ozet[:600].replace("\n", " "),
                                          ("\nDosyalar: " + ", ".join(dosyalar[:10])) if dosyalar else "")
    metin = guvenlik.gizli_temizle(metin)
    if str(is_.get("kim") or "").startswith("Gece denemesi"):
        tur = "deneme"
    with _kilit:
        v = _vt()
        v.execute("INSERT INTO notlar (icerik, is_id, tarih, tur) VALUES (?, ?, ?, ?)", (metin, str(is_.get("id", "")), time.time(), tur))
        v.commit()
        v.close()


def _sorgu(metin):
    k = [w for w in re.findall(r"[\wçğıöşü]{3,}", (metin or "").lower()) if w not in {"bir", "için", "olan", "gibi", "daha", "şunu", "bunu"}]
    return " OR ".join('"%s"' % w.replace('"', "") for w in k[:24])


_KALDIRILAN = re.compile(r"\blinux2\b|\bEgemenLinux\b|\blinux masaüstü\b.{0,40}\b(?:hazır|açılıyor)\b|\bfirin 4\b|\begemen[- ]yaz\b", re.I)      # 2.9.57: kaldırılmış iş «elimdeki Linux» diye anlatılıyordu (yeni söz B10)


def bul(metin, n=5, deneme=True):
    """deneme=False: kullanıcıyla konuşurken programın kendi denemeleri «yaptığım iş» sanılmasın."""
    q = _sorgu(metin)
    if not q:
        return []
    with _kilit:
        v = _vt()
        try:
            r = v.execute("SELECT icerik, tarih, tur FROM notlar WHERE notlar MATCH ? ORDER BY bm25(notlar) LIMIT ?", (q, n * 4 + 8)).fetchall()
        except sqlite3.OperationalError:
            r = []
        v.close()
    r = [x for x in r if not _KALDIRILAN.search(x[0]) and (deneme or x[2] != "deneme")][:n]
    return [(time.strftime("%d.%m.%Y", time.localtime(t)), m) for m, t, _ in r]


def sade(m):
    """Kayıt kalıbındaki «İş: / Sonuç (…):» başlıkları karşılaştırmada konu sayılmasın."""
    return re.sub(r"(?m)^(İş|Sonuç \([^)\n]*\)|Dosyalar): ", "", m or "")


def celiski_notu(l):
    """2.3: hatırlanan notlar birbirini tutmuyorsa modele açıkça söylenir (eskisi doğruymuş gibi kullanılmasın)."""
    from . import celiski
    c = celiski.bul([{"id": i, "baslik": t, "tarih": "-".join(reversed(t.split("."))), "metin": sade(m)} for i, (t, m) in enumerate(l)])
    return "\n⚠ Bu notlar birbirini tutmuyor (yeni tarihli olan geçerli sayılır, sonuçta kullanıcıya söyle):\n" + celiski.yazi(c[:3]) if c else ""


def unut(metin):
    """Eşleşen notları siler; silinen sayısını döner."""
    q = _sorgu(metin)
    if not q:
        return 0
    with _kilit:
        v = _vt()
        n = v.execute("DELETE FROM notlar WHERE rowid IN (SELECT rowid FROM notlar WHERE notlar MATCH ?)", (q,)).rowcount
        v.commit()
        v.close()
    return n


def sayi():
    with _kilit:
        v = _vt()
        n = v.execute("SELECT count(*) FROM notlar").fetchone()[0]
        v.close()
    return n

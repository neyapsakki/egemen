"""2.2 — Ders defteri: sistem kendi hatasından öğrenir (ACE yöntemi, arXiv 2510.04618: ajan testlerinde ortalama +%10,6).

Kurallar (araştırma 22.12.2026):
* Ders ancak KESİN kontrol sonucundan doğar: önce kaldı → sonra geçti (düzelten ders) ya da işin sonunda hâlâ kaldı (uyaran ders).
  Modelin kendi beğenisi ders sayılmaz; denetimsiz «kendi kendine yazılan» talimat ölçümlerde ZARARLI çıktı.
* Defter hiçbir zaman baştan yazdırılmaz (makalede 18.282 → 122 parçaya çöküp başarıyı düşürdü); yalnız madde eklenir, sayaç artar.
* Her dersin «yaradı / yaramadı» sayacı vardır; verildiği işin kesin sonucuna göre artar. Yaramadı ≥ 3 ve yaradıdan çoksa ders emekli olur.
* Benzer ders ikinci kez eklenmez, var olanın sayacı artar. En çok 300 ders tutulur."""
import logging
import re
import sqlite3
import threading
import time

from . import ayar, guvenlik
from .beceri import kelimeler

log = logging.getLogger("ekip.dersler")
_kilit = threading.Lock()
EN_COK = 300

ISTEM = """Aşağıda bir işin kesin kontrol geçmişi var. Bundan SONRAKİ benzer işlerde aynı hatayı önleyecek en çok 2 ders çıkar.
Ders kuralları: tek cümle; «… yaparken … yap / yapma, çünkü …» biçiminde; genel ve yeniden kullanılabilir; bu işe özel dosya adı,
kişi adı, sayı içermesin. Yalnız kontrol çıktısının GÖSTERDİĞİ hatadan çıkar, tahmin yürütme. Genel öğüt («dikkatli ol», «test et») yazma.
Çıkarılacak bir şey yoksa boş liste ver.
«iz»: kontrol çıktısında AYNEN geçen, bu hatayı başka hatadan ayıran 8-80 harflik parça (dosya adı, sayı değil). Bulamıyorsan o dersi yazma.
«degil»: bu dersin UYMADIĞI iş türü; bir iki kelime.
Yalnız JSON: {"dersler":[{"kural":"…","iz":"…","degil":"…"}]}"""

_BOS = re.compile(r"(?i)^(dikkatli ol|her zaman (test|kontrol) et|kodu? (test|kontrol) et)")


def _vt():
    v = sqlite3.connect(str(ayar.KOK / "dersler.db"), timeout=10)
    v.execute("CREATE TABLE IF NOT EXISTS ders (id INTEGER PRIMARY KEY, metin TEXT NOT NULL, tur TEXT, yaradi INTEGER DEFAULT 0, "
              "yaramadi INTEGER DEFAULT 0, tekrar INTEGER DEFAULT 1, olusma REAL, son REAL, emekli INTEGER DEFAULT 0, is_id TEXT)")
    var = {x[1] for x in v.execute("PRAGMA table_info(ders)")}
    if "konu" not in var:      # 2.9: dersin çıktığı işin konusu ve aynı işle kanıtlandı mı
        v.execute("ALTER TABLE ders ADD COLUMN konu TEXT DEFAULT ''")
        v.execute("ALTER TABLE ders ADD COLUMN kanitli INTEGER DEFAULT 0")
        v.execute("DELETE FROM ders WHERE metin LIKE '%tek .ino%' OR metin LIKE '%dosya düzeni%' OR metin LIKE '%dosya biçimini zorunlu%' OR metin LIKE '%tek dosyalı şema%'")      # yanlış denetim kuralından doğmuş dersler (iş 152 / 180)
        v.commit()
    if "iz" not in var:      # 2.9.32 (belge, Yapı Taşı 3): hangi tür işte, hangi kesin hatada, nerede DEĞİL, hangi modelde
        for a in ("profil", "iz", "disla", "model"):
            v.execute("ALTER TABLE ders ADD COLUMN %s TEXT DEFAULT ''" % a)
        v.commit()
    return v


def model_adi():
    try:
        return str(ayar.oku()["model"].get("ad") or "")
    except Exception:      # noqa: BLE001
        return ""


def _uygun(metin, profil, pr, disla, mo):
    """Başka tür işin, başka modelin ya da «uymaz» denen işin dersi girmez."""
    if pr and profil and pr != profil or mo and mo != model_adi():
        return False
    ist = set(kelimeler(metin))
    return not any(len(a) > 3 and a in ist for a in kelimeler(disla or ""))


def izle(cikti, metin, profil="", n=2):
    """Kontrol çıktısında dersin kesin izi (hatanın kendi yazısı) AYNEN geçiyorsa o ders. İzi program arar, yapay zekâ seçmez. Döner: [(no, metin)]"""
    c = re.sub(r"\s+", " ", str(cikti or "")).lower()
    with _kilit:
        v = _vt()
        try:
            l = v.execute("SELECT id, metin, iz, profil, disla, model, yaradi - yaramadi FROM ders WHERE emekli = 0 AND iz <> ''").fetchall()
        finally:
            v.close()
    l = [(f, i, m) for i, m, iz, pr, di, mo, f in l if iz.lower() in c and _uygun(metin, profil, pr, di, mo)]
    return [(i, m) for _, i, m in sorted(l, key=lambda x: (-x[0], x[1]))[:n]]


def _benzer(a, b):
    a, b = set(kelimeler(a)), set(kelimeler(b))
    return bool(a and b) and len(a & b) / len(a | b) >= 0.6


def _konu(m):
    return " ".join(list(dict.fromkeys(kelimeler(re.split(r"(?i)\bbitince usta", str(m or ""))[0])))[:14])


def dene_bitti(no, gecti):
    """Aynı iş bu dersle yeniden yapıldı. Geçtiyse ders kanıtlıdır; geçmediyse (yeniyse) silinir. None: deneme yarıda kaldı."""
    with _kilit:
        v = _vt()
        try:
            if gecti:
                v.execute("UPDATE ders SET kanitli = 1, yaradi = yaradi + 1, emekli = 0, son = ? WHERE id = ?", (time.time(), no))
            else:
                v.execute("DELETE FROM ders WHERE id = ? AND kanitli = 0 AND tekrar = 1", (no,))
            v.commit()
        finally:
            v.close()


def ekle(metin, tur="", is_id="", konu="", profil="", iz="", disla=""):
    """Döner: ders no ya da None (boş / genel öğüt / gizli bilgi). Benzeri varsa onun «tekrar» sayacı artar."""
    metin = re.sub(r"\s+", " ", guvenlik.gizli_temizle(str(metin or ""))).strip(" -•\"")
    if not (25 <= len(metin) <= 400) or _BOS.match(metin):
        return None
    with _kilit:
        v = _vt()
        try:
            for i, m in v.execute("SELECT id, metin FROM ders WHERE emekli = 0").fetchall():
                if _benzer(m, metin):
                    v.execute("UPDATE ders SET tekrar = tekrar + 1, son = ? WHERE id = ?", (time.time(), i))
                    v.commit()
                    return i
            i = v.execute("INSERT INTO ders (metin, tur, olusma, son, is_id, konu, profil, iz, disla, model) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                          (metin, tur, time.time(), time.time(), str(is_id), _konu(konu), profil, iz, disla, model_adi())).lastrowid
            fazla = v.execute("SELECT count(*) FROM ders WHERE emekli = 0").fetchone()[0] - EN_COK
            if fazla > 0:      # en az işe yarayan, en eski olanlar emekli
                v.execute("UPDATE ders SET emekli = 1 WHERE id IN (SELECT id FROM ders WHERE emekli = 0 AND id <> ? "
                          "ORDER BY (yaradi - yaramadi), son LIMIT ?)", (i, fazla))
            v.commit()
            return i
        finally:
            v.close()


def bul(metin, tur="", n=2, profil=""):
    """İşe verilecek dersler: [(no, metin)]. 2.9.26: varsayılan SIFIR ders. Yalnız aynı işte yararı kanıtlanmış ders ya da bu işin kendisinden çıkıp şu an denenen ders verilir.
    Neden: iki ortak kelimeyle seçilen kanıtsız dersler 199 kez yaramadı, 244 kez yaradı (yazı tura); not işine kasa bilgisi geliyordu. ReasoningBank (arXiv 2509.25140): 1 ders en iyisi, fazlası düşürüyor."""
    ko_ = _konu(metin)
    ist = set(kelimeler(metin))
    if not ist:
        return []
    with _kilit:
        v = _vt()
        try:
            l = v.execute("SELECT id, metin, tur, yaradi, yaramadi, tekrar, konu, kanitli, profil, disla, model FROM ders WHERE emekli = 0").fetchall()
        finally:
            v.close()
    puanli = []
    for i, m, t, y, z, tek, ko, ka, pr, di, mo in l:
        if not ka and not (ko and ko == ko_) or not _uygun(metin, profil, pr, di, mo):
            continue
        k = set(kelimeler(m + " " + (ko or "")))
        ortak = sum(1 for a in ist if any(a == b or (len(a) > 4 and len(b) > 4 and a[:5] == b[:5]) for b in k))
        if ortak < 3 and ko != ko_:      # konu, işin kendi sözlerinden: en az üç ortak söz
            continue
        puanli.append((ortak + (0.5 if t and t == tur else 0) + min(2, 0.3 * (y - z)) + min(1, 0.2 * (tek - 1)) + (2 if ka else 0), i, m))
    puanli.sort(key=lambda x: (-x[0], x[1]))
    return [(i, m) for _, i, m in puanli[:n]]


def sonuc(nolar, gecti):
    """Verilen derslerin sayacı YALNIZ kesin sonuçla artar."""
    if not nolar:
        return
    with _kilit:
        v = _vt()
        try:
            alan = "yaradi" if gecti else "yaramadi"
            v.executemany("UPDATE ders SET %s = %s + 1, son = ? WHERE id = ?" % (alan, alan), [(time.time(), i) for i in nolar])
            v.execute("UPDATE ders SET emekli = 1 WHERE yaramadi >= 3 AND yaramadi > yaradi + 2 * kanitli")
            v.commit()
        finally:
            v.close()


def liste(hepsi=False):
    with _kilit:
        v = _vt()
        try:
            l = v.execute("SELECT id, metin, tur, yaradi, yaramadi, tekrar, emekli FROM ders %s ORDER BY id DESC" %
                          ("" if hepsi else "WHERE emekli = 0")).fetchall()
        finally:
            v.close()
    return [dict(zip(("id", "metin", "tur", "yaradi", "yaramadi", "tekrar", "emekli"), x)) for x in l]


def sil(no):
    with _kilit:
        v = _vt()
        try:
            n = v.execute("DELETE FROM ders WHERE id = ?", (int(no),)).rowcount
            v.commit()
            return n
        finally:
            v.close()


def cikar(is_, model, ilk_kapi, son_kapi, gecti, profil=""):
    """İlk kontrolde kalan işten ders çıkarır (tek kısa model çağrısı). Döner: eklenen dersler."""
    if model is None or not ilk_kapi or ilk_kapi.get("gecti"):
        return []
    from .llm import json_cikar
    ist = ("İŞ: %s\n\nİLK KONTROLDE KALANLAR:\n%s\n\nSON DURUM: %s\n%s" % (
        (is_.get("metin") or "")[:600], "\n".join("- " + e[:400] for e in ilk_kapi.get("eksikler", [])[:6]),
        "düzeltildi, geçti" if gecti else "düzeltilemedi", "\n".join((son_kapi or {}).get("kanit", [])[-6:])[:1500]))
    try:
        c = model.sohbet([{"role": "system", "content": ISTEM}, {"role": "user", "content": ist}], dusunme="low", butce=512, en_cok=1024,
                         sure=120, json_kip=True)
        j = json_cikar(c.icerik) or {}
    except Exception as e:      # noqa: BLE001 — ders çıkmazsa iş etkilenmez
        log.info("ders çıkarılamadı: %s", e)
        return []
    eklenen = []
    for d in (j.get("dersler") or [])[:2]:
        if not isinstance(d, dict):
            continue
        iz = re.sub(r"\s+", " ", str(d.get("iz") or "")).strip()
        gordu = re.sub(r"\s+", " ", "\n".join(list(ilk_kapi.get("eksikler") or []) + list((son_kapi or {}).get("kanit") or []))).lower()
        if not 8 <= len(iz) <= 120 or iz.lower() not in gordu:      # izi gerçekten çıktıda olmayan ders yazılmaz
            continue
        if ekle(d.get("kural"), is_.get("tur") or "", is_.get("id") or "", profil=profil, iz=iz, disla=str(d.get("degil") or "")[:80]):
            eklenen.append(str(d["kural"]))
    return eklenen

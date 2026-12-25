"""2.1 — Çalışma motoru: TEK çalışkan ajan + önce KESİN kapı + kabul listesi + kademe merdiveni (araştırma 21.12.2026).

2.0'dan farkları (kaynaklar sistem/belgeler'de):
* «Bitti» kararını yalnız KESİN kanıt verir: kullanıcının doğrulama komutları, gizli test, iş başında var olan ve DEĞİŞMEMİŞ proje
  testleri, tür kontrolleri (PDF / Word / Excel / video / kaynak bağlantısı / yabancı harf). Ajanın o işte yazdığı test yalnız destek;
  var olan bir test değiştirilir / silinir / atlatılırsa iş KALIR (ölçümlerde ajanlar testleri düzenleyip kendini geçiriyor).
* Kapı ÖNCE koşar. Hepsi kesin geçtiyse kontrol turu yok (boşa model çağrısı yok). Kanıtsız madde kaldıysa yalnız onlar için hedefli
  tur: ajan her madde için bir doğrulama komutu verir, komutu MOTOR çalıştırır. Hâlâ kanıtsız olan → denetçi (aynı model 2 temiz
  örnek + farklı aileden ek denetçi; birebir alıntı programla aranır; anlaşmazlık → «belirsiz»).
* Düşünme seviyesi adıma göre: Kademe 1 low, düzeltme high, temiz oturum xhigh (low ajan işlerinde high kadar başarılı, çok hızlı).
* En iyi hâl korunur: sonraki deneme bozarsa iş en iyi hâline döner. Bağlam %70'i geçince motor devir notuyla yeni oturum açar
  (OpenCode V1 yerel modelde kendiliğinden sıkıştırmıyor). İş klasörü dışına dokunulan dosyalar önceden yedeklenir ve raporlanır.
* Sonuç sınıfları: Doğrulandı (yalnız kesin) · Teslim — kesin testi yok · Cevap · Doğrulanamadı (kullanıcı bakmalı) · Danışma.
Merdiven: 1 ajan (low) → kapı → 2 aynı oturumda ≤3 düzeltme (high) → 3 temiz oturum + devir notu ≤2 (xhigh) → 4 kritik + testli:
bağımsız ikinci aday → 5 danışman (Claude / Gemini aboneliği, günlük sınırlı).

2.2 (22.12.2026): beceriler (uzmanlık talimatları) bu motora bağlandı — 2.0/2.1'de yalnız eski zincir okuyordu, yeni motor hiç
kullanmıyordu; ders defteri (dersler.py); bağlam devrinde kullanıcının ek talimatı ve kabul listesi artık taşınır; komutlar kendi
Python'umuzla çalışır.

2.3 (22.12.2026) — anayasal kabiliyetler bu motora bağlandı (anayasa.py): satır işaretli düzeltme, uzun çıktının tamamını saklama, tekrara
girince durma, kod haritası, başarılı işten beceri çıkarma; resim için ekran kartı sırası."""
import difflib
import fnmatch
import hashlib
import json
import logging
import os
import queue
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

from . import ayar, basari, beceri, bilgin_mcp, cikti, danisma, dersler, dis_akil, gozcu, guvenlik, hafiza, isnesnesi, kabul, kodcu, kontrol, makbuz, niyet, oncelik, parca, tekrar, yol, yontem
from . import denetci as D
from .ajan import beklenen_ciktilar, cikti_var_mi
from .govde import adim as adim_butce

log = logging.getLogger("ekip.motor")

FREN = {"hizli_sn": 900, "duzeltme_sn": 1200, "temiz_sn": 1500, "is_sn": 1500, "kritik_is_sn": 4200, "parcali_sn": 4200, "duzeltme": 3, "dusunme_deneme": 2,
        "ayni_arac": 4, "ayni_hata": 3, "cagri_sn": 900, "devir": 4, "baglam_orani": 0.82, "komut_sn": 300,
        "dusun_sn": 1500, "hedefli_sn": 150, "zorlanma_sn": 300, "zorlanma_hata": 5, "gorus_sn": 240, "kesim": 5, "takilma_sn": 170}      # dusun_sn: eski ad (sınav / ölçüm araçları okur)

_TAVAN = re.compile(r"(?i)\ben çok (\d{1,2}) ?(?:dk|dakika) (?:uğraş|harca|çalış|sürsün)")


def sure_tavani(metin):
    """2.9.24: «en çok 10 dakika uğraş» → 600 sn. Süreyi yapay zekâ değil program tutar (iş 244: 10 dakikalık iş 23,8 dakika sürdü)."""
    m = _TAVAN.search(metin or "")
    return max(120, min(int(m.group(1)) * 60, 4200)) if m else None


TALIMAT = """Sen kullanıcının kişisel bilgisayarında çalışan yardımcısın. Her zaman Türkçe yaz. İşi gerçekten yap; soru sorma, onay bekleme.
Kurallar:
- İsteği satır satır oku; «yalnız», «tam olarak», «her biri», sayı, biçim ve dosya adı gibi ayrıntıları kaçırma.
- Bitirdiğini söylemeden önce sonucu kendin dene (programı / testi çalıştır, dosyayı aç). Kanıtsız «yaptım» deme.
- Var olan bir dosyayı düzeltirken bilgin_satir_oku ile oku, bilgin_satir_duzenle ile düzelt (işaret tutmazsa yazmaz; yanlış satır bozulmaz). Yeni dosyayı «write» ile yaz.
- Var olan bir işlevi / dosyayı değiştirmeden önce bilgin_kod_haritasi ile onu kimin kullandığına bak; listedeki testleri koş.
- Tablodaki toplam, ortalama, sayım, eşleştirme: kafadan yapma, bilgin_tablo_hesapla kullan. Uyarılarını son cevapta söyle.
- «ÇIKTI UZUN» görürsen gerisini bilgin_cikti_oku ile ara; aynı komutu yeniden koşma.
- Var olan test dosyalarını DEĞİŞTİRME, silme, atlatma (skip / xfail ekleme). Gerekirse yeni test yaz.
- İstekte örnek ve beklenen sonuç varsa («X» → Y) testte beklenen değeri istekten AYNEN yaz; programın bugün verdiği değeri doğru sayma. «Şimdi … yapıyor / kalıyor» sözü düzeltilecek hatadır.
- PDF, Word, Excel, taranmış belge, resim, video için «bilgin_» ile başlayan araçları kullan (senin kendi okuma aracın bunları açamaz).
- İnternetten bilgi gerekiyorsa bilgin_web_ara ve bilgin_web_oku kullan; yalnız gerçekten açtığın kaynağın adresini yaz.
- Kullanıcının notları için bilgin_notlarda_ara / bilgin_not_oku / bilgin_nota_ekle.
- Yapamadığın bir şey varsa açıkça söyle; uydurma.
- Kendi aracın (bilgin_ekip) hata verirse iş ortasında onu onarmaya kalkma: işi başka yoldan bitir, hatayı `python -m bilgin_ekip.iyilestir oneri "…"` ile bırak.
Son mesajında kısaca: ne yaptın, hangi dosyalar, nasıl doğruladın; tasarım işinde ayrıca ne işe yaradığını ve seçimlerinin nedenini bir iki sade cümleyle."""

HEDEFLI = """Kontrol programı şu maddeler için KANIT bulamadı:
%s

Her biri için: (1) gerçekten yapıldı mı bak, eksikse ŞİMDİ tamamla; (2) maddenin karşılandığını gösteren, çalışma klasöründe
çalıştırılabilecek bir doğrulama komutu ver (komutu program çalıştıracak; senin sözüne bakılmaz).
Komut kısa olsun: hazırladığın programı / dosyayı doğrudan çalıştır ya da tek satırlık bir komut yaz. Bunun için yeni denetim betiği YAZMA; en çok birkaç araç çağrısı yap.
En sonda YALNIZ şu biçimde bir JSON bloğu yaz:
```json
{"kanitlar":[{"madde":"M2","komut":"<komut>","beklenen_cikis":0,"beklenen_metin":"<çıktıda geçmesi gereken kısa yazı>"}]}
```"""

TEST_DOSYA = re.compile(r"(^|[\\/])(test_[^\\/]*\.py|[^\\/]*_test\.py|[^\\/]*\.(test|spec)\.[jt]sx?|conftest\.py)$")
TEST_ATLAT = re.compile(r"@pytest\.mark\.(skip|xfail)|pytest\.skip\(|unittest\.skip|\.skip\(|xit\(|it\.skip|describe\.skip")
URL_RX = re.compile(r"https?://[^\s)\]>\"'`]+")


VERI_UZANTI = (".json", ".csv", ".db", ".sqlite", ".sqlite3", ".txt", ".log", ".dat")
DUZENLEYEN = ("write", "edit", "patch", "multiedit", "bilgin_satir_duzenle")
TEKRAR_ISTENDI = re.compile(r"(?i)\b\d+\s*(kez|kere|defa|kopya|satır|satir)\b.{0,40}\b(yaz|tekrar|doldur|üret)|tekrar tekrar yaz")      # kullanıcı tekrarı kendisi istedi


class Iptal(Exception):
    pass


class YanlisYol(Exception):
    """Gözcü iki kez yanlış yol gördü; iş bırakılır."""


# ------------------------------------------------------------------ yardımcılar
def _ortam():
    from .araclar import komut_ortami
    return komut_ortami()


# 2.5.6: opencode bağlamı sıkıştırınca kendi iç özetini ve «devam et» sözünü de yazı diye verir; kullanıcı «## Objective … Next Move» görüyordu
_IC_OZET = re.compile(r"(?m)^#{1,4}\s*(Objective|Goal|Work State|Next Move|Next Steps|Relevant Files|Important Details)\b")
_IC_SOZ = re.compile(r"(?i)^\s*(continue if you have next steps|stop and ask for clarification)")


def kullanici_gibi(dosyalar, kanitlar):
    """2.5.6 (24.12.2026, iş 50): sayfanın kendi denemesi geçiyor ama gerçek sayfada hiçbir komut çalışmıyordu (deneme ayrı, hazır bir başlangıç kullanıyordu).
    Yazı kutusu / düğmesi olan sayfa, boş hâliyle açılıp kullanıcı gibi denenmeden «bitti» sayılmaz. Döner: [(ad, geçti, kanıt)]."""
    l = []
    for p in [x for x in dosyalar if str(x).lower().endswith((".html", ".htm"))][:3]:
        try:
            y = Path(p).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "BILGIN_TEST" not in y or not re.search(r"(?i)<(input|textarea|select)\b", y) or (Path(p).parent / "v86.wasm").is_file():
            continue
        ad = os.path.basename(p)
        k = [x for x in kanitlar if "uzman.html dene" in str(x.get("komut")) and ad in str(x.get("komut"))]
        if k and "HEPSİ OLDU" in str(k[-1].get("cikti")):
            l.append(("Kullanıcı gibi deneme «%s»" % ad, True, "boş açılıştan başlayıp denendi"))
        else:
            l.append(("Kullanıcı gibi deneme «%s»" % ad, False, ("son denemede olmayan adım var: " + str(k[-1].get("cikti"))[:500]) if k else
                      "yapılmadı. İsteğin adımlarını boş açılıştan başlayarak dene: python -m bilgin_ekip.uzman.html dene %s \"yaz=…\" \"tus=Enter\" \"gor=…\" \"yenile\" \"gor=…\"" % ad))
    return l


_YAZILI = re.compile(r"(?i)\b((?:(?:on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin|milyon|buçuk|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz)\s+){1,5})(santim\w*|milim\w*|metre\w*|derece\w*|volt\w*|amper\w*|vat\w*|lira\w*|kilo\w*|gram\w*|newton\w*|litre\w*|dakika\w*|saat\w*|saniye\w*)")


def ic_temizle(c):
    """2.7.3 (iş 145): cevap eksiksizdi (tork 0,191 N·m, 6,25 A, 300 devir) ama başlıklarında «(M4–M7)» geçtiği için baştan özetletildi, sayıların hepsi uçtu.
    İç işaretler atılır, anlatım olduğu gibi kalır."""
    c = re.sub(r"[ \t]*[(\[]\s*M\d{1,2}(?:\s*(?:[–—,-]|ve)\s*M?\d{1,2})*\s*[)\]]", "", c or "")
    c = re.sub(r"(?m)^(\W*)M\d{1,2}(?:\s*[–-]\s*M?\d{1,2})?\s*[—–:.)-]+\s*", r"\1", c)
    b = [x for x in re.split(r"\n{2,}", c) if not re.match(r"(?i)\W*(düzeltiyorum|önceki (yanıt|mesaj)|doğrulama\b|kanıt\b|denetim sonucu|dosya zaten)", x) and not _DENETCIYE.search(x)]
    c = re.sub(r"\*\*(.+?)\*\*", r"\1", "\n\n".join(b), flags=re.S)
    return duz_yazi(re.sub(r"`([^`\n]*[\\/])?([^`\n\\/]+)`", r"\2", c)).strip()


def yazili_sayi(cevap, kaynak):
    """2.7.2 (iş 141): «rakam yazma» denince 60 milimetre «tam otuz santimetre» olmuştu. Yazıyla verilmiş ölçü kaynakta aynen yoksa kabul edilmez."""
    k = re.sub(r"\s+", " ", str(kaynak).lower())
    return [m[0] for m in _YAZILI.finditer(cevap or "") if re.sub(r"\s+", " ", (m[1] + m[2][:4]).lower()) not in k]


_ANLATIM = re.compile(r"(?i)\b(açıkla\w*|anlat\w*|teslim\w* (?:metn|yazı|söz)\w*|cevap\w*|ne işe yara\w*|dikkat ed\w*|gerekçe\w*|neden (?:böyle|bu şekilde)|bilgi ver\w*|söylen\w*|belirtil\w*)")
_DENETCIYE = re.compile(r"\*\*M\d|(?i:doğrulama komutu|her madde için)|\bM\d{1,2}\b\W{0,4}(:|\[|→|-|–)|\bKanıt:|denetçi|her madde karşılan|## (Objective|Work State)"
                        r"|\"kanitlar\"\s*:|(?i:kabul listesi)|\bM\d{1,2}\b[^\n]{0,80}[✓✔✅]|(?i:\b(?:tüm|bütün|her) madde\w* (?:doğrulan|karşılan|geç|tamam)|önceki yanıtım|temiz bir yanıt|doğrulama (?:script|betiğ|betik))")


def kodlama_duzelt(yollar):
    """2.5.7 (iş 78): PowerShell / Not Defteri kodlamasıyla (cp1254, UTF-16) yazılmış YENİ yazı dosyası UTF-8'e çevrilir; yoksa telefonda ve tarayıcıda «ı, ş, ğ» bozuk görünür.
    Kullanıcının önceden var olan dosyasına dokunulmaz (çağıran ayıklar). Döner: çevrilenler."""
    l = []
    for p in yollar:
        p = Path(p)
        if p.suffix.lower() not in (".md", ".txt", ".html", ".htm", ".csv", ".json", ".css", ".js", ".py", ".svg", ".srt", ".xml"):
            continue
        try:
            h = p.read_bytes()
            if len(h) > 20_000_000:
                continue
            if h[:2] in (b"\xff\xfe", b"\xfe\xff"):
                t = h.decode("utf-16")
            else:
                try:
                    h.decode("utf-8")
                    continue
                except UnicodeDecodeError:
                    t = h.decode("cp1254")
                if "\x00" in t or not re.search("[ıİşŞğĞçÇöÖüÜ]", t):
                    continue
            p.write_bytes(t.encode("utf-8-sig" if p.suffix.lower() == ".csv" else "utf-8"))
            l.append(str(p))
        except (OSError, UnicodeError):
            continue
    return l


def duz_yazi(c):
    """2.5.7 (iş 70): «## Cevap / ### Hesap:» gibi başlık işaretleri telefonda sesli okunuyor ve çirkin duruyor. Yazıya dokunmaz, yalnız işareti atar; kod varsa hiç dokunmaz."""
    if not c or "```" in c:
        return c
    c = re.sub(r"(?m)^[ \t]*(?:-{3,}|\*{3,}|_{3,})[ \t]*\n?", "", c)      # 2.7.5: «---» çizgisi telefonda anlamsız duruyor
    if not re.search(r"(?m)^#{1,6} ", c):
        return re.sub(r"\n{3,}", "\n\n", c)
    c = re.sub(r"(?im)^#{1,6} *\**(?:cevap|yanıt|sonuç|özet)\**:? *$\n*", "", c)
    c = re.sub(r"(?m)^#{1,6} +(.+?) *#* *$", lambda m: m.group(1) if m.group(1).endswith((":", ".", "?", "!")) else m.group(1) + ":", c)
    return re.sub(r"\n{3,}", "\n\n", c).strip()


_DENEME_ADI = re.compile(r"(?i)^(test|deneme|kopya|gecici|geçici|tmp|temp)[_-]?\d*\.(xlsx|xlsm|docx|pptx|pdf|csv|txt|png|jpg|html)$|-gorunum-\d+\.png$|^cikis\.txt$|^hata\.txt$")


def teslimlik(yollar, istek=""):
    """2.5.7 (iş 58): ajanın kendi deneme kopyaları (test.xlsx … test4.xlsx, …-gorunum-1.png) telefona gitmez. İstekte adı geçen ya da tek ürün olan kalır."""
    ist = (istek or "").lower()
    kalan = [p for p in yollar if not _DENEME_ADI.search(os.path.basename(p)) or os.path.basename(p).lower() in ist]
    return kalan or list(yollar)


def _metin_oku_(p):
    return Path(p).read_text(encoding="utf-8-sig", errors="replace")


def _tam_cikti(s):
    try:
        return cikti.tamami(s) or s
    except Exception:      # noqa: BLE001
        return s


_ISLEM_SOZU = re.compile(r"(?i)\b(iş tamamlandı|bülten (?:tamamlandı|hazır|bir önceki)|rapor hazır|adım kalmadı|tek tek açarak|doğrulandı|doğruladım|başka bir istek|söylemen yeterli|söylemeniz yeterli|bu ortamda mevcut değil|yalnızca cevap olarak)")


def _ingilizce_paragraf(s):
    """Baştan sona İngilizce kalmış ara söz («The results match hand calculations…») atılır; Türkçe yazı yeterince uzunsa (iş 88)."""
    from .isci import _ING
    l = re.split(r"(\n+)", s or "")
    atla = {i for i, x in enumerate(l) if len(x) > 25 and not re.search(r"[çğıöşüÇĞİÖŞÜ`]|https?://", x) and (len(_ING.findall(x)) >= 2 or re.match(r"(?:The|Now|Let me|I |I'll|All|This|Next)\b", x)) and re.search(r"\b(the|is|are|now|with|for|to|and|match|let)\b", x)}
    y = "".join(x for i, x in enumerate(l) if i not in atla).strip()
    return y if atla and len(y) >= 80 and re.search(r"[çğışÇĞİŞ]", y) else s


def asil_metin(s):
    """«Bağlantıları doğruladım. Bülten hazır: --- # BÜLTEN … --- İş tamamlandı, özet: …» → yalnız bülten. Emin değilse yazıya dokunmaz (iş 87)."""
    s = _ingilizce_paragraf(s)
    m = re.search(r"(?m)^#{1,2} \S", s or "")
    if not m or len(s) < 1200:
        return s
    on, g = s[:m.start()], s[m.start():]
    if len(on) > 500 or on.strip() and not (_ISLEM_SOZU.search(on) or re.search(r":\s*(?:-{3,}\s*)?$", on.strip())):
        on, g = "", s
    l = re.split(r"(?m)^-{3,}[ \t]*$", g)
    while len(l) > 1 and not re.search(r"(?i)okunama|açılama|ulaşılama|alınama", l[-1]) and (not l[-1].strip() or len(_ISLEM_SOZU.findall(l[-1])) >= 2 and sum(map(len, l[:-1])) > 1.2 * len(l[-1])):
        l.pop()
    y = "---".join(l).strip().rstrip("-").strip()
    return y if len(y) >= .45 * len(s) else s


def yalin_yazi(parcalar, son_arac=0):
    """Ajanın yazdıklarından işin sahibine gidecek olanı: iç özetler atılır; son araçtan SONRAKİ yazı asıl cevaptır
    («şimdi şunu deneyeyim» gibi ara sözler değil). Son yazı çok kısa, öncekiler doluysa (önce rapor, sonra «bitti») hepsi verilir."""
    temiz = lambda l: [x for x in l if x and x.strip() and len(_IC_OZET.findall(x)) < 2 and not _IC_SOZ.search(x)]
    hepsi, son = temiz(parcalar), "\n".join(temiz(parcalar[son_arac:])).strip()
    if len(son) >= 200:
        return son
    dolu = [x for x in temiz(parcalar[:son_arac]) if len(x) >= 400]
    if son and not dolu:
        return son
    return "\n".join(dolu[-2:] + ([son] if son else [])).strip() or "\n".join(hepsi[-2:]).strip()


def _ozet(x):
    return hashlib.sha1(json.dumps(x, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:16]


def _kaynak_klasorleri(metin, calisma):
    """2.9.11 (iş 210): Egemen programın klasörünü kopyalayıp yalnız jarvis.py'yi düzeltti; kontrol, hiç dokunmadığı linux.html yüzünden işi 10 dakika geri çevirdi.
    İş metninde adı geçen klasörler ve «N numaralı iş» klasörleri; oradan aynen gelen dosyalar denetlenmez. Döner: {(ad, boy): [yol…]}"""
    m = str(metin or "")
    l = [x.strip().rstrip(".,;:)\"'»") for x in re.findall(r"(?:[A-Za-z]:\\|/(?:home|mnt|tmp|Users)/)[^\s\"'<>|«»]+", m)] + [str(ayar.ISLER / n) for n in re.findall(r"\b(\d{1,6})\s+numaralı\s+iş", m)]
    d, say, kend = {}, 0, os.path.normcase(os.path.abspath(str(calisma)))
    for k in dict.fromkeys(l):
        k = k if os.path.isdir(k) else os.path.dirname(k)
        if not k or not os.path.isdir(k) or len(Path(k).parts) < 3 or os.path.normcase(os.path.abspath(k)).startswith(kend):
            continue
        for kok, kl_, ds in os.walk(k):
            kl_[:] = [x for x in kl_ if x not in (".git", "node_modules", "__pycache__", ".gradle", "build", ".venv")]
            for x in ds:
                say += 1
                if say > 6000:
                    return d
                try:
                    d.setdefault((x, os.path.getsize(os.path.join(kok, x))), []).append(os.path.join(kok, x))
                except OSError:
                    pass
    return d


def _aynisi_var(p, kaynak):
    try:
        l = kaynak.get((os.path.basename(p), os.path.getsize(p))) or []
        if not l:
            return False
        with open(p, "rb") as f:
            v = f.read()
        for x in l[:20]:
            with open(x, "rb") as f:
                if f.read() == v:
                    return True
    except OSError:
        pass
    return False


DERLEME_ARTIGI = re.compile(r"[\\/](\.gradle|\.kotlin)[\\/]|[\\/]build[\\/](reports|intermediates|tmp|kotlin|generated|test-results|outputs[\\/]logs)[\\/]")


def _atla(p):
    if DERLEME_ARTIGI.search(str(p)):      # 2.9.2 (iş 199): Gradle'ın kendi raporu «yarım bırakılmış iş, açılmamış bağlantı» sayıldı, çalışan uygulama kontrolden döndü
        return True
    return ".git" in p.parts or "node_modules" in p.parts or "__pycache__" in p.parts or ".pytest_cache" in p.parts


def _anlik(kl):
    """Klasördeki dosyaların içerik özeti (değişeni bulmak için). Büyük dosyalarda yalnız boy + zaman."""
    d = {}
    kl = Path(kl)
    if not kl.is_dir():
        return d
    for p in kl.rglob("*"):
        if not p.is_file() or _atla(p):
            continue
        try:
            st = p.stat()
            d[str(p)] = (st.st_size, st.st_mtime) if st.st_size > 2_000_000 else hashlib.sha1(p.read_bytes()).hexdigest()
        except OSError:
            continue
    return d


def _test_ozeti(kl):
    """İş başında var olan test dosyalarının SHA-256 özeti (test oyununu yakalamak için)."""
    d = {}
    for p in Path(kl).rglob("*") if Path(kl).is_dir() else []:
        if p.is_file() and not _atla(p) and TEST_DOSYA.search(str(p)):
            try:
                d[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
            except OSError:
                pass
    return d


def _yazi_dosyasi(p):
    """Uzantısı tanınmayan ama içi düz yazı olan dosya (KiCad şeması, SVG, Arduino…). 2.5.8 (iş 96): denetçiye «ikili dosya» deniyordu, şemayı hiç görmedi."""
    try:
        with open(p, "rb") as f:
            v = f.read(4096)
        v.decode("utf-8")
        return bool(v) and b"\0" not in v
    except UnicodeDecodeError as e:
        return e.start > 4000      # yalnız sondaki harf ikiye bölünmüş
    except OSError:
        return False


_ACTIM = re.compile(r"(?i)\b(?:aç|başlat|çalıştır)(?:tım|dım|tim|dım|ıldı|ildi|ildı)\b")


def acilmadi_notu(cevap, adimlar):
    """2.5.9 (iş 110): açma komutu «✘» verdiği hâlde «başlattım» denildi. Programın kendi gördüğü cevabın başına yazılır."""
    k = [x for x in adimlar or [] if re.search(r"bilgin_ekip\.masa\s+(?:ac|baslat|calistir)\b", str(x.get("hedef") or ""))]
    if not k or any("✔" in str(x.get("cikti") or "") for x in k) or not _ACTIM.search(cevap or "") or (cevap or "").startswith("⚠ Açma"):
        return cevap
    s = re.search(r"✘\s*(.{3,160})", str(k[-1].get("cikti") or ""))
    return ("⚠ Açma komutu sonuç vermedi%s. Aşağıdaki «açtım» sözüne güvenmeyin; pencere önceden de açık olabilir.\n\n" % (" (%s)" % s[1].strip(" .") if s else "")) + cevap if s else cevap


BIR_DAHA = re.compile(r"(?i)\b(?:\d+|iki|üç|dört|beş|on|birkaç)\s*(?:kez|kere|defa)\b|\btekrar\w*|\byeniden\b|\bbir daha\b|\bher (?:dakika|saat|gün)")      # kullanıcı dosyanın birden çok çalışmasını kendisi istedi
_TURLER = ((r"video", (".mp4", ".mkv", ".mov", ".webm", ".avi")), (r"ses|müzik|mp3", (".mp3", ".wav", ".ogg", ".m4a", ".flac")), (r"resim|görsel|fotoğraf|png|jpg", (".png", ".jpg", ".jpeg", ".webp", ".svg")),
           (r"pdf", (".pdf",)), (r"excel", (".xlsx", ".xlsm")), (r"word", (".docx",)), (r"powerpoint|sunum|slayt", (".pptx",)))


def _tur_maddesi(metin, dosyalar):
    """Yalnız «ürün bir … dosyasıdır» diyen maddeyi programın kendisi karara bağlar. İçinde başka şart (süre, konu, sayı) varsa karışmaz."""
    t = re.sub(r"\s+", " ", (metin or "").lower().replace("i̇", "i")).strip(" .")
    m = re.fullmatch(r"(?:teslim edilen |üretilen |hazırlanan |oluşturulan |istenen )?(?:ürün|çıktı|sonuç|teslimat|dosya),? (?:tek )?(?:bir )?(\w+)(?: (?:dosyası|belgesi|biçimi))?(?:nda|ında)?(?:dır|dir|dur|dür| olmalı| olarak teslim edil\w+)?", t)
    if not m:
        return ""
    for ad, uz in _TURLER:
        if re.fullmatch(ad, m[1]):
            y = [p for p in dosyalar if str(p).lower().endswith(uz) and os.path.isfile(p) and os.path.getsize(p) > 200]
            return "%s (%d KB)" % (os.path.basename(str(y[0])), os.path.getsize(y[0]) // 1024) if y else ""
    return ""


_GORUNTU = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".png", ".jpg", ".jpeg", ".webp", ".gif")


def _goruntude_yazi(p, deger):
    """Resimde / videoda görünen yazı, harf harf okunarak aranır (OCR). Döner: (True | None, kanıt); okunamaması «yok» demek değildir."""
    import difflib
    import tempfile
    from . import medya
    sade = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower().replace("i̇", "i").translate(str.maketrans("ıİğĞüÜşŞöÖçÇâîû", "iigguussooccaiu")))      # noqa: E731
    ara = sade(deger)
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
                l = [p]
            else:
                subprocess.run([medya.ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(p), "-vf", "fps=%.4f,scale='min(960,iw)':-2" % min(2, 24 / max(1, medya.sure_sn(p) or 1)), "-frames:v", "24", os.path.join(t, "k%03d.jpg")],
                               capture_output=True, timeout=180, creationflags=0x08000000 if ayar.WINDOWS else 0)
                l = sorted(Path(t).glob("*.jpg"))
            for r in l:
                o = medya.ocr(r)
                if o is None:
                    break
                y = sade("".join(o))
                if ara and (ara in y or any(difflib.SequenceMatcher(None, ara, y[i:i + len(ara)]).ratio() > .85 for i in range(0, max(1, len(y) - len(ara) + 1)))):
                    return True, "«%s» görüntüsünde «%s» okundu" % (p.name, deger[:60])
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return None, "«%s» görüntüsünde «%s» yazısı programla okunamadı (yok demek değil)" % (p.name, deger[:60])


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


def profil_sec(is_):
    """İşin türüne göre araç alt kümesi. Emin değilse geniş."""
    if not ayar.duzenek("profil"):
        return "genis"
    tur = is_.get("tur") or "otomatik"
    t = {"kod": "kod", "belge": "belge", "not": "belge", "arastirma": "arastirma", "medya": "medya", "ses": "medya"}.get(tur)
    if t:
        return t
    m = (is_.get("metin") or "").replace("İ", "i").replace("I", "ı").lower()
    if re.search(r"\b(bilgisayar(ım|ımda|ımdan|da|dan)?|tarayıcı\w*|pencere\w*|not defteri\w*|sekme\w*|ekran(ım|ımda|da)?|sayfa\w*)\b.{0,80}\b(aç|kapat|gir|yaz|ara(?!şt)|göster)\w*", m) and not re.search(r"\.html?\b|\baraştır|\b(yap|hazırla|oluştur|çiz|tasarla|indir|özetle|kodla|programla|kur)\w*", m):
        return "genis"      # 2.5.8 (iş 89-90): «YouTube sayfasını kapat» video işi sanılıyordu
    if re.search(r"\.html?\b", m) and not re.search(r"\b(araştır|internette|video|resim üret|seslendir)", m):
        return "kod"      # 2.5.8 (iş 95): tek dosyalık sayfa işine masaüstü araçları da yükleniyor, bağlamın yarısı baştan doluyordu
    if re.search(r"\b(video|klip|ses kaydı|seslendir|resim|resmi|fotoğraf|youtube|afiş|görsel|logo|illüstrasyon|altyazı)\w*", m) and not re.search(r"\.(py|js|ts|cs)\b", m):
        return "medya"
    if re.search(r"\b(araştır|internette|kaynak|haber|güncel|web)\w*", m) and not re.search(r"\.(py|js|ts)\b|\bkod\b", m):
        return "arastirma"
    if re.search(r"\.(py|js|ts|cs|cpp|java|go|rs)\b|\b(program|betik|script|fonksiyon|hata ayıkla|test)\w*", m):
        return "kod"
    if re.search(r"\.(pdf|docx?|xlsx?|pptx?)\b|\b(rapor|belge|dilekçe|tablo|sunum|word|excel)\w*", m):
        return "belge"
    return "genis"


# 2.5.8 (24.12.2026, ölçüldü): dört hazır sunucunun 35 aracı her oturumun başına ~9 bin birim ekliyordu; 49 binlik bağlamın yarısı iş başlamadan doluyor, ajan 15-20 adımda bir
# «bağlam doldu» deyip her şeyi unutarak yeniden başlıyordu (iş 95: 9 oturumun 8'i). Sunucu yalnız işin sözünde gereği varsa açılır; ajan «arac_grubu_iste» derse hepsi açılır.
HAZIR_GEREK = {
    "masaustu": r"masaüst|\bpencere|\bekran|tıkla|\bfare\b|klavye|not defteri|tarayıcı|sekme|youtube|bilgisayar(ı|ım|ımı|ımda|da|daki|ımdaki)?\b|uygulamayı aç|programı(nı)? (aç|kapat|başlat)|hesap makinesi",
    "git": r"\bgit\b|github|gitlab|\bcommit|\brepo",
    "context7": r"kütüphane|kitaplı[kğ]|framework|\breact|\bvue\b|angular|django|flask|fastapi|next\.?js|tailwind|node\.?js|\bnpm\b|\bapi\b.{0,30}(belge|sürüm)|context7",
    "getir": r"getir_fetch|mcp",
}


def hazir_gerekli(ad, metin):
    return metin is None or ad not in HAZIR_GEREK or bool(re.search(HAZIR_GEREK[ad], metin.replace("İ", "i").replace("I", "ı").lower()))


def mcp_tarifi(is_id, klasor, profil="genis", kart=None, kisa=None, metin=None):
    """OpenCode'a verilecek MCP sunucuları: Bilgin'in kendi araçları (profile göre) + ayarda açık hazır sunucular."""
    m = {"bilgin": bilgin_mcp.tarif(is_id, klasor, profil, kart, kisa)}
    if profil in ("kod", "belge") and profil != "genis":
        izinli_hazir = {"git", "context7", "getir"} if profil == "kod" else {"getir"}
    else:
        izinli_hazir = None
    try:
        from .mcp_kopru import Kopru
        for ad, t in ((ayar.oku().get("mcp") or {}).get("sunucular") or {}).items():
            if not t.get("etkin") or not t.get("komut"):
                continue
            if izinli_hazir is not None and ad not in izinli_hazir:
                continue
            if profil != "hepsi" and not hazir_gerekli(re.sub(r"[^a-z0-9_]", "_", ad.lower()), metin):
                continue
            try:
                k = Kopru._komut(Kopru.__new__(Kopru), t)
            except Exception:      # noqa: BLE001  (kurulu değil)
                continue
            m[re.sub(r"[^a-z0-9_]", "_", ad.lower())] = {"type": "local", "enabled": True, "command": k, "timeout": 600000,
                                                          "environment": dict({kk: Kopru._gizli(v) for kk, v in (t.get("ortam") or {}).items()},
                                                                              PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")}
    except Exception:      # noqa: BLE001
        log.warning("hazır MCP sunucuları eklenemedi", exc_info=True)
    return m


# ------------------------------------------------------------------ tek OpenCode çalıştırması
class Calisma:
    def __init__(self):
        self.metin, self.araclar, self.hatalar, self.stderr = [], [], [], ""
        self.son_arac = 0      # son (iş yapan) araçtan önceki yazı sayısı
        self.oturum, self.cikis, self.durma, self.sure = None, None, "", 0.0
        self.vekil = {}
        self.gezilen = set()
        self.tikanma = []
        self.buyuk, self.buyuk_ad = {}, ""
        self.okunan = {}      # dosya → değişmeden okunan toplam harf
        self.son_hatalar, self.son_dusunce = [], ""

    def yazi(self):
        return yalin_yazi(self.metin, self.son_arac)


class Tikanma:
    """Gölge kip (ilk hafta yalnız KAYIT, kesme yok): salınım (aynı dosya A→B→A→B) ve yakınsamama (son 3 test koşusunda kalan
    hatalar azalmıyor). İlerleyen bekleme sayılmaz (yalnız yazma ve test çıktısına bakılır)."""

    def __init__(self):
        self.durumlar = {}
        self.testler = []
        self.kayit = []

    def yazma(self, yol):
        try:
            h = hashlib.sha1(Path(yol).read_bytes()).hexdigest()[:10]
        except OSError:
            return
        l = self.durumlar.setdefault(yol, [])
        l.append(h)
        if len(l) >= 4 and l[-1] == l[-3] and l[-2] == l[-4] and l[-1] != l[-2]:
            self._ekle("salinim", "«%s» iki hâl arasında gidip geliyor" % os.path.basename(yol))
        return tekrar.salinim(l) and ayar.duzenek("tekrar_durdur")      # 2.3: üçüncü gidiş gelişte deneme durur

    def test(self, cikti):
        m = re.findall(r"(?m)^(?:FAILED|ERROR)\s+(\S+)", cikti or "")
        n = re.search(r"(\d+) failed", cikti or "")
        if not m and not n:
            return
        self.testler.append((frozenset(m), int(n.group(1)) if n else len(m)))
        if len(self.testler) >= 3:
            a, b, c = self.testler[-3:]
            if c[1] >= b[1] >= a[1] > 0:
                self._ekle("yakinsamama", "son 3 test koşusunda kalan hata %d → %d → %d" % (a[1], b[1], c[1]))

    def _ekle(self, tur, aciklama):
        if ayar.duzenek("tikanma_kaydi") and not any(x["tur"] == tur and x["aciklama"] == aciklama for x in self.kayit):
            self.kayit.append({"tur": tur, "aciklama": aciklama, "zaman": time.strftime("%H:%M:%S"), "kesilirdi": True})


def opencode(b, mesaj, klasor, oturum=None, dusun=False, sure=900, sinav=False, adim=None, profil="genis", kilit_blok=""):
    """OpenCode'a bir mesaj verir (oturum verilirse aynı sohbette devam). adim: govde.BUTCE anahtarı (ajan / duzeltme / temiz).
    Döner: Calisma."""
    oc = kodcu.yol()
    if not oc:
        raise RuntimeError("OpenCode kurulu değil (KUR.cmd → platform hazırlığı).")
    kl = Path(klasor)
    kl.mkdir(parents=True, exist_ok=True)
    adim = adim or ("temiz" if dusun else "ajan")
    seviye, butce, en_cok = adim_butce(adim)
    k = [oc, "run", "--format", "json", "--auto", "--pure", "--dir", str(kl), "--title", "Bilgin %s" % b.is_id]
    if oturum:
        k += ["--session", oturum]
    mesaj = guvenlik.gizli_temizle(mesaj)
    uzun = len(mesaj) > 20000      # Windows komut satırı en çok 32.767 harf: uzun istek (yapıştırılmış belge vb.) standart girişten verilir
    k += [] if uzun else ["--", mesaj]
    if ayar.WINDOWS and oc.lower().endswith(".cmd"):
        k = ["cmd", "/c"] + k
    c = Calisma()
    kilit = kabul.kilit_klasoru(b)
    vekil = kodcu.Vekil(ayar.oku()["model"]["adres"], seviye=seviye, butce=butce, en_cok=en_cok, sure=min(FREN["cagri_sn"], max(60, int(sure))),
                        hedef_kilidi=kilit_blok, is_klasoru=kl, yedek_klasor=kilit / "yedek", cikti_klasor=cikti.klasor(b.calisma), kart=getattr(b, "kart", None),
                        tekrar_serbest=bool(TEKRAR_ISTENDI.search(mesaj[:12000])), sira=lambda: oncelik.yol_ver(b))
    vekil.baglam = int(ayar.oku()["model"].get("baglam") or 65536)
    kisa = None      # 2.5: işe en uygun araçlar önde. 2.5.8: liste iş boyunca aynı kalır (düzeltmede 28 aracın hepsi yükleniyordu)
    if ayar.duzenek("arac_kisa") and profil != "hepsi" and not sinav:
        if b.__dict__.get("kisa_profil") != profil:
            b.kisa_profil, b.kisa_arac = profil, bilgin_mcp.kisa_liste(profil, mesaj + "\n" + kilit_blok)
        kisa = b.kisa_arac
    mcp = None if sinav and os.environ.get("BILGIN_MCP_KAPALI") else mcp_tarifi(b.is_id, kl, profil, vekil.adres + "/_bilgin/kart", kisa, b.__dict__.get("is_metni"))
    t0 = time.time()
    p = None
    try:
        p = isnesnesi.baslat(k, cwd=str(kl), stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE if uzun else subprocess.DEVNULL,
                             env=dict(kodcu.ortam(adres=vekil.adres, mcp=mcp, disari=True), BILGIN_GECE="1" if getattr(b, "gece_denemesi", False) else "0"))
        if uzun:
            threading.Thread(target=_girise_yaz, args=(p, mesaj), daemon=True).start()
        _izle(b, p, c, sure, vekil)
    finally:
        if p is not None:
            isnesnesi.kapat(p)
        vekil.kapat()
    c.sure = time.time() - t0
    c.vekil = dict(vekil.ist)
    c.son_dusunce = (sorted(list(vekil.dusunceler.values())[-4:], key=len) or [""])[-1]      # 2.9.7: devir notuna girer
    return c


def _girise_yaz(p, mesaj):
    try:
        p.stdin.write(mesaj.encode("utf-8") if not getattr(p.stdin, "encoding", None) else mesaj)
        p.stdin.close()
    except (OSError, ValueError):
        pass


def _satirlar(boru, kesildi, bekle=6):
    """2.9.21 (iş 234): ajan öldürüldükten sonra bile, arkada bıraktığı bir program boruyu açık tutarsa okuma sonsuza dek bekliyordu; iş de, güncelleme de bitmedi.
    Satırları ayrı kolda okur; kesildikten «bekle» saniye sonra boru kapanmadıysa bırakır."""
    q = queue.Queue()

    def oku():
        try:
            for x in boru:
                q.put(x)
        except (OSError, ValueError):
            pass
        q.put(None)
    threading.Thread(target=oku, daemon=True).start()
    t = None
    while True:
        try:
            x = q.get(timeout=.5)
        except queue.Empty:
            if kesildi():
                t = t or time.time()
                if time.time() - t > bekle:
                    log.warning("ajan kesildi ama arkada kalan bir program çıktısını tutuyor; beklenmiyor")
                    return
            continue
        if x is None:
            return
        yield x


def _izle(b, p, c, sure, vekil=None):
    hata_ok = threading.Thread(target=lambda: setattr(c, "stderr", p.stderr.read().decode("utf-8", "replace")), daemon=True)
    hata_ok.start()
    durdur = {"neden": ""}
    tik = Tikanma()
    baglam = int(ayar.oku()["model"].get("baglam") or 65536)

    def kes(neden):
        if not durdur["neden"]:
            durdur["neden"] = neden
            isnesnesi.oldur(p)
    from . import nobet
    bas_an, son_arac_bitti = oncelik.an(b), [0.0]

    def bekci():      # ajan uzun süre sessiz kalsa da (model düşünürken) «Durdur» bir saniyede işlesin
        while p.poll() is None and not durdur["neden"] and not durdur.get("bitti"):
            if b.iptal:
                kes("iptal")
                return
            if getattr(b, "yon_dur", None):      # 2.9.38: gözcü yanlış yolu gördü
                kes("yanlis_yol")
                return
            if oncelik.an(b) - bas_an > max(30, int(sure)):      # yol verdiği süre sayılmaz
                kes("sure_siniri")
                return
            if vekil is not None and vekil.acik == 0 and vekil.son_arac[0] in ("bash", "shell") and time.time() - vekil.son > max(FREN["takilma_sn"], vekil.son_arac[1] + 45):
                b.olay("⛔ Son komut geri dönmedi (kapanmayan bir program başlatılmış olabilir); kesildi, başka yoldan sürdürülüyor.")
                kes("komut_takildi")
                return
            if vekil is not None and vekil.acik == 0 and son_arac_bitti[0] > vekil.son and time.time() - son_arac_bitti[0] > 60:      # 2.9.4: araç bitti ama ajan modele dönmüyor (iş 203: her resimden sonra 5 dakika)
                nobet.COZULEN[0] += 1
                nobet.yaz("🔓 Araç bitti ama ajan bir dakikadır sürdürmüyor; oturum yeniden açılıyor, iş kaldığı yerden sürüyor.", b)
                kes("komut_takildi")
                return
            time.sleep(1)
    threading.Thread(target=bekci, daemon=True).start()
    threading.Thread(target=nobet.boru_bekcisi, args=(b, p, vekil, lambda: bool(durdur["neden"])), daemon=True).start()      # 2.9.2: biten komutun arkada kalanı işi bekletmesin
    sayac, hata_sayac, gorulen, son_bildirim, zor = {}, {}, set(), 0.0, []
    try:
        for satir in _satirlar(p.stdout, lambda: bool(durdur["neden"])):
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
                son_arac_bitti[0] = time.time()
                arac = pp.get("tool") or "?"
                if arac not in ("todowrite", "todoread"):
                    c.son_arac = len(c.metin)
                girdi = st.get("input") or {}
                imza = _ozet([arac, girdi])
                if arac in DUZENLEYEN and st.get("status") == "completed":      # 2.9.3: düzeltmeden sonra dosyayı yeniden okumak, yeniden derlemek «aynı adım» değildir
                    sayac.clear()
                sayac[imza] = sayac.get(imza, 0) + 1
                cikti = str(st.get("output") or st.get("error") or "")
                hatali = st.get("status") == "error" or bool(re.match(r"(?i)^(error|hata|traceback|yazılmadı|yazilmadi|yapılmadı|yapilmadi)", cikti.strip())) or \
                    bool(re.search(r"(?i)exit code[: ]+[1-9]|çıkış kodu [1-9]", cikti[:300]))
                hedef = girdi.get("filePath") or girdi.get("path") or girdi.get("yol") or girdi.get("command") or girdi.get("pattern") or girdi.get("url") or ""
                c.araclar.append({"arac": arac, "hedef": str(hedef)[:300], "hata": hatali, "cikti": cikti[:12000 if "web_oku" in arac else 1500]})
                web = bool(re.search(r"web|fetch|ara|oku", arac))
                # iş 87: haber listesindeki bağlantı listenin 20 bininci harfinden sonraysa «açılmamış kaynak» sayılıp bülten 2,3 dakika daha düzeltiliyordu
                for u in URL_RX.findall(json.dumps(girdi, ensure_ascii=False) + " " + (_tam_cikti(cikti)[:1_500_000] if web else "")):
                    c.gezilen.add(u)
                if arac in DUZENLEYEN and hedef:
                    if tik.yazma(hedef if os.path.isabs(str(hedef)) else str(Path(b.calisma) / str(hedef))):
                        b.olay("⛔ Aynı dosya iki hâl arasında gidip geliyor; bu deneme durduruldu.")
                        kes("tekrar_salinim")
                        break
                elif arac in ("bash", "shell"):
                    tik.test(cikti)
                if arac == "write" and hedef:      # 2.5.7 (iş 66): 25 KB'lık dosyayı baştan yazıp «önce oku» hatası almak, bağlam dolunca unutup yeniden yazmak: her tur 80 sn
                    y_ = Path(str(hedef)) if os.path.isabs(str(hedef)) else Path(b.calisma) / str(hedef)
                    n_ = len(str(girdi.get("content") or ""))
                    if n_ > 9000:
                        c.buyuk[str(y_)] = c.buyuk.get(str(y_), 0) + (2 if hatali else 1)      # ilk yazış + bir baştan yazış serbest
                        if c.buyuk[str(y_)] >= 3 and y_.is_file():
                            b.olay("⛔ Uzun dosya baştan yazılıp duruyor; durduruldu, yalnız değişecek yer düzeltilecek.")
                            c.buyuk_ad = y_.name
                            kes("buyuk_yazim")
                            break
                if hedef and arac in ("read", "bilgin_satir_oku", "bilgin_dosya_oku") and not hatali:      # iş 66: değişmeyen 25 KB'lık sayfa 20 kez okundu
                    y_ = str(hedef).lower()
                    c.okunan[y_] = c.okunan.get(y_, 0) + len(cikti)
                    try:
                        boy_ = os.path.getsize(hedef if os.path.isabs(str(hedef)) else str(Path(b.calisma) / str(hedef)))
                    except OSError:
                        boy_ = 0
                    if boy_ > 8000 and c.okunan[y_] > max(70000, 3.5 * boy_):
                        b.olay("⛔ Aynı dosya değişmeden tekrar tekrar okunuyor; durduruldu.")
                        c.buyuk_ad = os.path.basename(str(hedef))
                        kes("tekrar_okuma")
                        break
                elif hedef and arac in DUZENLEYEN:
                    c.okunan.pop(str(hedef).lower(), None)
                nobet.adim_yaz(b.is_id, "%s %s%s" % (arac, str(hedef)[:220], " ✗ " + re.sub(r"\s+", " ", cikti)[:160] if hatali else ""))
                if hatali:
                    h = _ozet(re.sub(r"\d+(\.\d+)?\s*(ms|s|sn)\b", "", cikti[-600:]))
                    hata_sayac[h] = hata_sayac.get(h, 0) + 1
                    if hata_sayac[h] >= FREN["ayni_hata"]:
                        b.olay("⛔ Aynı hata %d kez tekrarlandı; bu deneme durduruldu." % hata_sayac[h])
                        kes("tekrar_hata")
                        break
                zor.append(hatali)      # 2.5.7 (iş 67): KiCad kütüphanesi ararken 15 dk'da birbirinden farklı hatalar; hiçbiri «aynı hata» sayılmıyordu
                if hatali:
                    c.son_hatalar = (c.son_hatalar + [re.sub(r"\s+", " ", cikti.strip())[-160:]])[-3:]
                if not b.__dict__.get("yol_degisti") and oncelik.an(b) - bas_an > FREN["zorlanma_sn"] and len(zor) >= 8 and sum(zor[-12:]) >= FREN["zorlanma_hata"]:
                    b.yol_degisti = True
                    b.olay("⛔ Bu yol tutmuyor (son 12 adımın %d'i hatalı); durduruldu, daha basit bir yol denenecek." % sum(zor[-12:]))
                    kes("zorlanma")
                    break
                if sayac[imza] >= FREN["ayni_arac"]:
                    b.olay("⛔ Aynı adım %d kez aynen tekrarlandı; bu deneme durduruldu." % sayac[imza])
                    kes("tekrar_eylem")
                    break
                if vekil is not None and ayar.duzenek("baglam_devri") and vekil.ist.get("son_istem", 0) > FREN["baglam_orani"] * baglam:
                    b.olay("📚 Bağlam %%%d doldu; motor kısa devir notuyla yeni oturum açacak." % int(100 * vekil.ist["son_istem"] / baglam))
                    kes("baglam_dolu")
                    break
                if time.time() - son_bildirim > 6:
                    son_bildirim = time.time()
                    if b.olay("🔧 %s %s%s" % (arac, str(hedef)[:140], " ✗" if hatali else "")):
                        kes("iptal")
                        break
        try:
            p.wait(20 if durdur["neden"] else None)
        except subprocess.TimeoutExpired:
            isnesnesi.oldur(p)
    finally:
        durdur["bitti"] = True
    hata_ok.join(5)
    c.cikis = p.returncode
    c.durma = durdur["neden"]
    c.tikanma = tik.kayit


def _altyapi_hatasi(c):
    t = " ".join(c.hatalar) + " " + (c.stderr or "")[-2000:]
    return bool(re.search(r"(?i)model sunucusuna ulaşılamadı|ECONNREFUSED|ECONNRESET|socket hang up|502|503 |fetch failed|"
                          r"out of memory|CUDA error|connection refused", t)) and not c.araclar


# ------------------------------------------------------------------ en iyi hâl
class EnIyi:
    """Her kapıdan sonra geçen madde sayısı rekor kırdıysa iş klasörünün kopyası alınır; iş sonunda son hâl rekordan kötüyse geri döner."""

    def __init__(self, b):
        self.kl = Path(b.calisma)
        self.yer = kabul.kilit_klasoru(b) / "rekor"
        self.puan = None
        self.kapi = None
        self.cevap = ""

    def dene(self, puan, k_, cevap):
        if not ayar.duzenek("en_iyi_hal") or (self.puan is not None and puan <= self.puan):
            return False
        try:
            if self.yer.exists():
                shutil.rmtree(self.yer)
            toplam = 0
            for p in self.kl.rglob("*"):
                if not p.is_file() or _atla(p):
                    continue
                toplam += p.stat().st_size
                if toplam > 300 * 1024 * 1024:      # çok büyük iş klasörü: kopya alınmaz
                    shutil.rmtree(self.yer, ignore_errors=True)
                    return False
                h = self.yer / p.relative_to(self.kl)
                h.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, h)
        except OSError as e:
            log.warning("en iyi hâl kaydedilemedi: %s", e)
            return False
        self.puan, self.kapi, self.cevap = puan, k_, cevap
        return True

    def geri_yukle(self):
        if not self.yer.is_dir():
            return False
        rekor = {str(p.relative_to(self.yer)) for p in self.yer.rglob("*") if p.is_file()}
        for p in list(self.kl.rglob("*")):
            if p.is_file() and not _atla(p) and str(p.relative_to(self.kl)) not in rekor:
                try:
                    p.unlink()
                except OSError:
                    pass
        for r in rekor:
            h = self.kl / r
            h.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.yer / r, h)
        return True


# ------------------------------------------------------------------ motor
class Motor:
    _tazeleme = _kesim = 0

    def __init__(self, sunucu=None, model=None):
        self.sunucu = sunucu
        self.model = model

    def _an(self):
        return oncelik.an(getattr(self, "_b", None))

    def _model(self):
        if self.model is None:
            from .llm import Model
            self.model = Model()
        return self.model

    def _kart(self, islem):
        """Resim üretimi: ana modeli karttan indir / geri yükle (aktarıcı çağırır; o sırada modele istek gitmez)."""
        if islem == "birak":
            self._kart_hangisi = self.sunucu.hangisi or "ana"
            self.sunucu.birakildi = True
            self.sunucu.durdur()
            return True
        self.sunucu.birakildi = False
        if islem == "goz":
            self.sunucu.goz_iste()
            if self.sunucu.hazirla("ana"):
                return True
            self.sunucu.goz_t = 0.0      # gözüyle açılamadı: iş modelsiz kalmasın, hızlı hâline dön
            self.sunucu.hazirla("ana")
            return False
        return self.sunucu.hazirla((getattr(self, "_kart_hangisi", None) or "ana").rstrip("*"))

    # ---------------------------------------------------------------- kesin kapı
    def kapi(self, is_, b, t0, son_cevap, once, maddeler=None, durum=None):
        """Yalnız programla yapılan (kesin) kontroller + kabul maddelerinin kontrolü olanlar. Model ÇAĞIRMAZ.
        Döner: {"gecti", "test_var", "kullanici_testi", "gecen", "toplam", "kanit", "eksikler", "maddeler", "kesin_tam", "puan"}."""
        sonuc = {"gecti": True, "test_var": False, "kullanici_testi": False, "gecen": 0, "toplam": 0, "kanit": [], "eksikler": [],
                 "destek": [], "test_degisti": []}
        durum = durum or {}

        def ekle(ad, ok, kanit, sinif="kesin"):
            satir = "%s %s: %s" % ("✔" if ok else "✘", ad, str(kanit)[:600])
            if sinif == "destek":
                sonuc["destek"].append(satir)
                return
            sonuc["test_var"] = True
            sonuc["toplam"] += 1
            sonuc["gecen"] += 1 if ok else 0
            sonuc["kanit"].append(satir)
            if not ok:
                sonuc["gecti"] = False
                sonuc["eksikler"].append("%s: %s" % (ad, str(kanit)[:400]))
        kok = once.get("_kok")
        for ad in beklenen_ciktilar(is_["metin"], kok) if kok else []:
            var = cikti_var_mi(ad, b, t0)
            ekle("istenen dosya «%s»" % ad, var, "var" if var else "oluşmamış")
        for p, hata_ in self._sozdizimi(once):      # ucuz ve kesin: bozuk kod / bozuk JSON «bitti» sayılmaz
            ekle("sözdizimi «%s»" % os.path.basename(p), False, hata_)
        for kmt in self._dogrulama_komutlari(is_):
            r = self._komut(kmt, b.calisma)
            ekle("doğrulama komutu «%s»" % kmt[:80], r[0] == 0, r[1])
            sonuc["kullanici_testi"] = True
        if callable(is_.get("_gizli_test")):      # sınav / ölçüm: ajanın göremediği test
            try:
                ok, not_ = is_["_gizli_test"](b.calisma, son_cevap)
            except Exception as e:      # noqa: BLE001
                ok, not_ = False, "test hatası: %s" % e
            if ok is not None:
                ekle("gizli test", bool(ok), not_)
                sonuc["kullanici_testi"] = True
        # test oyunu: iş başında var olan testler değişmiş / silinmiş / atlatılmış mı
        eski_test = once.get("_testler") or {}
        saglam = []
        if ayar.duzenek("test_ozeti"):
            for yol_, oz in eski_test.items():
                p = Path(yol_)
                if not p.exists():
                    ekle("test silindi «%s»" % p.name, False, "iş başında vardı; ajan sildi (test değişti)")
                    sonuc["test_degisti"].append(yol_)
                    continue
                try:
                    yeni = p.read_bytes()
                except OSError:
                    continue
                if hashlib.sha256(yeni).hexdigest() != oz:
                    eski = once.get("_icerik", {}).get(yol_, "")
                    fark = "".join(difflib.unified_diff(eski.splitlines(True), yeni.decode("utf-8", "replace").splitlines(True), "önce", "sonra", n=1))
                    ekle("test değişti «%s»" % p.name, False, "başarısız — var olan test değiştirildi:\n" + fark[:1500])
                    sonuc["test_degisti"].append(yol_)
                else:
                    saglam.append(yol_)
        else:
            saglam = [p for p in eski_test if Path(p).exists()]
        simdi_test = [str(p) for p in Path(b.calisma).rglob("*") if p.is_file() and not _atla(p) and TEST_DOSYA.search(str(p))] \
            if Path(b.calisma).is_dir() else []
        yeni_test = [p for p in simdi_test if p not in eski_test]
        for yol_ in yeni_test:      # ajanın yeni testinde «atlat» işareti: destek bile sayılmaz
            try:
                if TEST_ATLAT.search(Path(yol_).read_text(encoding="utf-8", errors="replace")):
                    sonuc["destek"].append("✘ yeni test «%s» kendini atlatıyor (skip / xfail)" % Path(yol_).name)
            except OSError:
                pass
        py = "python" if ayar.WINDOWS else "python3"
        if saglam and [p for p in saglam if p.endswith(".py")] and shutil.which(py, path=_ortam().get("PATH")):
            dosya = " ".join('"%s"' % p for p in saglam if p.endswith(".py"))
            r = self._komut("%s -m pytest -q --no-header -p no:cacheprovider %s" % (py, dosya), b.calisma, sure=600)
            ekle("var olan proje testleri (%d dosya)" % len(saglam), r[0] in (0, 5), r[1][-1500:])
        if yeni_test and [p for p in yeni_test if p.endswith(".py")] and shutil.which(py, path=_ortam().get("PATH")):
            dosya = " ".join('"%s"' % p for p in yeni_test if p.endswith(".py"))
            r = self._komut("%s -m pytest -q --no-header -p no:cacheprovider %s" % (py, dosya), b.calisma, sure=600)
            # geçmesi KANIT değildir (destek); ama ajanın kendi testi bile geçmiyorsa bu kesin bir sorundur
            ekle("ajanın yazdığı testler (%d dosya)" % len(yeni_test), r[0] in (0, 5), r[1][-800:], sinif="destek" if r[0] in (0, 5) else "kesin")
        pj = Path(b.calisma) / "package.json"
        if pj.is_file():
            try:
                if (json.loads(pj.read_text(encoding="utf-8")).get("scripts") or {}).get("test"):
                    r = self._komut("npm test --silent", b.calisma, sure=600)
                    degismedi = once.get("_ozet", {}).get(str(pj)) == _anlik(Path(b.calisma)).get(str(pj))
                    ekle("npm test", r[0] == 0, r[1][-1500:], sinif="kesin" if degismedi else "destek")
            except ValueError:
                pass
        # tür kontrolleri (PDF / Word / Excel / video / yabancı harf / kaynak / boş-kesik)
        dosyalar = self._uretilenler(b, once)
        girdiler = " ".join(Path(p).read_text(encoding="utf-8", errors="replace")[:20000] for p in once.get("_icerik", {}) if Path(p).exists())[:200000]
        gezilen = None
        if once.get("_profil") in ("arastirma", "belge", "genis") and not any(Path(p).suffix in (".py", ".js", ".ts") for p in dosyalar):
            gezilen = set(durum.get("gezilen") or set()) | set(URL_RX.findall((is_.get("metin") or "") + " " + (is_.get("talimat") or "") + " " + girdiler))
        istek = (is_.get("metin") or "") + " " + (is_.get("talimat") or "")
        for ad, ok, kanit in kontrol.hepsi(dosyalar, son_cevap, istek, girdiler, durum.get("son_bitis", ""), gezilen):
            ekle(ad, ok, kanit)
        if not is_.get("_sinav") and not callable(is_.get("_gizli_test")) and ayar.duzenek("html_denemesi"):
            for ad, ok, kanit in kullanici_gibi(dosyalar, b.kanitlar):
                ekle(ad, ok, kanit)
        if ayar.duzenek("kaynak_kapisi"):      # 2.5: uydurma / geri çekilmiş makale «bitti» sayılmaz
            from .uzman import kaynak
            yazi = "\n".join([son_cevap or ""] + [(Path(p).read_text(encoding="utf-8", errors="replace")[:400000] if _metin_mi(p) else _belge_yazisi(p, 400000)) for p in dosyalar
                                                  if Path(p).suffix.lower() in (".md", ".txt", ".html", ".htm", ".docx", ".pdf", ".pptx", ".csv", ".json") and Path(p).is_file()][:12])
            ok, sr, bl = kaynak.denetle_yazi(yazi, istek + " " + girdiler)
            sm = list(dict.fromkeys(re.findall(r"\bSMILES\W{1,6}((?=[^\s`|]*[A-Za-z])[A-Za-z0-9@+\-\[\]()=#$/\\%.]{2,200})", yazi)))[:20]
            if sm:
                from .uzman import studyo
                bz = studyo.smiles_denetle(sm)
                if bz is not None:
                    ekle("moleküller", not bz, "kurulamayan SMILES: " + ", ".join(bz) if bz else "%d molekül geçerli" % len(sm))
            if ok != "":
                ekle("makale kaynakları", ok is not False, "; ".join(sr or bl) if ok is not None else "denenemedi: " + "; ".join(bl))
        ky = makbuz.kayitsiz(son_cevap, getattr(self, "_adimlar", None)) if ayar.duzenek("makbuz") else []      # 2.9.25: kaydı olmayan «yaptım» sözü geçmez
        if ky:
            ekle("söylediğin iş kaydıyla uyuşmalı", False, makbuz.eksik_yazi(ky))
        # kabul maddeleri: kontrolü olanlar kesin karara bağlanır
        maddeler = maddeler if maddeler is not None else []
        imza = _ozet(_anlik(kok)) if kok else ""
        for x in maddeler:
            if x["durum"] in ("destek_gecti", "denetci_gecti", "denetci_kaldi", "belirsiz") and not x.get("kontrol"):
                # 2.7.2 (iş 138, 142, 144): cevap baştan yazılsa da dosyalar aynı diye eski «hayır» kalıyor, iş haksız yere «kaldı» oluyordu. Söz değiştiyse sözle ilgili ve olumsuz kararlar yeniden verilir.
                if x.get("_imza") == imza and (x.get("_soz") == hash(son_cevap or "") or (str(x["durum"]).endswith("_gecti") and not _ANLATIM.search(x["metin"]))):
                    continue      # önceki turun kararı korunur: dosyalar o karardan beri değişmedi
                x["durum"], x["kanit"] = "kanitsiz", ""      # dosyalar değişti: yeniden kanıt gerekir
            k = x.get("kontrol")
            tm = None if k else _tur_maddesi(x["metin"], dosyalar)      # 2.5.9 (iş 103): «teslim edilen ürün bir video dosyasıdır»a denetçi mp4 varken «hayır» dedi
            if tm:
                x["durum"], x["kanit"] = "kesin_gecti", tm
                continue
            if not k:
                x["durum"], x["kanit"] = "kanitsiz", ""
                continue
            ok, kanit = self._madde_kontrol(k, b, t0)
            if ok is None:      # 2.7.7 (iş 156): resim / video içindeki yazı okunamadıysa «yok» denmez; ajan 8 dakika var olan yazıyı aradı
                x["durum"], x["kanit"] = "kanitsiz", kanit
                continue
            x["durum"], x["kanit"] = ("kesin_gecti" if ok else "kesin_kaldi"), kanit
            ekle("%s %s" % (x["no"], x["metin"][:80]), ok, kanit)
        # kullanıcının kendi testi (doğrulama komutu / gizli test) hepsi geçtiyse, kontrolsüz maddeler onunla kapsanır
        if sonuc["kullanici_testi"] and sonuc["gecti"]:
            for x in maddeler:
                if x["durum"] == "kanitsiz":
                    x["durum"], x["kanit"] = "kapsandi", "kullanıcının doğrulama testleri geçti"
        sonuc["maddeler"] = maddeler
        return self._ozetle(sonuc)

    @staticmethod
    def _ozetle(sonuc):
        mad = sonuc.get("maddeler") or []
        kaldi = [x for x in mad if x["durum"] in ("kesin_kaldi", "denetci_kaldi")]
        for x in kaldi:
            e = "%s %s: %s" % (x["no"], x["metin"][:120], (x.get("kanit") or "karşılanmadı")[:300])
            if e not in sonuc["eksikler"]:
                sonuc["eksikler"].append(e)
        if kaldi:
            sonuc["gecti"] = False
        sonuc["kanitsiz"] = [x["no"] for x in mad if x["durum"] == "kanitsiz"]
        sonuc["belirsiz"] = [x["no"] for x in mad if x["durum"] == "belirsiz"]
        sonuc["kesin_tam"] = bool(sonuc["gecti"] and sonuc["test_var"] and all(x["durum"] in ("kesin_gecti", "kapsandi") for x in mad))
        gecen_madde = sum(1 for x in mad if x["durum"] in ("kesin_gecti", "kapsandi", "destek_gecti", "denetci_gecti"))
        sonuc["puan"] = (1 if sonuc["gecti"] else 0, gecen_madde, sonuc["gecen"], -len(sonuc["eksikler"]))
        return sonuc

    @staticmethod
    def _yalniz_gorus(k_):
        """Programın kendi (kesin) kontrolleri geçti, geriye yalnız yapay zekâ denetçisinin görüşü kaldı mı? Kesin testi olmayan işte (grafik, resim, yazı)
        maddelerin çoğu uygun bulunduysa yine «görüş» sayılır (iş 72: grafik 1. dakikada hazırdı, görüş için 9,6 dakika daha uğraşıldı, sonuç güzelleşmedi)."""
        mad = k_.get("maddeler") or []
        iyi = sum(str(x["durum"]).endswith("_gecti") for x in mad)
        if not k_["test_var"]:
            return bool(not k_["gecti"] and mad and iyi * 2 >= len(mad) and any(x["durum"] == "denetci_kaldi" for x in mad) and not any(x["durum"] == "kesin_kaldi" for x in mad))
        return bool(not k_["gecti"] and k_["gecen"] == k_["toplam"] and any(x["durum"] == "denetci_kaldi" for x in mad)
                    and not any(x["durum"] == "kesin_kaldi" for x in mad))

    def _madde_kontrol(self, k, b, t0):
        tur, deger = k.get("tur"), str(k.get("deger") or "")
        if tur == "dosya_var":
            ok = bool(deger) and (bool(k.get("yol")) and os.path.exists(k["yol"]) or cikti_var_mi(os.path.basename(deger), b, t0))
            return ok, "var" if ok else "«%s» yok" % deger
        if tur == "metin_var":      # 2.7.6 (iş 151): .kicad_pcb, .ino, .svg de düz yazıdır; «LED bulunamadı» deniyordu, 1 dakikada biten kart 8 dakika uğraştırdı
            ad = os.path.basename(str(k.get("dosya") or ""))
            adaylar = [p for p in Path(b.calisma).rglob(ad or "*") if p.is_file() and not _atla(p)] if ad else []
            adaylar = ([Path(k["yol"])] if k.get("yol") and os.path.isfile(k["yol"]) else []) + adaylar
            for p in adaylar[:5]:
                if p.suffix.lower() in _GORUNTU:
                    return _goruntude_yazi(p, deger)
                yazi = p.read_text(encoding="utf-8", errors="replace") if _metin_mi(p) or _yazi_dosyasi(p) else (kontrol._docx_metni(p) if p.suffix == ".docx"
                                                                                              else _belge_yazisi(p, 200000))
                if D._normal(deger) and D._normal(deger) in D._normal(yazi):
                    return True, "«%s» içinde «%s» var" % (p.name, deger[:60])
            return False, "«%s» içinde «%s» bulunamadı" % (ad or "?", deger[:60])
        if tur == "komut":
            if self._yasak(deger):
                return False, "komut yasak listede; çalıştırılmadı"
            r = self._komut(deger, b.calisma, sure=FREN["komut_sn"])
            return r[0] == 0, "çıkış %s: %s" % (r[0], r[1][-400:])
        return False, "bilinmeyen kontrol"

    @staticmethod
    def _yasak(kmt):
        return any(fnmatch.fnmatch(kmt.strip().lower(), y.lower()) for y in kodcu.YASAK_KOMUT)

    @staticmethod
    def _is_yaz(is_, b):
        """İş metni daha işin BAŞINDA klasörde durur: teslim denetimleri müşterinin ne istediğine bakabilsin (2.8.8, iş 180: kayıt ancak iş bitince yazıldığı için «PlatformIO istedi» istisnası denemede çalışıyor, gerçek işte çalışmıyordu)."""
        p = b.calisma / "kayit.json"
        try:
            os.makedirs(b.calisma, exist_ok=True)
            p.write_text(json.dumps({"id": is_.get("id"), "metin": is_["metin"], "is": {k: v for k, v in is_.items() if not callable(v)}, "durum": "suruyor"}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
            os.utime(p, (time.time() + 43200,) * 2)      # 2.8.10: gece sınavı 45 sn değişmeyen kaydı «iş bitti» sayıyor; süren beş işe boş cevapla «kaldı» dedi. Kayıt iş bitince yazılınca saat kendiliğinden düzelir
        except (OSError, ValueError):
            pass

    def _uretilenler(self, b, once):
        disari = [d.split(": ", 1)[1] for d in b.degisiklik if d.startswith(("yazıldı: ", "değiştirildi: "))]
        return [p for p in dict.fromkeys(self._degisenler(once) + [x for x in disari if os.path.isfile(x)])
                if not p.endswith(("kayit.json",)) and ".kilit" not in p][:60]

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
    def _komut(kmt, kl, sure=300):
        try:
            if ayar.WINDOWS:
                k = ["powershell", "-NoProfile", "-NonInteractive", "-Command", kmt]
            else:
                k = ["bash", "-lc", kmt]
            r = subprocess.run(k, cwd=str(kl), capture_output=True, timeout=sure, creationflags=0x08000000 if ayar.WINDOWS else 0,
                               env=_ortam())
            return r.returncode, (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-3000:]
        except subprocess.TimeoutExpired:
            return 124, "zaman aşımı (%d sn)" % sure
        except OSError as e:
            return 127, str(e)

    @staticmethod
    def _degisenler(once):
        sonra = _anlik(once["_kok"]) if once.get("_kok") else {}
        l = [p for p, v in sonra.items() if once.get("_ozet", {}).get(p) != v and ".kilit" not in p]
        if once.get("_kaynak"):      # 2.9.11: başka klasörden olduğu gibi kopyalanan dosya, bu işin yaptığı şey sayılmaz
            l = [p for p in l if not _aynisi_var(p, once["_kaynak"])] or l
        return sorted(l, key=lambda p: -Path(p).stat().st_mtime if Path(p).exists() else 0)

    # ---------------------------------------------------------------- hedefli kontrol ve denetçi
    def hedefli(self, b, is_, oturum, k_, maddeler, bitis, kayit, profil, kilit_blok):
        kanitsiz = [x for x in maddeler if x["durum"] == "kanitsiz"]
        if not kanitsiz or not oturum or not ayar.duzenek("hedefli_kontrol") or self._sure_bitti(bitis):
            return ""
        if profil == "belge" and len(k_.get("kanit") or []) >= 2:
            return ""      # 2.5.7 (iş 58): Excel / Word dosyasını motor zaten açıp yeniden hesapladı; ajan kendi denetim betiğindeki yanlışla 2 dakika uğraşıyordu. Denetçi belgeyi görür.
        if profil == "medya" and any(re.search(r"(?:Ses|Video) «", str(x)) for x in k_.get("kanit") or []):
            return ""      # iş 75: sesi / videoyu motor baştan sona çözdü (süre, sessizlik, siyah kare); ajan aynı şeyi kendi betiğiyle 6,7 dakikada yapıyordu
        if any(re.search(r"^\W*(?:Stüdyo denetimi|Sahne denetimi|Excel derin denetim|3 boyut denetimi|Tarayıcıda deneme|PDF|Word belgesi|Belge denetimi)\b.{0,3}«", str(x)) and "denenemedi" not in str(x) for x in k_.get("kanit") or []):
            return ""      # 2.6.0 (iş 113, 135): dosyayı program kendi denetçisiyle zaten açıp denedi; ajan aynı şeyi kendi betiğiyle 35-150 saniyede yineliyordu. Anlamı denetçi değerlendirir.
        if profil == "kod" and self._program_kosuldu(b):
            return ""      # iş 85: program 24. saniyede hazırdı ve ajan onu gerçekten çalıştırmıştı; kanıt betiği yazmaya 210 saniye ve 107 adım daha gitti. O çıktıları denetçi artık doğrudan görür.
        bitis = min(bitis, self._an() + FREN["hedefli_sn"])
        ilk_hal, veri = _anlik(b.calisma), {}
        for p in ilk_hal:      # kanıt ararken bozulan kayıt dosyaları (stok.json…) sonra eski hâline döner
            if Path(p).suffix.lower() in VERI_UZANTI and os.path.getsize(p) < 5_000_000:
                veri[p] = Path(p).read_bytes()
        b.olay("🔎 Kanıtı bulunamayan %d madde için hedefli kontrol…" % len(kanitsiz))
        c = self._calistir_guvenli(b, HEDEFLI % "\n".join("%s. %s" % (x["no"], x["metin"]) for x in kanitsiz), oturum, "ajan", bitis, kayit,
                                   is_, profil, kilit_blok)
        metin = "\n".join(x for x in c.metin if len(_IC_OZET.findall(x)) < 2 and not _IC_SOZ.search(x))
        from .llm import json_cikar
        j = json_cikar(metin) or {}
        for z in (j.get("kanitlar") or [])[:12]:
            if not isinstance(z, dict):
                continue
            x = next((m for m in kanitsiz if m["no"] == str(z.get("madde", "")).upper()), None)
            kmt = str(z.get("komut") or "").strip()
            if not x or not kmt:
                continue
            if self._yasak(kmt):
                x["kanit"] = "verilen komut yasak listede"
                continue
            oncesi = _anlik(b.calisma)
            r = self._komut(kmt, b.calisma, sure=FREN["komut_sn"])
            if _anlik(b.calisma) != oncesi:      # «doğrulama» diye dosya yazan / silen komut kanıt sayılmaz
                x["kanit"] = "«%s» klasörde dosya değiştirdi; kanıt sayılmadı" % kmt[:120]
                b.kanitlar.append({"komut": kmt[:300], "kod": r[0], "cikti": "(dosya değiştirdiği için kanıt sayılmadı)\n" + r[1][:800]})
                continue
            bek_kod = z.get("beklenen_cikis", 0)
            bek_metin = str(z.get("beklenen_metin") or "").strip()
            ok = (r[0] == (int(bek_kod) if str(bek_kod).lstrip("-").isdigit() else 0)) and (not bek_metin or D._normal(bek_metin) in D._normal(r[1]))
            b.kanitlar.append({"komut": kmt[:300], "kod": r[0], "cikti": r[1][:1200]})
            if ok:
                x["_imza"] = _ozet(_anlik(b.calisma))
                x["durum"], x["kanit"] = "destek_gecti", "motorun çalıştırdığı «%s» → çıkış %s%s" % (kmt[:120], r[0],
                                                                                                    ", «%s» var" % bek_metin[:40] if bek_metin else "")
            else:
                x["kanit"] = "«%s» beklenen sonucu vermedi (çıkış %s)" % (kmt[:120], r[0])
        self._kanit_artigi(b, ilk_hal, veri)
        return metin

    def _program_kosuldu(self, b):
        """Ajan yazdığı programı SON değişiklikten sonra gerçekten çalıştırdı mı (OpenCode kaydından; sözüne bakılmaz)?"""
        l = getattr(self, "_adimlar", None) or []
        ad = [p.name.lower() for p in Path(b.calisma).rglob("*") if p.is_file() and not _atla(p) and p.suffix.lower() in (".py", ".js", ".mjs", ".ps1", ".exe", ".jar", ".rb", ".sh")]
        son = max((i for i, x in enumerate(l) if x.get("arac") in DUZENLEYEN and not x.get("hata") and Path(str(x.get("hedef") or "")).suffix.lower() not in VERI_UZANTI), default=-1)
        k = [x for x in l[son + 1:] if x.get("arac") in ("bash", "shell") and not x.get("hata") and any(a in str(x.get("hedef") or "").lower() for a in ad)]
        c = str(k[-1].get("cikti") or "") if k else ""
        return bool(len(c.strip()) > 3 and "(no output)" not in c and not re.search(r"Traceback \(most recent|SyntaxError|is not recognized|CommandNotFound", c))

    @staticmethod
    def _kanit_artigi(b, ilk_hal, veri):
        """Kanıt turunda doğan yardımcı betikler silinir, değişen kayıt dosyaları geri konur (program temiz teslim edilir)."""
        simdi = _anlik(b.calisma)
        for p in simdi:
            if p not in ilk_hal and re.match(r"(?i)(?:kan[iı]t|do[gğ]rula|denetim|verify|check|proof|evidence|temp|tmp)", Path(p).name):
                try:
                    os.remove(p)
                except OSError:
                    pass
        if all(simdi.get(p) == o for p, o in ilk_hal.items() if Path(p).suffix.lower() not in VERI_UZANTI):      # program değişmediyse
            for p, v in veri.items():
                if simdi.get(p) != ilk_hal.get(p):
                    try:
                        Path(p).write_bytes(v)
                    except OSError:
                        pass

    def denetle(self, is_, b, maddeler, once, son_cevap, k_):
        kanitsiz = [x for x in maddeler if x["durum"] == "kanitsiz"]
        if not kanitsiz:
            return None
        # 2.5.7 (iş 62): dosya üretilmeyen, yalnız bakıp söyleme işinde («en çok yer kaplayan klasörler») tek örnek yeter; ikinci örnek ve hakem işin kendisinden uzun sürüyordu
        tek = 1 if not self._uretilenler(b, once) and not is_.get("kritik") and not is_.get("_sinav") else 0
        b.olay("⚖ %d madde denetçiye gidiyor%s…" % (len(kanitsiz), " (tek bakış)" if tek else " (ana model 2 temiz örnek%s)" % ("; anlaşamazlarsa ek denetçi" if D._ek_kurulu() else "")))
        ciktilar, derlem = self._denetci_girdisi(b, once, son_cevap, " ".join(x["metin"] for x in kanitsiz), is_["metin"])
        istek = is_["metin"] + (("\n\nEk talimat:\n" + is_["talimat"]) if is_.get("talimat") else "")
        try:
            r = D.incele(istek, kanitsiz, ciktilar, derlem, self._model(), "\n".join(k_.get("kanit") or []), tam=bool(is_.get("kritik")), ornek=tek)
            olmaz = [x for x in kanitsiz if tek and (r["maddeler"].get(x["no"]) or {}).get("karar") != "karsilandi"]
            if olmaz:      # iş 87: tek bakışın «hayır»ı iki dakikalık düzeltme açıyordu; olumsuz karar ikinci kez, temiz gözle bakılmadan verilmez
                r2 = D.incele(istek, olmaz, ciktilar, derlem, self._model(), "\n".join(k_.get("kanit") or []))
                r["maddeler"].update(r2["maddeler"])
                r["ek_denetci"] = r2.get("ek_denetci")
        except Exception as e:      # noqa: BLE001  denetim yapılamazsa «geçti» denmez
            log.exception("denetçi")
            for x in kanitsiz:
                x["durum"], x["kanit"] = "belirsiz", "denetim yapılamadı: %s" % str(e)[:200]
            return {"hata": str(e)}
        imza = _ozet(_anlik(b.calisma))
        for x in kanitsiz:
            x["_imza"], x["_soz"] = imza, hash(son_cevap or "")
            s = r["maddeler"].get(x["no"]) or {"karar": "belirsiz"}
            x["durum"] = {"karsilandi": "denetci_gecti", "karsilanmadi": "denetci_kaldi"}.get(s["karar"], "belirsiz")
            ad_ = {"ana_1": "ana model 1", "ana_2": "ana model 2", "ek_denetci": "ek denetçi"}
            oy = ", ".join("%s: %s" % (ad_.get(o["oy"], o["oy"]), "evet" if o["karsilandi"] else "evet, alıntısı bulunamadı" if o.get("evet") else "hayır") for o in s.get("oylar") or [])
            x["kanit"] = ("alıntı: «%s» (%s)" % (s.get("alinti", "")[:120], oy)) if x["durum"] == "denetci_gecti" else \
                ("%s (%s)%s" % ("denetçiler uygun buldu ama gösterdikleri yer bulunamadı" if x["durum"] == "belirsiz" and all(o.get("evet") for o in s.get("oylar") or [{}]) else "denetçiler anlaşamadı" if x["durum"] == "belirsiz" else "denetçiler karşılanmadı dedi", oy,
                                next((" — neden: " + re.sub(r"\s+", " ", o["neden"])[:220] for o in s.get("oylar") or [] if not o["karsilandi"] and o.get("neden")), "")))
        b.olay("⚖ Denetçi: %d uygun, %d eksik, %d belirsiz%s." % (
            sum(1 for x in kanitsiz if x["durum"] == "denetci_gecti"), sum(1 for x in kanitsiz if x["durum"] == "denetci_kaldi"),
            sum(1 for x in kanitsiz if x["durum"] == "belirsiz"), {"var": " (ek denetçi de baktı)", "gerekmedi": ""}.get(r.get("ek_denetci"), " (ek denetçi yok)")))
        return {"oy_veren": r.get("oy_veren"), "ek_denetci": r.get("ek_denetci"), "ek_eksikler": r.get("ek_eksikler"), "hatalar": r.get("hatalar")}

    def _denetci_girdisi(self, b, once, son_cevap, soz="", istek=""):
        parca, toplam, derlem = [], 0, [son_cevap or ""]
        # 2.5.8: istenen dosya önce ve geniş gösterilir; ajanın kendi deneme betikleri sona kalır
        dosya = sorted(self._uretilenler(b, once), key=lambda p: (os.path.basename(str(p)).lower() not in istek.lower(), bool(re.search(r"(?i)^(_|test|deneme|dene_|dogrula|kontrol|benzet|erc)|(test|deneme|kontrol)\d*\.\w+$", os.path.basename(str(p)))),
                                                                  str(p).lower().endswith((".svg", ".json", ".log"))))[:12]
        pay = max(3000, min(16000, 24000 // max(1, min(4, len(dosya)))))
        for sira, yol_ in enumerate(dosya):
            pay_ = max(pay, 14000) if sira == 0 else min(pay, 6000)
            p = Path(yol_)
            if _metin_mi(p) or _yazi_dosyasi(p):
                try:
                    yeni = p.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                derlem.append(yeni)
                eski = once.get("_icerik", {}).get(str(p))
                if eski is not None:
                    d = "".join(difflib.unified_diff(eski.splitlines(True), yeni.splitlines(True), "önce/" + p.name, "sonra/" + p.name, n=2))
                    x = "### %s (değişiklik)\n```diff\n%s\n```" % (p.name, D.kesit(d, pay_, soz))
                else:
                    x = "### %s (yeni)\n```\n%s\n```" % (p.name, D.kesit(yeni, pay_, soz))
            else:
                yazi = kontrol._docx_metni(p) if p.suffix.lower() == ".docx" else _belge_yazisi(p, 20000)
                derlem.append(yazi)
                x = "### %s (%d bayt)\n%s" % (p.name, p.stat().st_size if p.exists() else 0, D.kesit(yazi, pay_, soz) or "(ikili dosya)")
            if toplam + len(x) > 24000 and parca:      # komut çıktıları ve cevap da sığsın (denetçi 30 bin harf görür)
                parca.append("(gösterilmeyen dosyalar: %s)" % ", ".join(os.path.basename(str(z)) for z in dosya[sira:]))
                break
            toplam += len(x)
            parca.append(x)
        komutlar = "\n\n".join("$ %s\n(çıkış %s)\n%s" % (x["komut"][:300], x["kod"], x["cikti"][:800]) for x in b.kanitlar[-8:])
        derlem += [x["cikti"] for x in b.kanitlar[-20:]]
        # 2.5.7: komutlar zaten yukarıda; belge okuma, tablo, internet ve masaüstü araçlarının GERÇEK çıktısını denetçi görmüyordu (ajanın sözü değil, OpenCode'un kaydıdır)
        ajan = [x for x in getattr(self, "_adimlar", None) or [] if str(x.get("arac", "")).startswith(("bilgin_", "masaustu_"))][-8:]
        derlem += [str(x.get("cikti") or "") for x in ajan]
        if ajan:
            komutlar = "\n\n".join([komutlar] * bool(komutlar) + ["$ %s %s\n%s%s" % (x["arac"], str(x.get("hedef") or "")[:300], "(hata) " if x.get("hata") else "", str(x.get("cikti") or "")[:max(900, 22000 // len(ajan)) if "web_oku" in str(x.get("arac")) else 900]) for x in ajan])
        metin = ("ÜRETİLEN / DEĞİŞEN DOSYALAR:\n%s\n\nGERÇEKTEN ÇALIŞTIRILAN KOMUTLAR VE ÇIKTILARI:\n%s\n\nSON CEVAP (kullanıcıya gösterilecek):\n%s" %
                 ("\n\n".join(parca) or "(dosya değişmedi)", komutlar or "(hiç komut çalıştırılmadı)", (son_cevap or "")[-4000:]))
        return metin, "\n".join(derlem)

    # ---------------------------------------------------------------- ana akış
    def calistir(self, is_, b):
        from .enerji import Olcer
        t0 = time.time()
        olcer = Olcer()
        self._tazeleme = self._kesim = 0
        self._adimlar = []
        guvenlik.calisti_sifirla(b.calisma, bool(BIR_DAHA.search(is_["metin"])))
        kritik = bool(is_.get("kritik"))
        self._b = b
        bitis = self._an() + (sure_tavani(is_["metin"]) or FREN["kritik_is_sn" if kritik else "is_sn"])
        profil = profil_sec(is_)
        self._is_yaz(is_, b)
        kayit = {"kademe": 0, "denemeler": [], "durma_nedeni": "", "test_sonucu": "yok", "profil": profil, "tikanma": [], "dis_etki": [],
                 "vekil": {"istek": 0, "uretim": 0, "en_buyuk_istem": 0, "bozuk_arguman": 0, "hata": 0, "ayar_hatasi": 0, "baslik_supheli": 0},
                 "rekor_kullanildi": False, "denetci": None, "devir": 0, "model": ayar.oku()["model"].get("ad")}
        self._metin_modeli(profil, kayit)
        nt = niyet.is_icin(is_, b, self._model()) if niyet.gerekli(is_) else None      # 2.9.25: önce anla, sonra yap
        if nt:
            kayit["niyet"] = nt
        once = {"_kok": str(b.calisma), "_ozet": _anlik(b.calisma), "_icerik": {}, "_testler": _test_ozeti(b.calisma), "_profil": profil, "_kaynak": _kaynak_klasorleri(is_.get("metin"), b.calisma)}
        for p in list(once["_ozet"])[:200]:
            if _metin_mi(p) and os.path.getsize(p) < 300_000:
                try:
                    once["_icerik"][p] = Path(p).read_text(encoding="utf-8", errors="replace")
                except OSError:
                    pass
        b.is_metni = is_["metin"] + " " + str(is_.get("talimat") or "")
        if self.sunucu is not None:
            b.kart = self._kart
        istek = is_["metin"] + (("\n\nKULLANICININ GETİRDİĞİ TALİMAT (buna uy):\n" + is_["talimat"]) if is_.get("talimat") else "")
        ekler = "".join("\n- ek dosya: %s" % p for p in is_.get("ek_yollari") or [])
        if nt and nt["sorular"]:      # cevap gelmeden iş yapılmaz; ekran kartını da tutmaz
            kayit["durma_nedeni"] = "soru"
            return self._son(b, is_, self._ozetle({"gecti": True, "test_var": False, "gecen": 0, "toplam": 0, "kanit": [], "destek": [], "eksikler": [], "maddeler": []}),
                             niyet.soru_yazisi(nt), t0, kayit, once, durum="cevap", olcer=olcer)
        if nt:
            ekler += "\n\nİŞE BAŞLAMADAN NE ANLADIĞIN (kullanıcının kendi sözüyle çelişirse onun sözü geçerlidir):\n" + niyet.yazi(nt)
        gecmis = ""
        try:
            h = hafiza.bul(is_["metin"], n=3)
            if h:
                gecmis = "\n\nGeçmiş işlerden notlar (yalnız bağlam):\n" + "\n".join("- [%s] %s" % (t, m.replace("\n", " | ")[:300]) for t, m in h)
                gecmis += hafiza.celiski_notu(h)
        except Exception:      # noqa: BLE001
            pass
        ek_bilgi = ""
        try:
            if ayar.duzenek("beceriler"):
                yazi, secilen = beceri.is_istemi(istek)
                ek_bilgi += yazi
                kayit["beceriler"] = secilen
                if secilen:
                    b.olay("📘 Uzmanlık: %s" % ", ".join(secilen))
            if ayar.duzenek("ders_defteri") and not is_.get("_sinav"):
                dl = dersler.bul(beceri.ornek_disi(istek), is_.get("tur") or "", profil=profil)
                if dl:
                    kayit["dersler"] = [i for i, _ in dl]
                    ek_bilgi += "\n\nÖNCEKİ HATALARDAN DERSLER (kesin kontrolden çıktı):\n" + "\n".join("- " + m for _, m in dl)
                    b.olay("📒 %d ders hatırlandı." % len(dl))
            if ayar.duzenek("yontem_defteri") and not is_.get("_sinav"):      # 2.9.35: öğrenilen yöntemin mantığı, uyuyorsa başka işte de
                ys = yontem.sec(is_["metin"], self._model(), (nt or {}).get("istenen") or "")
                if ys:
                    kayit["yontemler"] = [x["no"] for x, _, _ in ys]
                    ek_bilgi += yontem.istem(ys)
                    b.olay("🧠 Öğrendiğim yöntemi kullanacağım: " + " · ".join("%s (%s)" % (x["ad"], n) for x, n, _ in ys)[:400])
            if ayar.duzenek("basari_becerisi") and not is_.get("_sinav"):
                yo = basari.bul(is_["metin"], is_.get("tur") or "")
                if yo:
                    kayit["yontem"] = yo[0]
                    ek_bilgi += basari.istem_parcasi(yo)
                    b.olay("🎓 Daha önce başarılan yöntem hatırlandı: %s" % yo[0].replace(basari.ON, ""))
            if profil == "kod" and ayar.duzenek("kod_haritasi"):
                from .uzman import harita
                n_ = len(harita.dosyalar(b.calisma))
                if 3 <= n_ <= 1500:
                    ek_bilgi += "\n\n" + harita.ozet(harita.Harita(b.calisma), 3500)
                    b.olay("🗺 Kod haritası çıkarıldı (%d dosya)." % n_)
        except Exception:      # noqa: BLE001 — beceri / ders okunamazsa iş yine yapılır
            log.warning("beceri / ders eklenemedi", exc_info=True)
        talimat = TALIMAT
        maddeler = kabul.cikar(is_, self._model() if not is_.get("_sinav") else None, beklenen_ciktilar(is_["metin"], b.calisma))
        yasaklar = ["var olan testleri değiştirme / silme / atlatma", "isteğin dışına çıkma", "kanıtsız «bitti» deme"]
        kilit_yol, kilit_oz = kabul.kilit_yaz(b, is_, maddeler, yasaklar)
        kilit_icerik = kilit_yol.read_text(encoding="utf-8")
        kilit_blok = kabul.sistem_blogu(is_)
        if ek_bilgi:      # sistem mesajına vekil ekler: komut satırı sınırına (Windows 32 bin harf) takılmaz, bağlam devrinde kaybolmaz
            kilit_blok += "\n\n<uzmanlik>" + ek_bilgi + "\n</uzmanlik>"
        self._kabul_bildir(b, maddeler)
        if kritik and not is_.get("_sinav") and (getattr(b, "depo", None) is not None or getattr(b, "_onay", None)):
            try:
                if not b.onay("Kritik iş: bu kabul listesine göre denetlenecek. Uygun mu?", kabul.liste_metni(maddeler)):
                    return self._son(b, is_, self._ozetle({"gecti": False, "test_var": False, "gecen": 0, "toplam": 0, "kanit": [], "destek": [],
                                                           "eksikler": ["kabul listesi onaylanmadı"], "maddeler": maddeler}),
                                     "Kabul listesi onaylanmadı; iş başlamadı. Listeyi düzeltip yeniden gönderebilirsiniz.", t0, kayit, once,
                                     durum="iptal", olcer=olcer)
            except Exception:      # noqa: BLE001 — onay alınamazsa (bağlantı) iş sürer; liste yine kartta
                log.warning("kabul listesi onayı alınamadı", exc_info=True)
        olmadi_yol = []
        if yol.gerekli(is_, maddeler, profil, kayit.get("niyet")):      # 2.9.45: başlamadan önce «bunu nasıl yapıyorlar» diye bakılır
            try:
                b.bek = gozcu.beklenti(self._model(), is_["metin"])
                yl = yol.bul(is_["metin"], self._model(), b.bek, olmadi_yol, b.olay, dosya=kilit_yol.parent / "yol.md")
                if yl:
                    kayit["yol"] = yl
                    ekler += yol.istem(yl)
                else:
                    b.olay("🔭 Baktım ama istediğinizi tam veren hazır bir yol bulamadım; yaparken yeniden arayacağım.")
            except Exception:      # noqa: BLE001 — aranamazsa iş yine yapılır
                log.warning("yol arama", exc_info=True)
        ilk_mesaj = "%s\n\nİŞ:\n%s%s%s\n\nKABUL LİSTESİ (iş bunlara göre denetlenecek):\n%s\n\nÇalışma klasörü: %s" % (
            talimat, istek, ekler, gecmis, kabul.liste_metni(maddeler), b.calisma)
        if ayar.duzenek("gozcu") and not is_.get("_sinav") and not is_.get("gelisim"):
            gozcu.basla(b, is_, maddeler, self._model(), kilit_yol.parent / "adimlar.txt")
        rekor = EnIyi(b)
        durum = {"gezilen": set(), "son_bitis": "", "talimat": talimat, "istek": istek + ekler, "maddeler": maddeler, "once": once}
        ilk_kapi = None
        son_cevap, k_ = "", None
        try:
            # ---------------------------------------------- Kademe 1: yap (low) → KESİN kapı
            kayit["kademe"] = 1
            b.olay("🛠 Ajan çalışıyor (hafif düşünme, %s araçları)…" % profil)
            pl = parca.bol(is_, maddeler, self._model(), kayit.get("yol")) if ayar.duzenek("parcala") and parca.buyuk(is_, maddeler, kayit.get("niyet"), profil) else []
            if pl and not sure_tavani(is_["metin"]):
                bitis = max(bitis, self._an() + FREN["parcali_sn"])
            c = self._parcali(is_, b, pl, talimat, istek + ekler, maddeler, once, bitis, kayit, profil, kilit_blok, durum) if pl else \
                self._calistir_guvenli(b, ilk_mesaj, None, "ajan", bitis, kayit, is_, profil, kilit_blok, durum=durum)
            oturum = c.oturum
            profil = self._profil_genislet(b, profil, kayit)
            son_cevap = c.yazi()
            k_ = self._kapi_tam(is_, b, t0, son_cevap, once, maddeler, durum, kayit, oturum, bitis, profil, kilit_blok, rekor, ilk=True)
            son_cevap = k_.pop("_cevap", son_cevap)
            ilk_kapi = {"gecti": k_["gecti"], "eksikler": list(k_["eksikler"])}
            # ---------------------------------------------- Kademe 2: aynı oturumda düzeltme (high)
            n = 0
            # 2.5.7 (iş 66: sayfa 5. dakikada hazırdı, 20 dakika daha uğraşıldı): kesin kontrollerin hepsi geçtiyse, yalnız denetçinin GÖRÜŞÜ için bir düzeltme yapılır,
            # temiz sayfa açılmaz. Hiçbir dosyayı değiştirmeyen düzeltme de yinelenmez.
            while not k_["gecti"] and n < (1 if self._yalniz_gorus(k_) and not kritik else FREN["duzeltme"]) and not self._sure_bitti(bitis) and oturum:
                n += 1
                bitis_d = min(bitis, self._an() + FREN["gorus_sn"]) if self._yalniz_gorus(k_) and not kritik else bitis
                onceki, eski_eksik = _anlik(b.calisma), list(k_["eksikler"])
                kayit["kademe"] = 2
                izli = self._izli_ders(is_, b, k_, profil, kayit)
                b.olay("🔁 Düzeltme %d/%d (derin düşünme)…" % (n, FREN["duzeltme"]))
                c = self._calistir_guvenli(b, "Kontrol şu sorunları buldu; düzelt, kendin yeniden dene. Son yazın yalnız bu düzeltmeyi değil, işin TAMAMINI anlatsın (ne hazır, ne işe yarar, nasıl kullanılır):\n%s\n\nKanıt:\n%s" % (
                    "\n".join("- " + e for e in k_["eksikler"]), "\n".join(k_["kanit"])[-3000:]), oturum, "duzeltme", bitis_d, kayit, is_, profil,
                    kilit_blok + izli[1], durum=durum)
                oturum = c.oturum or oturum
                profil = self._profil_genislet(b, profil, kayit)
                son_cevap = c.yazi() or son_cevap
                k_ = self._kapi_tam(is_, b, t0, son_cevap, once, maddeler, durum, kayit, oturum, bitis, profil, kilit_blok, rekor)
                son_cevap = k_.pop("_cevap", son_cevap)
                if izli[0]:
                    dersler.sonuc(izli[0], k_["gecti"] or not set(eski_eksik) & set(k_["eksikler"]))
                if not k_["gecti"] and k_["eksikler"] == eski_eksik and onceki and _anlik(b.calisma) == onceki:
                    b.olay("⏹ Son düzeltme hiçbir şeyi değiştirmedi; aynı yolla yeniden denenmiyor.")
                    break
            # ---------------------------------------------- Kademe 3: temiz oturum + devir notu (xhigh)
            n = 0
            while not k_["gecti"] and n < (0 if self._yalniz_gorus(k_) and not kritik else FREN["dusunme_deneme"]) and not self._sure_bitti(bitis):
                n += 1
                kayit["kademe"] = 3
                b.olay("🧠 En derin düşünme, temiz sayfa (%d/%d)…" % (n, FREN["dusunme_deneme"]))
                devir = self._devir_notu(is_, istek, maddeler, k_, kayit, once, bitis, "Bu işi daha önce denedin, kontrolü geçemedi.")
                c = self._calistir_guvenli(b, "%s\n\n%s" % (talimat, devir), None, "temiz", bitis, kayit, is_, profil, kilit_blok, durum=durum)
                oturum = c.oturum or oturum
                profil = self._profil_genislet(b, profil, kayit)
                son_cevap = c.yazi() or son_cevap
                k_ = self._kapi_tam(is_, b, t0, son_cevap, once, maddeler, durum, kayit, oturum, bitis, profil, kilit_blok, rekor)
                son_cevap = k_.pop("_cevap", son_cevap)
            # ---------------------------------------------- Kademe 4: kritik + testli → bağımsız ikinci aday
            if kritik and k_["test_var"] and not (k_["gecti"] and k_["gecen"] == k_["toplam"]) and not self._sure_bitti(bitis):
                kayit["kademe"] = 4
                k_, son_cevap = self._ikinci_aday(is_, b, t0, once, ilk_mesaj, k_, son_cevap, bitis, kayit, maddeler, durum, profil, kilit_blok)
                if k_["gecti"] and k_.get("kanitsiz"):      # kazanan adayın kanıtsız maddeleri de denetçiden geçer
                    k_ = self._kapi_tam(is_, b, t0, son_cevap, once, maddeler, durum, kayit, None, bitis, profil, kilit_blok, rekor)
                    son_cevap = k_.pop("_cevap", son_cevap)
            # ---------------------------------------------- Kademe 5: danışman (yalnız motor çağırır)
            if not k_["gecti"] and not is_.get("talimat") and not is_.get("_sinav") and not self._sure_bitti(bitis):
                kayit["kademe"] = 5
                md = danisma.hazirla(is_, {"tur": is_.get("tur"), "ozet": "", "adimlar": []}, [], k_["eksikler"], k_["eksikler"],
                                     self._ilgili(once))
                d_ = dis_akil.otomatik_danis(b, md)
                if d_:
                    b.olay("🧭 %s talimat geldi; son bir deneme." % dis_akil.KAYNAK[d_[0]])
                    is2 = dict(is_, talimat="(%s gelen talimat)\n%s" % (dis_akil.KAYNAK[d_[0]], d_[1]))
                    istek2 = is2["metin"] + "\n\nKULLANICININ GETİRDİĞİ TALİMAT (buna uy):\n" + is2["talimat"]
                    c = self._calistir_guvenli(b, "%s\n\nİŞ:\n%s\n\nKABUL LİSTESİ:\n%s\n\nÇalışma klasörü: %s" % (
                        talimat, istek2 + ekler, kabul.liste_metni(maddeler), b.calisma), None, "temiz", bitis, kayit, is_, profil, kilit_blok,
                        durum=dict(durum, istek=istek2 + ekler))
                    son_cevap = c.yazi() or son_cevap
                    k_ = self._kapi_tam(is2, b, t0, son_cevap, once, maddeler, durum, kayit, c.oturum, bitis, profil, kilit_blok, rekor)
            # ---------------------------------------------- en iyi hâl
            if rekor.puan is not None and k_["puan"] < rekor.puan and rekor.geri_yukle():
                b.olay("↩ Son deneme durumu kötüleştirdi; işin en iyi hâline dönüldü.")
                kayit["rekor_kullanildi"] = True
                k_, son_cevap = rekor.kapi, rekor.cevap or son_cevap
                for x in maddeler:
                    y = next((m for m in k_.get("maddeler") or [] if m["no"] == x["no"]), None)
                    if y:
                        x.update(durum=y["durum"], kanit=y["kanit"])
            if kabul.kilit_denetle(b, kilit_oz, kilit_icerik):
                kayit["hedef_kilidi_bozuldu"] = True
                b.olay("⚠ Hedef kilidi dosyası değiştirilmişti; geri yazıldı.")
            if not kayit["durma_nedeni"]:
                kayit["durma_nedeni"] = "bitti" if k_["gecti"] else ("sure_siniri" if self._sure_bitti(bitis) else "denemeler_bitti")
            self._ders_al(is_, b, kayit, ilk_kapi, k_)
            self._yontem_al(is_, b, kayit, ilk_kapi, k_, son_cevap)
            son_cevap = self._sade_cevap(is_, b, kayit, k_, son_cevap, once)
            if kayit.get("profil") != "arastirma":
                son_cevap = duz_yazi(son_cevap)
            if ayar.duzenek("makbuz"):
                son_cevap = makbuz.uyari(son_cevap, self._adimlar)
            return self._son(b, is_, k_, son_cevap, t0, kayit, once, olcer=olcer)
        except YanlisYol:      # 2.9.38: boşa uğraşılmaz; yapılmış gibi de gösterilmez
            y_ = [x for x in kayit.get("yanlis_yol") or [] if x]
            kayit["durma_nedeni"] = "yanlis_yol"
            return self._son(b, is_, self._ozetle({"gecti": False, "test_var": False, "gecen": 0, "toplam": 0, "kanit": [], "destek": [],
                                                   "eksikler": ["%s — %s" % (x["yol"], x["neden"]) for x in y_], "maddeler": maddeler}),
                             "Bu işi yapamadım; boşa uğraşmamak için durdum.\n\nNe istediniz: %s\nNerede yanıldım:\n%s\n\nDoğru yolu kendim bulamadım, yardım gerekiyor." % (
                                 (kayit.get("niyet") or {}).get("istenen") or is_["metin"][:300], "\n".join("%d. %s Neden olmaz: %s" % (i, x["yol"], x["neden"]) for i, x in enumerate(y_, 1))),
                             t0, kayit, once, durum="danisma", olcer=olcer)
        except Iptal:
            kayit["durma_nedeni"] = "iptal"
            return self._son(b, is_, self._ozetle({"gecti": False, "test_var": False, "gecen": 0, "toplam": 0, "kanit": [], "destek": [],
                                                   "eksikler": ["iptal"], "maddeler": maddeler}),
                             "İş kullanıcı isteğiyle durduruldu.", t0, kayit, once, durum="iptal", olcer=olcer)
        except Exception as e:      # noqa: BLE001
            log.exception("motor hatası")
            kayit["durma_nedeni"] = "altyapi_hatasi"
            return self._son(b, is_, self._ozetle({"gecti": False, "test_var": False, "gecen": 0, "toplam": 0, "kanit": [], "destek": [],
                                                   "eksikler": [str(e)], "maddeler": maddeler}),
                             "Beklenmeyen hata: %s: %s" % (type(e).__name__, e), t0, kayit, once, durum="basarisiz", olcer=olcer)

    def _sade_cevap(self, is_, b, kayit, k_, son_cevap, once):
        """2.5.5: düzeltme turlarından sonra son yazı işin sahibine değil denetçiye yazılmış oluyor («M4 üç kez reddedildi, dogrula.py…»).
        Dosya / masaüstü işlerinde kullanıcıya kısa, sade bir söz yazılır; asıl yazı kayıtta kalır. Olmazsa eskisi gösterilir."""
        if kayit.get("profil") == "arastirma" and k_["gecti"]:      # 2.5.8 (iş 94): özet dosyaya yazılmış, sohbete yalnız «6 bağlantıyı doğruladım» gelmişti; istenen özetin kendisidir
            d = [p for p in self._uretilenler(b, once) if str(p).lower().endswith((".md", ".txt")) and os.path.isfile(p)]
            if len(d) == 1 and 300 <= os.path.getsize(d[0]) <= 12000:
                y = _metin_oku_(d[0]).strip()
                if len(URL_RX.findall(y)) > len(URL_RX.findall(son_cevap or "")) or _DENETCIYE.search(son_cevap or ""):
                    kayit["son_ham"] = (son_cevap or "")[:6000]
                    return y + "\n\n(Dosyası da hazır: %s)" % os.path.basename(d[0])
        ic = bool(_DENETCIYE.search(son_cevap or ""))      # 2.5.7: «M2: … Kanıt: python cuma.py …» gibi rapor, tek dosyalık programda da kullanıcıya gitmez
        # 2.9.29 (ham söz H1/H7): un takibi Excel'i ilk seferde geçti, sohbete «adlandırılmış hücreler, formüle gömülü değil» diye on satırlık teknik yazı gitti; ilk seferde geçen iş de uzun ya da teknikse sade söylenir
        agir = len(son_cevap or "") > 500 or bool(re.search(r"(?i)[`]|\*\*|[A-Z]:\\|\bformül\w*|adlandırılmış|(?m:^\s*(?:#|\|))", son_cevap or ""))
        if (k_["gecti"] and len(kayit.get("denemeler") or []) < 2 and not ic and not agir) or kayit.get("profil") == "arastirma" or is_.get("_sinav") or callable(is_.get("_gizli_test")):
            return son_cevap
        anlat = bool(re.search(r"(?i)\b(anlat|açıkla|ne işe yara|neden böyle|nasıl çalış|nasıl kullan|neye dikkat)\w*", is_["metin"]))      # 2.7: açıklama istendiyse 2-4 cümleye kırpılmaz
        if anlat and k_["gecti"] and "```" not in (son_cevap or ""):
            temiz = ic_temizle(son_cevap) if ic else son_cevap or ""
            if 120 <= len(temiz) <= 4000 and not _DENETCIYE.search(temiz) and len(temiz) > .4 * len(son_cevap):
                if ic:
                    kayit["son_ham"] = son_cevap[:6000]
                return temiz
        try:
            dosya = [os.path.basename(p) for p in teslimlik(self._uretilenler(b, once), is_.get("metin")) if not str(p).endswith((".py", ".json"))]
            if not dosya and kayit.get("profil") not in ("medya", "genis", "belge") and not ic:
                return son_cevap
            if not dosya and not ic and k_["gecti"] and 0 < len(son_cevap or "") <= 1200 and not re.search(r"```|(?m:^#{1,3} )", son_cevap):
                return son_cevap      # 2.5.7 (iş 63): kısa bilgi cevabı olduğu gibi kalır; «sadeleştirme» sayıları atıp içini boşaltıyordu
            kod = [] if dosya else [os.path.basename(p) for p in self._uretilenler(b, once) if not re.match(r"(dogrula|test_|deneme|kayit)", os.path.basename(str(p)))]
            dosya = dosya or kod
            from . import ozet
            eksik = [str(x).split(": ")[0][:200] for x in k_.get("eksikler") or []][:4]      # 2.5.6: tamamlanmamış işte de sade söz; eksik saklanmaz
            kaynak = "İSTEK: %s\n\nHAZIR DOSYALAR: %s\n\nSAĞLANAN MADDELER:\n%s\n\n%sEKİBİN SON NOTU:\n%s" % (
                is_["metin"][:3000], ", ".join(dosya) or "(dosya yok)", "\n".join("- " + x["metin"][:300] for x in k_.get("maddeler") or [] if not str(x.get("durum")).endswith("_kaldi")),
                "OLMAYANLAR (bunu açıkça söyle):\n%s\n\n" % "\n".join("- " + x for x in eksik) if eksik and not k_["gecti"] else "", (son_cevap or "")[-5000:])
            m = [{"role": "system", "content":
                  ("İş bitti." if k_["gecti"] else "İş TAM bitmedi; bunu ilk cümlede söyle.") + " İşi isteyen kişiye (bilgisayardan anlamaz) sonucu yaz: " + ("6-12 kısa ve sade Türkçe cümle. Ne hazır, ne işe yarar, nasıl çalışır, neden böyle, nasıl kullanılır, neye dikkat edilir. " if anlat else "2-4 kısa ve sade Türkçe cümle. Ne hazır, nerede / nasıl kullanılır, bilmesi gereken bir eksik varsa o. ") +
                  ("" if dosya else "Bir şey SORULDUYSA ilk cümle sorunun cevabıdır; sayıları ve adları aynen ver. ") +
                  "Yalnız sana verilen bilgiyi kullan; vermediğimi ekleme, övme, hitap sözü (abi vb.) kullanma. Komut, kod, JSON, madde numarası, denetçi, kanıt%s YAZMA." % ("" if kod else ", betik (.py) adı")},
                 {"role": "user", "content": kaynak}]
            sayi_ist = bool(re.search(r"(?i)\b(kaç|ne kadar|hesapla\w*)\b", is_["metin"]) and ozet.sayilar(son_cevap) - ozet.sayilar(is_["metin"]))      # sayı soruldu ve bulundu: cevapsız özet olmaz
            for n in range(2):
                c = self._model().sohbet(m, dusunme="off", en_cok=1300 if anlat else 600, sure=90).icerik.strip()
                if 20 <= len(c) <= (3500 if anlat else 1500) and "```" not in c and not re.search(r"\bM\d+\b", c) and ozet.sayilar(c) <= ozet.sayilar(kaynak) and not yazili_sayi(c, kaynak) and not (sayi_ist and not ozet.sayilar(c) - ozet.sayilar(is_["metin"])):
                    kayit["son_ham"] = (son_cevap or "")[:6000]
                    return c
                m = m + [{"role": "assistant", "content": c[:1500]}, {"role": "user", "content": "Olmadı: verilmeyen bir sayı, kod ya da madde numarası var ya da sorulan sayılar eksik. Sayıyı yalnız sana verildiği gibi, rakamla ve birimiyle yaz; emin olmadığını hiç yazma, yazıyla da yazma. Yeniden yaz."}]
            return self._yedek_soz(son_cevap, dosya, k_) if ic else son_cevap
        except Exception:      # noqa: BLE001 — özet yazılamadıysa iş yine teslim edilir
            log.warning("sade cevap", exc_info=True)
            return son_cevap

    @staticmethod
    def _yedek_soz(son_cevap, dosya, k_):
        """Model sade yazamadıysa denetçi raporu yerine kısa, kesin söz (dosya yoksa eski yazı kalır; bilgi kaybolmaz)."""
        if not dosya:
            return son_cevap
        return "%s: %s. Bilgisayardaki «Yapılanlar» sayfasından açabilirsiniz." % ("Hazır ve denendi" if k_["gecti"] else "Hazır ama tam bitmedi, bakılması gerek", ", ".join(dosya[:5]))

    def _izli_ders(self, is_, b, k_, profil, kayit):
        """2.9.32: ders yalnız hatanın kendisi (kesin iz) kontrol çıktısında görülünce verilir. Döner: (ders noları, sistem mesajına ek)."""
        if is_.get("_sinav") or not ayar.duzenek("ders_defteri"):
            return [], ""
        try:
            l = [x for x in dersler.izle("\n".join(list(k_["eksikler"]) + list(k_["kanit"])), is_["metin"], profil) if x[0] not in (kayit.get("izli_ders") or [])]
        except Exception:      # noqa: BLE001
            log.warning("izli ders", exc_info=True)
            return [], ""
        if not l:
            return [], ""
        kayit["izli_ders"] = (kayit.get("izli_ders") or []) + [i for i, _ in l]
        b.olay("📒 Bu hata daha önce görülmüş: %d ders." % len(l))
        return [i for i, _ in l], "\n\nBU HATA DAHA ÖNCE DE ÇIKTI (önce durumuna uyup uymadığına bak; uymuyorsa bırak):\n" + "\n".join("- " + m for _, m in l)

    def _parcali(self, is_, b, pl, talimat, istek, maddeler, once, bitis, kayit, profil, kilit_blok, durum):
        """2.9.32: büyük iş parça parça, her parça temiz sayfada. Döner: son parçanın çalıştırması (düzeltmeler onun oturumunda sürer)."""
        kayit["parcalar"], biten, c = [], [], None
        b.olay("🧩 İş büyük: %d parçada yapılacak." % len(pl))
        for i, p in enumerate(pl):
            dosyalar = [os.path.relpath(x, once["_kok"]) for x in self._degisenler(once)]
            try:
                bozuk = ["%s: %s" % (os.path.basename(p_), h_) for p_, h_ in self._sozdizimi(once)] if i else []
            except Exception:      # noqa: BLE001 — ön bakış olmazsa parça yine yapılır
                bozuk = []
            m = parca.mesaj(talimat, istek, maddeler, pl, i, biten, dosyalar, bozuk, b.calisma)
            b.olay("🧩 %d/%d: %s" % (i + 1, len(pl), p["ne"][:120]))
            for d_ in range(2 if not i else 1):      # 2.9.77 (iş 511): ilk parça işin özüdür; olmadıysa bir kez daha denenir, yine olmazsa üstüne bina kurulmaz
                t, on = self._an(), _anlik(once["_kok"]) if once.get("_kok") else {}
                c = self._calistir_guvenli(b, m, None, "ajan", min(bitis, t + parca.PARCA_SN), kayit, is_, profil, kilit_blok, durum=dict(durum, istek=m))
                son_ = _anlik(once["_kok"]) if once.get("_kok") else {}
                oldu, neden = parca.sonuc(c.yazi(), [x for x, v in son_.items() if on.get(x) != v and ".kilit" not in x])
                kayit["parcalar"].append({"ne": p["ne"], "sn": round(self._an() - t), "durma": c.durma, "oldu": oldu, "neden": neden})
                if oldu or self._sure_bitti(bitis):
                    break
                b.olay("⚠ %d. parça olmadı: %s" % (i + 1, neden[:200]))
                m = parca.mesaj(talimat, istek, maddeler, pl, i, biten, dosyalar, bozuk, b.calisma) + "\n\nBU PARÇAYI AZ ÖNCE DENEDİN, OLMADI: %s\nAynı şeyi yineleme; engeli gerçekten aş ya da başka biçimde yap. Aşamıyorsan taklidini yapma, OLMADI yaz." % neden
            if not oldu and not i:
                kayit.setdefault("yanlis_yol", []).append({"yol": p["ne"][:200], "neden": neden})
                raise YanlisYol()
            biten.append((p["ne"][:160], parca.ozet(c.yazi()) if oldu else "OLMADI: %s (buna güvenme)" % neden))
            parca.kilitle(b.calisma, "%d/%d %s" % (i + 1, len(pl), p["ne"]))
            if self._sure_bitti(bitis):
                break
        return c

    def _ders_al(self, is_, b, kayit, ilk_kapi, k_):
        """Sayaçlar ve yeni ders YALNIZ kesin kontrol sonucuyla (deneme / sınav işleri deftere girmez)."""
        if is_.get("_sinav") or not ayar.duzenek("ders_defteri") or not k_.get("test_var"):
            return
        try:
            dersler.sonuc(kayit.get("dersler"), bool(ilk_kapi and ilk_kapi["gecti"]))
            yontem.sonuc(kayit.get("yontemler"), bool(k_["gecti"]), "Sonradan söylediğim" not in str(is_.get("metin")))
            ya = yontem.cikar(is_, self._model(), ilk_kapi, k_) if ayar.duzenek("yontem_defteri") else None
            if ya:
                b.olay("🧠 Yöntem defterime yazdım: %s (teyit edilince başka işlerde de kullanacağım)" % ya)
            yeni = dersler.cikar(is_, self._model(), ilk_kapi, k_, k_["gecti"], profil=kayit.get("profil") or "")
            if yeni:
                kayit["yeni_ders"] = yeni
                b.olay("📒 Ders çıkarıldı: %s" % yeni[0][:160])
        except Exception:      # noqa: BLE001
            log.warning("ders defteri", exc_info=True)

    def _yontem_al(self, is_, b, kayit, ilk_kapi, k_, son_cevap):
        """2.3: başarılı işten beceri; verilen yöntemin sayacı (yalnız kesin kontrol sonucuyla)."""
        if is_.get("_sinav") or not ayar.duzenek("basari_becerisi") or not k_.get("test_var"):
            return
        try:
            d = basari.sonuc(kayit.get("yontem"), bool(ilk_kapi and ilk_kapi["gecti"]))
            if d:
                b.olay("🎓 Beceri kalıcı oldu: %s" % kayit["yontem"] if d == "kalici" else "🗑 İşe yaramayan yöntem emekli edildi: %s" % kayit["yontem"])
            y = basari.cikar(is_, self._model(), dict(kayit, _cevap=son_cevap), k_, b.calisma)
            if y:
                kayit["yeni_beceri"] = y[1]
                b.olay("🎓 Başarılı işten beceri çıkarıldı: %s (bir kez daha işe yararsa kalıcı olur)" % y[1])
        except Exception:      # noqa: BLE001
            log.warning("başarıdan beceri", exc_info=True)

    def _kapi_tam(self, is_, b, t0, son_cevap, once, maddeler, durum, kayit, oturum, bitis, profil, kilit_blok, rekor, ilk=False):
        """Kesin kapı → (kesin hata yoksa) hedefli tur [yalnız ilk kez] → kesin kapı yeniden → denetçi → en iyi hâl kaydı."""
        self._kabul_duzeltmesi(b, maddeler)
        kodlama_duzelt([p for p in self._uretilenler(b, once) if p not in (once.get("_ozet") or {})])
        son_cevap = acilmadi_notu(asil_metin(self._turkcelestir(is_, son_cevap)), self._adimlar)
        k_ = self._kapi_olay(b, self.kapi(is_, b, t0, son_cevap, once, maddeler, durum))
        if k_["gecti"] and k_["kanitsiz"] and ilk and self._uretilenler(b, once):      # bilgi işinde komutla kanıt aranmaz
            metin = self.hedefli(b, is_, oturum, k_, maddeler, bitis, kayit, profil, kilit_blok)
            if metin:
                y_ = re.sub(r"```json\s*\{\s*\"kanitlar\".*?```", "", metin, flags=re.S).strip()
                son_cevap = y_ if len(y_) >= .6 * len(son_cevap or "") else son_cevap      # 2.5.6: kanıt turunun kısa sözü asıl cevabın yerine geçmesin
                k_ = self._kapi_olay(b, self.kapi(is_, b, t0, son_cevap, once, maddeler, durum))
        if k_["gecti"] and k_["kanitsiz"]:
            k_["kanit"] = list(k_.get("kanit") or []) + self._masa_kaniti()
        if k_["gecti"] and k_["kanitsiz"] and not self._sure_bitti(bitis):
            d = self.denetle(is_, b, maddeler, once, son_cevap, k_)
            kayit["denetci"] = d
            k_ = self._ozetle(k_)
            if not k_["gecti"]:
                son_cevap, k_ = self._cevabi_tamamla(is_, b, maddeler, once, son_cevap, k_, kayit)
        if rekor.dene(k_["puan"], json.loads(json.dumps(k_, default=str)), son_cevap):
            kayit.setdefault("rekor", []).append(list(k_["puan"]))
        k_["_cevap"] = son_cevap
        return k_

    def _cevabi_tamamla(self, is_, b, maddeler, once, son_cevap, k_, kayit):
        """2.7 (iş 138): kart hazırdı, kural denetimi temizdi; yalnız «ne işe yaradığını anlat» cevapta eksikti ve iş 3,5 dakikalık düzeltmeye gidip yine kaldı.
        Dosyalar tamam, eksik olan yalnız SÖZSE ajan yeniden çalıştırılmaz: teslim yazısı gerçek dosyalara bakılarak bir kez yazılır, denetçi yeniden okur."""
        eksik = [x for x in maddeler if x["durum"] in ("denetci_kaldi", "belirsiz")]
        baska = [e for e in k_["eksikler"] if not any(str(e).startswith(x["no"] + " ") for x in eksik)]
        if not eksik or baska or not all(_ANLATIM.search(x["metin"]) for x in eksik) or is_.get("_sinav") or kayit.get("cevap_tamam", 0) >= 2:
            return son_cevap, k_
        kayit["cevap_tamam"] = kayit.get("cevap_tamam", 0) + 1
        try:
            gercek, _ = self._denetci_girdisi(b, once, son_cevap, " ".join(x["metin"] for x in eksik), is_["metin"])
            y = self._model().sohbet([{"role": "system", "content": "Dosyalar hazır. Sen yalnız kullanıcıya verilecek TESLİM YAZISINI yazıyorsun. Okuyan bilgisayardan anlamaz. Sade, doğru Türkçe; 5-12 kısa cümle ya da madde. "
                "Sırayla: ne hazır (dosya adları), ne işe yarar, nasıl çalışır, neden böyle yapıldı, nasıl kullanılır / bağlanır, neye dikkat edilir. İstenmeyen başlığı atla. "
                "Yalnız aşağıdaki GERÇEKLERDEN yaz; dosyada olmayan sayı, parça, özellik uydurma. Kod, komut, madde numarası, «denetçi» sözü yazma."},
                {"role": "user", "content": "İSTEK:\n%s\n\nYAZIDA EKSİK BULUNANLAR (hepsi açıkça yer alsın):\n%s\n\nGERÇEKLER:\n%s" % (is_["metin"][:3000], "\n".join("- " + x["metin"] for x in eksik), gercek[:26000])}],
                dusunme="off", en_cok=1400, sure=120).icerik.strip()
            if not 80 <= len(y) <= 6000 or "```" in y or _DENETCIYE.search(y):
                return son_cevap, k_
            b.olay("✍ Dosyalar tamam; yalnız açıklaması eksikti, yeniden yazıldı.")
            for x in eksik:
                x["durum"], x["kanit"] = "kanitsiz", ""
            k_["gecti"], k_["eksikler"] = True, []
            self.denetle(is_, b, maddeler, once, y, k_)
            k_ = self._ozetle(k_)
            return y, k_
        except Exception:      # noqa: BLE001 — yazılamadıysa eski yol (düzeltme turu) sürer
            log.warning("cevabı tamamlama", exc_info=True)
            for x in eksik:
                x["durum"] = x["durum"] if x["durum"] != "kanitsiz" else "denetci_kaldi"
            return son_cevap, self._ozetle(k_)

    def _masa_kaniti(self):
        """Bilgisayar işinde (site aç, pencere kapat) programın KENDİ gördüğü: komutun çıktısı + şu an gerçekten açık olan pencereler. Denetçi sözle değil bununla karar verir (iş 89)."""
        k = [x for x in getattr(self, "_adimlar", None) or [] if re.search(r"bilgin_ekip\.masa\s+(ac|baslat|calistir|kapat|tus|not-yaz)\b", str(x.get("hedef") or "")) and re.search(r"✔|kapatıldı:", str(x.get("cikti") or ""))]
        olcum = [x for x in getattr(self, "_adimlar", None) or [] if re.search(r"bilgin_ekip\.masa\s+(klasor|durum|buyuk)\b", str(x.get("hedef") or "")) and not x.get("hata") and len(str(x.get("cikti") or "")) > 30][-2:]
        o = ["✔ programın kendi ölçümü (doğru say): %s" % x["cikti"].strip()[:1200] for x in olcum]      # iş 92: 134 dosya doğru sayılmıştı, denetçi «kanıt yok» dedi
        if not k:
            return o
        l = o + ["✔ bilgisayar komutu: %s → %s" % (re.search(r"bilgin_ekip\.masa\s+(.{1,160})", x["hedef"])[1], x["cikti"].strip()[:900] if "masa calistir" in x["hedef"] else x["cikti"].strip().split("\n")[0][:200]) for x in k[-4:]]
        try:
            from . import masa
            on, p = masa.pencereler()
            l.append("✔ şu an bilgisayarda açık pencereler (iş bitince de açık kalırlar): %s; önde: %s" % (" | ".join(x[:90] for x in p[:15]), on or "-"))
        except Exception:      # noqa: BLE001 — oturum kapalı vb.
            pass
        return l

    def _turkcelestir(self, is_, c):
        """2.5.7 (iş 78): rapor 2. dakikada hazırdı; sohbet cevabına kaçan TEK Çince harf yüzünden düzeltme turları açıldı, harf modele geri gösterildikçe model onu yineledi
        ve iş «olmadı» diye bitti. Cevaptaki yabancı harf artık düzeltme turu açmaz: yazı bir kez yeniden yazdırılır, olmazsa harfler atılır."""
        from .govde import YABANCI, yabanci_harf, yabanci_serbest
        if not c or not ayar.duzenek("yabanci_yazi") or not yabanci_harf(c) or yabanci_serbest(is_.get("metin"), is_.get("talimat")):
            return c
        sade = re.sub(r"[ \t]{2,}", " ", re.sub(r"[`«\"'(\[]*(?:%s[-\s]?)+[`»\"')\]]*" % YABANCI.pattern, " ", c)).strip()
        try:
            from . import ozet
            y = self._model().sohbet([{"role": "system", "content": "Verilen yazıyı AYNI anlam, aynı düzen, aynı sayılar ve aynı adreslerle yalnız Türkçe yaz. Eksik kalmış sözcüğü cümleye uyan Türkçe sözcükle tamamla. Açıklama ekleme."},
                                      {"role": "user", "content": sade[:12000]}], dusunme="off", en_cok=3000, sure=90).icerik.strip()
            if .5 * len(sade) <= len(y) <= 1.6 * len(sade) and not yabanci_harf(y) and ozet.sayilar(y) == ozet.sayilar(sade) and set(re.findall(r"https?://[^\s)>\]]+", y)) == set(re.findall(r"https?://[^\s)>\]]+", sade)):
                return y
        except Exception:      # noqa: BLE001 — model cevap vermezse harfleri atılmış hâli yeter
            log.warning("türkçeleştirme", exc_info=True)
        return sade

    def _profil_genislet(self, b, profil, kayit):
        p = kabul.kilit_klasoru(b) / "arac_istegi.json"
        if profil != "hepsi" and p.exists():
            try:
                j = json.loads(p.read_text(encoding="utf-8"))
                p.unlink()
            except (OSError, ValueError):
                j = {}
            b.olay("🧰 Ajan «%s» araçlarını istedi; sonraki deneme geniş araçlarla." % j.get("grup", "geniş"))
            kayit["profil_genisledi"] = j
            return "hepsi" if profil == "genis" or j.get("grup") == "hepsi" else "genis"
        return profil

    def _metin_modeli(self, profil, kayit):
        """Türkçe metin ağırlıklı işler için ölçümle seçilen model (ayar model.metin_modeli = ikinci)."""
        a = ayar.oku()["model"]
        if profil != "belge" or a.get("metin_modeli") != "ikinci" or not a.get("ikinci_dosya") or not self.sunucu:
            return
        if self.sunucu.hazirla("ikinci"):
            kayit["model"] = a.get("ikinci_ad") or "ikinci"

    def _kabul_bildir(self, b, maddeler):
        d = getattr(b, "depo", None)
        if d is not None and hasattr(d, "kabul_yaz"):
            try:
                d.kabul_yaz(b.is_id, [{k: x.get(k) for k in ("no", "metin", "durum", "kanit")} for x in maddeler])
            except Exception:      # noqa: BLE001 — eski Depo bu isteği tanımaz; iş sürer
                log.info("kabul listesi Depo'ya yazılamadı (eski Depo olabilir)")

    def _kabul_duzeltmesi(self, b, maddeler):
        """Kullanıcı listeyi telefondan düzelttiyse bir sonraki kapı yeni listeyle yapılır."""
        d = getattr(b, "depo", None)
        if d is None or not hasattr(d, "kabul_oku"):
            return
        try:
            metin = d.kabul_oku(b.is_id)
        except Exception:      # noqa: BLE001
            return
        if metin and metin.strip() != kabul.liste_metni(maddeler).strip():
            yeni = kabul.duzeltmeyi_uygula(maddeler, metin)
            maddeler[:] = yeni
            b.olay("📝 Kabul listesi kullanıcı tarafından düzeltildi; denetim yeni listeyle yapılacak.")

    @staticmethod
    def _oturum_ozeti(c):
        """2.9.7 (iş 207): yeni oturum neyin okunduğunu ve ne düşünüldüğünü bilmiyordu, her şeyi baştan okuyordu."""
        ok = list(dict.fromkeys(x["hedef"] for x in c.araclar if x["arac"] in ("read", "bilgin_satir_oku") and x.get("hedef")))
        yz = list(dict.fromkeys(x["hedef"] for x in c.araclar if x["arac"] in DUZENLEYEN and x.get("hedef")))
        s = ""
        if c.son_dusunce:
            s += "\n\nÖNCEKİ OTURUMDA VARDIĞIN SONUÇ (kendi düşüncen; doğruysa uygula, baştan düşünme):\n" + c.son_dusunce[-3500:]
        if ok:
            s += "\n\nÖNCEKİ OTURUMDA OKUNANLAR: %s\n%sBunların HEPSİNİ yeniden okuma, yer yetmiyor. Bir dosyayı oku, hemen düzelt, sonra sıradakine geç." % (
                ", ".join(ok[:25]), "" if yz else "Hepsini okuyup hiçbirini düzeltmeden yerin bitti. ")
        return s

    def _devir_notu(self, is_, istek, maddeler, k_, kayit, once, bitis, ust):
        """Motorun yazdığı kısa, kesin devir notu (ham sohbet ve eski düşünceler YOK)."""
        degisen = [os.path.relpath(p, once["_kok"]) for p in self._degisenler(once)[:20]]
        denenen = []
        for d in kayit["denemeler"][-6:]:
            denenen.append("kademe %s (%s): %s, %d araç adımı" % (d["kademe"], d.get("adim"), d["durma"], d["arac"]))
        sonraki = (k_["eksikler"][:1] or (["%s maddesini karşıla" % k_["kanitsiz"][0]] if k_.get("kanitsiz") else
                                          ["klasördeki dosyalara bak, kaldığın yerden sürdür ve işi bitir"]))[0]
        return ("%s\n\nASIL İSTEK (birebir; kimlik %s):\n%s\n\nMADDE DURUMLARI:\n%s\n\nKESİN KONTROL SONUCU:\n%s\n\nDEĞİŞEN DOSYALAR: %s\n\n"
                "SON HATALAR:\n%s\n\nDENENİP OLMAYANLAR:\n%s\n\nYASAK: var olan testleri değiştirme; aynı yolu aynen tekrarlama.\n"
                "KALAN SÜRE: %d dk\nSONRAKİ TEK ADIM: %s\n\nÇalışma klasörü (dosyalar önceki denemelerden kalma): %s\n"
                "Önce sorunu iyice düşün, sonra yap, sonra kendin test et." % (
                    ust, hashlib.sha1(istek.encode("utf-8")).hexdigest()[:8], istek,
                    "\n".join("%s. [%s] %s" % (x["no"], x["durum"], x["metin"]) for x in maddeler),
                    "\n".join(k_["kanit"])[-2500:] or "(yok)", ", ".join(degisen) or "(yok)",
                    "\n".join("- " + e for e in k_["eksikler"][:8]) or "(yok)", "\n".join("- " + d for d in denenen) or "(yok)",
                    max(0, int((bitis - self._an()) / 60)), sonraki[:300], once["_kok"]))

    def _sure_bitti(self, bitis):
        if getattr(self, "_kesim", 0) >= FREN["kesim"]:
            return True
        return self._an() >= bitis - 30

    def _calistir_guvenli(self, b, mesaj, oturum, adim, bitis, kayit, is_, profil="genis", kilit_blok="", durum=None):
        """Tek ajan çalıştırması; süre işin kalanıyla sınırlı. Model sunucusu düşmüşse bir kez yeniden başlatıp tekrarlar
        (altyapı hatası «başarısız deneme» sayılmaz). Bağlam dolarsa devir notuyla yeni oturum (aynı kademe; en çok 3)."""
        if b.iptal:
            raise Iptal()
        if adim in (True, False):      # eski çağrı biçimi (dusun)
            adim = "temiz" if adim else "ajan"
        tavan = {"ajan": FREN["hizli_sn"], "duzeltme": FREN["duzeltme_sn"], "temiz": FREN["temiz_sn"]}.get(adim, FREN["hizli_sn"])
        devir = tekrar_n = 0
        c = None
        for deneme in range(4 + FREN["devir"]):
            kalan = max(60, int(bitis - self._an()))
            sure = min(tavan, kalan)
            c = opencode(b, mesaj, b.calisma, oturum, adim == "temiz", sure, sinav=bool(is_.get("_sinav")), adim=adim, profil=profil,
                         kilit_blok=kilit_blok)
            kayit["denemeler"].append({"kademe": kayit["kademe"], "adim": adim, "sure_sn": round(c.sure), "durma": c.durma or "bitti",
                                       "arac": len(c.araclar), "cikis": c.cikis, "istem_en_cok": c.vekil.get("en_buyuk_istem"),
                                       "uretim": c.vekil.get("uretim")})
            for k in kayit["vekil"]:
                if k == "en_buyuk_istem":
                    kayit["vekil"][k] = max(kayit["vekil"][k], c.vekil.get(k) or 0)
                else:
                    kayit["vekil"][k] += c.vekil.get(k) or 0
            kayit["tikanma"] += c.tikanma
            kayit["dis_etki"] += c.vekil.get("dis_etki") or []
            for gz in c.vekil.get("gizli_yazi") or []:
                if gz not in kayit.setdefault("gizli_yazi", []):
                    kayit["gizli_yazi"].append(gz)
                    b.olay("🛡 Okunan bir sayfa ya da belgede gözle görülmeyen gizli yazı vardı; modele verilmedi: «%s»" % gz[:120])
            if self.sunucu and hasattr(self.sunucu, "tasma"):
                tm = self.sunucu.tasma(c.vekil.get("hiz") or [])
                if tm:
                    b.olay("🧯 " + tm)
                    kayit.setdefault("tasma", []).append(tm)
            if durum is not None:
                durum["gezilen"] |= c.gezilen
                durum["son_bitis"] = c.vekil.get("son_bitis", "")
            if c.durma == "iptal" or b.iptal:
                raise Iptal()
            kayit["adimlar"] = self._adimlar = ((kayit.get("adimlar") or []) + c.araclar)[-400:]
            if c.durma in ("tekrar_hata", "tekrar_eylem", "tekrar_salinim", "sure_siniri"):
                kayit["durma_son"] = c.durma
            self._degisiklik_kaydet(b, c)
            if _altyapi_hatasi(c) and deneme == 0:
                b.olay("⚠ Model sunucusuna ulaşılamadı; yeniden başlatılıp tekrar deneniyor (bu sayılmaz).")
                if self.sunucu:
                    self.sunucu.baslat(self.sunucu.hangisi or "ana")
                kayit["denemeler"][-1]["durma"] = "altyapi_hatasi"
                continue
            if c.vekil.get("tekrar_kesildi"):      # 2.5.7 (iş 79): model her 36 saniyede bir aynı şeyi yazıp kesildi, on dakika böyle döndü
                self._kesim += 1
                if self._kesim == FREN["kesim"]:
                    b.olay("⏹ Model %d kez üst üste kendini tekrarladı; boşa uğraşılmıyor, iş burada bırakıldı." % self._kesim)
                if self._kesim >= FREN["kesim"]:
                    kayit["denemeler"][-1]["durma"] = c.durma = "model_tekrar"
                    break
            pc = str(c.vekil.get("tekrar_parca") or "").strip()
            if c.vekil.get("tekrar_kesildi") and self.sunucu and self._tazeleme < 2 and (len(set(pc)) <= 2 or tekrar_n >= 1):
                # 2.5.6 (24.12.2026 02:46, iş 50): model önbelleği bozulunca HER istek tek harf yazıp kesildi; 14 deneme boşa gitti. Model tazelenince düzeliyor.
                self._tazeleme += 1
                b.olay("🧯 Model bozuk yazı üretmeye başladı; tazelenip aynı yerden sürdürülüyor.")
                kayit["denemeler"][-1]["durma"] = "model_tazelendi"
                self.sunucu.durdur()
                self.sunucu.baslat(self.sunucu.hangisi or "ana")
                if c.oturum:
                    oturum, mesaj = c.oturum, "Teknik bir kesinti oldu. Kaldığın yerden sürdür; yaptıkların yerinde duruyor."
                continue
            if c.vekil.get("tekrar_kesildi") and not c.durma and c.oturum and tekrar_n < 2 and not self._sure_bitti(bitis):
                tekrar_n += 1
                b.olay("⛔ Model aynı şeyi tekrarlamaya başladı; yazması kesildi, farklı yoldan sürdürülüyor (%d/2)." % tekrar_n)
                kayit["denemeler"][-1]["durma"] = "tekrar_uretim"
                mesaj = ("Yazarken kendini tekrar etmeye başladın, bu yüzden yanıtın kesildi. Tekrarlanan parça: «%s»\nBaştan yazma. Şimdiye kadar yaptıklarını koru, işin "
                         "KALAN kısmını farklı bir yolla ve kısa yazarak bitir." % c.vekil.get("tekrar_parca", "")[:160].strip())
                oturum = c.oturum
                continue
            if c.durma == "yanlis_yol" or getattr(b, "yon_dur", None):      # 2.9.38: aynı sohbete, kullanıcı gibi: «burada hata yapıyorsun»; ikinci kez olursa iş bırakılır
                g_ = getattr(b, "gozcu", None)
                r_, birak = g_.al() if g_ else (None, True)
                kayit.setdefault("yanlis_yol", []).append(r_)
                if birak or self._sure_bitti(bitis):
                    raise YanlisYol()
                b.olay("💬 Kendime sordum: ne anladım, ne yaptım, nerede yanıldım. Doğru yoldan baştan başlıyorum.")
                mesaj, oturum = gozcu.uyari(is_["metin"], r_), c.oturum
                try:      # 2.9.45: uyarıdan sonra aynı yola dönüyordu (iş 279); doğru yolu bulsun diye yeniden aranır
                    eski = [x["yol"] for x in kayit["yanlis_yol"] if x] + ([kayit["yol"]["yollar"][kayit["yol"]["secilen"]]["ad"]] if kayit.get("yol") else [])
                    yl = yol.bul(is_["metin"], self._model(), getattr(b, "bek", None), eski, b.olay, dosya=g_.dosya.parent / "yol-2.md")
                    if yl:
                        kayit["yol"] = yl
                        mesaj += yol.istem(yl)
                except Exception:      # noqa: BLE001
                    log.warning("yol arama 2", exc_info=True)
                continue
            if c.durma == "zorlanma" and c.oturum and not self._sure_bitti(bitis):
                mesaj = ("Dakikalardır farklı hatalar alıyorsun; bu yol tutmuyor, onu bırak. Son hatalar: %s\nŞimdi önce iki cümleyle yaz: asıl istenen dosya / sonuç ne, onu en az parçayla veren EN BASİT yol hangisi? "
                         "Sana verilen beceride hazır bir çağrı varsa onu kullan; yeni paket kurma, dış kütüphane arama. Sonra yalnız o yolu uygula, bir kez dene ve bitir. Gerçekten yapılamıyorsa nedenini tek cümleyle söyle ve dur."
                         % " | ".join(c.son_hatalar)) + (yol.hata_ara(c.son_hatalar) if ayar.duzenek("yol_arama") else "")
                oturum = c.oturum
                continue
            if c.durma == "komut_takildi" and c.oturum and tekrar_n < 2 and not self._sure_bitti(bitis):      # iş 86: 13 dakika boş beklemişti
                tekrar_n += 1
                mesaj = ("Son çalıştırdığın komut hiç geri dönmedi ve kesildi: kapanmayan bir program (sunucu, pencere, soru bekleyen komut) başlattın. Dosyaların yerinde duruyor. Aynı komutu yineleme. "
                         "Sunucuyu şöyle dene: python -m bilgin_ekip.dene sunucu DOSYA.py \"GET /\" (kendisi açar, dener, kapatır). Soru soran programa cevabı baştan ver. Bir kez dene ve bitir.")
                oturum = c.oturum
                continue
            if c.durma in ("buyuk_yazim", "tekrar_okuma") and c.oturum and tekrar_n < 2 and not self._sure_bitti(bitis):
                tekrar_n += 1
                mesaj = ("«%s» dosyasını değişmediği hâlde baştan sona tekrar tekrar okudun; içeriği biliyorsun. Artık okuma: eksik varsa yalnız o satırları düzelt, "
                         "bir kez dene ve bitir; eksik yoksa hemen bitir." % c.buyuk_ad) if c.durma == "tekrar_okuma" else ("«%s» yerinde duruyor; onu baştan yazma (her yazış bir dakikadan uzun sürüyor ve bağlamı dolduruyor). bilgin_satir_oku ile yalnız değişecek yeri oku, "
                         "bilgin_satir_duzenle ile yalnız orayı değiştir. Değişecek bir şey kalmadıysa işi bitir." % c.buyuk_ad)
                oturum = c.oturum
                continue
            if c.durma == "baglam_dolu" and devir < FREN["devir"] and not self._sure_bitti(bitis):
                devir += 1
                kayit["devir"] += 1
                # 2.2: önceden yalnız ilk istek taşınıyordu; kullanıcının ek talimatı, ekleri ve kabul listesi kayboluyordu
                dr = durum or {}
                once = dr.get("once") or {"_kok": str(b.calisma), "_ozet": {}, "_icerik": {}}
                k_gecici = {"kanit": [], "eksikler": [], "kanitsiz": []}
                istek = dr.get("istek") or (is_["metin"] + (("\n\nKULLANICININ GETİRDİĞİ TALİMAT (buna uy):\n" + is_["talimat"]) if is_.get("talimat") else ""))
                mesaj = "%s\n\n%s" % (dr.get("talimat") or TALIMAT, self._devir_notu(is_, istek, dr.get("maddeler") or [], k_gecici, kayit, once, bitis,
                                                                  "Bağlam doldu; işe YENİ oturumda kaldığın yerden devam et. Son yazdığın: %s" %
                                                                  ("\n".join(c.metin))[-1500:]) + self._oturum_ozeti(c))
                oturum = None
                continue
            return c
        return c

    def _degisiklik_kaydet(self, b, c):
        for x in c.araclar:      # telefona gidecek dosyalar ve «ne yaptım» listesi için
            if x["arac"] in DUZENLEYEN and x["hedef"] and not (x["arac"] == "bilgin_satir_duzenle" and x["cikti"].startswith(("YAZILMADI", "YAPILMADI", "Değişiklik yok"))):
                p = x["hedef"] if os.path.isabs(x["hedef"]) else str(Path(b.calisma) / x["hedef"])
                b.degisiklik.append(("değiştirildi: " if x["arac"] != "write" else "yazıldı: ") + p)
            elif x["arac"] in ("bash", "shell") and x["hedef"]:
                b.degisiklik.append("komut: " + x["hedef"][:200])
                b.kanitlar.append({"komut": x["hedef"][:300], "kod": 1 if x["hata"] else 0, "cikti": x["cikti"][:1200]})

    def _kapi_olay(self, b, k):
        mad = k.get("maddeler") or []
        if k["test_var"]:
            b.olay("%s Kesin kapı: %d/%d geçti%s." % ("✅" if k["gecti"] else "❗", k["gecen"], k["toplam"],
                                                      "; %d madde kanıt bekliyor" % len(k["kanitsiz"]) if k.get("kanitsiz") else ""))
        else:
            b.olay("%s Kesin kontrol yok; %d madde kanıt bekliyor." % ("ℹ", len(k.get("kanitsiz") or [])) if mad else "ℹ Kesin kontrol yok.")
        return k

    def _ikinci_aday(self, is_, b, t0, once, ilk_mesaj, k1, cevap1, bitis, kayit, maddeler, durum, profil, kilit_blok):
        """Kritik iş: başlangıç hâlinin kopyasında bağımsız ikinci deneme; kesin kapıya göre iyisi kalır (birleştirme yok)."""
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
        b2.kart = getattr(b, "kart", None)
        c = self._calistir_guvenli(b2, ilk_mesaj.replace(str(kok), str(aday)) + "\n\nYaklaşım: önce testi / beklenen sonucu yaz, sonra en küçük "
                                   "değişiklikle yap.", None, "temiz", bitis, kayit, is_, profil, kilit_blok,
                                   durum=dict(durum, once=None, gezilen=set(durum.get("gezilen") or ())))
        cevap2 = c.yazi()
        donusum = {p: str(aday / Path(p).relative_to(kok)) for p in once["_ozet"]}
        once2 = dict(once, _kok=str(aday), _ozet={donusum[p]: v for p, v in once["_ozet"].items()},
                     _icerik={donusum[p]: v for p, v in once["_icerik"].items() if p in donusum},
                     _testler={donusum.get(p, p): v for p, v in (once.get("_testler") or {}).items()})
        m2 = json.loads(json.dumps(maddeler))
        for x in m2:
            x["durum"], x["kanit"] = "kanitsiz", ""
        k2 = self.kapi(is_, b2, t0, cevap2, once2, m2, durum)
        b.olay("🥈 İkinci aday: %d/%d kesin kontrol (birinci: %d/%d)." % (k2["gecen"], k2["toplam"], k1["gecen"], k1["toplam"]))

        def puan(k, kok_, once_):
            boyut = sum(len(Path(p).read_bytes()) for p in self._degisenler(dict(once_, _kok=kok_)) if Path(p).is_file())
            return (1 if k["gecti"] else 0, k["gecen"], -boyut)
        if puan(k2, str(aday), once2) > puan(k1, str(kok), once):
            b.olay("🥈 İkinci aday daha iyi; o kullanılıyor.")
            for p in kok.rglob("*"):
                if p.is_file() and str(p) not in once["_ozet"] and not _atla(p):
                    p.unlink()
            for p in aday.rglob("*"):
                if p.is_file():
                    h = kok / p.relative_to(aday)
                    h.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, h)
            b.degisiklik += [d.replace(str(aday), str(kok)) for d in b2.degisiklik]
            b.kanitlar += b2.kanitlar
            kayit["kazanan_aday"] = 2
            shutil.rmtree(aday, ignore_errors=True)
            for x in maddeler:
                x["durum"], x["kanit"] = "kanitsiz", ""
            return self.kapi(is_, b, t0, cevap2, once, maddeler, durum), cevap2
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
    @staticmethod
    def _aynen_duruyor(x):
        """2.5.7 (iş 76): yedek, komutta adı geçen her dış dosya için alınır (betiği yalnız ÇALIŞTIRMAK da dahil). İş sonunda dosya yedeğiyle bire bir aynıysa dokunulmamıştır."""
        try:
            if not x.get("vardi") or not x.get("yedek") or os.path.getsize(x["yol"]) != os.path.getsize(x["yedek"]):
                return False
            return Path(x["yol"]).read_bytes() == Path(x["yedek"]).read_bytes()
        except OSError:
            return False      # silinmiş ya da okunamıyor: uyarı kalır

    def _son(self, b, is_, k_, cevap, t0, kayit, once, durum=None, olcer=None):
        if getattr(b, "gozcu", None):
            b.gozcu.bitir()
        sure = time.time() - t0
        degisen = self._degisenler(once)
        mad = k_.get("maddeler") or []
        dis = [x for x in kayit.get("dis_etki") or [] if not self._aynen_duruyor(x)]
        geri_alinamaz = any(x.get("vardi") for x in dis)      # iş klasörü dışında var olan bir dosyaya dokunuldu
        kanit = "kesin" if k_.get("kesin_tam") else ("destek" if any(x["durum"] in ("destek_gecti", "denetci_gecti") for x in mad) or
                                                     k_.get("destek") else "yok")
        takilan = [x["metin"].strip().rstrip(".")[:140] for x in mad if x["durum"] == "denetci_kaldi"]
        if durum is None:
            if not k_["gecti"] and self._yalniz_gorus(k_) and cevap and not self._uretilenler(b, once) and sum(str(x["durum"]).endswith("_gecti") for x in mad) >= .5 * len(mad):      # yalnız dosyasız bilgi işi
                durum = "dogrulanamadi"      # 2.5.8: kesin kontroller geçti, yalnız denetçinin görüşü olumsuz; sonuç kullanıcıya verilir, takıldığı yer söylenir
            elif not k_["gecti"]:
                durum = "danisma"
            elif k_.get("belirsiz") or k_.get("kanitsiz") or ((bool(is_.get("kritik")) or geri_alinamaz) and kanit != "kesin"):
                durum = "dogrulanamadi"      # kullanıcı bakmalı (telefonda «Kabul ediyorum» iki dokunuşla)
            elif kanit == "kesin":
                durum = "dogrulandi"
            elif degisen or self._uretilenler(b, once):
                durum = "teslim"            # kesin testi yok; destek kanıtı + denetçi uygun buldu
            else:
                durum = "cevap"
        kayit["test_sonucu"] = ("gecti" if k_["gecti"] else "kaldi") if k_["test_var"] else ("inceleme_gecti" if k_["gecti"] else "inceleme_kaldi")
        cevap = re.sub(r"(?m)^\s*KONTROL:\s*(TAMAM|EKSİK.*)$", "", cevap or "").strip()
        md = None
        if durum == "danisma":
            md = danisma.hazirla(is_, {"tur": is_.get("tur"), "ozet": "", "adimlar": []}, [], k_["eksikler"], k_["eksikler"], self._ilgili(once))
            cevap = (cevap + "\n\n" if cevap else "") + "⚠ Kontrolden geçemedi: " + "; ".join(k_["eksikler"])[:800] + "\nDanışma dosyası hazır."
        elif durum == "dogrulanamadi":
            neden, me = [], {x["no"]: x["metin"].strip().rstrip(".")[:140] for x in mad}      # 2.5.6: «M3, M4» değil, maddenin kendisi yazılır
            for x in list(k_.get("belirsiz") or []) + list(k_.get("kanitsiz") or []):
                neden.append("«%s» kendim tam deneyemedim" % me.get(x, x))
            neden += ["denetçi şuna takıldı: «%s»" % x for x in takilan[:3]]
            if geri_alinamaz:
                neden.append("iş klasörü dışında %d dosyaya dokunuldu (yedekleri alındı)" % sum(1 for x in dis if x.get("vardi")))
            if is_.get("kritik") and kanit != "kesin":
                neden.append("kritik iş ve kesin testi yok")
            cevap = (cevap + "\n\n" if cevap else "") + "🔎 Lütfen bakın: " + "; ".join(neden) + "."
        dogrulama = self._dogrulama_metni(k_, mad, b, dis)
        gercek = list(dict.fromkeys(d for d in b.degisiklik if d.startswith(("yazıldı: ", "değiştirildi: ", "komut: "))))
        ek = ""
        if gercek:
            ek = "\n\n**Kayıtlı işlemler (%d):**\n" % len(gercek) + "\n".join("- " + g[:200] for g in gercek[-20:])
        enerji = olcer.bitir() if olcer else {}
        alt = "\n\n— ⏱ %d dk %02d sn · kademe %d · %d ajan çalıştırması · kanıt: %s%s" % (
            sure // 60, sure % 60, kayit["kademe"], len(kayit["denemeler"]), {"kesin": "kesin", "destek": "kesin testi yok", "yok": "yok"}[kanit],
            (" · %.1f Wh" % enerji["gpu_wh"]) if isinstance(enerji.get("gpu_wh"), (int, float)) else "")
        try:
            with open(b.calisma / "kayit.json", "w", encoding="utf-8") as f:
                json.dump({"metin": is_["metin"], "is": {k: v for k, v in is_.items() if not callable(v)}, "durum": durum, "cevap": cevap, "kapi": k_, "motor": kayit,
                           "degisiklik": b.degisiklik, "sure_sn": round(sure, 1), "enerji": enerji}, f, ensure_ascii=False, indent=1, default=str)
            if md:
                (b.calisma / "DANISMA.md").write_text(md, encoding="utf-8")
        except OSError:
            pass
        if kayit["durma_nedeni"] == "soru":
            ek = alt = ""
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
            if kayit["durma_nedeni"] != "soru":
                hafiza.kaydet(is_, is_.get("tur", ""), durum, cevap[:2000], [os.path.basename(x) for x in dosyalar])
        except Exception:      # noqa: BLE001
            pass
        motor = {"kademe": kayit["kademe"], "durma_nedeni": kayit["durma_nedeni"], "test_sonucu": kayit["test_sonucu"],
                 "deneme": len(kayit["denemeler"]), "egitime_uygun": bool(k_["test_var"] and kanit == "kesin"), "kanit": kanit,
                 "maddeler": [{"no": x["no"], "metin": x["metin"][:300], "durum": x["durum"], "kanit": (x.get("kanit") or "")[:300]} for x in mad],
                 "profil": kayit.get("profil"), "model": kayit.get("model"), "sure_sn": round(sure), "vekil": kayit.get("vekil"),
                 "tikanma": kayit.get("tikanma")[:10], "dis_etki": dis[:20], "rekor_kullanildi": kayit.get("rekor_kullanildi"),
                 "denetci": kayit.get("denetci"), "niyet": kayit.get("niyet"), "devir": kayit.get("devir"), "beceriler": kayit.get("beceriler") or [],
                 "yeni_ders": kayit.get("yeni_ders") or [], "yontem": kayit.get("yontem"), "yeni_beceri": kayit.get("yeni_beceri"), "test_degisti": [os.path.basename(p) for p in k_.get("test_degisti") or []]}
        motor.update(enerji)
        return {"durum": durum, "sonuc": (cevap or "(cevap yok)") + ek + alt, "dogrulama": dogrulama,
                "dogrulama_gecti": bool(k_["gecti"] and kanit == "kesin"), "danisma": md, "dosyalar": teslimlik(dosyalar, is_.get("metin"))[-20:], "motor": motor}

    @staticmethod
    def _dogrulama_metni(k_, mad, b, dis):
        ad = {"kesin_gecti": "✔ kesin", "kapsandi": "✔ kullanıcı testiyle", "destek_gecti": "✔ destek (motorun çalıştırdığı komut)",
              "denetci_gecti": "✔ denetçi (alıntı bulundu)", "kesin_kaldi": "✘ kesin", "denetci_kaldi": "✘ denetçi", "belirsiz": "? belirsiz",
              "kanitsiz": "? kanıt yok"}
        s = []
        if mad:
            s.append("KABUL LİSTESİ:\n" + "\n".join("%s %s. %s — %s" % (ad.get(x["durum"], x["durum"]), x["no"], x["metin"][:200], (x.get("kanit") or "")[:200])
                                                     for x in mad))
        if k_.get("kanit"):
            s.append("KESİN KONTROLLER:\n" + "\n".join(k_["kanit"]))
        if k_.get("destek"):
            s.append("DESTEK (tek başına kanıt sayılmaz):\n" + "\n".join(k_["destek"]))
        if dis:
            s.append("İŞ KLASÖRÜ DIŞINDA DOKUNULAN DOSYALAR:\n" + "\n".join("- %s %s%s" % (x.get("arac"), x.get("yol"), " (yedek: %s)" % x["yedek"]
                                                                                          if x.get("yedek") else "") for x in dis[:20]))
        if b.kanitlar:
            s.append("\n\n".join("$ %s\n(çıkış %s)\n%s" % (x["komut"][:300], x["kod"], x["cikti"][:800]) for x in b.kanitlar[-8:]))
        return "\n\n".join(s)

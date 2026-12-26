"""2.3 — Anayasal kabiliyet 1: dosyayı ŞAŞIRMADAN düzeltme (satır işaretli düzenleme).

Sorun: model «şu parçayı bununla değiştir» derken bir boşluğu yanlış hatırlarsa düzeltme ya uygulanmaz ya yanlış yere gider; satır numarası da
araya satır girince kayar. Çözüm: dosya okunurken her satır «42:k7f│ kod» biçiminde, içeriğinden hesaplanan kısa bir işaretle gösterilir.
Düzeltme bu işaretle istenir; işaret o satırın ŞU ANKİ içeriğiyle tutmuyorsa HİÇBİR ŞEY yazılmaz, güncel satırlar gösterilir.

* Bir çağrıdaki işlemlerin hepsi ya birlikte uygulanır ya hiçbiri (yarım düzeltme olmaz). Çakışan işlemler reddedilir.
* Satır sonu (CRLF / LF), BOM, kodlama (UTF-8 / Windows-1254) ve dosya sonu olduğu gibi kalır.
* Sağlam bir .py / .json dosyasını bozacak düzeltme yazılmaz (bilerek isteniyorsa yine_de=true).
* Eski hâli yedeklenir; yazma tek hamlede olur (elektrik kesilse de dosya yarım kalmaz)."""
import ast
import hashlib
import json
import os
import re
import shutil
import tempfile
import time
from pathlib import Path

HARF = "abcdefghjkmnpqrstuvwxyz23456789"      # karışan harfler yok (i l o 0 1)
ISARET = re.compile(r"^\s*(\d+)\s*[:#]\s*([a-z0-9]{3})\b")
EN_BUYUK = 5_000_000


class Uyusmaz(ValueError):
    pass


def isaret(satir):
    n = int.from_bytes(hashlib.sha1(satir.rstrip().encode("utf-8", "surrogatepass")).digest()[:4], "big")
    k = len(HARF)
    return HARF[n % k] + HARF[n // k % k] + HARF[n // k // k % k]


def yukle(p):
    """(satırlar, biçim) — biçim yazarken aynen korunur."""
    ham = Path(p).read_bytes()
    if len(ham) > EN_BUYUK:
        raise ValueError("Dosya çok büyük (%d MB). Büyük veri dosyası elle düzeltilmez; bir Python betiğiyle işle." % (len(ham) >> 20))
    if b"\x00" in ham[:8000]:
        raise ValueError("Bu düz yazı dosyası değil; satır satır düzeltilemez.")
    bom = ham.startswith(b"\xef\xbb\xbf")
    for kod in ("utf-8", "cp1254", "latin-1"):
        try:
            t = ham[3 if bom else 0:].decode(kod)
            break
        except UnicodeDecodeError:
            continue
    crlf = t.count("\r\n")
    son = "\r\n" if crlf and crlf >= t.count("\n") - crlf else "\n"
    satirlar = re.split(r"\r\n|\n", t)
    bitis = satirlar[-1] == "" and len(satirlar) > 1
    if bitis:
        satirlar.pop()
    elif t == "":
        satirlar = []
    return satirlar, {"bom": bom, "kod": kod, "son": son, "bitis": bitis or t == "", "ozet": hashlib.sha1(ham).hexdigest(),
                      "karisik": bool(crlf) and crlf != t.count("\n"), "ham": t}


def goster(satirlar, bas=1, adet=400):
    bas = max(1, int(bas))
    return "\n".join("%d:%s│ %s" % (bas + i, isaret(s), s) for i, s in enumerate(satirlar[bas - 1: bas - 1 + int(adet)]))


def _yer(s, satirlar, ad):
    m = ISARET.match(str(s if s is not None else ""))
    if not m:
        raise Uyusmaz("«%s» satır işareti eksik: satir_oku çıktısındaki gibi «42:k7f» biçiminde ver (gelen: %r)." % (ad, str(s)[:40]))
    n, h = int(m.group(1)), m.group(2)
    if not 1 <= n <= len(satirlar):
        raise Uyusmaz("%d. satır yok; dosya %d satır." % (n, len(satirlar)))
    if isaret(satirlar[n - 1]) != h:
        baska = [i + 1 for i, x in enumerate(satirlar) if isaret(x) == h]
        raise Uyusmaz("%d. satır senin gördüğün satır değil (dosya değişmiş ya da numara yanlış).%s" % (
            n, " Bu işaret şu an %d. satırda." % baska[0] if len(baska) == 1 else ""))
    return n - 1


def _temiz(yeni):
    """Model işaretleri de kopyaladıysa (her satırı «42:k7f│ …») ayıklar."""
    if isinstance(yeni, list):
        yeni = "\n".join(str(x) for x in yeni)
    l = re.split(r"\r\n|\n", str(yeni if yeni is not None else ""))
    if len(l) > 1 and l[-1] == "":
        l.pop()
    dolu = [x for x in l if x.strip()]
    if dolu and all(re.match(r"^\s*\d+:[a-z0-9]{3}│ ?", x) for x in dolu):
        l = [re.sub(r"^\s*\d+:[a-z0-9]{3}│ ?", "", x) for x in l]
    return l


def hesapla(satirlar, islemler):
    """Yeni satır listesi + değişen aralıklar. Hiçbir şey yazmaz; uyuşmazsa Uyusmaz."""
    if isinstance(islemler, dict):
        islemler = [islemler]
    if not isinstance(islemler, list) or not islemler:
        raise Uyusmaz("islemler boş. Örnek: [{\"islem\":\"degistir\",\"bas\":\"42:k7f\",\"son\":\"44:p2a\",\"yeni\":\"…\"}]")
    plan = []
    for i, x in enumerate(islemler):
        if not isinstance(x, dict):
            raise Uyusmaz("%d. işlem nesne değil." % (i + 1))
        tur = str(x.get("islem") or "degistir").lower().replace("ğ", "g").replace("ş", "s")
        if tur in ("ekle", "sonra", "ekle_sonra", "once", "ekle_once", "basa", "sona"):
            y = _temiz(x.get("yeni"))
            if tur == "basa" or (tur != "sona" and str(x.get("bas")).strip() in ("0", "bas", "basa") or not satirlar):
                k = 0
            elif tur == "sona":
                k = len(satirlar)
            else:
                k = _yer(x.get("bas"), satirlar, "bas") + (0 if tur in ("once", "ekle_once") else 1)
            plan.append((k, k, y, i, 1 if tur in ("once", "ekle_once", "sona") else 0))      # aynı araya: önce üsttekinin «sonra»sı, sonra alttakinin «önce»si
        elif tur in ("degistir", "sil"):
            a = _yer(x.get("bas"), satirlar, "bas")
            z = _yer(x.get("son"), satirlar, "son") if x.get("son") else a
            if z < a:
                raise Uyusmaz("%d. işlemde son satır baştan önce." % (i + 1))
            if tur == "degistir" and x.get("yeni") is None:
                raise Uyusmaz("%d. işlemde «yeni» yok. Silmek için islem=sil." % (i + 1))
            plan.append((a, z + 1, [] if tur == "sil" else _temiz(x["yeni"]), i, 2))
        else:
            raise Uyusmaz("Bilinmeyen işlem «%s» (degistir, sil, ekle, once, basa, sona)." % tur)
    plan.sort(key=lambda t: (t[0], t[1], t[4], t[3]))
    for a, b in zip(plan, plan[1:]):
        if b[0] < a[1]:
            raise Uyusmaz("%d. ve %d. işlemler aynı satırlara dokunuyor; tek işlemde birleştir." % (a[3] + 1, b[3] + 1))
    yeni, aralik, k = [], [], 0
    for a, z, y, _, _ in plan:
        yeni += satirlar[k:a]
        aralik.append((len(yeni), len(yeni) + len(y), z - a))
        yeni += y
        k = z
    return yeni + satirlar[k:], aralik


def _bozuk(p, t):
    u = Path(p).suffix.lower()
    try:
        if u == ".py":
            ast.parse(t)
        elif u == ".json":
            json.loads(t)
    except SyntaxError as e:
        return "satır %s: %s" % (e.lineno, e.msg)
    except (ValueError, RecursionError) as e:
        return str(e)[:200]
    return ""


def yaz(p, satirlar, b):
    """Tek hamlede yazar; okuduğumuzdan beri başkası değiştirdiyse yazmaz."""
    p = Path(p)
    if hashlib.sha1(p.read_bytes()).hexdigest() != b["ozet"]:
        raise Uyusmaz("Dosya tam bu sırada değişti; hiçbir şey yazılmadı. Yeniden satir_oku.")
    t = b["son"].join(satirlar) + (b["son"] if b["bitis"] and satirlar else "")
    try:
        v = t.encode(b["kod"])
    except UnicodeEncodeError:
        v = t.encode("utf-8")      # eski kodlamaya sığmayan harf eklendi
    f, gec = tempfile.mkstemp(dir=str(p.parent), prefix=".satir-")
    try:
        with os.fdopen(f, "wb") as h:
            h.write((b"\xef\xbb\xbf" if b["bom"] else b"") + v)
        try:
            shutil.copymode(p, gec)
        except OSError:
            pass
        os.replace(gec, p)
    except BaseException:
        if os.path.exists(gec):
            os.unlink(gec)
        raise


# ------------------------------------------------------------------ araçlar
def satir_oku(b, yol, bas=1, adet=300):
    from .araclar import _yol
    p = _yol(b, yol)
    if not p.is_file():
        return "Dosya yok: %s" % p
    s, bic = yukle(p)
    bas, adet = max(1, int(bas or 1)), max(1, min(1500, int(adet or 300)))
    son = min(len(s), bas - 1 + adet)
    return "%s — %d satır; %d–%d%s\n%s" % (p, len(s), bas, son, " (devamı var)" if son < len(s) else "", goster(s, bas, adet))


def satir_duzenle(b, yol, islemler, yine_de=False):
    from .araclar import _yol
    p = _yol(b, yol)
    if not p.is_file():
        return "Dosya yok: %s (yeni dosya için «write» kullan)" % p
    if isinstance(islemler, str):
        try:
            islemler = json.loads(islemler)
        except ValueError:
            return "YAZILMADI: islemler okunamadı (JSON listesi olmalı)."
    s, bic = yukle(p)
    try:
        yeni, aralik = hesapla(s, islemler)
    except Uyusmaz as e:
        yer = [int(m.group(1)) for x in (islemler if isinstance(islemler, list) else [islemler]) if isinstance(x, dict)
               for m in [ISARET.match(str(x.get("bas") or ""))] if m]
        o = max(1, min(yer or [1]) - 4)
        return "YAZILMADI: %s\nŞu anki satırlar:\n%s" % (e, goster(s, o, min(40, (max(yer or [1]) - o) + 12)))
    if yeni == s:
        return "Değişiklik yok: yeni içerik eskisiyle aynı."
    if not yine_de:
        h = _bozuk(p, "\n".join(yeni))
        if h and not _bozuk(p, "\n".join(s)):
            return ("YAZILMADI: bu düzeltme sağlam dosyayı bozuyor (%s). Birbirine bağlı değişiklikleri tek çağrıda ver ya da düzelt. "
                    "Bozuk hâl olurdu:\n%s" % (h, goster(yeni, max(1, aralik[0][0] - 2), aralik[0][1] - aralik[0][0] + 6)))
    b.yaz_izni(p, "Dosya değiştirilecek")
    y = Path(str(Path(b.calisma).resolve()) + ".kilit") / "yedek" / ("%s-%06d_%s" % (time.strftime("%H%M%S"), time.perf_counter_ns() // 1000 % 1000000, p.name))
    y.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, y)
    yaz(p, yeni, bic)
    b.degisiklik.append("değiştirildi: %s" % p)
    parca = []
    for a, z, silinen in aralik[:8]:
        parca.append("… %d satır gitti, %d satır geldi:\n%s" % (silinen, z - a, goster(yeni, max(1, a - 1), min(60, z - a + 4))))
    return "Düzeltildi: %s (%d işlem, %d → %d satır). Satır numaraları kaymış olabilir; güncel işaretler:\n%s" % (
        p, len(aralik), len(s), len(yeni), "\n".join(parca))

"""2.3 — Anayasal kabiliyet 2: uzun çıktının TAMAMI dosyaya yazılır, modele özü ve yeri verilir.

Bir testin 200 bin harflik çıktısı modelin belleğini doldurup işin başını unutturur. Burada: çıktı sınırı aşınca tamamı işin yanındaki
«<iş>.kilit/ciktilar» klasörüne yazılır; modele başı, sonu ve aradaki hata satırları gider. Model isterse «cikti_oku» ile içinde arar ya da
istediği satırları okur. Hiçbir satır kaybolmaz.

Kısaltma belirlenimcidir: aynı çıktı her seferinde aynı özete dönüşür (llama.cpp'nin istem önbelleği bozulmaz)."""
import hashlib
import json
import re
from pathlib import Path

SINIR = 6000            # komut / arama çıktısı (~1.500–2.000 kelime-parçası)
SINIR_OKUMA = 24000     # dosyanın kendisini okuma: içerik işin malzemesi, daha geniş pay
OKUMA = re.compile(r"(?i)^(read|bilgin_(dosya_oku|satir_oku|beceri_ac|cikti_oku|belge_oku|not_oku|web_oku|metin_isle|resme_bak|tablo_hesapla))$")
# 2.9.3 (iş 201): ajan 11 KB'lık kod dosyasını komutla (Get-Content) okuyunca 6.000 harfte kırpılıyordu; aynı dosyayı dört beş parçada yeniden okudu. Yalnız dosya okuyan komut da «okuma»dır.
OKUYAN_KOMUT = re.compile(r"(?is)^(?:\s*(?:\[console\]::\w+\s*=[^;\n]*|\$\w+\s*=\s*[\"'][^\"'\n]*[\"']|chcp\s+\d+[^;\n]*|write-(?:host|output)[^;\n]*|[\"'][^\"'\n]*[\"'])\s*[;\n]+)*\s*(?:get-content|gc|cat|type|more)\b(?!.*(?:\bnpm\b|\bpytest\b|gradle(?:w|\.bat)?\s|\bpython\b\s|\bdotnet\b\s))")
ONEMLI = re.compile(r"(?i)\b(error|errors|failed|failure|exception|traceback|fatal|assert\w*|hata\w*|başarısız|bulunamadı|undefined|cannot|warning: unused)\b|✘|^E\s{2,}")


def klasor(calisma):
    return Path(str(Path(calisma).resolve()) + ".kilit") / "ciktilar"


TAM_YER = re.compile(r"(?m)^\s*(?:Full output saved to|Full output written to|The tool call succeeded but the output was truncated\. Full output saved to):\s*(\S.*?[\\/]tool-output[\\/][\w.-]+)\s*$")


def tamami(metin):
    """Ajan programı (OpenCode) uzun çıktıyı bizden ÖNCE kırpar ve tamamını kendi klasörüne yazar; kırpılmışı değil aslını alırız."""
    m = TAM_YER.search(metin[:1500]) or TAM_YER.search(metin[-1500:])
    if m:
        try:
            p = Path(m.group(1))
            if p.is_file() and p.stat().st_size < 200_000_000:
                return p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
    return metin


def sakla(metin, kl):
    kl = Path(kl)
    kl.mkdir(parents=True, exist_ok=True)
    ad = hashlib.sha1(metin.encode("utf-8", "replace")).hexdigest()[:10]
    p = kl / (ad + ".txt")
    if not p.exists():
        g = kl / (ad + ".yarim")
        g.write_text(metin, encoding="utf-8", errors="replace", newline="")
        g.replace(p)
    return ad, p


def oz(metin, sinir):
    """Başı + aradaki önemli satırlar + sonu (sonu daha uzun: sonuç genelde sonda)."""
    bas, son = int(sinir * 0.25), int(sinir * 0.45)
    a = metin[:bas]
    a = a[: a.rfind("\n") + 1] or a
    z = metin[-son:]
    z = z[z.find("\n") + 1:] or z
    orta = metin[len(a): len(metin) - len(z)]
    onemli, n, gor = [], 0, set()
    no = a.count("\n") + 1
    for i, s in enumerate(orta.split("\n")):
        t = s.strip()
        if t and ONEMLI.search(t) and t not in gor:
            gor.add(t)
            y = "%d: %s" % (no + i, t[:240])
            if n + len(y) > sinir * 0.25:
                break
            onemli.append(y)
            n += len(y)
    return a.rstrip("\n"), onemli, z


def kisalt(metin, kl, sinir=SINIR):
    """Sınırı aşmıyorsa aynen döner."""
    metin = metin if isinstance(metin, str) else str(metin)
    if len(metin) <= sinir or kl is None:
        return metin
    try:
        ad, p = sakla(metin, kl)
    except OSError:
        return metin      # diske yazılamıyorsa bilgi atılmaz
    a, onemli, z = oz(metin, sinir)
    return ("%s\n\n⟦ÇIKTI UZUN: %d satır, %d harf. TAMAMI KAYITLI → no: %s (%s). Aradakini görmek için bilgin_cikti_oku no=%s ara=\"…\" ya da bas=<satır>.%s⟧\n\n%s" % (
        a, metin.count("\n") + 1, len(metin), ad, p, ad, ("\nAradaki önemli satırlar:\n" + "\n".join(onemli)) if onemli else "", z))


def mesajlari_kisalt(j, kl):
    """Vekil: modele giden araç sonuçları. Döner: kısaltılan sayısı."""
    if kl is None:
        return 0
    ad, okuyan, n = {}, set(), 0
    for m in j.get("messages") or []:
        if not isinstance(m, dict):
            continue
        for tc in m.get("tool_calls") or []:
            f = tc.get("function") or {}
            ad[tc.get("id")] = f.get("name") or ""
            if ad[tc.get("id")].lower() in ("bash", "shell"):
                try:
                    k = json.loads(f.get("arguments") or "{}").get("command") or ""
                except (ValueError, AttributeError):
                    k = ""
                if OKUYAN_KOMUT.match(str(k)[:4000]):
                    okuyan.add(tc.get("id"))
        if m.get("role") != "tool":
            continue
        s = SINIR_OKUMA if OKUMA.match(ad.get(m.get("tool_call_id")) or m.get("name") or "") or m.get("tool_call_id") in okuyan else SINIR
        c = m.get("content")
        if isinstance(c, str):
            if (len(c) > s or TAM_YER.search(c[:1500])) and "⟦ÇIKTI UZUN:" not in c[: s]:
                m["content"] = kisalt(tamami(c), kl, s)
                n += 1
        elif isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get("type") == "text" and len(x.get("text") or "") > s:
                    x["text"] = kisalt(tamami(x["text"]), kl, s)
                    n += 1
    return n


def cikti_oku(b, no, bas=0, adet=120, ara=""):
    kl = klasor(b.calisma)
    ad = re.sub(r"[^0-9a-f]", "", str(no).lower())[:10]
    p = kl / (ad + ".txt")
    if len(ad) != 10 or not p.is_file():
        return "Böyle kayıtlı çıktı yok: %s. Olanlar: %s" % (no, ", ".join(sorted(x.stem for x in kl.glob("*.txt"))) or "-")
    l = p.read_text(encoding="utf-8", errors="replace").split("\n")
    adet = max(1, min(400, int(adet or 120)))
    if ara:
        try:
            rx = re.compile(ara, re.I)
        except re.error:
            rx = re.compile(re.escape(ara), re.I)
        bul = [i for i, s in enumerate(l) if rx.search(s)]
        gos, son = [], -1
        for i in bul[:60]:
            for k in range(max(son + 1, i - 1), min(len(l), i + 2)):
                gos.append("%d: %s" % (k + 1, l[k][:400]))
                son = k
        return "«%s»: %d satırda geçiyor%s.\n%s" % (ara, len(bul), " (ilk 60)" if len(bul) > 60 else "", "\n".join(gos)[:18000])
    bas = int(bas or 0) or 1
    if bas < 0:
        bas = max(1, len(l) + bas + 1)
    s = "\n".join("%d: %s" % (bas + i, x[:1000]) for i, x in enumerate(l[bas - 1: bas - 1 + adet]))
    return "Satır %d–%d / %d:\n%s" % (bas, min(len(l), bas - 1 + adet), len(l), s[:18000])


def temizle(kok, gun=14):
    """Eski işlerin çıktı kayıtları (en çok 14 gün)."""
    import time
    n = 0
    for p in Path(kok).glob("*.kilit/ciktilar/*"):
        try:
            if time.time() - p.stat().st_mtime > gun * 86400:
                p.unlink()
                n += 1
        except OSError:
            pass
    return n

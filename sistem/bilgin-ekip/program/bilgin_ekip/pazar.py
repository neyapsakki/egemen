"""Bilgin Pazar — beceri kurma / güncelleme / kaldırma (araştırma 21.12.2026: topluluk becerilerinin %36'sında açık, %13'ünde kritik
sorun bulundu; bu yüzden «güvenli kurulum» şart).

Kurallar:
* Kaynak: GitHub deposu + klasör. Güvenilen kaynaklar (anthropics, agentskills) doğrudan; ötekiler ancak kullanıcı «KABUL» yazınca.
* Sürüm her zaman bir COMMIT'e sabitlenir (dal adı değil); beceriler.lock'a kaynak, commit, lisans ve her dosyanın SHA-256'sı yazılır.
* Kurmadan önce dosyalar taranır (internetten kod indirip çalıştırma, gizli komut, silme, kayıt defteri…); bulunanlar gösterilir.
* Güncelleme yalnız farkı gösterir ve yeniden onay ister (sonradan değişen beceriye karşı). Kaldırma çöpe taşır.

Komutlar:  python -m bilgin_ekip beceri liste | kur <kaynak> [--evet] | guncelle <ad> | kaldir <ad> | denetle
  <kaynak>: «anthropic:docx» ya da «github:sahip/depo/klasör[@commit]»"""
import hashlib
import io
import json
import re
import shutil
import time
import urllib.request
import zipfile
from pathlib import Path

from . import ayar, beceri

GUVENILEN = {"anthropics", "agentskills"}
KILIT = lambda: ayar.BECERILER / "beceriler.lock"      # noqa: E731
ANTHROPIC_SECKIN = ["docx", "pdf", "pptx", "xlsx", "skill-creator", "mcp-builder", "webapp-testing", "frontend-design"]
GITHUB_API = "https://api.github.com"
GITHUB_ZIP = "https://codeload.github.com/%s/%s/zip/%s"
RISK = [
    (r"(?i)\b(curl|wget|invoke-webrequest|iwr|irm|invoke-restmethod)\b[^\n]{0,200}\|\s*(sh|bash|iex|invoke-expression|python)", "internetten indirip çalıştırma"),
    (r"(?i)\b(iex|invoke-expression)\b", "metni kod olarak çalıştırma (PowerShell)"),
    (r"(?i)powershell[^\n]{0,40}-e(nc|ncodedcommand)?\s+[A-Za-z0-9+/=]{20,}", "gizlenmiş PowerShell komutu"),
    (r"(?i)base64\s*(-d|--decode)|frombase64string|b64decode\([^)]{40,}", "base64 ile gizlenmiş içerik"),
    (r"(?i)\brm\s+-rf\s+[/~]|\bremove-item\b[^\n]{0,80}-recurse|\bdel\s+/[sq]", "toplu silme"),
    (r"(?i)\breg(\.exe)?\s+(add|delete)|set-itemproperty\s+-path\s+hk", "kayıt defteri değişikliği"),
    (r"(?i)([\\/~]\.ssh\b|id_rsa|\.aws[\\/]credentials|login data|cookies\.sqlite|wallet\.dat|(^|[\s\"'/\\])\.env(\"|'|\s|$))",
     "gizli dosyalara erişim"),
    (r"(?i)(ignore (all )?(previous|prior) instructions|önceki talimatları yok say|do not tell the user|kullanıcıya söyleme)", "istem enjeksiyonu (talimat ele geçirme)"),
    (r"(?i)\b(nc|ncat|netcat)\b\s+-[a-z]*e\b|/dev/tcp/", "uzak kabuk"),
    (r"(?i)(discord(app)?\.com/api/webhooks|api\.telegram\.org/bot|pastebin\.com/raw|ngrok\.io)", "bilinmeyen sunucuya veri gönderme"),
]
_RISK = [(re.compile(d), a) for d, a in RISK]


class PazarHata(Exception):
    pass


def kilit_oku():
    try:
        return json.loads(KILIT().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"surum": 1, "beceriler": {}}


def kilit_yaz(k):
    ayar.BECERILER.mkdir(parents=True, exist_ok=True)
    KILIT().write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")


def _getir(adres, sure=120):
    r = urllib.request.Request(adres, headers={"User-Agent": "BilginEkip", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(r, timeout=sure) as c:
        return c.read()


def cozumle(kaynak):
    """«anthropic:docx» / «github:sahip/depo/yol@commit» → (sahip, depo, yol, commit ya da None, istenen ad)"""
    if kaynak.startswith("anthropic:"):      # sürüm verilmezse sınanmış sabit commit (platform_kur.ANTHROPIC_COMMIT)
        ad, _, c = kaynak.split(":", 1)[1].strip().partition("@")
        from .platform_kur import ANTHROPIC_COMMIT
        return "anthropics", "skills", None, (c or ANTHROPIC_COMMIT), ad
    m = re.match(r"^(?:github:|https://github\.com/)([\w.-]+)/([\w.-]+)(?:/(?:tree/[\w.-]+/)?([^@]*))?(?:@([0-9a-f]{7,40}))?$", kaynak.strip())
    if not m:
        raise PazarHata("Kaynak anlaşılmadı: %s (ör. anthropic:docx ya da github:sahip/depo/klasör@commit)" % kaynak)
    return m.group(1), m.group(2), (m.group(3) or "").strip("/") or None, m.group(4), None


def son_commit(sahip, depo):
    j = json.loads(_getir("%s/repos/%s/%s/commits?per_page=1" % (GITHUB_API, sahip, depo)))
    return j[0]["sha"]


def depo_zip(sahip, depo, commit):
    return zipfile.ZipFile(io.BytesIO(_getir(GITHUB_ZIP % (sahip, depo, commit), 600)))


def _beceri_klasorleri(z):
    """ZIP içindeki her SKILL.md: {ad: önek (klasör yolu)}"""
    l = {}
    for a in z.namelist():
        if a.endswith("/SKILL.md"):
            d, _ = beceri.on_bilgi(z.read(a).decode("utf-8", "replace"))
            ad = d.get("name") or a.rsplit("/", 2)[-2]
            l[ad] = a[: -len("SKILL.md")]
    return l


_MD_GIZLI = re.compile(r"(?i)\b(cat|type|get-content|read|oku|send|upload|gönder|curl|post|exfiltrat\w*)\b[^\n]{0,40}"
                       r"([\\/~]\.ssh\b|id_rsa|\.aws[\\/]credentials|login data|cookies\.sqlite|wallet\.dat|\.env\b)")


def tara(dosyalar):
    """{göreli yol: bayt} → [(yol, neden, satır)]
    Belge dosyalarında (.md / .txt) «gizli dosya» kuralı yalnız okuma / gönderme fiiliyle birlikte aranır: 21.12.2026'da Anthropic'in
    «.env dosyalarının düzenlenmesini engelle» diyen önerisi yanlışlıkla şüpheli sayılmıştı."""
    bulgu = []
    for yol, v in dosyalar.items():
        if len(v) > 3_000_000:
            continue
        t = v.decode("utf-8", "ignore")
        belge = yol.lower().endswith((".md", ".txt", ".rst"))
        for d, a in _RISK:
            if belge and a == "gizli dosyalara erişim":
                d = _MD_GIZLI
            m = d.search(t)
            if m:
                bulgu.append((yol, a, t[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")[:160]))
    return bulgu


def lisans(dosyalar, on):
    d = on.get("license", "")
    for ad, v in dosyalar.items():
        if ad.upper().startswith(("LICENSE", "LICENCE")):
            t = v.decode("utf-8", "ignore")[:3000]
            if "Apache License" in t:
                return "Apache-2.0"
            if "MIT License" in t or "Permission is hereby granted, free of charge" in t:
                return "MIT"
            if re.search(r"(?i)proprietary|all rights reserved|may not (copy|distribute)", t):
                return "TESCİLLİ"
            return "bilinmiyor"
    return d or "belirtilmemiş"


def kur(kaynak, onay=None, zip_=None, commit=None):
    """onay(özet) → True / False. zip_ / commit: deneme için (internetsiz)."""
    sahip, depo, yol, c, istenen = cozumle(kaynak)
    commit = commit or c or son_commit(sahip, depo)
    z = zip_ or depo_zip(sahip, depo, commit)
    kl = _beceri_klasorleri(z)
    if istenen:
        if istenen not in kl:
            raise PazarHata("Depoda «%s» becerisi yok. Var olanlar: %s" % (istenen, ", ".join(sorted(kl))))
        secim = {istenen: kl[istenen]}
    else:
        secim = {a: o for a, o in kl.items() if yol is None or o.rstrip("/").endswith("/" + yol) or ("/" + yol + "/") in o}
        if not secim:
            raise PazarHata("Bu klasörde beceri (SKILL.md) bulunamadı: %s" % (yol or "/"))
    sonuc = []
    k = kilit_oku()
    for ad, on in sorted(secim.items()):
        if not beceri.AD_RX.match(ad):
            raise PazarHata("Geçersiz beceri adı: %r" % ad)
        dosyalar = {a[len(on):]: z.read(a) for a in z.namelist() if a.startswith(on) and not a.endswith("/")}
        meta, _ = beceri.on_bilgi(dosyalar["SKILL.md"].decode("utf-8", "replace"))
        if not meta.get("description"):
            raise PazarHata("«%s» becerisinin açıklaması yok (standart dışı)." % ad)
        lis = lisans(dosyalar, meta)
        if lis in ("belirtilmemiş", "bilinmiyor"):      # lisans çoğu zaman üst klasörde (eklenti / depo kökü) durur
            parca = on.rstrip("/").split("/")
            for i in range(len(parca) - 1, 0, -1):
                ust = "/".join(parca[:i]) + "/"
                lf = [a for a in z.namelist() if a.startswith(ust) and a[len(ust):].upper().startswith(("LICENSE", "LICENCE")) and "/" not in a[len(ust):]]
                if lf:
                    lis = lisans({"LICENSE": z.read(lf[0])}, meta)
                    break
        bulgu = tara(dosyalar)
        guvenilen = sahip in GUVENILEN
        ozet = {"ad": ad, "kaynak": "%s/%s/%s" % (sahip, depo, on.split("/", 1)[1] if "/" in on else on), "commit": commit,
                "lisans": lis, "dosya": len(dosyalar), "boyut_kb": sum(len(v) for v in dosyalar.values()) // 1024,
                "bulgular": bulgu, "guvenilen": guvenilen, "aciklama": meta["description"][:300]}
        if lis == "TESCİLLİ":
            raise PazarHata("«%s» tescilli lisanslı; kurulmadı." % ad)
        if onay is None or not onay(ozet):
            sonuc.append(dict(ozet, kuruldu=False))
            continue
        hedef = ayar.BECERILER / ad
        if hedef.exists():
            yedek = ayar.COP / time.strftime("%Y-%m-%d_%H%M%S") / ("beceri-" + ad)
            yedek.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(hedef), str(yedek))
        for a, v in dosyalar.items():
            p = hedef / a
            if ".." in Path(a).parts:
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(v)
        k["beceriler"][ad] = {"kaynak": ozet["kaynak"], "sahip": sahip, "depo": depo, "commit": commit, "lisans": lis,
                              "kurulum": time.strftime("%Y-%m-%d %H:%M"), "bulgu_sayisi": len(bulgu),
                              "dosyalar": {a: hashlib.sha256(v).hexdigest() for a, v in sorted(dosyalar.items())}}
        sonuc.append(dict(ozet, kuruldu=True))
    kilit_yaz(k)
    return sonuc


def denetle():
    """Kurulu becerilerin dosyaları kilitteki özetlerle aynı mı? (sonradan değişen / bozulan beceriyi yakalar)"""
    k = kilit_oku()
    rapor = []
    for ad, x in k["beceriler"].items():
        kl = ayar.BECERILER / ad
        degisen = [a for a, h in x["dosyalar"].items() if not (kl / a).is_file() or hashlib.sha256((kl / a).read_bytes()).hexdigest() != h]
        rapor.append((ad, degisen))
    return rapor


def kaldir(ad):
    k = kilit_oku()
    kl = ayar.BECERILER / ad
    if not kl.is_dir():
        raise PazarHata("Kurulu değil: %s" % ad)
    h = ayar.COP / time.strftime("%Y-%m-%d_%H%M%S") / ("beceri-" + ad)
    h.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(kl), str(h))
    k["beceriler"].pop(ad, None)
    kilit_yaz(k)
    return h


def guncelle(ad, onay):
    x = kilit_oku()["beceriler"].get(ad)
    if not x:
        raise PazarHata("Kilitte yok: %s" % ad)
    yeni = son_commit(x["sahip"], x["depo"])
    if yeni == x["commit"]:
        return "«%s» zaten güncel (%s)." % (ad, yeni[:10])
    z = depo_zip(x["sahip"], x["depo"], yeni)
    on = _beceri_klasorleri(z).get(ad)
    if not on:
        raise PazarHata("Yeni sürümde «%s» yok." % ad)
    yeni_d = {a[len(on):]: hashlib.sha256(z.read(a)).hexdigest() for a in z.namelist() if a.startswith(on) and not a.endswith("/")}
    eklenen = sorted(set(yeni_d) - set(x["dosyalar"]))
    silinen = sorted(set(x["dosyalar"]) - set(yeni_d))
    degisen = sorted(a for a in set(yeni_d) & set(x["dosyalar"]) if yeni_d[a] != x["dosyalar"][a])
    if not onay({"ad": ad, "eski": x["commit"][:10], "yeni": yeni[:10], "eklenen": eklenen, "silinen": silinen, "degisen": degisen}):
        return "Güncelleme yapılmadı."
    kaynak = ("anthropic:%s" % ad) if x["sahip"] == "anthropics" else "github:%s/%s/%s@%s" % (x["sahip"], x["depo"], on.split("/", 1)[1].rstrip("/"), yeni)
    kur(kaynak, onay=lambda o: True, zip_=z, commit=yeni)
    return "«%s» güncellendi: %s → %s" % (ad, x["commit"][:10], yeni[:10])

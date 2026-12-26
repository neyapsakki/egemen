"""2.9.32 — Büyük iş parçalara bölünür; her parça temiz sayfada, kısa durum özetiyle başlar (işletme sahibinin 25.12.2026'da verdiği belge, Yapı Taşı 2).

Neden: «Egemen Yaz» 8 kez yaptırıldı, 8'inde de bitmedi. Aynı oturum uzadıkça yapay zekâ ne yaptığını unutuyor, bir yeri düzeltirken öbürünü bozuyordu.
* Küçük iş bölünmez (yalnız geciktirir). * Bölmeyi model önerir, program denetler: her kabul maddesi bir parçada olmalı; açıkta kalan son parçaya eklenir.
* Parçalar arasında eski sohbet TAŞINMAZ: yalnız ne bitti, hangi dosyalar var, ne bozuk. * Teslim kapısı eskisi gibi bütün işe bakar.
Kapatmak için ayar «duzenek.parcala» = false."""
import json
import logging
import re

from .llm import json_cikar

log = logging.getLogger("ekip.parca")
EN_AZ, EN_COK, PARCA_SN = 2, 6, 600
SISTEM = """Bir işi, sırayla yapılacak 2-6 parçaya böl. Her parça tek şey yapar, kendi başına denenebilir ve öncekinin üstüne kurulur.
İLK parça, işin ÖZÜNÜN gerçekten olabildiğini gösterir: en zor, en belirsiz yer küçük ama GERÇEK bir denemeyle çalışır (taklidi, «hazır» yazan boş ekranı değil). Düğme, menü, görünüm, ayar sonraya kalır; öz olmazsa onlar boşa gider. İlk parça olmuyorsa iş orada durur, başka yol aranır. Son parça hepsini birlikte dener. «Araştır», «planla» gibi çıktısı olmayan parça yazma.
SEÇİLEN YOL yazıyorsa bütün parçalar O yolla yapılır; başka yolun parçasını, aracını yazma. İlk parça «önce şunu çalıştır» denen denemenin kendisidir.
Yalnız şu JSON: {"parcalar": [{"ne": "bu parçada yapılacak tek şey", "maddeler": ["M1"], "deneme": "bittiği nasıl denenir"}]}"""


def buyuk(is_, maddeler, niyet=None, profil=""):
    """Kaba ama kesin ölçü: çok maddeli kod / uygulama işi. Emin değilse küçük sayılır."""
    if is_.get("_sinav") or profil in ("arastirma", "medya", "belge"):
        return False
    adim = len((niyet or {}).get("yapacagim") or [])
    m = str(is_.get("metin") or "")
    uyg = bool(re.search(r"(?i)\b(uygulama\w*|program\w*|oyun\w*|site\w*)\b", m))
    return uyg and (len(maddeler) >= 7 or (len(maddeler) >= 5 and adim >= 5))


def bol(is_, maddeler, model, yol=None):
    """yol: işten önce seçilen yol (yol.bul). 25.12.2026, iş 511: yol «PC'de sanal makine» seçilmişti, parçalar ondan habersiz «telefonun içinde» diye yazıldı; iki yol birbirini bozdu. Döner: [{ne, maddeler, deneme}] ya da [] (bölünemedi → iş eskisi gibi tek parça yapılır)."""
    try:
        d = json_cikar(model.sohbet([{"role": "system", "content": SISTEM}, {"role": "user", "content": "İŞ:\n%s%s\n\nMADDELER:\n%s" % (
            is_["metin"][:5000], yol_yazi(yol), "\n".join("%s. %s" % (x["no"], x["metin"]) for x in maddeler))}], dusunme="low", butce=768, en_cok=2200, sure=150, json_kip=True, dil_denetimi=False).icerik) or {}
    except Exception as e:      # noqa: BLE001 — bölünemezse iş yine yapılır
        log.info("iş bölünemedi: %s", e)
        return []
    return duzenle(d.get("parcalar"), [x["no"] for x in maddeler])


def yol_yazi(d):
    try:
        y = d["yollar"][d["secilen"]]
        return "\n\nSEÇİLEN YOL: %s\nNasıl: %s\nÖnce şunu çalıştır: %s" % (y["ad"], str(y.get("nasil") or "")[:700], str(d.get("ilk_deneme") or "—")[:500])
    except (KeyError, IndexError, TypeError):
        return ""


_SON = re.compile(r"(?im)\bSONU[ÇC]\s*:[\s*_]*(OLDU|OLMADI)\b[\s*_:.,;—–-]*(.*)$")


def sonuc(yazi, uretilen=None):
    """Parça gerçekten yapıldı mı? Döner: (oldu mu, neden). uretilen: bu parçada değişen dosyalar (None: bakılmadı).
    İş 511: ilk parça hiçbir şey kurmadan «bitti» sayıldı, sonraki dört parça olmayan şeyin üstüne yazıldı."""
    m = _SON.findall(str(yazi or ""))
    if m and m[-1][0].upper() == "OLMADI":
        return False, (m[-1][1].strip() or "nedenini yazmadı")[:300]
    if uretilen is not None and not [x for x in uretilen if not str(x).lower().endswith((".md", ".txt"))] and not (m and m[-1][0].upper() == "OLDU" and len(m[-1][1]) > 12):
        return False, "bu parçada hiçbir şey yapılmadı; yalnız bakıldı ya da not yazıldı"
    return True, ""


def duzenle(l, nolar):
    p, gorulen = [], set()
    for x in l if isinstance(l, list) else []:
        ne = re.sub(r"\s+", " ", str((x or {}).get("ne") or "")).strip() if isinstance(x, dict) else ""
        if len(ne) < 8:
            continue
        m = [n for n in map(str, x.get("maddeler") or []) if n in nolar and n not in gorulen]
        gorulen.update(m)
        p.append({"ne": ne[:400], "maddeler": m, "deneme": re.sub(r"\s+", " ", str(x.get("deneme") or "")).strip()[:240]})
    while len(p) > EN_COK:      # 2.9.34 (iş 275): model işi 6'dan çok parçaya bölünce bütün bölme atılıyordu; artık en az maddeli iki komşu birleşir
        i = min(range(len(p) - 1), key=lambda k: (len(p[k]["maddeler"]) + len(p[k + 1]["maddeler"]), k))
        b = p.pop(i + 1)
        p[i] = {"ne": (p[i]["ne"].rstrip(".") + "; ardından " + b["ne"])[:500], "maddeler": p[i]["maddeler"] + b["maddeler"], "deneme": "; ".join(x for x in (p[i]["deneme"], b["deneme"]) if x)[:300]}
    if len(p) < EN_AZ:
        return []
    p[-1]["maddeler"] += [n for n in nolar if n not in gorulen]      # hiçbir madde açıkta kalmaz
    return p


def mesaj(talimat, istek, maddeler, parcalar, i, biten, dosyalar, bozuk, kok):
    """Parçanın temiz sayfadaki tek girdisi. Eski sohbet yok."""
    p = parcalar[i]
    md = {x["no"]: x["metin"] for x in maddeler}
    s = ["%s\n\nBÜYÜK BİR İŞİN %d. PARÇASINI yapıyorsun (toplam %d). YALNIZ bu parçayı yap; sonrakilere geçme.\n\nBU PARÇA: %s" % (talimat, i + 1, len(parcalar), p["ne"])]
    if p["deneme"]:
        s.append("BİTTİĞİNİ ŞÖYLE DENE: " + p["deneme"])
    if p["maddeler"]:
        s.append("BU PARÇANIN MADDELERİ:\n" + "\n".join("%s. %s" % (n, md[n]) for n in p["maddeler"] if n in md))
    if biten:
        s.append("BİTEN PARÇALAR (bozma; değiştirdiysen yeniden dene):\n" + "\n".join("- %s → %s" % (a, b) for a, b in biten))
    if dosyalar:
        s.append("KLASÖRDEKİ DOSYALAR (öncekilerden; önce bunlara bak): " + ", ".join(dosyalar[:25]))
    if bozuk:
        s.append("ÖNCE ŞUNU DÜZELT, önceki parçadan bozuk kalmış:\n" + "\n".join("- " + x for x in bozuk[:4]))
    if i + 1 < len(parcalar):
        s.append("SONRA GELECEKLER (şimdi yapma): " + "; ".join(x["ne"][:120] for x in parcalar[i + 1:]))
    s.append("İŞİN TAMAMI (bilgi için):\n%s\n\nÇalışma klasörü: %s\nBitince iki cümleyle yaz: ne yaptın, nasıl denedin. EN SON satır yalnız şu olsun: «SONUÇ: OLDU — gerçekten gördüğün kanıt» ya da «SONUÇ: OLMADI — neyin eksik kaldığı». Yapamadığını yazmak ayıp değil; olmamış parçaya «oldu» demek ayıptır." % (istek[:4000], kok))
    return "\n\n".join(s)


def kilitle(kok, ne):
    """Biten parça git kaydıyla kilitlenir (yalnız işin kendi klasöründe). Döner: kaydedildi mi."""
    import os
    import shutil
    import subprocess
    if not shutil.which("git"):
        return False
    k = lambda *a: subprocess.run(["git", "-C", str(kok), "-c", "user.name=Egemen", "-c", "user.email=egemen@yerel", *a], capture_output=True, timeout=90, creationflags=0x08000000 if os.name == "nt" else 0).returncode
    try:
        if not os.path.isdir(os.path.join(str(kok), ".git")) and k("init", "-q"):
            return False
        return k("add", "-A") == 0 and k("commit", "-q", "-m", str(ne)[:120]) == 0
    except (OSError, subprocess.SubprocessError):
        return False


def ozet(yazi):
    """Biten parçanın sonrakine geçecek kısa özeti."""
    t = re.sub(r"\s+", " ", re.sub(r"```.*?```", " ", str(yazi or ""), flags=re.S)).strip()
    return (t[:260].rsplit(" ", 1)[0] + "…") if len(t) > 260 else t or "bitti"

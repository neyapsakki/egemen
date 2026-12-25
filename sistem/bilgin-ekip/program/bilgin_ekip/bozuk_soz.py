"""2.9.61 — Yapay zekânın uydurduğu bozuk sözleri («sigreyi», «hırültır», «elafbende») bulur ve yalnız onları düzeltir.
Bulma program işidir: sözün ilk beş harfiyle başlayan hiçbir Türkçe söz yoksa şüphelidir (107 cevapta 4.906 sözden 62'si; ölçüm 25.12.2026).
Düzeltme yapay zekâdan sorulur ama cümle yeniden yazdırılmaz: söz → doğrusu; program yerine koyar. Emin olunmayan söz olduğu gibi kalır.
veri/tr-onek.txt.gz: wordfreq (Robyn Speer, CC BY-SA 4.0) Türkçe söz listesinin beş harflik başlangıçları."""
import gzip
import json
import re
from pathlib import Path

_SOZ = re.compile(r"(?<![\w'’./@#-])[a-zçğıöşüâîû]{5,}(?![\w/@-]|\.\w)")
_TANIDIK = re.compile(r"^(?:asenk|trifa|monof|klem|rulm|röle|nötr|kontak|kondens|komüt|karbür|megger|megoh|induk|endük|tork|valf|takoz|civata|cıvata|vida|pano|bara|eksi|homur|cızır|yüksüz|ölç|kısayol|boşken|kesit|kasna|izole|flanş|flans|"
                      r"brülör|enjek|potans|dirsek|matkap|freze|torna|lehim|konnekt|soket|pinle|firmw|widget|ekran|topuk|topuğ|ikaz|itin|ılık|ısı|inik|üstü|kuray|körel|fazın|fazla|şokla|del(?:er|ik|in|me))")
_G = {}


def _on():
    if "p" not in _G:
        try:
            _G["p"] = set(gzip.decompress((Path(__file__).parent / "veri" / "tr-onek.txt.gz").read_bytes()).decode("utf-8").split())
        except OSError:
            _G["p"] = set()
    return _G["p"]


def bul(metin, soru=""):
    """Şüpheli sözler (küçük harfle yazılmış, en az beş harf). Kod, adres, «tırnak içi» ve kullanıcının kendi sözleri sayılmaz."""
    p = _on()
    if not p or "```" in str(metin):
        return []
    t = re.sub(r"«[^»]*»|\"[^\"\n]*\"|“[^”]*”|`[^`]*`|https?://\S+", " ", str(metin or ""))
    s = set(re.findall(r"\w+", str(soru or "").lower()))
    return [x for x in dict.fromkeys(_SOZ.findall(t)) if x[:5] not in p and not _TANIDIK.match(x) and x not in s][:12]


def duzelt(model, metin, soru=""):
    """Döner: (metin, {bozuk: doğrusu})."""
    l = bul(metin, soru)
    if not l:
        return metin, {}
    c = model.sohbet([{"role": "system", "content": "Bir Türkçe metinde bazı sözler bozuk yazılmış olabilir. Verilen her söz için cümledeki anlamına bak: bozuksa ya da Türkçe değilse cümleye aynı ekle uyan DOĞRU Türkçe sözü yaz; söz doğruysa (teknik terim, ad) aynısını yaz. Yalnız tek JSON ver: {\"söz\": \"doğrusu\"}"},
                      {"role": "user", "content": "METİN:\n%s\n\nSÖZLER: %s" % (str(metin)[:5000], ", ".join(l))}], dusunme="off", en_cok=400, sure=20, json_kip=True, ornek={"temperature": 0.1})
    m = re.search(r"\{.*\}", str(c.icerik or ""), re.S)
    try:
        j = json.loads(m.group(0)) if m else {}
    except ValueError:
        return metin, {}
    y = {}
    for a, b in (j.items() if isinstance(j, dict) else ()):
        b = " ".join(str(b or "").split())
        if a not in l or not b or b == a or len(b.split()) > 3 or len(b) > 2.2 * len(a) + 6 or not re.fullmatch(r"[a-zçğıöşüâîû' ]+", b) or any(x[:4] not in {q[:4] for q in _on()} for x in bul(b)):
            continue
        y[a] = b
    for a, b in y.items():
        metin = re.sub(r"(?<!\w)%s(?!\w)" % re.escape(a), b, metin)
    return metin, y

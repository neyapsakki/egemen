"""Ücretsiz bulut havuzu (FreeLLMAPI, MIT; `winget install TashfeenAhmed.FreeLLMAPI`) — yalnız GİZLİ OLMAYAN metin işleri için.
İşletme sahibi 21.12.2026: «7 milyar token ücretsiz sistemi de kuralım; araştırma, haberler, günlük işler buradan yararlansın.»

Neden sınırlı (araştırma 21.12.2026):
* Ücretsiz katmanlarda gönderilen içerik sağlayıcının ürün geliştirmesinde kullanılabilir, insanlar okuyabilir (Google'ın kendi koşulu:
  «hassas, gizli, kişisel bilgi göndermeyin»; Türkiye muafiyet dışında). → Kişisel bilgi taşıyan metin buluta GİTMEZ, yerel modelde işlenir.
* Ücretsiz modellerin araç çağırma kalitesi ve erişilebilirliği günden güne değişir → ekibin araç döngüsü (dosya, ekran, komut) her zaman
  yerel Qwen'de kalır; bulut yalnız «şu metni özetle / çevir / taslak yaz» gibi tek adımlık işleri yapar.
* Her sağlayıcıya kullanıcının KENDİ TEK hesabının anahtarı girilir (FreeLLMAPI panelinde); çok hesap açıp anahtar döndürmek yok.
* Bulut yoksa, kapalıysa ya da hata verirse aynı iş sessizce yerel modelle yapılır (iş durmaz).
Ayar: ayar.json → "bulut": {"etkin": true, "adres": "http://127.0.0.1:3001", "model": "auto"}; birleşik anahtar gizli kasada «bulut.anahtar»."""
import json
import re
import time
import urllib.error
import urllib.request

from . import ayar, guvenlik

_KISISEL = [
    (re.compile(r"\bTR\d{2}[\s]?(\d{4}[\s]?){5}\d{2}\b", re.I), "IBAN"),
    (re.compile(r"(?<!\d)[1-9]\d{10}(?!\d)"), "11 haneli kimlik numarası"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "e-posta adresi"),
    (re.compile(r"(?<!\d)(\+?90[\s-]?)?0?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)"), "telefon numarası"),
    (re.compile(r"(?i)\b(parola|şifre|password|token|api[_ -]?key)\b\s*[:=]"), "parola / anahtar"),
    (re.compile(r"(?i)\b(kart no|kredi kartı|cvv)\b|\b(?:\d[ -]?){15,16}\b"), "kart numarası"),
]


def ayarlar():
    v = {"etkin": False, "adres": "http://127.0.0.1:3001", "model": "auto", "sure_sn": 180, "en_cok_karakter": 200000}
    v.update(ayar.oku().get("bulut") or {})
    return v


def acik():
    return bool(ayarlar().get("etkin"))


def kisisel_mi(metin):
    """Metinde kişisel / gizli bilgi işareti varsa nedenini döner (o metin buluta gitmez)."""
    m = str(metin or "")
    if guvenlik.gizli_temizle(m) != m:
        return "gizli bilgi (parola / anahtar / hesap)"
    for d, ad in _KISISEL:
        if d.search(m):
            return ad
    return None


def _cagir(mesajlar, en_cok=4000):
    a = ayarlar()
    bas = {"Content-Type": "application/json"}
    k = ayar.gizli_oku("bulut.anahtar")
    if k:
        bas["Authorization"] = "Bearer " + k
    govde = json.dumps({"model": a["model"], "messages": mesajlar, "max_tokens": en_cok, "temperature": 0.3}).encode("utf-8")
    r = urllib.request.Request(a["adres"].rstrip("/") + "/v1/chat/completions", data=govde, headers=bas)
    with urllib.request.urlopen(r, timeout=int(a["sure_sn"])) as c:
        j = json.loads(c.read().decode("utf-8"))
    m = ((j.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    return m.strip(), j.get("model") or a["model"]


def isle(b, talimat, metin, yerel_model=None):
    """Tek adımlık metin işi. Döner: (sonuç, nerede yapıldı)."""
    a = ayarlar()
    metin = str(metin or "")[: int(a["en_cok_karakter"])]
    mesaj = [{"role": "system", "content": "Türkçe yaz. Metinde olmayan bilgiyi uydurma; sayıları ve adları aynen aktar."},
             {"role": "user", "content": "%s\n\n---\n%s" % (talimat, metin)}]
    neden = kisisel_mi(talimat + "\n" + metin)
    if acik() and not neden:
        t0 = time.time()
        try:
            s, model = _cagir(mesaj)
            if s:
                b.kanitlar.append({"bulut": model, "sure_sn": round(time.time() - t0), "karakter": len(metin)})
                return s, "ücretsiz bulut (%s)" % model
        except (urllib.error.URLError, OSError, ValueError) as e:
            b.olay("☁ Ücretsiz bulut cevap vermedi (%s); yerel modelle yapılıyor." % str(e)[:120])
    elif acik() and neden:
        b.olay("🔒 Metinde %s var; buluta gönderilmedi, yerel modelde işleniyor." % neden)
    if yerel_model is None:
        return "Bulut kullanılamadı ve yerel model verilmedi.", "yok"
    c = yerel_model.sohbet(mesaj, dusunme="off", en_cok=4000)
    return c.icerik.strip(), "yerel model"

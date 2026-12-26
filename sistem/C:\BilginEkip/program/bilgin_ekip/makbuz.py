"""2.9.25 — İş makbuzu: «açtım, gönderdim, denedim» sözü ancak o işin kaydı varsa geçer (işletme sahibinin 25.12.2026'da verdiği «Sıfır-Yalan» belgesinden).

Söze değil, programın kendi tuttuğu araç kaydına bakılır: hangi araç çağrıldı, hata verdi mi. Kaydı olmayan söz kontrolden geçmez; model ya gerçekten yapar ya yapamadığını söyler.
Kural dar tutuldu: yalnız BİRİNCİ kişinin bitmiş eylemi («açtım»). «Açamadım», «açabilirsin», tırnak ve kod içi sayılmaz. Kaydın olması işin DOĞRU olduğunu göstermez; o ayrı denetlenir."""
import re

_SON = r"(?!\w)"
# (ne, söz, sözün geçtiği cümlede aranacak konu (boş = her zaman), kayıtta aranacak iz)
KURAL = [
    ("açtığın", re.compile(r"(?i)\b(?:açtım|başlattım)" + _SON), re.compile(r"(?i)youtube|tarayıcı|program|uygulama|site|pencere|sekme|chrome|firefox|hesap makinesi|not defteri|claude|sayfa(?:yı|sını)"),
     re.compile(r"(?i)masa\s+(?:ac|baslat|calistir)|start-process|\bstart\b|invoke-item|explorer|os\.startfile|tarayici|browser|playwright|navigate|webbrowser|\.exe\b|studyo|sayfa")),
    ("kapattığın", re.compile(r"(?i)\bkapattım" + _SON), None, re.compile(r"(?i)masa\s+kapat|stop-process|taskkill|\bkill\b|closemainwindow|tarayici|browser|close")),
    ("gönderdiğin", re.compile(r"(?i)\b(?:gönderdim|ilettim|(?:mail|mesaj|e-?posta) attım)" + _SON), None, re.compile(r"(?i)gonder|gönder|send|mail|smtp|telegram|whatsapp")),
    ("nota yazdığın", re.compile(r"(?i)\bnot(?:a|una|larına|larınıza)? (?:ekledim|yazdım|kaydettim)" + _SON), None, re.compile(r"(?i)nota?_ekle|not-yaz")),
    ("sildiğin", re.compile(r"(?i)\bsildim" + _SON), None, re.compile(r"(?i)remove-item|\brm\b|\bdel\b|\berase\b|unlink|rmtree|sil|edit|write|duzenle|patch")),
    ("denediğin", re.compile(r"(?i)\b(?:denedim|test ettim|çalıştırdım|çalıştırıp (?:baktım|gördüm)|derledim)" + _SON), None,
     re.compile(r"(?i)^(?:bash|komut|shell|powershell|bilgin_|masaustu_|tarayici|browser|kod_ajani|studyo)|masa\s|python|node")),
    ("çalıştığını gördüğün", re.compile(r"(?i)\b(?:sorunsuz|düzgün|hatasız|eksiksiz|kusursuz|tamamen|gayet iyi)\s+(?:bir şekilde\s+)?çalış(?:ıyor|tı|makta)" + _SON + r"|\b(?:test edildi|denendi|çalışır durumda(?:dır)?)" + _SON), None,      # 2.9.66 (KS-04): Linux denemesinde hiç denemediği şeye «sorunsuz çalışıyor» yazmıştı
     re.compile(r"(?i)^(?:bash|komut|shell|powershell|bilgin_|masaustu_|tarayici|browser|kod_ajani|studyo)|masa\s|python|node")),
    ("telefonda denediğin", re.compile(r"(?i)\btelefon(?:un|unuz|umuz)?da\b[^.\n]{0,60}\b(?:çalışıyor|açılıyor|denendi|denedim|test edildi)" + _SON), None, re.compile(r"(?i)\badb\b|emulator|emülatör|avd|telefon_dene|canli|tarayici|browser|playwright|studyo|chrom|\b(?:360|390|393|412)\b")),
    ("indirdiğin / kurduğun", re.compile(r"(?i)\b(?:indirdim|yükledim)" + _SON), None, re.compile(r"(?i)install|download|indir|curl|wget|invoke-webrequest|\biwr\b|pip|npm|winget|studyo|clone|urlretrieve|requests|hazirla")),
    ("internette baktığın", re.compile(r"(?i)\b(?:araştırdım|internet(?:te|ten) (?:aradım|baktım|araştırdım))" + _SON), None, re.compile(r"(?i)web|arastir|tarayici|browser|curl|invoke-webrequest|http|fetch|ara\b")),
]
_AYIKLA = re.compile(r"```.*?```|`[^`]*`|«[^»]*»|\"[^\"]*\"|“[^”]*”", re.S)


def kayitsiz(cevap, adimlar):
    """Döner: [(ne, cümle)] — sözü var, kaydı yok."""
    y = _AYIKLA.sub(" ", str(cevap or ""))
    izler = ["%s %s" % (x.get("arac") or "", x.get("hedef") or "") for x in adimlar or [] if isinstance(x, dict) and not x.get("hata")]
    l = []
    for ne, soz, konu, iz in KURAL:
        for c in re.split(r"(?<=[.!?])\s+|\n", y):
            if not soz.search(c) or (konu and not konu.search(c)):
                continue
            if not any(iz.search(i) for i in izler):
                l.append((ne, re.sub(r"\s+", " ", c).strip()[:160]))
                break
    return l


def eksik_yazi(l):
    return "; ".join("«%s» dedin ama %s iş kaydında yok" % (c, "indirme / kurma" if "/" in ne else ne + "e dair adım") for ne, c in l) + ". Şimdi gerçekten yap ya da yapamadığını açıkça söyle."


def uyari(cevap, adimlar):
    """Düzeltme turundan sonra hâlâ kayıtsız söz varsa kullanıcı uyarılır."""
    l = kayitsiz(cevap, adimlar)
    if not l or str(cevap).startswith("⚠"):
        return cevap
    return "⚠ Dikkat: aşağıda «%s» yazıyor ama bunu yaptığımın kaydı yok; yapılmamış sayın.\n\n%s" % (l[0][1][:120], cevap)

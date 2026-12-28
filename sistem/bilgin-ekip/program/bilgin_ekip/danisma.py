"""Danışma dosyası: yerel ekip bir işte zorlanınca, kullanıcının başka bir yapay zekâya (Claude, Gemini…) vereceği Markdown.

İşletme sahibi 20.12.2026: «API kullanmak yerine zor şeylerde bana Markdown dosyası olarak verir, talimatları Markdown olarak geri
veririz.» Dosyada gizli bilgi (parola, anahtar, kimlik / kart no, e-posta) otomatik gizlenir. Telefondan okunacak: dar, tablosuz."""
import platform
import time

from . import SURUM, ayar, guvenlik


def _ortam():
    a = ayar.oku()
    return "\n".join([
        "- İşletim sistemi: %s" % ayar.windows_surum(),
        "- Ekip sürümü: Bilgin Ekip %s, yerel model: %s (llama.cpp)" % (SURUM, a["model"].get("ad")),
        "- Python: %s" % platform.python_version(),
    ])


def hazirla(is_, plan, olaylar, hatalar, eksikler, dosyalar, soru=None):
    s = []
    s.append("# Danışma: İş #%s\n" % is_.get("id"))
    s.append("> Bu dosyayı Bilgin Ekip (kendi bilgisayarımdaki yerel yapay zekâ) hazırladı. Bu işte zorlandı. "
             "Lütfen aşağıyı okuyup **«Cevap biçimi»** bölümündeki gibi adım adım bir talimat dosyası yaz.\n")
    s.append("## İstenen iş\n\n%s\n" % is_.get("metin", "").strip())
    if is_.get("talimat"):
        s.append("## Daha önce verilen talimat\n\n%s\n" % is_["talimat"].strip()[:6000])
    s.append("## Ortam\n\n%s\n" % _ortam())
    if plan:
        s.append("## Ekibin planı\n")
        s.append("- Tür: %s" % plan.get("tur"))
        for a in plan.get("adimlar") or []:
            s.append("- %s" % a)
        if plan.get("basari_olcutleri"):
            s.append("\nBaşarı ölçütleri:")
            for a in plan["basari_olcutleri"]:
                s.append("- %s" % a)
        s.append("")
    if olaylar:
        s.append("## Yapılanlar (son adımlar)\n")
        for o in olaylar[-40:]:
            s.append("- %s" % o.replace("\n", " ")[:400])
        s.append("")
    if hatalar:
        s.append("## Alınan hatalar\n")
        for h in hatalar[-8:]:
            s.append("```\n%s\n```" % h[-2500:])
        s.append("")
    if eksikler:
        s.append("## Denetçinin bulduğu eksikler\n")
        for e in eksikler:
            s.append("- %s" % e)
        s.append("")
    if dosyalar:
        s.append("## İlgili dosyalar (kısaltılmış)\n")
        for ad, icerik in dosyalar[:6]:
            s.append("### %s\n\n```\n%s\n```\n" % (ad, icerik[:5000]))
    s.append("## Sorum\n\n%s\n" % (soru or "Bu iş nasıl doğru yapılır? Ekip nerede yanlış yaptı?"))
    s.append("## Cevap biçimi\n")
    s.append("Cevabını tek bir Markdown dosyası olarak ver:\n")
    s.append("1. `# Talimat` başlığıyla başla.")
    s.append("2. Adımları numaralı yaz; her adımda çalıştırılacak komutu ya da dosyanın tam içeriğini kod bloğuna koy.")
    s.append("3. Sonunda `## Doğrulama` başlığıyla, işin bittiğini gösterecek kontrolü yaz (komut + beklenen çıktı).")
    s.append("4. Windows 10, PowerShell. Kısa ve kesin ol.\n")
    s.append("---\n_Hazırlanma: %s_\n" % time.strftime("%d.%m.%Y %H:%M"))
    return guvenlik.gizli_temizle("\n".join(s))

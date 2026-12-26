"""Başka uygulamayla alışveriş, kullanıcı gibi: gelen Word / PDF / sunum / Markdown / CSV / resim doğrudan açılır; giden dosya seçilen uygulamaya gider. /tmp/deneme.apk, /tmp/ornek.apk; pip: openpyxl python-docx python-pptx"""
import os, subprocess
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
import docx, pptx
from PIL import Image, ImageDraw
def tb(): v = yay("--es tablo x"); return json.loads(base64.b64decode(v)) if re.fullmatch(r"[A-Za-z0-9+/=]+", v or "") else []
def medya(ad): q = sh("content query --uri content://media/external/file --projection _id:_display_name"); i = re.search(r"_id=(\d+), _display_name=" + re.escape(ad), q); return i and "content://media/external/file/" + i[1]
def ac(ad, mime, eylem="VIEW"):
    u = medya(ad); a = "-d %s" % u if eylem == "VIEW" else "-d %s --eu android.intent.extra.STREAM %s" % (u, u); r = sh("am start -W -a android.intent.action.%s -t %s %s --grant-read-uri-permission %s" % (eylem, mime, a, PK)); time.sleep(3.5); return r
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; yardimci()
    w = docx.Document(); w.add_heading("Şükrü Bey ile toplantı", 0); w.add_paragraph("Un fiyatı ay sonuna kadar sabit."); w.add_heading("Kararlar", 1); w.add_paragraph("Teslim salı günü", style="List Bullet"); t = w.add_table(2, 2); t.cell(0, 0).text = "Ürün"; t.cell(0, 1).text = "Tutar"; t.cell(1, 0).text = "Un"; t.cell(1, 1).text = "1.450,00"; w.save("/tmp/toplanti.docx")
    p = pptx.Presentation(); s = p.slides.add_slide(p.slide_layouts[1]); s.shapes.title.text = "Yıl sonu"; s.placeholders[1].text = "Satış arttı"; p.save("/tmp/sunum.pptx")
    m = Image.new("RGB", (1240, 1754), "white"); z = ImageDraw.Draw(m); z.text((120, 200), "FATURA 2026-114", fill="black", font_size=60); z.text((120, 330), "TOPLAM 1535,50", fill="black", font_size=60); m.save("/tmp/fatura.pdf", resolution=150, save_all=True, append_images=[Image.new("RGB", (1240, 1754), "white")]); m.save("/tmp/resim1.jpg")
    open("/tmp/plan.md", "w").write("# Haftalık plan\n\nÖzet **kısa**.\n\n| Gün | Un |\n|---|---|\n| Pazartesi | 12 |\n\n- [ ] Değirmeni ara\n"); open("/tmp/cari.csv", "w").write("Ad;Borç\nŞükrü;1.250,50\n"); open("/tmp/bozuk.docx", "wb").write(b"PK\x03\x04 bozuk")
    for f in ("toplanti.docx", "sunum.pptx", "fatura.pdf", "resim1.jpg", "plan.md", "cari.csv", "bozuk.docx"): adb("push", "/tmp/" + f, "/sdcard/Download/" + f)
    sh("content call --method scan_volume --uri content://media --arg external_primary"); time.sleep(4)
    O_ = "application/vnd.openxmlformats-officedocument."
    ac("toplanti.docx", O_ + "wordprocessingml.document"); gor("word"); n = nott("Şükrü Bey ile toplantı"); d("Word dosyası not oldu", n and [(s["bicim"], s["metin"]) for s in n["satirlar"] if s["metin"]] == [("p", "Un fiyatı ay sonuna kadar sabit."), ("h", "Kararlar"), ("li", "Teslim salı günü"), ("li", "Ürün · Tutar"), ("li", "Un · 1.450,00")], n); d("içindeki tablo Tablolar'da", any(x["ad"] == "Şükrü Bey ile toplantı" and x["sayfalar"][0]["h"]["B2"][1] == "1.450,00" for x in tb()), tb()); d("not ekranda açık", bul("Kararlar", 3) or bul("Un fiyatı", 3))
    ac("sunum.pptx", O_ + "presentationml.presentation", "SEND"); gor("sunum"); n = nott("Yıl sonu"); d("sunum not oldu", n and any(s["metin"] == "Satış arttı" for s in n["satirlar"]), n)
    ac("plan.md", "text/markdown"); gor("md"); n = nott("Haftalık plan"); d("Markdown dosyası not oldu", n and any(s["bicim"] == "todo" and s["metin"] == "Değirmeni ara" for s in n["satirlar"]), n)
    ac("cari.csv", "text/csv"); time.sleep(1); gor("csv"); d("CSV tablo oldu", any(x["ad"] == "cari" and x["sayfalar"][0]["h"].get("A2", [0, 0])[1] == "Şükrü" for x in tb()), tb())
    ac("fatura.pdf", "application/pdf"); gor("pdf"); n = nott("fatura"); d("PDF nota eklendi", n and any(s["mime"] == "application/pdf" for s in n["satirlar"]), n); bas("fatura.pdf"); time.sleep(2.5); gor("pdf-acik"); d("PDF uygulamanın içinde açıldı", bul("2 sayfa", 4)); bas("Yazısını al", tam=True); time.sleep(9); gor("pdf-yazi"); n = nott("fatura"); d("PDF'teki yazı nota geçti", n and "1535,50" in " ".join(s["metin"] for s in n["satirlar"]), n)
    ac("resim1.jpg", "image/jpeg", "SEND"); time.sleep(2); gor("resim"); n = nott("Fotoğraf"); d("paylaşılan resim not oldu", n and any(s["mime"] == "image/jpeg" for s in n["satirlar"]), n)
    k0 = len(defter()); ac("bozuk.docx", O_ + "wordprocessingml.document"); gor("bozuk"); d("bozuk dosyada uyarı, boş not yok", len(defter()) == k0 and bul("açılamadı", 4), [x["t"] for x in agac()][-4:])
    sh("am start -W -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'Mehmet Bey 30 ekmek istedi' %s" % PK); time.sleep(2); d("paylaşılan düz yazı not oldu", nott("Mehmet Bey 30 ekmek istedi"), [x["baslik"] for x in defter()])
    # giden: sanal telefonda Gmail / yapay zekâ yok; yazdırma ve genel paylaşma bakılır
    ev(); bas("Haftalık plan"); time.sleep(1); bas("Çıktı al", tam=True); time.sleep(2.5); gor("giden"); print("SNC not: doğrudan gönder", [x["m"] for x in agac() if "ile gönder" in x["m"]], flush=True); bas("Paylaş", tam=True); time.sleep(3); gor("paylas"); d("paylaş menüsü açıldı", "chooser" in sh("dumpsys activity activities | grep -i resumed").lower() or "intentresolver" in sh("dumpsys activity activities | grep -i resumed").lower(), sh("dumpsys activity activities | grep -i resumed"))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

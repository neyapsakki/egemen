"""Tablolar: kullanıcı gibi yazma, formül, dokunarak adres, kısayollar, geri alma, Excel'e kaydetme ve Excel'den açma. /tmp/deneme.apk; pip: openpyxl"""
import base64, os, subprocess
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k[:k.index("# ---- Depo\n")], P, "exec"))
import openpyxl
from openpyxl.styles import Font
def tb(ad=None): v = yay("--es tablo x"); l = json.loads(base64.b64decode(v)) if re.fullmatch(r"[A-Za-z0-9+/=]+", v or "") else []; return l if ad is None else next((x for x in l if x["ad"] == ad), None)
def h(ad, a, n=1): time.sleep(1.1); x = tb(ad); return (x["sayfalar"][0]["h"].get(a) or [None] * 3)[n] if x else None
YOG = 2.625
def yer(r, c, en=(11,) * 9):
    g = bul("Tablo alanı"); x = g["sol"] + (38 + sum(e * 7 + 5 for e in en[:c]) + (en[c] * 7 + 5) / 2) * YOG; return int(x), int(g["ust"] + (26 + 30 * r + 15) * YOG)
def dokun(r, c): sh("input tap %d %d" % yer(r, c)); time.sleep(.6)
def kombi(*a): sh("input keycombination " + " ".join(map(str, a))); time.sleep(.5)
CT, SH, ENT, TAB = 113, 59, 66, 61
def yz(m): sh("input text '%s'" % str(m)); time.sleep(.5)
def tus(*a): [sh("input keyevent %d" % x) for x in a]; time.sleep(.4)
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); print("SNC not:", adb("install", "-r", "/tmp/deneme.apk")[-80:]); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; ev(); ana(); sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(18); ev(); print("SNC not: yardımcı", sh("settings get secure enabled_accessibility_services").strip(), len(agac()), flush=True); d("Tablolar bölümü açıldı", bas("Tablolar", tam=True)); time.sleep(1); gor("liste")
    bas("Yeni tablo", tam=True); time.sleep(1); gor("yeni"); bas("Boş tablo", tam=True); time.sleep(1.5); gor("bos"); d("boş tablo açıldı", bul("Tablo alanı"))
    # klavyeden doğrudan yazma: harfe basınca kutu yazılır, Enter alta, Tab sağa
    for m in ("Un", "Maya", "Tuz"): yz(m); tus(ENT)
    gor("yazildi"); d("Enter alta geçti", [h("Tablo", "A%d" % i) for i in (1, 2, 3)] == ["Un", "Maya", "Tuz"], tb("Tablo")); bas("Tamam", tam=True); dokun(0, 1); gor("b1")
    for a, b in ((12, 1450), (20, 85), (6, 120)): yz(a); tus(TAB); yz(b); tus(ENT); tus(21) if h("Tablo", "A1") else None
    time.sleep(1); x = tb("Tablo")["sayfalar"][0]["h"]; print("SNC not:", x, flush=True); gor("sayilar"); d("Tab sağa geçti", x.get("B1", [0, 0])[1] == "12" and x.get("C1", [0, 0])[1] == "1450", x)
    # parmakla: formül yaz, kutuya dokun
    bas("Tamam", tam=True) if bul("Tuş =", 1) else None; dokun(0, 3); dokun(0, 3); time.sleep(1); gor("yazma-acik"); d("iki dokunuşta yazma açıldı, formül tuşları geldi", bul("Tuş =", 3)); bas("Tuş =", tam=True); dokun(0, 1); bas("Tuş ×", tam=True); dokun(0, 2); gor("formul-dokun"); bas("Tamam", tam=True); time.sleep(.8)
    d("kutuya dokunarak formül", h("Tablo", "D1", 0) == "=B1*C1" and h("Tablo", "D1") == "17400", h("Tablo", "D1", 0)); dokun(0, 3); bas("Kalın", tam=True); d("kalın oldu", h("Tablo", "D1", 2))
    # tutamaçtan seçip doldurma: Shift+ok, Ctrl+D
    dokun(0, 3); kombi(SH, 20); kombi(SH, 20); gor("secim"); kombi(CT, 32); d("aşağı doldurma adresleri kaydırdı", h("Tablo", "D3", 0) == "=B3*C3" and h("Tablo", "D3") == "720", (h("Tablo", "D2", 0), h("Tablo", "D3")))
    dokun(3, 3); bas("Topla", tam=True); d("topla düğmesi", h("Tablo", "D4", 0) == "=TOPLA(D1:D3)", (h("Tablo", "D4", 0), h("Tablo", "D4"))); gor("toplam")
    dokun(1, 1); yz("30"); tus(ENT); d("değişince toplam yenilendi", h("Tablo", "D4") == "20670", h("Tablo", "D4")); kombi(CT, 54); d("geri al (Ctrl+Z)", h("Tablo", "D4") == "19820", h("Tablo", "D4")); bas("Yinele", tam=True); d("yinele düğmesi", h("Tablo", "D4") == "20670", h("Tablo", "D4"))
    dokun(3, 3); kombi(CT, 31); dokun(4, 0); kombi(CT, 50); d("kopyala yapıştır", h("Tablo", "A5", 0) not in (None, ""), h("Tablo", "A5", 0)); tus(67); d("silme tuşu", h("Tablo", "A5") in (None, ""), h("Tablo", "A5"))
    # hatalı formül: yazı kaybolmaz, uyarı çıkar
    dokun(5, 0); yz("=TOPLAA\\(1"); tus(ENT); gor("hatali"); d("hatalı formül kaybolmadı", bul("Tuş =", 2)); tus(111); time.sleep(.5)
    # satır ekle / sırala
    dokun(0, 0); bas("Satır ve sütun", tam=True); time.sleep(.8); gor("menu"); bas("Üste satır ekle", tam=True); d("satır eklenince formül kaydı", h("Tablo", "D5", 0) == "=TOPLA(D2:D4)", h("Tablo", "D5", 0)); dokun(0, 0)
    for m in ("Urun", "Adet", "Fiyat", "Tutar"): yz(m); tus(TAB)
    dokun(1, 1); bas("Satır ve sütun", tam=True); time.sleep(.8); bas("Küçükten büyüğe sırala", tam=True); time.sleep(1); gor("sirali"); d("sıralandı, başlık yerinde", [h("Tablo", x) for x in ("A1", "A2", "A3", "A4")] == ["Urun", "Tuz", "Un", "Maya"], [h("Tablo", x) for x in ("A1", "A2", "A3", "A4", "D2", "D5")])
    d("sıralamadan sonra hesap doğru", h("Tablo", "D5") == "20670" and h("Tablo", "D2") == "720", (h("Tablo", "D2"), h("Tablo", "D5")))
    # form
    dokun(2, 0); bas("Form ile doldur", tam=True); time.sleep(1); gor("form"); d("form açıldı", bul("Sonraki", 3, True)); bas("Bitti", tam=True); time.sleep(.6)
    # Excel olarak kaydet
    bas("Çıktı al", tam=True); time.sleep(3); gor("cikti"); bas("Excel", tam=True); time.sleep(1); bas("Telefona kaydet", tam=True); time.sleep(4); gor("kaydedildi"); os.makedirs(O + "/cikti", exist_ok=True); adb("pull", "/sdcard/Download/Egemen", O + "/cikti"); f = O + "/cikti/Egemen/Tablo.xlsx"
    if d("Excel dosyası oluştu", os.path.exists(f), sh("ls -l /sdcard/Download/Egemen")): w = openpyxl.load_workbook(f)[tb("Tablo")["sayfalar"][0]["ad"]]; v = openpyxl.load_workbook(f, data_only=True).active; d("Excel'de formül ve değer yerinde", w["D5"].value == "=SUM(D2:D4)" and v["D5"].value == 20670, (w["D5"].value, v["D5"].value))
    bas("Çıktı al", tam=True); time.sleep(2); bas("PDF", tam=True); time.sleep(2); gor("pdf"); bas("Yazdır", tam=True); time.sleep(6); gor("yazdir"); d("yazdırma ekranı", "printspooler" in sh("dumpsys activity activities | grep -i resumed")); tus(4); time.sleep(1.5)
    # kapat-aç
    sh("am force-stop " + PK); time.sleep(1); ev(); bas("Tablolar", tam=True); time.sleep(1); gor("yeniden"); d("kapatıp açınca duruyor", h("Tablo", "D5") == "20670" and bul("Tablo", 3, True))
    # dışarıdan gelen Excel
    b = openpyxl.Workbook(); s = b.active; s.title = "Cari"; s.append(["Müşteri", "Borç", "Ödenen", "Kalan"]); [s.append([n, x, y, "=B%d-C%d" % (i, i)]) for i, (n, x, y) in enumerate([("Şükrü Çağlayan", 1500.5, 500), ("İpek Öz", 200, 200)], 2)]; s["A1"].font = Font(bold=True); s.freeze_panes = "A2"; s["D5"] = "=SUM(D2:D3)"; b.create_sheet("İkinci")["A1"] = "=Cari!D5*2"; b.save("/tmp/cari.xlsx"); adb("push", "/tmp/cari.xlsx", "/sdcard/Download/cari.xlsx"); sh("content call --method scan_volume --uri content://media --arg external_primary"); time.sleep(3)
    q = sh("content query --uri content://media/external/file --projection _id:_display_name"); i = re.search(r"_id=(\d+), _display_name=cari\.xlsx", q); print("SNC not:", i and i[0], sh("am start -W -a android.intent.action.VIEW -n %s/com.bilgin.egemen.ekran.EvActivity -d content://media/external/file/%s -t application/vnd.openxmlformats-officedocument.spreadsheetml.sheet --grant-read-uri-permission" % (PK, i[1]))[:200] if i else q[-300:], flush=True); time.sleep(4); gor("disardan")
    x = tb("cari"); d("gelen Excel açıldı", x and x["sayfalar"][0]["h"]["D5"][1] == "1000,5" and x["sayfalar"][1]["h"]["A1"][1] == "2001" and x["sayfalar"][0]["donukS"] == 1, x)
    # yan çevirme
    sh("settings put system accelerometer_rotation 0; settings put system user_rotation 1"); time.sleep(2); gor("yan"); d("yan dönünce tablo açık kaldı", bul("Tablo alanı", 3)); sh("settings put system user_rotation 0"); time.sleep(1.5); tus(4); time.sleep(.8); gor("son"); d("geri tuşu listeye döndü", bul("Yeni tablo", 3, True))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

"""Notta herhangi bir satıra dokununca imleç oraya gelir, Enter gerekmez; satır içi hesap, telefon / IBAN önerisi, işaretleri kaldırma, resim çıktısı. Kullanıcı gibi, ekrandan. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def tik(x, y): sh("input tap %d %d" % (x, y)); time.sleep(1.3)
def yazisi(): n = defter(); return [s["metin"] for s in n[0]["satirlar"]] if n else []
def ekranda(): return next((q for q in agac() if q["yaz"] and "ust" in q and q["m"] == "Not yazısı"), None) or next((q for q in agac() if q["yaz"] and q["t"]), None)
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; settings put secure spell_checker_enabled 0; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; yardimci()
    ev(); bas("Yeni not", tam=True); time.sleep(1); k_ = bul("Klavye", 2, True); k_ and bas("Klavye", tam=True); time.sleep(1); tik(400, 760); yaz("ilk satir"); time.sleep(1); gor("ilk")
    # klavye açıkken boş yere dokun
    tik(500, 1150); gor("dokundu-klavyeli"); yaz("asagidaki satir"); time.sleep(1.2); s = yazisi(); gor("yazdi-klavyeli"); d("klavye açıkken: dokunulan satıra yazdı", any("asagidaki satir" in x.lower() for x in s) and s[0].lower() == "ilk satir", s); d("arada boş satır var", "" in s, s)
    # klavye kapalıyken en alta dokun
    sh("input keyevent BACK"); time.sleep(1.2); tik(500, 1750); gor("dokundu-kapali"); x = bul("Klavye", 2, True); x and bas("Klavye", tam=True); time.sleep(1); yaz("en alttaki"); time.sleep(1.2); s2 = yazisi(); gor("yazdi-alt"); d("klavye kapalıyken en alta dokunup yazdı", any("en alttaki" in x.lower() for x in s2), s2); d("öncekiler yerinde", [x for x in s2 if x][:2] == [x for x in s if x][:2], s2)
    # üstteki satıra dön
    sh("input keyevent BACK"); time.sleep(1.2); sh("input swipe 540 700 540 1500 200"); time.sleep(1); tik(900, 530); gor("yukari-dokundu"); x = bul("Klavye", 2, True); x and bas("Klavye", tam=True); time.sleep(1); yaz(" ek"); time.sleep(1.2); s3 = yazisi(); gor("yukari"); d("üstteki satıra dokununca oraya yazdı", s3 and s3[0].lower().startswith("ilk satir") and "ek" in s3[0].lower(), s3)
    # dokunup bir şey yazmadan çıkmak
    n0 = len(s3); tik(500, 1300); ev(); time.sleep(1); d("yazmadan çıkınca boş satır kalmadı", yazisi() and yazisi()[-1] != "", yazisi())
    # satır içi hesap
    ev(); bas("Yeni not", tam=True); time.sleep(1); bul("Klavye", 2, True) and bas("Klavye", tam=True); tik(400, 760); yaz("un 1450*3="); time.sleep(2); gor("hesap"); d("sonuç önerildi", bul("= 4.350", 4), [q["m"] or q["t"] for q in agac()][:25]); bas("= 4.350"); time.sleep(1.3); d("dokununca yazıldı", any("4.350" in x for x in yazisi()), yazisi())
    sh("input keyevent ENTER"); yaz("usta 05321112233"); time.sleep(2); gor("telefon"); d("numarayı çevirmeyi önerdi", bul("numarasını çevir", 4), [q["m"] for q in agac() if q["m"]][:25])
    # işaretleri kaldır
    bas("Yapılacak", tam=True); time.sleep(.6); gor("yapilacak"); u = next((q for q in agac() if q["yaz"] and "usta" in q["t"].lower()), None); d("yapılacak oldu", u and "☐" in u["t"], u and u["t"])
    tik(85, 601); gor("isaretli"); print("SNC not: işaret", [(s["metin"], s["tamam"]) for s in defter()[0]["satirlar"]], flush=True)
    if any(s["tamam"] for s in defter()[0]["satirlar"]): bas("Not menüsü", tam=True); time.sleep(1); gor("menu"); d("işaretleri kaldır var", bas("Bütün işaretleri kaldır", tam=True)); time.sleep(1.2); d("işaretler kalktı", not any(s["tamam"] for s in defter()[0]["satirlar"]), defter()[0]["satirlar"])
    # resim çıktısı
    bas("Çıktı al", tam=True); time.sleep(2); d("Resim seçeneği", bas("Resim", tam=True)); time.sleep(2); gor("resim"); d("ne olduğu yazıyor", bul("Tek resim", 5)); bas("Paylaş", tam=True); time.sleep(3); gor("paylas"); d("paylaşma menüsü açıldı", "hooser" in sh("dumpsys activity activities | grep -iE 'topResumed'"), sh("dumpsys activity activities | grep -iE 'topResumed'")); print("SNC not:", sh("run-as %s ls -l cache/cikti" % PK), flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

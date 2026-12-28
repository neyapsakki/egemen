"""Egemen'in kafası: iner, internet kapalıyken dağınık sözü anlar, emin değilse seçtirir; olmayan işi yapmaz. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
var = lambda ad: "tamam" in sh("run-as %s ls files/%s" % (PK, ad))
def s(ad, m, *v, sn_=12): c = soyle(m, sn_); gor(re.sub(r"\W+", "-", ad)); d(ad, any(x.lower() in c.lower() for x in v), c); return c
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; setprop persist.sys.timezone Europe/Istanbul"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS; pm grant %s android.permission.READ_CONTACTS" % (PK, PK, PK)); yardimci(); b = time.time()
    while time.time() - b < 240 and not var("ses-1"): time.sleep(3)
    sh("run-as %s rm -f shared_prefs/kafa.xml" % PK); sh("am start -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3)
    for i in range(9):
        if bul("Egemen'in kafası", 1): break
        sh("input swipe 540 1700 540 900 300"); time.sleep(.8)
    gor("ayar-iniyor"); x = bul("Egemen'in kafasını indir", 1); x and bas("Egemen'in kafasını indir"); b = time.time()
    while time.time() - b < 240 and not var("kafa-1"): time.sleep(3)
    d("kafa indi", var("kafa-1"), "%.0f sn" % (time.time() - b)); time.sleep(1); bul("Wait", 1) and bas("Wait"); time.sleep(1); gor("ayar-hazir"); print("SNC not:", sh("run-as %s ls -l files/kafa-1" % PK).replace("\n", " / "), flush=True)
    ag(False, False); sh("input keyevent HOME"); time.sleep(1)
    s("sayaç", "Yumurta kaynıyor, sekiz dakika tut.", "8 dakika başladı"); s("hatırlatma", "Yarın kombici gelecekti ya saat ona doğru, aklımda tut.", "Kurayım mı", "yarın saat 10:00"); s("evet", "Evet.", "Kurdum"); s("silme", "O kombici meselesini iptal et, gelmiyor artık.", "silinsin mi"); s("evet sil", "Evet.", "Silindi")
    s("not yazar", "Bir kenara yaz, elektrikçinin istediği kablo 2.5 luk.", "Not aldım: «Elektrikçinin"); s("ses", "Kulağım patladı, kıs şunu.", "kısıldı"); s("kaldı mı", "Kurban bayramına ne kaldı?", "gün kaldı"); s("hesap", "Altı yüz liranın dörtte biri kaç?", "150"); s("fener", "Çok karanlık, ışık yak telefondan.", "ener"); s("masraf", "Elden üç yüz elli verdim çaycıya, gidere işle.", "350", "tablo yok"); s("masraf evet", "Evet.", "350"); s("aynı deftere", "Masraf ekle simitçi yirmi lira.", "Gider", sn_=8)
    s("sohbet: uydurmaz", "Hamur neden ekşir?", "yapamıyorum"); s("internet isteyen", "Üstüme kalın bir şey alayım mı dışarı çıkarken?", "internet")
    def iki(ad, m, *v):      # bir solukta iki iş: ikisi de cevaplanır
        n = len(cevaplar()); soyle(m, 12); b = time.time()
        while time.time() - b < 12 and not all(any(x.lower() in c.lower() for c in cevaplar()[n:]) for x in v): time.sleep(.3)
        c = " / ".join(cevaplar()[n:]); gor(re.sub(r"\W+", "-", ad)); d(ad, all(x.lower() in c.lower() for x in v), c)
    iki("iki iş, bir de", "Yarın sekizde dişçiyi hatırlat, bir de listeye süt ekle.", "Kurdum", "süt"); iki("iki iş, kafayla", "Pilav pişiyor yedi dakika tut, tuz da bitmiş yaz onu.", "7 dakika", "tuz"); s("ikinci işe evet", "Evet.", "tuz"); iki("üç iş", "Sesi kıs, feneri kapat, bir de yarın dokuzda bankayı hatırlat.", "kısıldı", "Kurdum")
    s("rehberde olmayan", "Usta açmadı, bir daha dene.", "Rehberde", "istediniz"); s("boşta vazgeç", "Vazgeç.", "Peki"); s("listeden çıkar", "Tuzu aldım, listeden düş.", "çıkardım"); s("kararsız ayar", "Şunu aşağıya bırak olsun bitsin.", "yapamıyorum", "istediniz")
    for x in ("Limon tamam, düşebilirsin.", "Şunu aşağıya bırak olsun bitsin.", "Usta açmadı, bir daha dene.", "Bizim işler ne âlemde, toparla.", "Diş macununu buldum evde, sil onu.", "Kombici işi ne oldu, al getir."):      # kararsız sözde seçtirir, seçileni öğrenir
        c = soyle(x, 12)
        if "Listeden «limon» çıkarayım" in c: d("tek ihtimalde açık sorar", True, c); s("tek: evet", "Evet.", "listede", "liste", "çıkar"); s("tek: öğrendi", x, "çıkarayım mı"); continue
        if "Hangisini istediniz" in c:
            gor("sectirir"); q = next((q for q in dokum() if (q["t"] or q["m"]) in ("Listeden çıkar", "Not al", "Hatırlatma sil", "Notlarımda bul", "Hatırlatmalarımı göster", "Telefonla ara", "Listeye ekle", "Masraf toplamı", "Telefon ayarı", "Haritada bul") and q["x"]), None); ad = q and (q["t"] or q["m"]); d("seçenek var", ad, c)
            if ad: sh("input tap %d %d" % (q["x"], q["y"])); time.sleep(2); gor("secildi"); soyle("Vazgeç.", 6); c = soyle(x, 12); gor("ikinci"); d("ikinci kez sormaz", "Hangisini istediniz" not in c, c)
            break
    else: print("SNC not: kararsız söz çıkmadı, seçtirme denenmedi", flush=True)
    m = [x for x in sh("dumpsys meminfo %s | grep 'TOTAL PSS'" % PK).split() if x.isdigit()][:1]; print("SNC not: bellek", m, "KB; süreler", ["%.1f" % x for x in SURE], flush=True); d("cevap 3 saniyeden kısa (ilk açılış dışında)", sorted(SURE)[len(SURE) // 2] < 3, sorted(SURE)[-1])
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
print("SNC not: iz", adb("logcat", "-d", "-s", "EgemenKafa").splitlines()[-14:], flush=True)
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-6000:][:3000]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

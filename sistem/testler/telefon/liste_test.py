"""Liste işleri konuşur gibi: virgülsüz kalemler, «sütü aldım», «listede ne kaldı», yeni liste, son nota ekleme. İnternet kapalı. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def s(ad, m, *v, sn_=10): c = soyle(m, sn_); gor(re.sub(r"\W+", "-", ad)); d(ad, all(x.lower() in c.lower() for x in v), c); return c
def not_(b): n = nott(b); return [(x.get("metin"), x.get("tamam")) for x in (n or {}).get("satirlar", []) if (x.get("metin") or "").strip()]
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; setprop persist.sys.timezone Europe/Istanbul"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS; pm grant %s android.permission.READ_CONTACTS" % (PK, PK, PK)); yardimci(); time.sleep(3); ag(False, False)
    s("liste yok, sorar", "Listeye iki ekmek bir süt yarım kilo peynir ekle.", "listeniz yok"); s("evet", "Evet, aç.", "ekledim"); l = not_("Liste"); d("üç ayrı kalem", [x[0] for x in l] == ["İki ekmek", "Bir süt", "Yarım kilo peynir"], l)
    s("virgülsüz adlar", "Listeye domates biber soğan ekle.", "ekledim"); d("altı kalem", len(not_("Liste")) == 6, not_("Liste")); s("ne kaldı", "Listede ne kaldı?", "ekmek", "domates"); s("sütü aldım", "Sütü aldım.", "İşaretledim", "Kalan"); l = not_("Liste"); d("yalnız süt işaretli", [x[0] for x in l if x[1]] == ["Bir süt"], l)
    s("ikisi birden", "Domatesle biberi aldım.", "Domates", "Biber"); s("kalan azaldı", "Listemi oku.", "peynir", "3 tanesi tamam"); s("listede olmayan", "Randevu aldım.", "yapamıyorum")
    s("yeni liste", "Kamp listesi oluştur çadır fener ip.", "Çadır", "Fener"); d("yeni liste kalemleri", [x[0] for x in not_("Kamp listesi")] == ["Çadır", "Fener", "İp"], not_("Kamp listesi")); s("adıyla sor", "Kamp listesinde ne var?", "Çadır"); s("son nota ekle", "Son notuma ekle uyku tulumu.", "Kamp listesi")
    s("yeniden açmaz", "Kamp listesi oluştur.", "Çadır")
    # mesaj, konuşur gibi (rehberde gerçek kişi)
    sh("content insert --uri content://com.android.contacts/raw_contacts --bind account_type:n: --bind account_name:n:"); r = re.findall(r"_id=(\d+)", sh("content query --uri content://com.android.contacts/raw_contacts --projection _id"))[-1]
    for t, x in (("name", "Orhan Deneme"), ("phone_v2", "05550001122")): sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/%s --bind data1:s:'%s'" % (r, t, x))
    s("söyle ekmek alsın", "Orhan'a söyle ekmek alsın.", "Orhan Deneme için: «Ekmek alsın»"); s("fikrini değiştirir", "Vazgeç.", "Peki"); s("mesaj at … de", "Orhan'a mesaj at yarın gelemiyorum de.", "«Yarın gelemiyorum»"); s("numara", "Orhan'ın numarası ne?", "05550001122")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-6000:][:3000]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))

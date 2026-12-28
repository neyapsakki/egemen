"""Depo 2.5.2: «Bilgisayardaki yapay zekâ» güncelleme isteği: yalnız yönetici, bir kez iletilir, durum nabızdan okunur."""
import json, os, sys, tempfile, time; os.environ["DEPO_KOK"] = tempfile.mkdtemp(); os.environ["DEPO_DENEME"] = "1"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from depo import ekip as EP, guncelle as GU, vt
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:600])
def olmaz(f, soz):
    try: f(); return False
    except (EP.Hata, GU.Hata) as h: return soz in str(h) or print("SNC", h)
vt.ac(); EP.tablolar()
with vt.ana(), vt.Islem() as c: c.execute("DELETE FROM ekip_isci"); c.execute("INSERT INTO ekip_isci (ad, belirtec, olusturma) VALUES ('Asil', 'deneme', ?)", (vt.simdi(),))
with vt.ana(): I = vt.tek("SELECT * FROM ekip_isci")
SOZ = {"ekip": "9.0.1", "ekip_dosyalar": {"ekip/a": "0"}, "depo": "2.5.2", "yenilikler": ["x"]}; GU._liste = lambda: ("a" * 40, SOZ)
d("hiç bağlanmamış bilgisayar", olmaz(lambda: GU.ekip_basla("9.0.1", "furkan"), "kapalı"))
EP.nabiz(I, "2.5.8", {}); j = GU.ekip_bak(); d("eski Ekip: yeni sürüm görünür ama buradan kurulmaz", j["yeni"] == "9.0.1" and not j["destek"] and olmaz(lambda: GU.ekip_basla("9.0.1", "furkan"), "bir kez bilgisayardan"), j)
EP.nabiz(I, "2.5.9", {"guncelleme": {"suruyor": False}}); d("yayımlanandan başkası istenmez", olmaz(lambda: GU.ekip_basla("9.0.2", "furkan"), "başka bir sürüm"))
GU.ekip_basla("9.0.1", "furkan"); d("istek bekliyor", EP.guncelleme_durumu()["suruyor"]); d("ikinci istek reddedilir", olmaz(lambda: GU.ekip_basla("9.0.1", "furkan"), "zaten sürüyor"))
n = EP.nabiz(I, "2.5.9", {}); d("nabızla iletildi", n["guncelle"] == {"surum": "9.0.1"}, n); d("bir kez iletilir", EP.nabiz(I, "2.5.9", {})["guncelle"] is None)
EP.nabiz(I, "2.5.9", {"guncelleme": {"suruyor": True, "asama": "İndi. Süren iş bitince kurulacak…", "hedef": "9.0.1"}}); j = EP.guncelleme_durumu(); d("aşama telefonda görünür", j["suruyor"] and "Süren iş" in j["asama"], j)
with vt.ana(), vt.Islem() as c: c.execute("UPDATE ekip_isci SET son = ?", (time.time() - 300,))
j = EP.guncelleme_durumu(); d("kurulurken kapalı görünmesi hata sayılmaz", j["suruyor"] and not j["hata"], j)
with vt.ana(), vt.Islem() as c: c.execute("UPDATE ekip_isci SET son = ?", (time.time() - 4000,))
j = EP.guncelleme_durumu(); d("yarım saat ses yoksa söylenir", not j["suruyor"] and "yarım saat" in j["hata"], j)
EP.nabiz(I, "9.0.1", {"guncelleme": {"suruyor": False, "hedef": "9.0.1", "bitti": True, "tamam": True, "t": int(time.time()), "hata": ""}}); j = GU.ekip_bak(); d("kuruldu", j["son_is"]["tamam"] and j["yeni"] == "" and j["surum"] == "9.0.1", j)
EP.nabiz(I, "2.5.9", {"guncelleme": {"suruyor": False, "hedef": "9.0.1", "bitti": True, "tamam": False, "t": int(time.time()), "hata": "Yeni sürüm denemeden geçmedi"}}); j = EP.guncelleme_durumu(); d("olmadıysa nedeni", not j["son_is"]["tamam"] and "geçmedi" in j["hata"], j)
GU.ekip_basla("9.0.1", "furkan")
with vt.ana(), vt.Islem() as c: vt.ayar_yaz(c, "ekip_guncelle_%d" % I["id"], {"surum": "9.0.1", "t": time.time() - 900})
d("10 dakikadan eski istek düşer", EP.nabiz(I, "2.5.9", {})["guncelle"] is None)
# --- kendiliğinden (2.5.2)
from depo import dugme as DG, bildirim as BL
bil = []; BL.herkese = lambda y: bil.append(y) or (1, 0); kur = []; GU.basla = lambda v, kim: kur.append((v, kim)); T = time.time(); EP.nabiz(I, "2.5.9", {}); EP.nabiz(I, "2.5.9", {})
d("anahtar baştan kapalı: hiçbir şey kurulmaz", not DG.acik("oto_guncelle") and GU.oto_tur(T) == "" and not EP.guncelleme_durumu()["suruyor"])
DG.yaz("oto_guncelle", True, "furkan"); d("anahtar listede ve açık", any(x["ad"] == "oto_guncelle" and x["acik"] for x in DG.hepsi()["liste"]))
r = GU.oto_tur(T); d("açılınca bilgisayardaki kendisi güncellenir", r == "ekip 9.0.1" and EP.nabiz(I, "2.5.9", {"guncelleme": {"suruyor": True, "hedef": "9.0.1"}})["guncelle"] == {"surum": "9.0.1"}, r); d("sürerken yenisi başlamaz", GU.oto_tur(T + 9000) == "")
SOZ["depo"] = "9.0.1"; EP.nabiz(I, "2.5.9", {"guncelleme": {"hedef": "9.0.1", "bitti": True, "tamam": False, "t": int(T), "hata": "Yeni sürüm denemeden geçmedi"}})
GU.SON_KULLANIM[0] = T; d("bozuk sürüm bir daha denenmez; Depo kullanılırken kapatılmaz", GU.oto_tur(T + 60) == "" and not kur, kur); r = GU.oto_tur(T + 10800); d("boşta kalınca Depo da güncellenir, bozuk Ekip sürümü yine denenmez", r == "depo 9.0.1" and kur == [("9.0.1", "Kendiliğinden güncelleme")], (r, kur))
d("aynı Depo sürümü 2 saat dolmadan yinelenmez", GU.oto_tur(T + 10900) == ""); GU.oto_tur(T + 19000); GU.oto_tur(T + 27000); GU.oto_tur(T + 60000); d("en çok 3 deneme", len(kur) == 3, kur)
SOZ["ekip"] = "9.0.2"; EP.nabiz(I, "2.5.9", {"guncelleme": {"hedef": "9.0.1", "bitti": True, "tamam": False, "t": int(T), "hata": "geçmedi"}}); d("düzeltilmiş yeni sürüm denenir", GU.oto_tur(T + 60100) == "ekip 9.0.2")
bil.clear(); GU._ekip_bildir(); EP.nabiz(I, "9.0.2", {}); EP.nabiz(I, "9.0.2", {"guncelleme": {"hedef": "9.0.2", "bitti": True, "tamam": True, "t": int(T) + 5}}); GU._ekip_bildir(); GU._ekip_bildir(); d("sonuç bir kez bildirilir", [x["baslik"] for x in bil][-1:] == ["Bilgisayardaki yapay zekâ 9.0.2 oldu"] and len(bil) == 2, bil)
SOZ["ekip"] = "9.0.3"; DG.yaz("oto_guncelle", False, "furkan"); d("anahtar kapanınca durur", GU.oto_tur(T + 90000) == ""); SOZ["ekip"] = "9.0.4"
SOZ.pop("ekip_dosyalar"); d("listesi olmayan yayın önerilmez", GU.ekip_bak()["yeni"] == ""); d("işçinin iş listesinden açılamaz", "guncelle" not in EP.KOMUTLAR)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

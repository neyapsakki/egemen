"""Depo 2.4.4: Egemen sohbeti iş yaptırır. Önce: arac/sunucu.sh basla [pg]. İşçi elle oynatılır (gerçek Depo uçları)."""
import json, os, subprocess, sys, threading, time, httpx
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0
env = dict(l.split("=", 1) for l in open("/tmp/dt/ortam").read().splitlines() if "=" in l); os.environ.update({k: v for k, v in env.items() if k.startswith("DEPO_")}); sys.path.insert(0, "/tmp/dt")
from depo import jarvis as J
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
# ---- adres açan komutlar
for s, bek in (("YouTube'u açıp Furkan yazar mısın? Bunu becerebilir misin?", "search_query=Furkan"), ("youtube'da İbrahim Tatlıses ara", "search_query=%C4%B0brahim+Tatl%C4%B1ses"), ("YouTube aç", "youtube.com/"), ("Google'da ekmek fiyatları ara", "google.com/search?q=ekmek+fiyatlar%C4%B1"), ("haritada en yakın eczane göster", "query=en+yak%C4%B1n+eczane"), ("bana youtube'dan ekşi maya yapımı videosu bul", "search_query=ek%C5%9Fi+maya+yap%C4%B1m%C4%B1+videosu")):
    r = J.site_ac(s); d("adres: " + s, r and bek in r and not (s == "YouTube aç" and "search" in r), r)
for s in ("YouTube'daki şu videoyu özetle ve indir", "youtube nasıl para kazandırıyor", "Google'ın kurucusu kim", "merhaba nasılsın", "harita mühendisliği nedir", "bugün hava nasıl", "un siparişini aç"): d("adres değil: " + s, J.site_ac(s) is None, J.site_ac(s))
# ---- iş işareti
d("işaret ayıklandı", J.is_cikar("[[IS]] Bugünkü un fiyatlarını araştır", "un fiyatı?") == "Bugünkü un fiyatlarını araştır" and J.is_cikar("Tamam.\n[[İŞ]]: Excel hazırla", "x") == "Excel hazırla" and J.is_cikar("[[ iş ]] rapor yaz", "x") == "rapor yaz")
d("«yapamam» derse sorunun kendisi iş olur", J.is_cikar("Hayır, bilgisayara erişemiyorum; tarayıcı açamam veya senin adına YouTube'da arama yapamam.", "İnternette un fiyatlarını araştır") == "İnternette un fiyatlarını araştır")
for c, s in (("Evet, dinliyorum.", "Beni dinliyor musun?"), ("Bunu ben bilemem ama yapamam demem.", "Merhaba"), ("Hamuru 30 dakika dinlendirin, yoksa ekmek kabarmaz.", "Ekmek nasıl yapılır"), ("Ankara.", "Türkiye'nin başkenti neresi, bul")): d("iş değil: " + s, J.is_cikar(c, s) is None, J.is_cikar(c, s))
d("ekran yolunda iş açma tarifi yok", "[[IS]]" not in J.SISTEM and "[[IS]]" in J.SISTEM_SOHBET and J.SISTEM % "1" and J.SISTEM_SOHBET % "1")
# ---- baştan sona
c = httpx.Client(base_url=U, timeout=200); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j: c.post(y, json=j, headers=X).json()
import tempfile; os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); from bilgin_ekip import ayar as EA, depo as DP
EA.yaz({"depo": {"internet": U, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(P("/api/ekip/kod", {})["kod"], {"mac": "aa:bb:cc:dd:ee:09", "ip": "192.168.1.9"}); n = dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır"}); d("işçi bağlı", n.get("ok"), n)
I = lambda y, j: {"is": dp.al(j.get("yalniz"))}
bitir = lambda i, m: dp.bitir(i, "cevap", m, "", False, None)
j = P("/api/jarvis/sor", {"metin": "Bugünkü un fiyatlarını araştırır mısın?", "oturum": "t1"}); x = I("al", {"yalniz": "sohbet"})["is"]; d("soru sohbet koluna gitti, imkânlar modele anlatıldı", x and x["id"] == j["is_id"] and "[[IS]]" in json.loads(x["metin"])["sistem"], j)
r = bitir(x["id"], "[[IS]] Türkiye'de bugünkü un fiyatlarını internette araştır, kaynaklarıyla özetle."); y = c.get("/api/jarvis/durum?oturum=t1").json()["yeni"]; d("cevap iş oldu; ekran beklemeyi sürdürür", len(y) == 1 and y[0]["beyin"] == "bekliyor" and "İşe koyuldum" in y[0]["cevap"] and y[0]["mesaj_id"] == j["mesaj_id"], (r, y))
d("tekrar bakınca ikinci iş açılmaz", c.get("/api/jarvis/durum?oturum=t1").json()["yeni"] == [] and I("al", {"yalniz": "sohbet"})["is"] is None); w = I("al", {"yalniz": "is"})["is"]; d("iş Asistan kolunda, kullanıcının sözüyle", w and w["tur"] == "otomatik" and "un fiyatlarını internette" in w["metin"] and "Kullanıcının kendi sözü" in w["metin"], w)
bitir(w["id"], "50 kg un 1.234 TL. Kaynak: https://ornek.example/un"); y = c.get("/api/jarvis/durum?oturum=t1").json(); d("sonuç aynı mesaja yazıldı", y["yeni"] and y["yeni"][0]["mesaj_id"] == j["mesaj_id"] and "1.234 TL" in y["yeni"][0]["cevap"] and sum("1.234" in m["metin"] for m in c.get("/api/jarvis/durum?oturum=t1&mesajlar=1").json()["mesajlar"]) == 1, y["yeni"])
j = P("/api/jarvis/sor", {"metin": "YouTube'u açıp Furkan yazar mısın?", "oturum": "t1"}); d("YouTube hemen cevaplandı", j["beyin"] == "komut" and "search_query=Furkan" in j["cevap"], j)
# ---- telefon uygulaması
an = P("/api/egemen/cihaz", {"ad": "Tel"})["anahtar"]
def isci():
    for _ in range(100):
        x = I("al", {})["is"]
        if x: bitir(x["id"], "[[IS]] haber araştır" if x["tur"] == "sohbet" else "Üç haber bulundu."); 
        if x and x["tur"] != "sohbet": return
        time.sleep(.2)
threading.Thread(target=isci, daemon=True).start(); r = httpx.post(U + "/v1/chat/completions", json={"model": "egemen", "messages": [{"role": "user", "content": "Bugünün haberlerini araştır"}]}, headers={"Authorization": "Bearer " + an}, timeout=100).json(); d("uygulamadan istenen iş yapıldı, sonucu geldi", r["choices"][0]["message"]["content"] == "Üç haber bulundu.", r)
print("SONUÇ", ok, "geçti", hata, "kaldı"); sys.exit(bool(hata))

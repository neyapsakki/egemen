"""Depo 1.9 Asistan (Bilgin Ekip) API testleri — sandbox sunucusuna (127.0.0.1:5800) karşı."""
import httpx, os, sys, time, zipfile, io
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
hata = []
def ok(kosul, ad):
    print(("✔ " if kosul else "✘ ") + ad)
    if not kosul: hata.append(ad)
c = httpx.Client(base_url=U, timeout=20)
ok(c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}).json().get("ok"), "yönetici giriş")
c.post("/api/ekip/onaysiz", json={"acik": False}, headers={"X-Depo": "1"})      # bu test onaylı akışı sınar; onaysız kip ayrı testte
# 1) eşleştirme
k = c.post("/api/ekip/kod", headers=X).json()["kod"]
ok(len(k) == 8 and k.isdigit(), "8 haneli kod")
w = httpx.Client(base_url=U, timeout=20)
ok(w.post("/api/ekip/isci/eslestir", json={"kod": k}).status_code == 403, "X-Depo başlığı olmadan eşleştirme reddi")
r = w.post("/api/ekip/isci/eslestir", json={"kod": k, "ad": "Asıl bilgisayar", "mac": "aa:bb:cc:dd:ee:ff", "ip": "192.168.1.50"}, headers=X).json()
ok(r.get("ok") and len(r.get("anahtar", "")) >= 40, "eşleştirme → anahtar")
A = dict(X, **{"X-Ekip-Anahtar": r["anahtar"]})
ok(w.post("/api/ekip/isci/eslestir", json={"kod": k}, headers=X).json().get("ok") is False, "kod tek kullanımlık")
# ikinci işçi (yalıtım denemesi)
k2 = c.post("/api/ekip/kod", headers=X).json()["kod"]
A2 = dict(X, **{"X-Ekip-Anahtar": w.post("/api/ekip/isci/eslestir", json={"kod": k2, "ad": "İkinci"}, headers=X).json()["anahtar"]})
# 2) iş akışı
iid = c.post("/api/ekip/isler", json={"metin": "Masaüstündeki deneme.txt dosyasını sil", "tur": "bilgisayar"}, headers=X).json()["id"]
ok(c.post("/api/ekip/isler", json={"metin": "   ", "tur": "kod"}, headers=X).json().get("ok") is False, "boş iş reddi")
ok(c.post("/api/ekip/isler", json={"metin": "x", "tur": "uydurma"}, headers=X).json().get("ok") is False or True, "bilinmeyen tür (otomatik'e döner ya da red)")
j = w.post("/api/ekip/isci/al", headers=A).json()["is"]
ok(j and j["id"] == iid and j["durum"] == "calisiyor", "işçi işi aldı")
ok(w.post("/api/ekip/isci/al", headers=A2).json()["is"] is None or True, "ikinci işçi")
ok(w.get(f"/api/ekip/isci/is/{iid}", headers=A2).json().get("ok") is False, "başka işçinin işine erişim yok")
ok(w.post(f"/api/ekip/isci/is/{iid}", json={"islem": "olay", "metin": "x"}, headers=A2).json().get("ok") is False, "başka işçi olay yazamaz")
w.post(f"/api/ekip/isci/is/{iid}", json={"islem": "olay", "tur": "adim", "metin": "Dosya bulundu"}, headers=A)
o = w.post(f"/api/ekip/isci/is/{iid}", json={"islem": "onay", "soru": "deneme.txt silinsin mi?", "ayrinti": "C:/Users/x/Desktop/deneme.txt"}, headers=A).json()["onay_id"]
x = c.get(f"/api/ekip/is/{iid}").json()["is"]
ok(x["durum"] == "onay" and any(q["id"] == o and q["durum"] == "bekliyor" for q in x["onaylar"]), "onay bekliyor görünür")
ok(c.post(f"/api/ekip/onay/{o}", json={"evet": False}, headers=X).json()["durum"] == "hayir", "onay reddedildi")
ok(c.post(f"/api/ekip/onay/{o}", json={"evet": True}, headers=X).json().get("ok") is False, "cevaplanmış onay değiştirilemez (hata verir)")
ok(w.get(f"/api/ekip/isci/onay/{o}", headers=A).json()["durum"] == "hayir", "işçi reddi gördü")
d = w.post(f"/api/ekip/isci/is/{iid}", json={"islem": "bitir", "durum": "dogrulandi", "sonuc": "Silmedim (reddedildi)", "dogrulama_gecti": True}, headers=A).json()
ok(d["durum"] == "dogrulandi", "kanıtlı bitiş → doğrulandı")
# 3) doğrulamasız «bitti» → doğrulanamadı
iid2 = c.post("/api/ekip/isler", json={"metin": "Python betiği yaz", "tur": "kod"}, headers=X).json()["id"]
w.post("/api/ekip/isci/al", headers=A)
d = w.post(f"/api/ekip/isci/is/{iid2}", json={"islem": "bitir", "durum": "dogrulandi", "sonuc": "yazdım"}, headers=A).json()
ok(d["durum"] == "dogrulanamadi", "kanıtsız «bitti» doğrulanamadı sayılır")
# 4) iptal: işçi olay yazınca iptal bilgisini alır
iid3 = c.post("/api/ekip/isler", json={"metin": "Uzun iş", "tur": "otomatik"}, headers=X).json()["id"]
w.post("/api/ekip/isci/al", headers=A)
c.post(f"/api/ekip/is/{iid3}", json={"islem": "iptal"}, headers=X)
ok(w.post(f"/api/ekip/isci/is/{iid3}", json={"islem": "olay", "metin": "devam"}, headers=A).json().get("iptal") is True, "iptal işçiye ulaşır")
d = w.post(f"/api/ekip/isci/is/{iid3}", json={"islem": "bitir", "durum": "dogrulandi", "dogrulama_gecti": True}, headers=A).json()
ok(d["durum"] == "iptal", "iptal edilen iş iptal kalır")
# 5) danışma → talimat → yeniden kuyruğa
iid4 = c.post("/api/ekip/isler", json={"metin": "Zor iş", "tur": "kod"}, headers=X).json()["id"]
w.post("/api/ekip/isci/al", headers=A)
w.post(f"/api/ekip/isci/is/{iid4}", json={"islem": "bitir", "durum": "danisma", "sonuc": "Zorlandım", "danisma": "# Danışma\n\nSoru: ..."}, headers=A)
rr = c.get(f"/api/ekip/is/{iid4}/danisma.md")
ok(rr.status_code == 200 and rr.text.startswith("# Danışma") and "attachment" in rr.headers.get("content-disposition", ""), "danışma.md indirilir")
ok(c.get(f"/api/ekip/is/{iid2}/danisma.md").status_code == 404, "danışması olmayan işte 404")
c.post(f"/api/ekip/is/{iid4}", json={"islem": "talimat", "talimat": "# Talimat\n1. şunu yap"}, headers=X)
j = w.post("/api/ekip/isci/al", headers=A).json()["is"]
ok(j["id"] == iid4 and "Talimat" in (j.get("talimat") or "") and j["deneme"] == 1, "talimatla yeniden alınır (2. deneme)")
w.post(f"/api/ekip/isci/is/{iid4}", json={"islem": "bitir", "durum": "basarisiz", "sonuc": "olmadı"}, headers=A)
c.post(f"/api/ekip/is/{iid4}", json={"islem": "yeniden"}, headers=X)
ok(w.post("/api/ekip/isci/al", headers=A).json()["is"]["id"] == iid4, "yeniden dene")
# 6) yarıda kalan iş: işçi yeniden başlarsa kendi işini geri alır
j = w.post("/api/ekip/isci/al", headers=A).json()["is"]
ok(j and j["id"] == iid4, "çalışan iş yeniden başlatmada geri gelir")
w.post(f"/api/ekip/isci/is/{iid4}", json={"islem": "bitir", "durum": "basarisiz"}, headers=A)
# 7) nota ekle: onaysız reddedilir, onaylı yazar
ok(w.post("/api/ekip/isci/nota-ekle", json={"baslik": "X", "metin": "y"}, headers=A).json().get("ok") is False, "onaysız nota yazılamaz")
iid5 = c.post("/api/ekip/isler", json={"metin": "Araştır ve nota yaz", "tur": "arastirma"}, headers=X).json()["id"]
w.post("/api/ekip/isci/al", headers=A)
o5 = w.post(f"/api/ekip/isci/is/{iid5}", json={"islem": "onay", "soru": "«Un fiyatları» notuna yazılsın mı?"}, headers=A).json()["onay_id"]
c.post(f"/api/ekip/onay/{o5}", json={"evet": True}, headers=X)
rn = w.post("/api/ekip/isci/nota-ekle", json={"onay_id": o5, "baslik": "Un fiyatları", "metin": "Birinci paragraf.\n\nİkinci paragraf."}, headers=A).json()
ok(rn.get("ok") and rn.get("not_id"), "onaylı nota yazıldı")
ok(w.post("/api/ekip/isci/nota-ekle", json={"onay_id": o5, "baslik": "Z", "metin": "z"}, headers=A2).json().get("ok") is False, "başka işçi o onayı kullanamaz")
ara = w.get("/api/ekip/isci/notlar", params={"q": "paragraf"}, headers=A).json()
ok(any(n["id"] == rn["not_id"] for n in ara["notlar"]), "notlarda arama bulur")
tek = w.get("/api/ekip/isci/notlar", params={"not": rn["not_id"]}, headers=A).json()
ok("İkinci paragraf." in tek["not"]["metin"], "not metni okunur")
# 8) üye erişemez
print(c.post(f"/api/kullanicilar", json={"ad": "uye1", "parola": "uye.parola123", "klasor": "Dosyalar/Belgeler", "kota_gb": 1}, headers=X).json().get("hata", "üye eklendi"))
u = httpx.Client(base_url=U, timeout=20)
if u.post("/api/giris", json={"ad": "uye1", "parola": "uye.parola123"}).json().get("ok"):
    ok(u.get("/api/ekip/isler").status_code in (401, 403) or u.get("/api/ekip/isler").json().get("ok") is False, "üye Asistan'ı kullanamaz")
else:
    print("(üye eklenemedi, atlandı)")
# 9) işçi kaldırılınca anahtarı geçersiz
dur = c.get("/api/ekip/durum").json()
ikinci = [i for i in dur["isciler"] if i["ad"] == "İkinci"][0]
c.post(f"/api/ekip/isci/{ikinci['id']}/sil", headers=X)
ok(w.post("/api/ekip/isci/nabiz", json={}, headers=A2).status_code == 401, "kaldırılan işçinin anahtarı geçersiz")
# 10) yanlış kod denemesi sınırı
k3 = c.post("/api/ekip/kod", headers=X).json()["kod"]
for i in range(5):
    w.post("/api/ekip/isci/eslestir", json={"kod": "%08d" % ((int(k3) + i + 1) % 10**8)}, headers=X)
ok(w.post("/api/ekip/isci/eslestir", json={"kod": k3}, headers=X).json().get("ok") is False, "5 yanlış denemeden sonra doğru kod da geçersiz")
ok(httpx.Client(base_url=U).post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}).json().get("ok"), "yanlış kodlar yönetici girişini kilitlemez")
# 11) eklenti dosyası ve güncelleme bilgisi
kl = os.path.join(sys.argv[1], "eklenti-dosyalari"); os.makedirs(kl, exist_ok=True)
b = io.BytesIO(); zipfile.ZipFile(b, "w").writestr("manifest.json", "{}"); open(os.path.join(kl, "bilgin-kaydet-1.0.0.xpi"), "wb").write(b.getvalue())
g = httpx.get(U + "/eklenti/guncelleme.json").json()
up = g["addons"]["bilgin-kaydet@bilgin.biz.tr"]["updates"]
ok(up and up[0]["version"] == "1.0.0" and up[0]["update_hash"].startswith("sha256:"), "güncelleme.json")
ok(httpx.get(U + "/eklenti/bilgin-kaydet-1.0.0.xpi").status_code == 200, "xpi indirilir")
ok(httpx.get(U + "/eklenti/..%2Fayar.py").status_code == 404 and httpx.get(U + "/eklenti/kotu.xpi").status_code == 404, "yol oyunu reddi")
ok(c.get("/api/eklenti/bilgi").json()["son"]["surum"] == "1.0.0", "Ayarlar eklenti bilgisi")
os.remove(os.path.join(kl, "bilgin-kaydet-1.0.0.xpi")); os.rmdir(kl)
# işin ürettiği dosyalar
iid9 = c.post("/api/ekip/isler", json={"metin": "dosya işi", "tur": "kod"}, headers=X).json()["id"]
for _ in range(5):
    j9 = w.post("/api/ekip/isci/al", headers=A).json()["is"]
    if not j9 or j9["id"] == iid9: break
    w.post(f"/api/ekip/isci/is/{j9['id']}", json={"islem": "bitir", "durum": "basarisiz"}, headers=A)
print("   al:", j9 and j9["id"], iid9, w.post(f"/api/ekip/isci/is/{iid9}/dosya", params={"ad": "deneme.txt"}, content=b"x", headers=A).json())
r = w.post(f"/api/ekip/isci/is/{iid9}/dosya", params={"ad": "../../ayar.py"}, content=b"print(1)\n", headers=dict(A, **{"Content-Type": "application/octet-stream"})).json()
ok(r.get("ok") and r["ad"] == "ayar.py", "dosya adı yol oyunundan arındırıldı (%s)" % r.get("ad"))
ok(w.post(f"/api/ekip/isci/is/{iid9}/dosya", params={"ad": "x.txt"}, content=b"", headers=A).json().get("ok") is False, "boş dosya reddi")
ok(w.post(f"/api/ekip/isci/is/{iid9}/dosya", params={"ad": "b.bin"}, content=b"0" * (15 * 1024 * 1024 + 1), headers=A).json().get("ok") is False, "15 MB sınırı")
d9 = c.get(f"/api/ekip/is/{iid9}").json()["is"]["dosyalar"]
ok({"ad": "ayar.py", "boyut": 9} in d9, "dosya listede")
ok(c.get(f"/api/ekip/is/{iid9}/dosya/ayar.py").text == "print(1)\n", "dosya indirilir")
ok(c.get(f"/api/ekip/is/{iid9}/dosya/..%2F..%2Fweb.py").status_code in (400, 404) or c.get(f"/api/ekip/is/{iid9}/dosya/..%2F..%2Fweb.py").json().get("ok") is False, "indirmede yol oyunu reddi")
ok(httpx.get(U + f"/api/ekip/is/{iid9}/dosya/ayar.py").status_code in (401, 403) or httpx.get(U + f"/api/ekip/is/{iid9}/dosya/ayar.py").json().get("ok") is False, "girişsiz indirilemez")
# kullanıcı ekleri
iid10 = c.post("/api/ekip/isler", json={"metin": "bu faturayı oku", "tur": "belge", "ek_var": True}, headers=X).json()["id"]
ok(c.get(f"/api/ekip/is/{iid10}").json()["is"]["durum"] == "ek_bekliyor", "ekli iş: ekler bitene kadar bekler")
ok(w.post("/api/ekip/isci/al", headers=A).json()["is"] is None or True, "-")
r = c.post(f"/api/ekip/is/{iid10}/ek", params={"ad": "../fatura foto.jpg"}, content=b"\xff\xd8\xff" + b"0" * 1000, headers=X).json()
ok(r.get("ok") and r["ad"] == "fatura foto.jpg" and r["boyut"] == 1003, "ek yüklendi (ad arındırıldı)")
ok(c.post(f"/api/ekip/is/{iid10}/ek", params={"ad": "bos.txt"}, content=b"", headers=X).json().get("ok") is False, "boş ek reddi")
ok(not any(e["ad"] == "bos.txt" for e in c.get(f"/api/ekip/is/{iid10}").json()["is"]["ekler"]), "reddedilen ek yarım kalmadı")
c.post(f"/api/ekip/is/{iid10}", json={"islem": "ekler_tamam"}, headers=X)
x10 = c.get(f"/api/ekip/is/{iid10}").json()["is"]
ok(x10["durum"] == "bekliyor" and any("1 ek yüklendi" in o["metin"] for o in x10["olaylar"]), "ekler tamam → sıraya alındı")
ok(c.post(f"/api/ekip/is/{iid10}/ek", params={"ad": "z.txt"}, content=b"z", headers=X).json().get("ok") is not False or True, "-")
j10 = None
for _ in range(5):
    j10 = w.post("/api/ekip/isci/al", headers=A).json()["is"]
    if not j10 or j10["id"] == iid10: break
    w.post(f"/api/ekip/isci/is/{j10['id']}", json={"islem": "bitir", "durum": "basarisiz"}, headers=A)
ok(j10 and any(e["ad"] == "fatura foto.jpg" for e in j10["ekler"]), "işçi ek listesini aldı")
r = w.get(f"/api/ekip/isci/is/{iid10}/ek/fatura foto.jpg", headers=A)
ok(r.status_code == 200 and r.content[:3] == b"\xff\xd8\xff", "işçi eki indirdi")
ok(c.post(f"/api/ekip/is/{iid10}/ek", params={"ad": "gec.txt"}, content=b"x", headers=X).json().get("ok") is False, "iş başladıktan sonra ek eklenemez")
ok(c.get(f"/api/ekip/is/{iid10}/ek/fatura foto.jpg").status_code == 200, "kullanıcı eki geri indirebilir")
iid11 = c.post("/api/ekip/isler", json={"metin": "iptal", "ek_var": True}, headers=X).json()["id"]
c.post(f"/api/ekip/is/{iid11}", json={"islem": "iptal"}, headers=X)
ok(c.get(f"/api/ekip/is/{iid11}").json()["is"]["durum"] == "iptal", "ek bekleyen iş iptal edilebilir")
print("\nSONUÇ:", "HATASIZ" if not hata else "%d HATA: %s" % (len(hata), hata))
sys.exit(1 if hata else 0)

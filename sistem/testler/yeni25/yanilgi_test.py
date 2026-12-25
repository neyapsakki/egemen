"""Depo 2.6.13 — sohbetten öğrenme. Önce: arac/sunucu.sh basla"""
import os, sys, tempfile, httpx, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depo import yanilgi as Y
ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
for s, b in (("Yok öyle demedim, kışın diyorum", 1), ("yanlış anladın", 1), ("Uzatma dedim, yine uzun uzun yazmışsın", 1), ("hayır onu sormuyorum ben", 1), ("ne alakası var kardeşim", 1), ("yok sağ ol", 0), ("tamam güzel", 0), ("yine gelirim", 0), ("yarın sabah 8'de hatırlat", 0), ("ekmek nasıl yapılır", 0)):
    d("düzeltme mi: " + s, Y.duzeltme_mi(Y._duz(s)) == bool(b))
for s, b in (("Sen bundan ne anladın?", 1), ("ne yaptın bir söyle bakalım, nerede yanıldın", 1), ("hatanı söyle", 1), ("Ahmet ne anlatıyor", 0), ("yarın ne yapacağız", 0)): d("kendine mi: " + s, Y.kendine_mi(Y._duz(s)) == bool(b))
for s, b in (("Hataların neler?", 1), ("neler öğrendin", 1), ("bu dosyada hata ne", 0), ("neleri yanlış anladın", 1), ("yanlış yazdım pardon", 0)): d("defter sorusu: " + s, bool(Y._HATIRLA.search(Y._duz(s)) and "dosya" not in s) == bool(b))
c, k = Y.ayikla('Yaz sanmıştım.\nDERS: {"anladigim": "a", "dogrusu": "b"}'); d("program satırı ayrılır", c == "Yaz sanmıştım." and k["dogrusu"] == "b", (c, k))
c, k = Y.ayikla("Cevap.\n**DERS:** bozuk {"); d("bozuk satır da gösterilmez", c == "Cevap." and k is None, (c, k))
L = [{"soz": "ekmek niye kabarmıyor kışın", "dogrusu": "x", "iz": "", "ts": 1}, {"soz": "yarınki pozisyonları göster bana", "dogrusu": "opsiyonlar", "iz": "pozisyonları", "ts": 2}]
U = lambda m: [x["soz"][:6] for x in Y.uyan(m, l=L)]
d("aynı söz", U("Ekmek niye kabarmıyor kışın?") == ["ekmek "]); d("başka söyleyiş", U("kışın ekmekler neden kabarmıyor") == ["ekmek "], U("kışın ekmekler neden kabarmıyor")); d("yanlış anlaşılan yer başka işte", U("bütün pozisyonları sil") == ["yarınk"])
for m in ("ekmek kaç lira", "bana araba resmi çiz", "yarın hava nasıl", "kışın kayak nerede yapılır"): d("ilgisiz söze ders girmez: " + m, U(m) == [], U(m))
A = "http://127.0.0.1:5800"; c = httpx.Client(base_url=A, timeout=100); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j: c.post(y, json=j, headers={"X-Depo": "1"}).json(); J = lambda m, o="y1": P("/api/jarvis/sor", {"metin": m, "oturum": o})
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); from bilgin_ekip import ayar as EA, depo as DP
EA.yaz({"depo": {"internet": A, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(P("/api/ekip/kod", {})["kod"], {"mac": "aa:bb:cc:dd:ee:29", "ip": "192.168.1.9"}); dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır"})
def al(cv, tur="sohbet", durum="cevap", motor=None):
    x = dp.al(tur) if tur == "sohbet" else dp.al(); dp.bitir(x["id"], durum, cv, "", False, None, *( [motor] if motor else [])); return json.loads(x["metin"])["sistem"] if tur == "sohbet" else x["metin"]
D = lambda o="y1": c.get("/api/jarvis/durum?oturum=" + o).json(); son = lambda o="y1": json.dumps(D(o), ensure_ascii=False); L_ = lambda: dp.istek("GET", "/api/ekip/isci/yanilgi")["l"]
d("defter boşken söyler", "kayıtlı bir yanlış" in J("hataların neler", "y0")["cevap"])
J("Ekmek niye kabarmıyor kışın"); s = al("Ekmek 220 derecede pişer."); d("ilk soruda ders yok", "YANLIŞ" not in s); D()
J("Yok öyle demedim, mayayı soruyorum ben, soğukta maya niye çalışmıyor"); s = al('Pişirme sıcaklığı sandım, yanıldım. Kışın mayanın niye yavaşladığını soruyorsunuz. Hamur soğuk kalıyor.\nDERS: {"anladigim": "pişirme sıcaklığını sorduğunu", "dogrusu": "kabarmayı sorunca mayayı ve hamur sıcaklığını anlat", "neden": "kabarmayı pişme sandım", "iz": "niye kabarmıyor"}')
d("düzeltmede ne anladığı istenir", "Ne anlamıştın" in s and "220" in s, s[-900:]); m = son(); d("program satırı telefonda görünmez", "Hamur soğuk" in m and "DERS" not in m, m[:900])
l = L_(); d("deftere yazıldı, teyitsiz", len(l) == 1 and l[0]["durum"] == "yeni" and "maya" in l[0]["dogrusu"] and l[0]["iz"] == "niye kabarmıyor", l)
J("kışın ekmek neden kabarmıyor acaba", "y2"); s = al("Maya soğukta yavaşlar."); d("BAŞKA sohbette, başka sözle hatırlar", "Doğrusu: kabarmayı sorunca" in s, s[-600:]); D("y2")
J("bugün moralim iyi", "y3"); s = al("Sevindim."); d("ilgisiz sohbete girmez", "YANLIŞ ANLADIN" not in s); D("y3")
J("Yanlış anladın", "y3"); s = al("Moralinizin iyi olduğunu anladım. Ne demek istemiştiniz?"); D("y3"); d("ne istendiği belli değilse yazılmaz", len(L_()) == 1, L_())
d("teyit yazılır", dp.istek("POST", "/api/ekip/isci/yanilgi", {"no": 1, "sonuc": "ogrendi", "cevap": "maya"})["ok"] and L_()[0]["durum"] == "ogrendi"); j = J("neler öğrendin", "y4"); d("defterden söyler", "Teyit edilen: 1" in j["cevap"] and "teyit edildi" in j["cevap"], j)
J("Yok öyle demedim, mayayı soruyorum, sıcaklığı değil", "y2"); al("Tamam."); D("y2"); l = L_(); d("yeniden yanlış anlarsa teyit düşer", any(x["durum"] == "yeni" and "sıcaklığı değil" in x["dogrusu"] for x in l), l)
j = J("Bana haftalık un takibi için bir Excel dosyası hazırla", "y5"); x = dp.al(); d("iş açıldı", bool(x) and "un takibi" in x["metin"], (j, x))
if x and x["tur"] == "sohbet": dp.bitir(x["id"], "cevap", "[[IS]] Haftalık un takibi Excel", "", False, None); D("y5"); x = dp.al()
dp.bitir(x["id"], "danisma", "Telefonda çalışan bir sayfa yaptım.\n\n⚠ Kontrolden geçemedi: M2 Excel dosyası yok", "", False, None, {"niyet": {"istenen": "Telefonda un takibi sayfası istiyor"}}); D("y5")
j = J("Sen bundan ne anladın, ne yaptın, nerede yanıldın bir söyle bakalım", "y5"); s = al("Sayfa sandım, Excel istemişsiniz."); d("hatasını kaydından söyler", "Telefonda un takibi sayfası istiyor" in s and "Excel dosyası yok" in s and "Savunma yapma" in s, s[-1500:]); D("y5")
j = J("Yok öyle değil, ben Excel dosyası istedim, bilgisayarda açılan", "y5"); x = dp.al(); l = L_(); d("iş düzeltmesi de deftere girer", any(y["tur"] == "is" and "Excel dosyası istedim" in y["dogrusu"] and "sayfası" in y["anladigim"] for y in l), l); d("iş baştan açılır", x and "Sonradan söylediğim" in x["metin"], x)
q = dp.istek("POST", "/api/ekip/isci/yanilgi", {"ara": "haftalık un takibi excel dosyası hazırla"})["l"]; d("işten önce bilgisayar deftere bakabilir", len(q) == 1 and q[0]["tur"] == "is", q)
print("SONUÇ", ok, hata, "HATASIZ" if not hata else ""); os._exit(bool(hata))

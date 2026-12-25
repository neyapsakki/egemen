"""Ekip 2.9.35 — yöntem defteri ve teyit (sahte model)."""
import os, sys, tempfile, json, time
K = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = os.path.join(K, "BilginEkip"); os.makedirs(os.environ["BILGIN_EKIP_KOK"])
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import yontem as Y, yanilgi_teyit as T, motor, ham, niyet  # noqa: F401
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:600])
class C:
    def __init__(s, i): s.icerik = json.dumps(i, ensure_ascii=False) if not isinstance(i, str) else i
class M:
    def __init__(s, *l): s.l, s.g = list(l), []
    def sohbet(s, m, **k): s.g.append(m[0]["content"] + "\n" + m[-1]["content"]); return C(s.l.pop(0) if s.l else {})
G = {"ad": "Gerçeğini uzaktan göster", "belirti": "Küçük cihazın gücü istenen programa yetmiyor", "ilke": "Cihazda taklidini yazmak yerine gerçeğini güçlü makinede çalıştır, cihaza yalnız görüntüsünü ve dokunuşunu taşı.", "nerede": "telefonda ağır program istenen işler", "degil": "internetsiz çalışması istenen işler", "kanit": "Cihazdan dokununca gerçek programın sonucu değişir"}
d("iyi kart geçer", Y.temiz(G)); d("dosya adı giren kart geçmez (ezber)", not Y.temiz(dict(G, ilke=G["ilke"] + " baslat.cmd yaz"))); d("adres giren geçmez", not Y.temiz(dict(G, kanit="http://a.b aç ve gör"))); d("boş alan geçmez", not Y.temiz(dict(G, degil="")))
n = Y.ekle(G, "Telefona gerçek Linux masaüstü kur"); d("yazıldı", n == 1 and "Gerçeğini" in open(os.path.join(os.environ["BILGIN_EKIP_KOK"], "YONTEMLERIM.md"), encoding="utf-8").read()); d("aynı şey iki kez yazılmaz", Y.ekle(dict(G, ad="Başka ad verdim"), "x") is None)
d("teyitsiz kart başka işe girmez", Y.adaylar("bana film yap") == []); d("teyitsiz kart kendi işinde denenir", len(Y.adaylar("telefona gerçek linux masaüstü kur bakalım")) == 1)
Y.sonuc([1], True, bastan=False); d("yarım işin düzeltmesi teyit sayılmaz", Y.liste()[0]["durum"] == "yeni"); Y.sonuc([1], True); d("baştan yapıp geçince teyitli", Y.liste()[0]["durum"] == "ogrendi")
d("teyitli kart BAŞKA işte aday", len(Y.adaylar("telefonda ağır bir oyun oynat")) == 1)
m = M({"secilen": [{"no": 1, "neden": "telefonun gücü bu oyuna yetmiyor", "uygula": "oyunu bilgisayarda çalıştır"}]}); s = Y.sec("telefonda ağır bir oyun oynat", m); d("seçer ve nedenini yazar", len(s) == 1 and "yetmiyor" in Y.istem(s) and "KULLANILMAZ: internetsiz" in m.g[0], s)
d("nedensiz seçim sayılmaz", Y.sec("x y", M({"secilen": [{"no": 1, "neden": "uygun"}]})) == []); d("olmayan kart seçilemez", Y.sec("x y", M({"secilen": [{"no": 9, "neden": "bu işte çok gerekli bence"}]})) == []); d("uymazsa hiçbir şey eklenmez", Y.istem(Y.sec("x y", M({"secilen": []}))) == ""); d("bozuk cevap işi bozmaz", Y.sec("x y", M("bozuk")) == [])
for _ in range(6): Y.sonuc([1], False)
d("yaramayan kaldırılır", Y.liste()[0]["durum"] == "kalkti" and Y.adaylar("telefonda ağır bir oyun oynat") == [])
B = {"ad": "Önce küçüğünü dene", "belirti": "Uzun süren üretim sonunda bozuk çıkıyor", "ilke": "Bütününü üretmeden önce en zor yerinden kısa bir parça üretip ölç, geçmeden devam etme.", "nerede": "saatler süren üretim işleri", "degil": "zaten kısa süren işler", "kanit": "Kısa parça ölçümden geçince bütünü de geçer"}
r = Y.cikar({"metin": "uzun film yap"}, M(B), {"gecti": False, "eksikler": ["a"]}, {"gecti": True, "kanit": ["b"]}); d("kalıp geçen işten yöntem çıkar", r == B["ad"], r); d("ilk seferde geçen işten çıkmaz", Y.cikar({"metin": "z"}, M(B), {"gecti": True}, {"gecti": True}) is None); d("hâlâ kalan işten çıkmaz", Y.cikar({"metin": "z"}, M(B), {"gecti": False}, {"gecti": False}) is None)
os.makedirs(os.path.join(K, "EgemenAI-kaynak", "ham-soz")); json.dump([dict(G, ad="Dışarıdan öğretilen kart", ilke="Uzaktaki gücü kullan ve yalnız sonucunu cihaza taşı, taklit yazma sakın.", soz="linux kur")], open(os.path.join(K, "EgemenAI-kaynak", "ham-soz", "yontemler.json"), "w")); l = Y.liste(); d("öğretilen kart deftere girer, teyitsiz", l[-1]["ad"].startswith("Dışarıdan") and l[-1]["durum"] == "yeni" and len(Y.liste()) == len(l))
# teyit
Q = {"no": 5, "soz": "ekmek niye kabarmıyor kışın", "dogrusu": "mayayı anlat", "anladigim": "pişirme sıcaklığı", "durum": "yeni", "ts": 1, "tur": "sohbet"}
class Dp:
    def __init__(s, k, cv): s.k, s.cv, s.son, s.soru, s.ot = k, list(cv), None, [], []
    def istek(s, y, u, g=None, sure=0):
        if y == "GET" and "yanilgi" in u: return {"l": [s.k] if s.son is None else []}
        if "yanilgi" in u:
            if g.get("ara"): return {"l": [s.k]}
            s.son = g; return {"ok": True}
        if y == "POST": s.soru.append(g["metin"]); s.ot.append(g["oturum"]); return {}
        return {"mesajlar": [{"rol": "jarvis", "beyin": "pc", "metin": s.cv.pop(0)}]}
    def notlarda_ara(s, w): return []
def kos(k, cv, *ml):
    T._S.update(i=None, bak=0); i = type("I", (), {})(); i.depo, i.model, i.model_ac = Dp(k, cv), M(*ml), lambda: True
    for _ in range(12):
        T._S["bak"] = 0
        if i.depo.son: break
        T.adim(i)
    return i
E_, H_ = [{"uyuyor": True}, {"yanlis": False}], [{"uyuyor": True}, {"yanlis": True}]
i = kos(Q, ["maya soğukta yavaşlar", "maya soğuk sevmez"], *E_, {"soz": "soğukta hamur neden şişmiyor"}, *E_); d("iki söz de doğru: öğrendi", i.depo.son["sonuc"] == "ogrendi" and i.depo.soru == [Q["soz"], "soğukta hamur neden şişmiyor"], (i.depo.son, i.depo.soru)); d("her soru temiz sohbette", len(set(i.depo.ot)) == 2 and all(o.startswith("deneme-77") for o in i.depo.ot), i.depo.ot)
d("yalnız aynı söz doğru: ezberledi", kos(Q, ["maya soğukta", "220 derece pişir"], *E_, {"soz": "soğukta hamur neden şişmiyor"}, *H_).depo.son["sonuc"] == "ezberledi"); d("aynı yanlış: öğrenemedi", kos(Q, ["220 derece pişir"], *H_).depo.son["sonuc"] == "ogrenemedi"); d("iki bakış anlaşmazsa öğrendi denmez", kos(Q, ["bir şeyler yazdım"], {"uyuyor": False}, {"yanlis": False}).depo.son["sonuc"] == "ogrenemedi")
i = kos(dict(Q, tur="is", soz="un takibi için bir dosya hazırla"), [], {"istenen": "Excel dosyası"}, *E_, {"soz": "unu yazacağım bir tablo yap"}, {"istenen": "Excel tablosu"}, *E_); d("iş düzeltmesinde iş yapılmaz, ne anladığı sorulur", i.depo.son and i.depo.son["sonuc"] == "ogrendi" and i.depo.soru == [], i.depo.son); d("işten önce eski yanlışına bakar", "DAHA ÖNCE YANLIŞ" in i.model.g[0], i.model.g[0][-400:])
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))

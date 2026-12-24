"""2.5.9: kısa araştırma sabit sırayla (iş 111). Sahte model + sahte sayfalar."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_EKIP_KOK", tempfile.mkdtemp())
from bilgin_ekip import arastir as A, araclar, arama
from bilgin_ekip.araclar import Baglam
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:900])
for m, b in (("Ekmek fırınında enerji tasarrufu için neler yapılabilir, internetten araştır, kaynaklarıyla kısa bir özet yaz.", 1), ("ekşi maya nasıl yapılır araştır", 1), ("güneş paneli ömrünü internetten bul", 1),
             ("un fiyatlarını araştır", 0), ("bugünün haberlerini araştır", 0), ("ekşi mayayı araştır, Word dosyası hazırla", 0), ("ayrıntılı araştır: ekşi maya", 0), ("bana hesap makinesi uygulaması yap", 0), ("https://a.com sayfasını araştır", 0), ("ekşi maya hakkında rapor araştır", 0), ("Merhaba", 0)): d("uygun: " + m[:50], A.uygun({"metin": m}) == bool(b))
d("ekli işe karışmaz", not A.uygun({"metin": "bunu internetten araştır lütfen", "ek_yollari": ["a"]}))
SAYFA = {"https://tr.wikipedia.org/wiki/F%C4%B1r%C4%B1n": ("Fırın", "Menü\nAra\nFırın, ekmek ve benzeri yiyeceklerin pişirildiği kapalı ısıtma düzenidir ve enerji tüketimi yüksektir.\nBaca gazı ısı geri kazanımı ile fırında enerji tasarrufu yüzde 15 ile 25 arasında olabilir, yakıt gideri düşer.\nFutbol takımının 1987 yılında kazandığı kupa kulübün müzesinde uzun yıllar boyunca sergilenmiştir.\n" + "Kaynakça\n" + "x " * 50),
         "https://tr.wikipedia.org/wiki/Yal%C4%B1t%C4%B1m": ("Yalıtım", "Yalıtım, ısı kaybını azaltarak enerji tasarrufu sağlar; fırın kapağı ve gövdesi yalıtılırsa kayıp azalır ve ortam serin kalır.\nKapı contası yıpranan fırınlarda ısı kaçağı oluşur, conta değişince enerji tüketimi yeniden düşer ve pişirme eşit olur."),
         "https://ornek.org/bakim": ("Bakım", "Brülör bakımı düzenli yapılan fırınlarda yakıt daha verimli yanar, enerji tasarrufu artar ve baca gazı temizlenir; bakım yılda iki kez önerilir.\nDüzenli bakım fırının ömrünü uzatır ve arızadan doğan üretim kaybını önler, fırın enerji tüketimi de düşer.")}
DOAJ = []; arama.doaj = lambda q, n: DOAJ
arama.ara = lambda q, n=8: ([(v[0], k, v[1][:80], "Vikipedi") for k, v in SAYFA.items()] + [("2014 NBA Playoffları", "https://x/nba", "Miami Heat 99", "Vikipedi")], [])
oku = []; araclar._sayfa_ac = lambda u: oku.append(u) or (SAYFA[u][0], SAYFA[u][1], [], u)
class C:
    def __init__(s, i): s.icerik, s.bitis = i, "stop"
class Model:
    def __init__(s, *yaz, olmayan=()): s.yaz, s.olmayan, s.cagri = list(yaz), list(olmayan), []
    def sohbet(s, m, **k):
        s.cagri.append((m, k)); y = m[0]["content"]
        if "arama motoruna" in y: return C('{"tr":["fırın","ısı yalıtımı"],"en":["industrial oven"],"makale":["bakery energy"]}')
        if "sayfaları seç" in y: return C('{"sec":[1,2,3]}')
        if "İngilizce sözleri Türkçesiyle" in y: return C(m[1]["content"].replace("masonry", "taş").replace("Specific", "Belirli"))
        if "karşılaştır" in y: return C(json.dumps({"olmayan": s.olmayan}))
        return C(s.yaz.pop(0) if len(s.yaz) > 1 else s.yaz[0])
def kos(model, m="Ekmek fırınında enerji tasarrufu için neler yapılabilir, internetten araştır."):
    b = Baglam("1", tempfile.mkdtemp()); return A.calistir({"id": 1, "metin": m}, b, model), b
iyi = "Isı kaybını azaltmak ve atık ısıyı kullanmak en etkili yoldur.\n\n- **Isı geri kazanımı:** Baca gazından tasarruf yüzde 15-25 olabilir [1].\n- **Yalıtım:** Kapak ve gövde yalıtılırsa kayıp azalır [2].\n- **Bakım:** Brülör yılda iki kez bakılırsa yakıt verimli yanar [3]."
m = Model(iyi); r, b = kos(m); d("özet + kaynak listesi", r["durum"] == "cevap" and "[Fırın](https://tr.wikipedia.org" in r["sonuc"] and r["sonuc"].count("](http") == 3 and "**Kaynaklar**" in r["sonuc"], r); d("en çok 4 model çağrısı", len(m.cagri) == 4, len(m.cagri)); d("kayıt yazıldı", (b.calisma / "kayit.json").is_file()); print(r["sonuc"], "|", r["dogrulama"])
g = next(x[0][1]["content"] for x in m.cagri if "KAYNAKLAR (yalnız" in x[0][1]["content"]); d("modele ilgisiz satır ve kaynakça gitmez", "1987" not in g and "x x x" not in g and "geri kazanımı" in g, g)
uyd = iyi + "\n- **Uydurma:** Tasarruf yüzde 90'a çıkar [2].\n- **Yok:** LED kullanın [9]."; m = Model(uyd, iyi); r, _ = kos(m); d("uydurma sayı ve kaynak düzeltilir", "90" not in r["sonuc"] and "[9]" not in r["sonuc"] and len(m.cagri) == 5, r)
r, _ = kos(Model(uyd, uyd)); d("düzelmezse satır çıkarılır", "90" not in r["sonuc"] and "LED" not in r["sonuc"] and "Yalıtım" in r["sonuc"] and "2 madde çıkarıldı" in r["dogrulama"], r)
r, _ = kos(Model(iyi, olmayan=[2])); d("ikinci göz maddeyi çıkarır, kaynaklar yeniden numaralanır", "**Yalıtım" not in r["sonuc"] and "2. [Bakım]" in r["sonuc"] and "bakılırsa yakıt verimli yanar [2]" in r["sonuc"], r)
r, _ = kos(Model(iyi, olmayan=[1, 2, 3])); d("hepsi dayanaksızsa ajana", r is None, r); r, _ = kos(Model("kaynaksız yazı")); d("kaynak numarası yoksa ajana", r is None)
DOAJ[:] = [("Energy saving in bakery ovens", "https://doi.org/10.1/x", "Specific masonry oven insulation reduced the energy use of bakeries; waste heat recovery from flue gas heated the proofing water. " * 3, "Energies, 2024")]
_sec = Model.sohbet; Model.sohbet = lambda s, m, **k: C('{"sec":[1,2,3,4]}') if "sayfaları seç" in m[0]["content"] else _sec(s, m, **k)
kar = iyi + "\n- **Taş fırın:** Specific masonry fırında yalıtım enerjiyi azaltır [1].\n**Not:** İnternetten güncel araştırma yapılamamaktadır; özet yalnız sağlanan kaynaklara dayanır."; m = Model(kar); r, b = kos(m); kj = json.load(open(b.calisma / "kayit.json", encoding="utf-8")); d("dergi özeti kaynak olur, sayfası açılmaz", any(x["motor"].startswith("makale") for x in kj["kaynaklar"]) and "https://doi.org/10.1/x" not in oku, kj["kaynaklar"]); d("«internete erişemedim» notu atılır, İngilizce söz Türkçeleşir", "yapılamamakta" not in r["sonuc"] and "masonry" not in r["sonuc"].split("**Kaynaklar")[0] and "Belirli taş fırında" in r["sonuc"], r)
kk = [{"yazi": "masonry oven specific thermal mineral wool recovery heating"}, {"yazi": "mineral yün ısı yalıtımında çok kullanılır, fırın çevresine sarılır ğüş"}]; d("yabancı söz bulma", A.yabanci_sozler("Masonry fırında Specific mineral yün, LED ve termal", kk) == ["Masonry", "Specific"], A.yabanci_sozler("Masonry fırında Specific mineral yün, LED ve termal", kk)); DOAJ.clear(); Model.sohbet = _sec
arama.ara = lambda q, n=8: ([], ["DuckDuckGo: insan sınaması"]); r, _ = kos(Model(iyi)); d("arama yoksa dürüst cevap", r["durum"] == "basarisiz" and "kaynaksız bilgi yazmadım" in r["sonuc"], r)
d("sayı karşılaştırma", A.sayilar("1.250 kWh, %15,5 [3]\n2. madde") == {"1250", "155"}, A.sayilar("1.250 kWh, %15,5 [3]\n2. madde"))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))

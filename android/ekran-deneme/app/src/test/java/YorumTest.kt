import com.bilgin.soz.*
import com.bilgin.soz.Zincir.Adim
import org.junit.Assert.*
import org.junit.Test

/** 1.0.39: dağınık alışveriş sözü, beynin çıkardığı sözün denetimi, öne gelen sayfa. */
class YorumTest {
    private fun adr(m: String) = (Uygulamada.coz(m) { false }?.singleOrNull() as? Adim.Adres)?.uri?.let { java.net.URLDecoder.decode(it, "UTF-8") }
    @Test fun ayri_yazilan_magaza() {
        assertEquals("https://www.hepsiburada.com/ara?q=tablet&siralama=artanfiyat", adr("Hepsi burada da en ucuz tablet ara")); assertEquals("https://www.trendyol.com/sr?q=powerbank", adr("Trend yolda powerbank ara")); assertEquals("https://www.hepsiburada.com/ara?q=kablo", adr("hepsi buradan kablo bul"))
        assertEquals("Çocukların hepsi burada", Gundelik.magazalar("Çocukların hepsi burada")); assertEquals("Onların hepsi burada mı", Gundelik.magazalar("Onların hepsi burada mı")); assertEquals("Trendyol'dan kazak bak", Gundelik.magazalar("trend yoldan kazak bak")) }
    @Test fun bastan_alinan() {
        assertEquals("https://www.hepsiburada.com/ara?q=su ısıtıcı&siralama=artanfiyat", adr("Hepsi burada da şey bak iyisi mi sen bana, hepsi burada da en ucuz su ısıtıcı ara")); assertEquals("https://www.trendyol.com/sr?q=mont", adr("Trendyol'da şey ara dur, Trendyol'da mont ara"))
        assertNull(Uygulamada.bastan("Trendyol'da mont ara, Trendyol'da kazak ara")); assertNull(Uygulamada.bastan("Trendyol'da mont ara")) }
    @Test fun cok_satan() {
        for (x in listOf("Trend yolda bugün popüler olan ürünleri göster bakalım", "Trendyol'da çok satanları göster", "Trendyol'u aç, en çok satan ürünlere bak", "Trendyol'da popüler ürünler neler bul")) assertEquals(x, "https://www.trendyol.com/cok-satanlar", adr(x))
        assertEquals("https://www.hepsiburada.com/ara?q=kulaklık&siralama=coksatan", adr("Hepsiburada'da en çok satan kulaklık ara")); assertEquals("https://www.trendyol.com/sr?q=trençkot", adr("Trendyol'da trençkot ara")) }
    @Test fun beynin_cevabi() {
        assertEquals("n11'de en ucuz matkap ara", Yorum.coz("«n11'de en ucuz matkap ara.»\n")); assertNull(Yorum.coz("SOHBET")); assertNull(Yorum.coz("yarın 09:00 fatura hatırlat\ncuma 10:00 kira hatırlat"))
        for (x in listOf("orhan ustayı bi arasana", "süt bitmiş ekmek de yok kalmamış", "onu bi unutturma bana", "ankarada yarın hava nasıl")) assertTrue(x, Yorum.istek(x)); for (x in listOf("Gökyüzü neden mavi?", "Bugün çok yoruldum ya", "Teşekkür ederim", "Canım sıkılıyor")) assertFalse(x, Yorum.istek(x)) }
    @Test fun uydurma_kabul_edilmez() {
        fun u(s: String, k: String) = Yorum.uydurma(s, k)
        assertEquals(emptyList<String>(), u("hepsi burada da şey ara en iyisi sen bana en ucuz su ısıtıcısını ara", "Hepsiburada'da en ucuz su ısıtıcı ara")); assertEquals(emptyList<String>(), u("ya yarın sabah sekiz gibi sütçü gelecek unutturma", "yarın 08:00 sütçü gelecek hatırlat")); assertEquals(emptyList<String>(), u("benzine altı yüz elli lira verdim yaz bi kenara", "benzin 650 lira masraf yaz")); assertEquals(emptyList<String>(), u("akşam yedi buçukta fırını kapat hatırlat", "bugün 19:30 fırını kapat hatırlat")); assertEquals(emptyList<String>(), u("orhan ustayı bi arasana", "Orhan usta ara"))
        assertEquals(listOf("samsung"), u("en ucuz telefon ara", "en ucuz Samsung telefon ara")); assertEquals(listOf("15:00"), u("yarın sütçüyü hatırlat", "yarın 15:00 sütçü hatırlat")); assertEquals(listOf("750"), u("benzine altı yüz elli lira verdim", "benzin 750 lira masraf yaz")); assertEquals(listOf("selim"), u("ustayı ara", "Selim usta ara")) }
    @Test fun supheli() {
        fun s(m: String) = Uygulamada.coz(m) { false }?.let { Yorum.supheli(it) }
        assertEquals(false, s("Trendyol'da en ucuz powerbank ara")); assertEquals(true, s("En ucuz şey işte telefon kılıfı falan ara")); assertEquals(false, s("Trendyol'da çok satanları göster")) }
    private fun d(y: String, sol: Int = 100, ust: Int = 1000, en: Int = 800, boy: Int = 120, k: String = "") = Ortu.D(y, k, sol, ust, sol + en, ust + boy)
    @Test fun ondeki_sayfa() {
        assertEquals(2, Ortu.bul(listOf(d("Bildirimleri Aç"), d("Kabul et"), d("Daha sonra")), 1080, 2400)); assertEquals(1, Ortu.bul(listOf(d("Bildirimlere izin ver", ust = 1900), d("", 960, 120, 90, 90)), 1080, 2400)); assertEquals(1, Ortu.bul(listOf(d("Sepete ekle"), d("", 40, 700, 80, 80, "a.b:id/btnClose")), 1080, 2400))
        assertEquals(-1, Ortu.bul(listOf(d("Bildirimlere izin ver"), d("Kabul et")), 1080, 2400)); assertEquals(-1, Ortu.bul((1..8).map { d("Ürün $it") } + d("", 960, 120, 90, 90), 1080, 2400)); assertEquals(-1, Ortu.bul(listOf(d("Kapatılan siparişler"), d("Geçmiş")), 1080, 2400))
        assertEquals(-1, Ortu.bul(listOf(d("Kuponu kap"), d("Koşullar")), 1080, 2400)) }
    @Test fun ekrana_bakar() { val sayfa = "Trendyol\n" + (1..12).joinToString("\n") { "Örnek marka kablosuz powerbank $it" }
        assertEquals(Goz.Durum.GELDI, Goz.bak(sayfa, "powerbank")); assertEquals(Goz.Durum.GELDI, Goz.bak(sayfa, "")); assertEquals(Goz.Durum.BASKA, Goz.bak("Welcome to Chrome\nSign in to browse easier across devices", "powerbank")); assertEquals(Goz.Durum.BASKA, Goz.bak("Welcome to Chrome\nSign in to browse easier", "")); assertEquals(Goz.Durum.BOS, Goz.bak("", "powerbank"))
        assertEquals("Açtım ama istediğiniz sayfa gelmedi. Ekranda «Welcome to Chrome» yazıyor.", Goz.soz("x", Goz.Durum.BASKA, "Welcome to Chrome\nSign in")); assertEquals("powerbank", Goz.aranan(Uygulamada.coz("Trendyol'da powerbank ara") { false }!!.single() as Adim.Adres)) }
    @Test fun beynin_kaliplari() {
        val m = (Yorum.dogrudan("Selim kişisine yarın gelemiyorum yaz")!!.single() as Adim.Yap).i as Is.Mesaj; assertEquals("Selim", m.kime); assertEquals("Yarın gelemiyorum", m.metin); assertEquals(Adim.TabloSatir("masraf", "benzin 650 lira"), Yorum.dogrudan("benzine 650 lira masraf yaz")!!.single()); assertEquals(Adim.TabloSatir("masraf", "elektrik faturası 980 lira"), Yorum.dogrudan("elektrik faturası 980 lira masraf yaz")!!.single()); assertEquals(Adim.TabloSatir("masraf", "marangoz 3500 lira"), Yorum.dogrudan("marangoza 3500 lira masraf yaz")!!.single()); assertNull(Yorum.dogrudan("Orhan ara"))
        assertEquals(emptyList<String>(), Yorum.uydurma("pazartesi sabah ondan önce bankaya uğramam lazım", "pazartesi 09:00 bankaya uğra hatırlat")); assertEquals(listOf("15:00"), Yorum.uydurma("pazartesi sabah bankaya uğramam lazım", "pazartesi 15:00 bankaya uğra hatırlat")) }
}

import com.bilgin.egemen.ekran.Bilgi
import com.bilgin.soz.Ozetle
import com.bilgin.soz.Uygulamada
import com.bilgin.soz.Zincir.Adim
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class) @org.robolectric.annotation.Config(sdk = [35])
class ArastirTest {
    private fun c(m: String) = Uygulamada.coz(m) { it.lowercase().let { a -> "gemini" in a || "claude" in a || "chatgpt" in a } }
    @Test fun arastir_sozleri() {
        for ((m, ne) in listOf("Lifepo4 batarya kaç yıl dayanır araştır" to "Lifepo4 batarya kaç yıl dayanır", "Şunu araştır: asenkron motor devri nasıl ayarlanır" to "asenkron motor devri nasıl ayarlanır", "Bana en iyi ekmek mayası hangisi araştırır mısın?" to "en iyi ekmek mayası hangisi", "İnternette güneş paneli temizliği hakkında araştırma yap" to "güneş paneli temizliği", "Google'da hibrit inverter nedir araştır bakalım" to "hibrit inverter nedir"))
            assertEquals(m, listOf(Adim.Arastir(ne)), c(m))
        for (m in listOf("Bunu araştır", "Yarın sekizde araştırmayı hatırlat", "Araştır")) assertTrue(m, c(m)?.any { it is Adim.Arastir } != true)
    }
    @Test fun gemini_modeli() {
        val s = "Uzaya nasıl gidilir"; val y = Adim.Yaz(s, true)
        for (m in listOf("Gemini'yi aç, yüksek modelde şunu sor: uzaya nasıl gidilir", "Gemini'yi aç yüksek modeli seç uzaya nasıl gidilir diye sor", "Gemini'ye en iyi modelde uzaya nasıl gidilir diye sor")) assertEquals(m, listOf(Adim.Ac("Gemini"), Adim.Model("yuksek"), y), c(m))
        assertEquals(listOf(Adim.Ac("Gemini"), Adim.Model("hizli"), y), c("Gemini'yi aç, hızlı modelde şunu sor: uzaya nasıl gidilir")); assertEquals(listOf(Adim.Ac("Claude"), Adim.Model("opus")), c("Claude'u aç opus modelini seç"))
        assertEquals(listOf(Adim.Ac("Gemini"), y), c("Gemini'yi aç, şunu sor: uzaya nasıl gidilir")); assertTrue(c("Gemini'ye hangi model daha iyi diye sor")!!.none { it is Adim.Model })
    }
    @Test fun model_dugmesi() {
        val ekran = listOf("Menüyü aç", "2.5 Flash", "Yeni sohbet", "Profil", "Dosya ekle", "Gönder"); assertEquals(1, Uygulamada.modelSec(ekran, "yuksek", false)); assertEquals(-2, Uygulamada.modelSec(ekran, "hizli", false))
        val menu = listOf("2.5 Flash · Günlük işler için hızlı", "2.5 Pro · Zor sorular için", "Pro'ya yükselt", "Kapat"); assertEquals(1, Uygulamada.modelSec(menu, "yuksek", true)); assertEquals(0, Uygulamada.modelSec(menu, "hizli", true)); assertEquals(-1, Uygulamada.modelSec(listOf("Menü", "Gönder"), "yuksek", false))
        assertEquals(0, Uygulamada.modelSec(listOf("Opus 5 · En güçlü", "Sonnet 5", "Haiku 5"), "yuksek", true))
    }
    @Test fun sayfadan_cumle() {
        val h = "<html><head><style>p{}</style><script>var a='<p>LiFePO4 batarya ömrü 99 yıl derler bilmeyenler hep.</p>'</script></head><body><nav><li>Anasayfa ve ürünler ve batarya kategorisi burada listelenir</li></nav><p>LiFePO4 batarya &ouml;mr&uuml; genellikle 10 ila 15 yıl arasındadır.[1] Bu pillerin içinde kobalt bulunmaz ve güvenlidirler.</p><p>Çerez politikamızı kabul edin, batarya ömrü hakkında 5 bilgi alın.</p><p>Kargo iki gün içinde elinize ulaşır, iade kolaydır ve ücretsizdir.</p></body></html>"
        assertEquals(listOf("LiFePO4 batarya ömrü genellikle 10 ila 15 yıl arasındadır."), Ozetle.sec(Ozetle.parcalar(h), "lifepo4 batarya ömrü kaç yıl")); assertTrue(Ozetle.sec(Ozetle.parcalar(h), "asenkron motor devri").isEmpty())
    }
    @Test fun google_sayfasindan() { fun d(y: String, vararg c: com.bilgin.soz.Fiyat.Dal): com.bilgin.soz.Fiyat.Dal { return com.bilgin.soz.Fiyat.Dal(y, 0, c.toList()) }; val uzun = List(12) { d("Başka bir sonuç satırı $it konuyla ilgisiz bir yazı daha buraya gelir ve uzar gider.") }.toTypedArray()
        val k = d("", d("", d("AI Bakışı")), d("", d("Asenkron motorun devri pratikte en yaygın ve verimli şekilde "), d("frekans konvertörü (hız sürücüsü) ile"), d(" ayarlanır.")), d("", *uzun), d("", d("Lityum Akü Ömrü Kaç Yıl?"), d("23 Oca 2026 — Örneğin, bir LiFePO4 akü günde bir döngüde kullanılsa bile, "), d("8-13 yıl arasında"), d(" hizmet vermeye devam edecektir. Bu uzun ömür, yüksek başlangıç ...")))
        assertEquals(listOf("Asenkron motorun devri pratikte en yaygın ve verimli şekilde frekans konvertörü (hız sürücüsü) ile ayarlanır."), Ozetle.sec(Ozetle.bloklar(k), "Asenkron motor devri nasıl ayarlanır", 4, true)); val a = Ozetle.sec(Ozetle.bloklar(k), "Lifepo4 batarya ömrü kaç yıl", 4, true); assertTrue("$a", a.any { it.startsWith("Örneğin, bir LiFePO4 akü") }) }
    /** 27.12 sanal telefonda gerçek Google sayfasından gelen bloklar: etiketler, adresler ve videolar cevaba karışmasın. */
    @Test fun google_etiketleri() { val b = listOf("AI Bakışı LiFePO4 bataryalar [Vurgu başlangıcı] normal kullanımda genellikle 10–15 yıl dayanır; ideal koşullarda bu süre 15–20 yıla yaklaşabilir [Vurgu sonu] .", "Web sonuçları Oskay Enerji https://satis.oskayenerji.com Lityum Batarya Kaç Yıl Dayanır? (Gerçek Kullanım Ömrü ve İpuçları) Bu sonuç hakkında 20 Ara 2025 — Örneğin LiFePO4 bataryalar çoğu zaman 4000–6000 çevrim ömrü sunar.")
        assertEquals(listOf("LiFePO4 bataryalar normal kullanımda genellikle 10–15 yıl dayanır; ideal koşullarda bu süre 15–20 yıla yaklaşabilir.", "Örneğin LiFePO4 bataryalar çoğu zaman 4000–6000 çevrim ömrü sunar."), Ozetle.sec(b, "Lifepo4 batarya ömrü kaç yıl", 4, true))
        val m = listOf("Asenkron Motorlarda Devir Ayarı YouTube Elektrik Kütüphanesi 12 Nis 2021 Asenkron Motorlarda Devir Ayarı, yükleyen: Elektrik Kütüphanesi, platform: YouTube.", "9:11 Bu sonuç hakkında Monofaze asenkron motorun devir yönünü değiştirmek için 4 kablolu bağlantı gerekir.", "DonanımHaber Forum https://forum.donanimhaber.com Bir Fazlı Asenkron Motor'da Devir Ayarı Bu sonuç hakkında 3 Haz 2008 — bir fazlı asenkron motorlar gibi frekans ve kutup sayısı değiştirilerek devir ayarı yaptırılır ...")
        val a = Ozetle.sec(m, "Asenkron motor devri nasıl ayarlanır", 4, true); assertTrue("$a", a.none { "YouTube" in it || "9:11" in it || "http" in it } && a.any { "kutup sayısı değiştirilerek" in it }) }
    /** 27.12: on gerçek araştırmada araya karışan boş cümleler. */
    @Test fun bos_cumleler_ayiklanir() { val b = listOf("Step ve servo motorlar görünüşte benzer olsa da çalışma prensipleri farklıdır.", "Servo ve step motorlar arasındaki farklar, çalışma prensipleri ve kullanım alanları örneklerle açıklanıyor.", "Detaylı karşılaştırma için servo ve step motor farkı rehberine göz atabilirsiniz.", "Step motor adım adım döner, servo motor ise geri beslemeyle konumunu sürekli düzeltir.", "step motor ile servo motor arasında en büyük fark burada...", "SERVO MOTOR İLE STEP MOTOR FARKI NEDİR HEMEN BAKIN.")
        val a = Ozetle.sec(b, "Step motor ile servo motor farkı nedir", 4, true); assertEquals("$a", 2, a.size); assertTrue(a[0].startsWith("Step ve servo") && a[1].startsWith("Step motor adım")); val k = Ozetle.sec(listOf("Soğukta lityum iyon pilin içindeki kimyasal tepkimeler ve iyonların hareketi..."), "Lityum pil soğukta neden çabuk biter", 4, true); assertEquals("yarım da olsa tek sonuçsa gösterilir $k", 1, k.size) }
    @Test fun haber_yayini() {
        val rss = "<?xml version=\"1.0\"?><rss><channel><title>AA</title><item><title>Köprü açıldı, trafik rahatladı bugün</title><link>https://a.com/1</link><description><![CDATA[<img src=\"x\"/>Yeni köprü bu sabah trafiğe açıldı.]]></description><pubDate>Sun, 27 Dec 2026 03:10:37 +0300</pubDate></item></channel></rss>"
        val atom = "<?xml version=\"1.0\"?><feed xmlns=\"http://www.w3.org/2005/Atom\"><title>NTV</title><entry><title type=\"text\">Hava soğuyor, kar geliyor </title><summary>Kar yağışı salı günü başlıyor.</summary><published>2026-12-27T05:08:29+03:00</published><link rel=\"alternate\" href=\"https://n.com/2\"/></entry></feed>"
        val a = Bilgi.yayinCoz(rss.byteInputStream(), "AA"); val n = Bilgi.yayinCoz(atom.byteInputStream(), "NTV"); assertEquals("Yeni köprü bu sabah trafiğe açıldı.", a[0].ozet); assertEquals("https://n.com/2", n[0].adres); assertEquals("Hava soğuyor, kar geliyor", n[0].baslik); assertTrue(a[0].an > 0 && n[0].an > a[0].an); assertEquals(2, Bilgi.sirala(listOf(a, n, a)).size)
    }
}

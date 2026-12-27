import com.bilgin.soz.Fiyat
import com.bilgin.soz.Fiyat.Dal
import org.junit.Assert.*
import org.junit.Test

class FiyatTest {
    private fun kart(ust: Int, vararg y: String) = Dal("", ust, y.mapIndexed { i, s -> Dal(s, ust + i * 10) })
    @Test fun kartlardan_ad_ve_fiyat() {
        val s = Dal("", 0, listOf(Dal("Powerbank için 12.450 sonuç", 0), kart(100, "Sponsorlu", "Anker 10000 mAh Taşınabilir Powerbank Siyah", "4,5 (1.203 Değerlendirme)", "899,90 TL", "649,50 TL", "Kargo Bedava"), kart(300, "Baseus 20000 mAh Hızlı Şarj Powerbank", "Sepette 1.249 TL"), kart(500, "Powerbank Kılıfı Silikon", "₺99,99"), kart(700, "Telefon Tutucu Araç İçi", "49 TL", "300 TL üzeri kargo bedava")))
        val l = Fiyat.oku(s); assertEquals(listOf(64950L, 124900L, 9999L, 4900L), l.map { it.kurus }); assertEquals("Anker 10000 mAh Taşınabilir Powerbank Siyah", l[0].ad)
        val u = Fiyat.uygun(l, "20000 mah powerbank"); assertEquals(listOf(124900L), u.map { it.kurus }); assertEquals(listOf(9999L, 64950L, 124900L), Fiyat.uygun(l, "powerbank").map { it.kurus })
        assertEquals("649,50 TL", l[0].yazi); assertEquals("1.249 TL", l[1].yazi); assertEquals("En ucuzu 99,99 TL: Powerbank Kılıfı Silikon.", Fiyat.soz(Fiyat.uygun(l, "powerbank")))
    }
    @Test fun tek_yazida_ad_ve_fiyat() { val l = Fiyat.oku(Dal("", 0, listOf(Dal("Xiaomi Redmi 20000 mAh Powerbank 899,00 TL", 10), Dal("Ttec 10000 mAh Powerbank, 459 TL", 90)))); assertEquals(listOf(89900L, 45900L), l.map { it.kurus }); assertEquals("Xiaomi Redmi 20000 mAh Powerbank", l[0].ad); assertEquals("Ttec 10000 mAh Powerbank", l[1].ad) }
    @Test fun duz_siralanmis_sayfa() { val l = Fiyat.oku(Dal("", 0, listOf("Bosch Akülü Matkap GSR 120", "3.499,00 TL", "2.899,00 TL", "Makita Akülü Matkap DF333", "4.150 TL", "Einhell Akülü Vidalama Seti", "1.750 TL").mapIndexed { i, s -> Dal(s, i * 50) })); assertEquals(listOf("Bosch Akülü Matkap GSR 120" to 289900L, "Makita Akülü Matkap DF333" to 415000L, "Einhell Akülü Vidalama Seti" to 175000L), l.map { it.ad to it.kurus }) }
    @Test fun fiyati_once_yazan_kart() { val l = Fiyat.oku(Dal("", 0, listOf(kart(0, "259,90 TL", "Philips Led Ampul 9W E27"), kart(100, "120 TL", "Osram Led Ampul 8,5W")))); assertEquals(listOf(25990L, 12000L), l.map { it.kurus }) }
    @Test fun fiyat_olmayan_tutarlar() { for (m in listOf("500 TL üzeri 50 TL kupon", "3 x 150 TL taksit fırsatı", "Kargo 39,90 TL ek ücret")) assertTrue(m, Fiyat.oku(Dal("", 0, listOf(kart(0, "Deneme Ürünü Uzun Adı", m)))).isEmpty()) }
    @Test fun engel_sayfasi() { assertTrue(Fiyat.engelMi("Robot olmadığınızı doğrulayın")); assertFalse(Fiyat.engelMi("Powerbank fiyatları")) }
    @Test fun baska_urun_gosterilmez() { val l = listOf(Fiyat.Urun("Samsung Galaxy A15 Kılıf Şeffaf", 7900), Fiyat.Urun("Samsung Galaxy A15 128 GB Akıllı Telefon", 799900)); assertEquals(listOf(799900L), Fiyat.uygun(l, "samsung galaxy a15 telefon").map { it.kurus }) }
}

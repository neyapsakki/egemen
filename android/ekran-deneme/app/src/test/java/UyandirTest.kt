import com.bilgin.soz.*
import org.junit.Assert.*
import org.junit.Test

/** «Uyandır», «alarm kur»: sabah saati, neden ve tür. */
class UyandirTest {
    private val s = An.coz("2026-12-27 10:00")
    private fun k(m: String) = (Isler.coz(m, s) as? Is.Kur)?.l?.single()?.let { An.iso(it.zaman!!.gun).drop(5) + " " + it.zaman!!.saatYazi + " " + it.metin + (if (it.alarm) " A" else " H") } ?: Isler.coz(m, s).toString()
    @Test fun sozler() { val l = listOf("Yarın sabah yedide beni uyandır" to "12-28 07:00 Uyanma vakti A", "Beni yedide uyandır fırına gideceğim" to "12-28 07:00 Fırına gideceğim A", "Yarın altıda uyandır, otobüse yetişeceğim" to "12-28 06:00 Otobüse yetişeceğim A", "Yarın altıda beni uyandır çünkü otobüse yetişeceğim" to "12-28 06:00 Otobüse yetişeceğim A",
        "Alarm kur yediye" to "12-27 19:00 Alarm A", "Yarın beş buçuğa alarm kur" to "12-28 05:30 Alarm A", "Saat altıya alarm kur fırına gideceğim diye" to "12-27 18:00 Fırına gideceğim A", "Fırına gideceğim için beni sabah beşte uyandır" to "12-28 05:00 Fırına gideceğim A", "Şu sebepten dolayı uyandır yarın yedide hastaneye gidilecek" to "12-28 07:00 Hastaneye gidilecek A",
        "Yirmi dakika sonra beni uyandır" to "12-27 10:20 Uyanma vakti A", "Beni akşam yedide uyandır" to "12-27 19:00 Uyanma vakti A", "Yarın sabah altıda alarm kur sebebi ekmek dağıtımı" to "12-28 06:00 Ekmek dağıtımı A", "Yarın sabah altıda alarm kur, nedeni maya siparişi" to "12-28 06:00 Maya siparişi A", "Beni sekizde kaldır doktor randevum var" to "12-28 08:00 Doktor randevum var A",
        "Yarın sekizde un siparişini hatırlat" to "12-28 08:00 Un siparişini H", "Yarın yedide alarmı hatırlat" to null)
        val y = l.filter { (m, b) -> b != null && k(m) != b }.joinToString("\n") { (m, b) -> "$m\n   olmalı $b\n   çıkan  ${k(m)}" }; assertEquals("", y) }
    @Test fun tekrarli() { val h = (Isler.coz("Her sabah altıda uyandır", s) as Is.Kur).l.single(); assertTrue(h.alarm); assertNotNull(h.tekrar); assertEquals(360, h.zaman!!.dk) }
}

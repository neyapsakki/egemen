import com.bilgin.soz.*
import org.junit.Assert.*
import org.junit.Test

/** Mesajdan, sayfadan seçilen yazıdaki tarih doğru güne kurulmalı. */
class TarihYaziTest {
    private val s = An.coz("2026-12-27 10:00")
    private fun k(m: String) = (Isler.coz(m, s) as? Is.Kur)?.l?.single()?.let { An.iso(it.zaman!!.gun) + " " + it.zaman!!.saatYazi + " " + it.metin }
    @Test fun yazili_tarihler() { for ((m, z) in listOf(
        "05.01.2027 saat 14:30 dişçi hatırlat" to "2027-01-05 14:30 Dişçi", "05/01/2027 14.30 dişçi hatırlat" to "2027-01-05 14:30 Dişçi", "5 Ocak 2027 saat 14:30 dişçi hatırlat" to "2027-01-05 14:30 Dişçi", "3 Şubat 2027 Çarşamba 10:00 toplantı hatırlat" to "2027-02-03 10:00 Toplantı",
        "5 ocak saat 14:30 dişçi hatırlat" to "2027-01-05 14:30 Dişçi", "05.01 saat 14:30 dişçi hatırlat" to "2027-01-05 14:30 Dişçi", "15.03.2028 saat 09:00 vize hatırlat" to "2028-03-15 09:00 Vize", "28.12.26 saat 11:00 kargo hatırlat" to "2026-12-28 11:00 Kargo", "5.1.2027'de saat 16:00 dişçi hatırlat" to "2027-01-05 16:00 Dişçi")) assertEquals(m, z, k(m)) }
    @Test fun randevu_mesaji() { val m = k("Randevunuz 12.01.2027 tarihinde saat 09:15'tedir hatırlat")!!; assertTrue(m, m.startsWith("2027-01-12 09:15 ")) }
    @Test fun saatsiz_tarih() { val m = k("15.03.2027 vergi son gün hatırlat")!!; assertTrue(m, m.startsWith("2027-03-15 ")) }
    @Test fun gecmis_tarih_kurulmaz() { val c = Isler.coz("05.01.2020 saat 14:30 dişçi hatırlat", s); assertTrue("$c", c is Is.Cevap && "geçmiş" in c.soz) }
    @Test fun saat_tarih_sanilmaz() { for ((m, z) in listOf("Yarın 08.30'da un siparişini hatırlat" to "2026-12-28 08:30", "Bugün 17.05 ilaç hatırlat" to "2026-12-27 17:05", "Yarın 9.15 toplantı hatırlat" to "2026-12-28 09:15")) assertTrue(m + " " + k(m), k(m)!!.startsWith(z)) }
    @Test fun kisa_kayitlar_bozulmaz() { assertEquals("Fiyat 12.05 oldu", TarihYazi.al("Fiyat 12.05 oldu", s).metin); assertEquals("1.250,50 TL verdim", TarihYazi.al("1.250,50 TL verdim", s).metin); assertEquals("192.168.01.20 adresi", TarihYazi.al("192.168.01.20 adresi", s).metin) }
}

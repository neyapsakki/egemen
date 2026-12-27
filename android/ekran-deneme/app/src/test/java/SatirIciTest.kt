import com.bilgin.soz.SatirIci
import org.junit.Assert.*
import org.junit.Test
class SatirIciTest {
    @Test fun hesap() { for ((s, y) in listOf("1450 * 3 =" to "4.350", "Un 1.450,50 x 2=" to "2.901", "12*(3+4)=" to "84", "500 + %20 =" to "600", "500-%10=" to "450", "480 * %8 =" to "38,4", "10/4 =" to "2,5", "100 : 3 =" to "33,33", "a = " to null, "5 =" to null, "Toplam = " to null, "10/0=" to null, "2026-12-27 =" to "1.987", "250 + 120 + 30 = " to "400", "tarih 5" to null, "5 +=" to null)) assertEquals(s, y, SatirIci.hesap(s)) }
    @Test fun bulur() { val s = "Ali 0532 123 45 67, TR33 0006 1005 1978 6457 8413 26 www.ornek.com. a@b.com 444 1 234"; assertEquals(listOf("05321234567", "TR330006100519786457841326", "www.ornek.com", "a@b.com", "4441234"), SatirIci.hepsi(s).map { it.deger }); assertEquals("05321234567", SatirIci.bul(s, 8)?.deger); assertNull(SatirIci.bul(s, 1))
        for (x in listOf("1450 ekmek 3200 lira", "12.12.2026 08:00", "TR33 0006 1005 1978 6457 8413 27", "10.500.250", "Sipariş 5321234")) assertEquals(x, emptyList<String>(), SatirIci.hepsi(x).map { it.deger }) }
}

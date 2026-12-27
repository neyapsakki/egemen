import com.bilgin.soz.*
import org.junit.Assert.assertEquals
import org.junit.Test

/** Saat nasıl söylenirse söylensin (ses tanımanın araya koyduğu virgüllerle de) doğru anlaşılır. Şimdi: 27 Aralık 04:52. */
class SaatSozTest {
    private val s = An.coz("2026-12-27 04:52")
    private fun b(m: String): String = (Isler.coz(Zincir.temizle(m), s) as? Is.Kur)?.l?.joinToString("&") { it.zaman.toString().substring(8) + (if (it.metin in listOf("Uyanma vakti", "Hatırlatma", "Alarm")) "" else " " + it.metin) } ?: Isler.coz(Zincir.temizle(m), s).toString().substringAfterLast('.')
    private fun k(z: String, vararg l: String) = assertEquals("", l.map { it to b(it) }.filter { it.second != z }.joinToString("\n") { "${it.first}\n      $z olmalı, çıkan ${it.second}" })
    @Test fun bes_kirk_bes() = k("27 05:45", "Beni beşi kırk, beşe alarm, kur uyandır.", "Saat beşi kırk beşe alarm kur beni uyandır.", "Beşi kırk beşte beni uyandır.", "Beş kırk beşe alarm kur.", "Saat beş kırk beşte uyandır beni.", "saat beş, kırk beş, alarm kur", "5 45'e alarm kur", "5.45'te uyandır", "5:45 alarm kur", "05:45'e alarm kurar mısın", "Beni sabah beşi kırk beş geçe uyandır.", "altıya çeyrek kala alarm kur", "altıya çeyrek var alarm kur", "Alarm kur beş kırk beşe.", "Bana saat beş kırk beş için alarm kur.", "sabah beş kırk beşte kaldır beni", "saat beşi kırk beş geçe alarmı kur", "5'i 45 geçe uyandır", "Saat 5 45 alarm kur.", "beşi kırk beşe kur alarmı", "altıya on beş dakika kala uyandır")
    @Test fun baska() { k("27 06:30", "altı buçukta uyandır", "saat altı buçuğa alarm kur", "Saat altı, buçuk alarm kur.", "sabah altı buçuk alarm kur", "altı otuzda uyandır beni", "6 30 a alarm kur"); k("27 07:10", "yediyi on geçe uyandır", "yedi ona alarm kur", "saat yediyi on geçe alarm kur"); k("27 06:00", "altıya alarm kur", "saat altı alarm kur", "altıda kaldır beni", "sabah altıya kur alarmı"); k("27 12:30", "yarımda alarm kur", "saat yarıma alarm kur", "on iki buçukta alarm kur"); k("27 05:52", "bir saat sonra uyandır", "bir saate uyandır beni", "beni bir saat sonraya kur", "bir saat sonrasına alarm kur"); k("27 05:20", "beşi yirmi geçe uyandır", "beş yirmide uyandır") }
    @Test fun isli() { k("27 08:15 Fırını kapat", "sekizi çeyrek geçe fırını kapat diye hatırlat", "Sekizi on beş geçe fırını kapat diye hatırlat"); k("28 14:20 Dişçi", "yarın ikiyi yirmi geçe dişçi hatırlat", "yarın on dört yirmide dişçiyi hatırlat".replace("dişçiyi", "dişçi")); k("27 10:52 Un al", "altı saat sonra un al diye hatırlat") }
    @Test fun dokunmaz() { assertEquals("Beş kırk ekmek ayır", Gundelik.saatDuz("Beş kırk ekmek ayır")); k("27 08:00 On beş ekmek ayır", "sekizde on beş ekmek ayır hatırlat"); k("27 09:00 İki yüz lira ver", "dokuzda iki yüz lira ver diye hatırlat") }
}
class HatirlatmaBulTest {
    @Test fun saatle_bulunur() { val s = An.coz("2026-12-27 04:52"); val l = listOf("Uyanma vakti" to An.coz("2026-12-27 05:45"), "Fırın" to An.coz("2026-12-27 06:52"))
        for (m in listOf("Beşi kırk beşteki alarmı altıya al.", "5.45'teki alarmı altıya al", "beş kırk beşteki alarmı altıya al")) { val t = Isler.coz(m, s) as Is.Tasi; assertEquals(m, listOf("Uyanma vakti"), Isler.bul(t.aranan, l, { it.first }, { it.second }, s).map { it.first }); assertEquals(m, "2026-12-27 06:00", Gundelik.yeniZaman(l[0].second, t.zaman, s).toString()) } }
}

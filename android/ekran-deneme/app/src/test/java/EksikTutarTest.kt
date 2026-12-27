import com.bilgin.soz.Anla
import com.bilgin.tablo.*
import org.junit.Assert.assertEquals
import org.junit.Test

/** Tutarı yazıyla söylenip boş kalmış eski masraf satırları bulunur, doldurulur; ötekilere dokunulmaz. */
class EksikTutarTest {
    @Test fun doldurur() { val k = Kitap(); for (m in listOf("simit 20", "Elden üç yüz elli verdim çaycıya", "Elektrikçi geldi", "benzin bin iki yüz lira")) SatirKoy.ekle(k, SatirKoy.coz(m)!!, 46383.0)
        val e = Topla.eksikler(k, Anla::kayitDuz); assertEquals(3, e.size); assertEquals(listOf(350.0, null, 1200.0), e.map { it.tutar }); assertEquals(20.0, Topla.coz(k, null, "")!!.toplam, 0.001)
        assertEquals(2, Topla.doldur(k, e)); assertEquals(1570.0, Topla.coz(k, null, "")!!.toplam, 0.001); assertEquals(1, Topla.eksikler(k, Anla::kayitDuz).size); val sf = k.sayfalar[0]; assertEquals("Elden çaycı", (sf.al(2, 1)!!.deger as Deger.Yazi).v); assertEquals("Elektrikçi geldi", (sf.al(3, 1)!!.deger as Deger.Yazi).v) }
    @Test fun dokunmaz() { val k = Kitap(); SatirKoy.ekle(k, SatirKoy.coz("ekmek 15")!!, 46383.0); assertEquals(0, Topla.eksikler(k, Anla::kayitDuz).size) }
    @Test fun masraf_ekle_kurali() { assertEquals("masraf" to "simit yirmi lira", com.bilgin.soz.Gundelik.masrafa("Masraf ekle simit yirmi lira.")); assertEquals("gider" to "çaycı 350", com.bilgin.soz.Gundelik.masrafa("gider yaz, çaycı 350")); assertEquals(null, com.bilgin.soz.Gundelik.masrafa("masraf ekle bakalım")) }
    @Test fun birkac_masraf() { for ((m, b) in listOf("markete iki yüz elli kasaba dört yüz verdim" to "markete 250 | kasaba 400", "bugün üç yüz lira benzin yüz lira yemek gitti" to "bugün benzin 300 | bugün yemek 100", "simit yirmi, çay on beş" to "simit 20 | çay 15", "benzin 1.200" to "benzin 1.200", "3 adet poğaça 7,5 lira" to "3 adet poğaça 7,5 lira", "elektrik 450 lira" to "elektrik 450 lira", "2026 vergisi 3200" to "2026 vergisi 3200")) assertEquals(m, b, Anla.kayitlar(m).joinToString(" | ")) }
}
